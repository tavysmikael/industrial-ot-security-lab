# Regras e runbooks de triagem

Os alertas contêm o identificador da execução, ativo, zona, criticidade,
janelas de manutenção cadastradas, intervalo UTC e IDs das evidências.
Somente coloque no caso o que pode ser sustentado pelos eventos. Hipóteses
e lacunas devem ficar separadas de fatos.

## AUTH_CHAIN — acesso após sequência de falhas (alta)

- **Hipótese/fontes:** um acesso bem-sucedido após tentativas repetidas pode
  indicar uso indevido; exige fonte de autenticação que registre ambos os resultados.
- **Campos e janela:** mesma execução, ativo e conta; ação `login`, categoria
  `auth`, eventos de falha distintos em `[sucesso − 5 min, sucesso)`; exige três.
  Horários iguais ao sucesso não comprovam precedência. O atraso de ingestão não
  altera a janela; ao chegar nova evidência relevante a lista pode ser atualizada.
- **Falsos positivos:** erros de digitação, senha expirada ou cliente com credencial antiga.
- **Verificar:** sequência UTC, identidade e origem disponíveis, histórico da conta e
  dados ausentes (MFA e endereço de origem não são simulados). Propor verificação
  com o dono fictício da conta, não bloqueio automático.

## OT_CONFIG — alteração OT fora da manutenção (alta)

- **Hipótese/fontes:** uma mudança bem-sucedida no ativo OT pode estar sem
  cobertura operacional. Exige log de engenharia e inventário de manutenção.
- **Campos e janela:** categoria `maintenance`, ação `config_change`, resultado
  `success`, ativo, zona e horário do evento. Compara com janela aprovada por ativo
  `[início, fim)`; para `eng-01`, autorização LAB-42 é 12:00–13:00 UTC. Trata-se
  de contexto fictício por ativo e horário, não validação de identidade ou de
  autorização de cada operação.
- **Falsos positivos:** relógio incorreto, janela não cadastrada ou extensão de emergência.
- **Verificar:** IDs, UTC, escopo, ordem de serviço e parâmetro antes/depois.
  Contatar operação (simulada); perguntar por emergência e estado seguro. Registrar
  impacto de perda de supervisão ou parada antes de propor contenção; priorizar
  observar e revisar junto da operação. Nunca aplicar a ação neste laboratório.

## ZONE_FLOW — observação fora da política (média)

- **Hipótese/fontes:** um coletor observou comunicação interzona fora da política
  fictícia. O gerador publica descrição de fluxo, sem enviar pacotes aos ativos.
- **Campos e janela:** evento único; categoria `network`, ação `observe_flow`,
  resultado `observed`, ativo, destino, zonas e allowlist direcional. Fluxos
  intrazona não são avaliados nesta regra.
- **Falsos positivos:** inventário desatualizado, exceção temporária ou atribuição errada.
- **Verificar:** direção, criticidade dos dois pontos, mudanças recentes e exceções.
  Propor revisão da política com as equipes responsáveis.

## SOURCE_GAP — perda de visibilidade (média)

- **Hipótese/fontes:** um coletor previamente observado não confirmou continuidade.
  É evidência de lacuna de observação, não de incidente no ativo.
- **Campos e janela:** execução, fonte, `health/heartbeat/success`, tempo de chegada.
  Prazo de 10 s a partir do último heartbeat aceito, verificado em ciclos de ~1 s.
  Reenvio do mesmo ID e heartbeat antigo fora de ordem não renovam a saúde.
  O encerramento explícito do exercício evita alertar pela parada planejada.
- **Falsos positivos:** atraso do emissor, fila, reinício do coletor ou manutenção.
- **Verificar:** último heartbeat, diferença evento/chegada, outras fontes de
  observação e confirmação da operação. Propor restabelecer observabilidade antes
  de concluir sobre a saúde do CLP.

## Ciclo do caso

`aberto → em triagem → investigado → encerrado`. O SOC guarda uma cópia do alerta e
dos eventos ordenados na abertura, além do histórico de decisões. O encerramento
descreve quem faria o quê, por quê e o possível impacto; todo registro é dry run.
