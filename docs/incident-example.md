# Relatório de incidente simulado

- Caso: portfolio/incident
- Estado: encerrado
- Classificação: OT_CONFIG / high
- Ativo: eng-01 (Supervisão OT; criticidade high)
- Alerta: OT_CONFIG:portfolio/ot-outside/0 gerado em 2026-12-23T03:09:46.645225+00:00
- Manutenção cadastrada: [{"asset": "eng-01", "start": "2026-01-15T12:00:00Z", "end": "2026-01-15T13:00:00Z", "ticket": "LAB-42"}]

## Linha do tempo

- 2026-01-15T11:00:00+00:00 — portfolio/ot-outside/0 — config_change / success (ingestão: 2026-12-23T03:09:46.644689+00:00)

## Histórico de decisão — dry run

- 2026-12-23T03:09:46.656894+00:00 — **aberto**: Alteração confirmada por log sintético, fora da janela LAB-42; ativo OT de criticidade alta.
- 2026-12-23T03:09:46.662935+00:00 — **em triagem**: Correlacionei o evento de origem com o inventário e a janela. Impacto no processo é desconhecido.
- 2026-12-23T03:09:46.667878+00:00 — **investigado**: Operação (simulada) não confirmou ordem emergencial. Hipótese não confirmada: erro de agenda. Lacunas: aprovação independente, identidade humana e comparação de parâmetros.
- 2026-12-23T03:09:46.672585+00:00 — **encerrado**: DRY RUN — responsável: líder de operação (simulado). Propor revisão do parâmetro e da ordem de serviço em conjunto com engenharia. Não propor isolamento imediato: pode comprometer a visibilidade e interromper o processo. Nenhuma ação executada; exercício encerrado.

## Controle autorizado

O mesmo tipo de alteração foi ingerido no início da janela LAB-42, sem alerta.

Resultados: {"passed": 8, "run": "portfolio", "latencies_ms": [0.101, 0.145, 0.536], "p95_ms_nearest_rank": 0.536}
