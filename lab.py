"""Deterministic synthetic emitter and live integration/case demonstration."""
import argparse
import json
import math
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from soc import SOURCES

BASE = "http://127.0.0.1:8765"
EPOCH = datetime.fromisoformat("2026-01-15T11:00:00+00:00")
SCENARIOS = json.loads(Path(__file__).with_name("scenarios.json").read_text())


def generate(name, run):
    scenario = SCENARIOS[name]
    source = scenario["source"]
    return [
        {"id": f"{run}/{name}/{idx}", "scenario": f"{run}/{name}", "synthetic": True,
         "timestamp": (EPOCH + timedelta(seconds=offset)).isoformat(),
         "source": source, "asset": SOURCES[source], "category": category, "action": action,
         "result": result, **details}
        for idx, (offset, category, action, result, details) in enumerate(scenario["events"])
    ]


def request(path, data=None, query=None):
    if query is not None:
        path += "?" + urlencode({"q": query})
    body = json.dumps(data).encode() if data is not None else None
    with urlopen(Request(BASE + path, body, {"Content-Type": "application/json"}), timeout=5) as result:
        if result.headers.get_content_type() == "application/json":
            return json.load(result)
        return result.read().decode()


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def emit(events):
    for event in events:
        request("/events", event)


def check_scenario(name, run, events):
    scenario = f"{run}/{name}"
    actual = request("/alerts", query=scenario)
    require(sorted(row["rule"] for row in actual) == SCENARIOS[name]["expected"],
            f"{name}: unexpected alerts: {actual}")
    persisted = request("/events", query=scenario)
    require({row["id"] for row in persisted} == {row["id"] for row in events},
            f"{name}: missing or duplicate evidence")
    require(all(row["id"] in request("/", query=scenario) for row in actual),
            f"{name}: alert missing from dashboard")
    return actual


def investigate(run, finding):
    notes = {
        "aberto": "Alteração confirmada por log sintético, fora da janela LAB-42; ativo OT de criticidade alta.",
        "em triagem": "Correlacionei o evento de origem com o inventário e a janela. Impacto no processo é desconhecido.",
        "investigado": "Operação (simulada) não confirmou ordem emergencial. Hipótese não confirmada: erro de agenda. "
                       "Lacunas: aprovação independente, identidade humana e comparação de parâmetros.",
        "encerrado": "DRY RUN — responsável: líder de operação (simulado). Propor revisão do parâmetro e da ordem "
                     "de serviço em conjunto com engenharia. Não propor isolamento imediato: pode comprometer a "
                     "visibilidade e interromper o processo. Nenhuma ação executada; exercício encerrado.",
    }
    case_id = f"{run}/incident"
    for state, note in notes.items():
        case = request("/cases", {"id": case_id, "state": state, "alert": finding["id"], "note": note})
    stored = request("/cases", query=case_id)
    require(stored == [case] and case["state"] == "encerrado" and len(case["history"]) == 4,
            "case was not durably closed")
    require([event["id"] for event in case["timeline"]] == finding["events"], "timeline mismatch")
    return case


def exercise(run, full):
    names = list(SCENARIOS) if full else ["ot-outside", "ot-approved"]
    results = {}
    delayed = {}
    for name in names:
        events = generate(name, run)
        if name.startswith("health-"):
            emit(events[:1])
            delayed[name] = events
            continue
        emit(events)
        require(request("/events", events[0]) == {"inserted": False}, "duplicate inserted")
        results[name] = check_scenario(name, run, events)
        if name == "ot-outside":
            case = investigate(run, results[name][0])
    if delayed:
        time.sleep(7)
        emit(delayed["health-control"][1:2])
        deadline = time.monotonic() + 7
        while not request("/alerts", query=f"{run}/health-gap") and time.monotonic() < deadline:
            time.sleep(0.25)
        statuses = request("/health")
        require(any(row.get("scenario") == f"{run}/health-control" and row["status"] == "ativa"
                    for row in statuses), "control source was not active at gap detection")
        emit(delayed["health-control"][2:])
        for name, events in delayed.items():
            results[name] = check_scenario(name, run, events)
    latency = sorted(row["latency_ms"] for findings in results.values() for row in findings
                     if row["latency_ms"] is not None)
    metrics = {"passed": len(results), "run": run, "latencies_ms": latency,
               "p95_ms_nearest_rank": latency[math.ceil(0.95 * len(latency)) - 1]}
    return case, metrics


def write_report(case, metrics, path):
    finding = case["alert"]
    lines = [
        "# Relatório de incidente simulado", "",
        f"- Caso: {case['id']}", f"- Estado: {case['state']}",
        f"- Classificação: {finding['rule']} / {finding['severity']}",
        f"- Ativo: {finding['asset']} ({finding['zone']}; criticidade {finding['criticality']})",
        f"- Alerta: {finding['id']} gerado em {finding['created']}",
        f"- Manutenção cadastrada: {json.dumps(finding['maintenance'], ensure_ascii=False)}",
        "", "## Linha do tempo", "",
    ]
    lines.extend(f"- {row['timestamp']} — {row['id']} — {row['action']} / {row['result']} "
                 f"(ingestão: {row['ingested']})" for row in case["timeline"])
    lines.extend(["", "## Histórico de decisão — dry run", ""])
    lines.extend(f"- {row['at']} — **{row['state']}**: {row['note']}" for row in case["history"])
    lines.extend(["", "## Controle autorizado", "",
                  "O mesmo tipo de alteração foi ingerido no início da janela LAB-42, sem alerta.",
                  "", f"Resultados: {json.dumps(metrics)}", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("demo", "integration", "emit"))
    cli.add_argument("--scenario", choices=SCENARIOS)
    cli.add_argument("--run", default=None)
    cli.add_argument("--report", type=Path, default=Path("artifacts/incident.md"))
    args = cli.parse_args()
    run = args.run or uuid.uuid4().hex[:12]
    if args.command == "emit":
        if not args.scenario:
            cli.error("--scenario is required for emit")
        emit(generate(args.scenario, run))
        print(f"{run}/{args.scenario}")
        return
    case, metrics = exercise(run, args.command == "integration")
    write_report(case, metrics, args.report)
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
