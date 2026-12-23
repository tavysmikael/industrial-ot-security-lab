# Evidências e medições

## macOS / Docker Desktop

- Host `Darwin arm64`; VM Docker `aarch64`, 10 CPUs e ~7,75 GiB disponíveis.
  Docker Compose v5.8.1. Emissor e testes no host com Python 3.13.18; SOC em Python 3.13.11.
- Ruff sem diagnósticos, **8/8 testes** unitários/de regra e Compose válido.
- Execução `portfolio`: **8/8 cenários HTTP** com o resultado esperado, incluindo quatro controles;
  18 eventos únicos, quatro alertas, caso aberto e encerrado em dry run. A consulta ao
  HTML confirmou que os alertas estavam no painel. A [captura](painel.png) é do painel real.
- `OT_CONFIG`: **0,536 ms**; `AUTH_CHAIN`: **0,145 ms**; `ZONE_FLOW`: **0,101 ms**.
  Medição interna entre o recebimento do evento que completou a regra e a geração
  do alerta; não inclui a ida e volta HTTP, a renderização ou o commit do SQLite.
  O P95 por posto mais próximo foi 0,536 ms (n=3, equivale ao máximo). Não é benchmark.
- `SOURCE_GAP`: aproximadamente **10,17 s** desde o último heartbeat até a geração
  do alerta (prazo de 10 s e verificação periódica). A medição não entra no P95
  das regras acionadas por eventos.
- Uma amostra de `docker stats --no-stream` após o primeiro smoke observou **0,24% CPU
  e 15,05 MiB RAM**. Limites configurados: 1 CPU e 256 MiB. A imagem observada
  tinha aproximadamente **201 MB** de uso em disco, incluindo camadas, e **43,1 MB**
  de conteúdo segundo o Docker. O SQLite ocupava 80 KiB após os ensaios locais; o volume cresce com a retenção; não há
  expurgo automático. Essas medidas não incluem o custo da VM Docker.

## CI e revisão

- [PR #1 — implementação e CI](https://github.com/tavysmikael/industrial-ot-security-lab/pull/1)
  tem base `main`. [Workflow Validate lab](https://github.com/tavysmikael/industrial-ot-security-lab/actions/workflows/ci.yml)
  executa Ruff, unittest, Compose e integração em runner Ubuntu.
- O PR de documentação é empilhado sobre `feat/soc-lab`, para separar os diffs.
  Revise a implementação antes da documentação; ambos ficam abertos para revisão.

## Três decisões de projeto

1. **Manutenção:** comparar o horário do evento, não o da ingestão, com a janela
   UTC semiaberta do ativo. O início é autorizado; o fim não é. A janela prova
   cobertura temporal de um ticket fictício, não autoria ou autorização individual.
2. **Visibilidade:** observar continuidade de fontes separadamente. Um heartbeat
   ausente após o prazo é uma lacuna de telemetria e não prova falha ou comprometimento do CLP.
3. **Contenção OT:** quem opera o processo precisa avaliar consequências para segurança,
   disponibilidade e supervisão antes de qualquer isolamento. O caso registra proposta,
   responsável e justificativa; não aciona equipamentos.
