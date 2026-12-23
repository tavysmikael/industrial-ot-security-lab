"""Local collector, correlation store and analyst dashboard."""
import html
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

INVENTORY = json.loads(Path(__file__).with_name("inventory.json").read_text())
ASSETS = INVENTORY["assets"]
SOURCES = INVENTORY["sources"]
TIMEOUT = timedelta(seconds=10)
AUTH_WINDOW = timedelta(minutes=5)
DB = os.getenv("LAB_DB", "lab.sqlite")


def utc(value=None):
    if value is None:
        return datetime.now(UTC).isoformat()
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("timezone required")
    return result.astimezone(UTC).isoformat()


@contextmanager
def database(path=None):
    connection = sqlite3.connect(path or DB)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY, scenario TEXT NOT NULL,
            body TEXT NOT NULL, ingested TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS scenario_events ON events(scenario);
        CREATE TABLE IF NOT EXISTS alerts (
            id TEXT PRIMARY KEY, scenario TEXT NOT NULL,
            body TEXT NOT NULL, created TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cases (
            id TEXT PRIMARY KEY, body TEXT NOT NULL
        );
    """)


def normalize(raw):
    if raw.get("synthetic") is not True:
        raise ValueError("only synthetic events are accepted")
    fields = ("id", "scenario", "asset", "source", "category", "action", "result", "timestamp")
    event = {field: raw[field] for field in fields}
    if not all(isinstance(value, str) and value.strip() for value in event.values()):
        raise ValueError("nonempty string fields required")
    if SOURCES[event["source"]] != event["asset"]:
        raise ValueError("source does not match inventory")
    event.update(timestamp=utc(event["timestamp"]), zone=ASSETS[event["asset"]]["zone"],
                 severity="info", synthetic=True, original=raw)
    if event["category"] == "maintenance":
        event["approved_maintenance"] = maintenance(event["asset"], event["timestamp"])
    if event["action"] == "observe_flow" and raw.get("destination") not in ASSETS:
        raise ValueError("unknown destination")
    if event["category"] == "auth" and not isinstance(raw.get("account"), str):
        raise ValueError("account required")
    return event


def maintenance(asset, timestamp):
    return next((window for window in INVENTORY["maintenance"]
                 if window["asset"] == asset
                 and utc(window["start"]) <= timestamp < utc(window["end"])), None)


def alert(db, rule, severity, event, evidence, trigger=None, observed=None):
    alert_id = f"{rule}:{event['id']}"
    now = observed or utc()
    windows = [window for window in INVENTORY["maintenance"] if window["asset"] == event["asset"]]
    body = {
        "id": alert_id, "rule": rule, "severity": severity, "created": now,
        "scenario": event["scenario"], "asset": event["asset"], "zone": event["zone"],
        "criticality": ASSETS[event["asset"]]["criticality"], "maintenance": windows,
        "approved_maintenance": maintenance(event["asset"], event["timestamp"]),
        "start": evidence[0]["timestamp"], "end": event["timestamp"],
        "events": [item["id"] for item in evidence],
        "latency_ms": round((datetime.fromisoformat(now) -
                             datetime.fromisoformat(trigger or event["ingested"])).total_seconds() * 1000, 3),
    }
    if rule == "SOURCE_GAP":
        body["end"] = now
        body["source"] = event["source"]
        body["latency_ms"] = None
    existing = db.execute("SELECT body FROM alerts WHERE id = ?", (alert_id,)).fetchone()
    if existing:
        previous = json.loads(existing[0])
        if rule != "AUTH_CHAIN" or previous["events"] == body["events"]:
            return
        for field in ("created", "latency_ms"):
            body[field] = previous[field]
        db.execute("UPDATE alerts SET body = ? WHERE id = ?", (json.dumps(body), alert_id))
        return
    db.execute("INSERT INTO alerts VALUES (?, ?, ?, ?)",
               (alert_id, event["scenario"], json.dumps(body), now))


def scenario_events(db, scenario):
    return [json.loads(row[0]) for row in db.execute(
        "SELECT body FROM events WHERE scenario = ?", (scenario,)
    )]


def correlate_auth(db, trigger):
    group = [event for event in scenario_events(db, trigger["scenario"])
             if event["category"] == "auth" and event["action"] == "login"
             and event["asset"] == trigger["asset"]
             and event["original"]["account"] == trigger["original"]["account"]]
    for success in group:
        if success["result"] != "success":
            continue
        end = datetime.fromisoformat(success["timestamp"])
        failures = sorted(
            (event for event in group if event["result"] == "failure"
             and end - AUTH_WINDOW <= datetime.fromisoformat(event["timestamp"]) < end),
            key=lambda row: (row["timestamp"], row["id"]),
        )
        if len(failures) >= 3:
            alert(db, "AUTH_CHAIN", "high", success, [*failures, success], trigger["ingested"])


def health(db, now):
    latest = {}
    for event in search(db, "events"):
        if (event["category"] != "health" or event["result"] != "success"
                or event["action"] not in {"heartbeat", "exercise_end"}):
            continue
        key = event["scenario"], event["source"]
        previous = latest.get(key)
        if previous is None or (event["timestamp"], event["ingested"]) > (previous["timestamp"], previous["ingested"]):
            latest[key] = event
    rows = []
    for (scenario, source), event in sorted(latest.items()):
        age = datetime.fromisoformat(now) - datetime.fromisoformat(event["ingested"])
        status = "ativa"
        if event["action"] == "exercise_end":
            status = "exercício concluído"
        elif age >= TIMEOUT:
            status = "sem heartbeat"
            alert(db, "SOURCE_GAP", "medium", event, [event], observed=now)
        rows.append({"source": source, "scenario": scenario, "status": status,
                     "event_time": event["timestamp"], "ingested": event["ingested"]})
    for source in sorted(SOURCES.keys() - {row["source"] for row in rows}):
        rows.append({"source": source, "status": "não observada"})
    return rows


def ingest(db, raw, received=None):
    event = normalize(raw)
    event["ingested"] = received or utc()
    existing = db.execute("SELECT body FROM events WHERE id = ?", (event["id"],)).fetchone()
    if existing:
        if json.loads(existing[0])["original"] != raw:
            raise ValueError("event ID already refers to different data")
        return False
    if event["category"] == "health":
        health(db, event["ingested"])
    db.execute("INSERT INTO events VALUES (?, ?, ?, ?)",
               (event["id"], event["scenario"], json.dumps(event), event["ingested"]))
    if (event["category"], event["action"], event["result"]) == ("maintenance", "config_change", "success"):
        if event["zone"] != "TI" and event["approved_maintenance"] is None:
            alert(db, "OT_CONFIG", "high", event, [event])
    if event["category"] == "auth" and event["action"] == "login":
        correlate_auth(db, event)
    if (event["category"], event["action"], event["result"]) == ("network", "observe_flow", "observed"):
        destination = raw["destination"]
        if ASSETS[destination]["zone"] != event["zone"] and [
            event["asset"], destination
        ] not in INVENTORY["allowed_flows"]:
            alert(db, "ZONE_FLOW", "medium", event, [event])
    return True


def search(db, table, query=""):
    if table not in {"events", "alerts", "cases"}:
        raise ValueError("invalid collection")
    return [json.loads(row[0]) for row in db.execute(
        f"SELECT body FROM {table} WHERE instr(lower(body), lower(?)) > 0", (query,)
    )]


CASE_STATES = ("aberto", "em triagem", "investigado", "encerrado")


def advance_case(db, request):
    case_id = request["id"]
    next_state = request["state"]
    note = request["note"]
    if not all(isinstance(value, str) and value.strip() for value in (case_id, next_state, note)):
        raise ValueError("case requires id, state and note")
    record = db.execute("SELECT body FROM cases WHERE id = ?", (case_id,)).fetchone()
    if record:
        case = json.loads(record[0])
        if case["state"] == next_state and case["history"][-1]["note"] == note:
            return case
        allowed = CASE_STATES[CASE_STATES.index(case["state"]) + 1:]
        if not allowed or allowed[0] != next_state:
            raise ValueError("invalid case transition")
    elif next_state == CASE_STATES[0]:
        row = db.execute("SELECT body FROM alerts WHERE id = ?", (request["alert"],)).fetchone()
        if not row:
            raise ValueError("unknown alert")
        finding = json.loads(row[0])
        evidence = [event for event in scenario_events(db, finding["scenario"])
                    if event["id"] in finding["events"]]
        case = {"id": case_id, "alert": finding, "dry_run": True, "history": [],
                "timeline": sorted(evidence, key=lambda event: (event["timestamp"], event["id"]))}
    else:
        raise ValueError("initial state must be aberto")
    case["state"] = next_state
    case["history"].append({"state": next_state, "at": utc(), "note": note})
    db.execute("INSERT OR REPLACE INTO cases VALUES (?, ?)", (case_id, json.dumps(case)))
    return case


def dashboard(db, query):
    def table(rows, columns):
        header = "".join(f"<th>{html.escape(label)}</th>" for _, label in columns)
        data = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(row.get(key, '—')))}</td>" for key, _ in columns) + "</tr>"
            for row in rows
        )
        return f"<table><thead><tr>{header}</tr></thead><tbody>{data}</tbody></table>"

    statuses = [row for row in health(db, utc())
                if not row.get("scenario") or query.casefold() in json.dumps(row, ensure_ascii=False).casefold()]
    sections = ["<h2>Saúde das fontes</h2>" + table(statuses, [
        ("source", "Fonte"), ("scenario", "Cenário"), ("status", "Estado"),
        ("event_time", "Evento UTC"), ("ingested", "Ingestão UTC"),
    ])]
    alerts = search(db, "alerts", query)
    counts = {}
    for entry in alerts:
        key = entry["severity"], entry["zone"]
        counts[key] = counts.get(key, 0) + 1
    sections.append("<h2>Alertas por severidade e zona</h2>" + table(
        [{"severity": sev, "zone": zone, "count": count} for (sev, zone), count in sorted(counts.items())],
        [("severity", "Severidade"), ("zone", "Zona"), ("count", "Total")],
    ))
    for collection in ("alerts", "events"):
        rows = search(db, collection, query)
        rows.sort(key=lambda row: row.get("timestamp", row.get("created")), reverse=True)
        items = "".join(
            f"<details><summary>{html.escape(' · '.join((row.get('timestamp', row.get('created')), row['asset'], row.get('rule', row['id']))))}</summary>"
            f"<pre>{html.escape(json.dumps(row, ensure_ascii=False, indent=2))}</pre></details>"
            for row in rows
        )
        label = {"alerts": "Alertas e ativos afetados", "events": "Linha do tempo"}[collection]
        sections.append(f"<h2>{label} ({len(rows)})</h2>{items}")
    return ('''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>Industrial OT SOC</title><style>
body{font:16px system-ui;background:#101923;color:#ebf1f7;max-width:1050px;margin:2rem auto;padding:0 1rem}
pre{white-space:pre-wrap;background:#1c2b3c;padding:1rem}a{color:#91e3da}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:.65rem;border-bottom:1px solid #35475a}
summary{padding:.5rem;cursor:pointer}h2{color:#91e3da}
</style><h1>Industrial OT SOC</h1><p>Telemetria sintética · UTC</p>
<form><label>Busca <input name="q" value="''' + html.escape(query, quote=True)
            + '"></label><button>Buscar</button></form>' + "".join(sections))


class Handler(BaseHTTPRequestHandler):
    def send_data(self, payload, status=200, content_type="application/json"):
        data = (json.dumps(payload) if content_type == "application/json" else payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query).get("q", [""])[0]
        with database() as db:
            if url.path == "/":
                self.send_data(dashboard(db, query), content_type="text/html; charset=utf-8")
            elif url.path in {"/events", "/alerts", "/cases"}:
                self.send_data(search(db, url.path[1:], query))
            elif url.path == "/health":
                self.send_data(health(db, utc()))
            else:
                self.send_data({"error": "not found"}, 404)

    def do_POST(self):
        try:
            if self.path not in {"/events", "/cases"}:
                self.send_data({"error": "not found"}, 404)
                return
            if self.headers.get_content_type() != "application/json":
                raise ValueError("expected application/json")
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32768:
                raise ValueError("invalid body length")
            raw = json.loads(self.rfile.read(length))
            if not isinstance(raw, dict):
                raise ValueError("expected a JSON object")
            with database() as db:
                if self.path == "/cases":
                    response = advance_case(db, raw)
                    status = 200
                else:
                    inserted = ingest(db, raw)
                    response, status = {"inserted": inserted}, 201 if inserted else 200
            self.send_data(response, status)
        except (ValueError, KeyError, TypeError) as error:
            self.send_data({"error": str(error)}, 400)


class LabServer(HTTPServer):
    def service_actions(self):
        if getattr(self, "next_health", 0) <= datetime.now(UTC).timestamp():
            with database() as db:
                health(db, utc())
            self.next_health = datetime.now(UTC).timestamp() + 1


if __name__ == "__main__":
    with database() as db:
        initialize(db)
    LabServer((os.getenv("LAB_HOST", "0.0.0.0" if os.getenv("LAB_DB") else "127.0.0.1"), 8765),
              Handler).serve_forever()
