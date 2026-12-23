# Industrial OT Security Lab

Laboratório SOC de TI/OT com ingestão HTTP, correlação, busca, painel e casos persistentes. Todos os ativos e eventos são fictícios. O laboratório não abre conexões com os ativos que representa e não executa ações de contenção.

## Início rápido no macOS

Pré-requisitos: Docker Desktop com Compose v2 ou posterior e Python 3.13. O emissor e os testes usam apenas a biblioteca padrão. O contêiner executa Python 3.13.11 em imagem multiarch fixada por digest.

```bash
docker compose up -d --build --wait
python3 lab.py demo
open http://127.0.0.1:8765/
```

O comando mostra o identificador da execução. Use-o como filtro no painel. O relatório gerado fica em `artifacts/incident.md`. A API também permite consultar `/alerts?q=IDENTIFICADOR`, `/events?q=IDENTIFICADOR` e `/cases?q=IDENTIFICADOR`. Cada execução usa IDs novos por padrão, sem sobrescrever os casos anteriores.

Para parar preservando os dados: `docker compose down`. Para **apagar todos os eventos, alertas e casos do volume do laboratório**, após guardar o que precisa: `docker compose down -v`. O relatório exportado no host não é removido.

## Arquitetura

```mermaid
flowchart LR
    subgraph TI["TI corporativa · zona lógica"]
        CORP["corp-01 · servidor"]
    end
    subgraph SUP["Supervisão OT · zona lógica"]
        ENG["eng-01 · estação de engenharia"]
        HMI["hmi-01 · supervisório"]
    end
    subgraph CEL["Célula industrial · zona lógica"]
        PLC["plc-01 · CLP virtual"]
    end
    CORP & ENG & HMI & PLC --> GEN["Emissor Python real no host"]
    GEN -->|"JSON sintético · HTTP loopback"| SOC
    subgraph NET["Bridge Compose · rede real"]
        SOC["SOC · coletor, regras, busca e painel"]
        SOC <--> DB[("SQLite · volume persistente")]
    end
    SOC -->|"HTTP loopback"| USER["Analista no navegador"]
```

| Zona | Ativo / componente | Fonte | Implementação |
|---|---|---|---|
| TI corporativa | `corp-01` (média) | `auth`: autenticação, sistema e observação de fluxo | Simulada |
| Supervisão OT | `eng-01` (alta) | `engineering`: alterações e manutenção | Simulada |
| Supervisão OT | `hmi-01` (alta) | `supervision`: supervisão, fluxo e heartbeat | Simulada |
| Célula industrial | `plc-01` (crítica) | `cell`: heartbeat | Simulada |
| Monitoramento SOC | Serviço Python/SQLite | API, watchdog, regras, painel e casos | Real |

As zonas TI/OT não são redes Docker: são atributos do inventário. A bridge é dedicada ao serviço SOC; não representa uma DMZ ou segmentação industrial real. Só a porta `127.0.0.1:8765` é publicada. O MVP é local e não oferece autenticação multiusuário, TLS, alta disponibilidade ou retenção automática. Não publique a porta em outra interface.

### Escolha do SIEM

A [documentação oficial do Wazuh](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html) inclui ARM64, mas exige 4 núcleos, 8 GB de RAM e 50 GB para nó único. O Docker Desktop disponível reportou `aarch64`, 10 CPUs e 8.319.438.848 bytes (~7,75 GiB); o serviço completo não foi instalado. A alternativa sem dependências, baseada no [SQLite do Python](https://docs.python.org/3.13/library/sqlite3.html) e [Docker Compose](https://docs.docker.com/compose/), mantém ingestão, persistência, busca, detecção e painel reais. O objetivo é um SIEM mínimo de laboratório, não paridade com Wazuh.

### Eventos e contexto temporal

O coletor exige `synthetic: true` e valida o par fonte/ativo. Normaliza UTC com fuso obrigatório e mantém o evento original. O campo `timestamp` reflete o evento, `ingested` a chegada e `created` a detecção. A chave do evento deduplica reenvios idênticos; reutilizar a chave com outro conteúdo retorna erro. A regra de autenticação reavalia a correlação por horário do evento mesmo se o sucesso chegar primeiro. Cada alerta mantém os IDs das evidências, zona, criticidade e janelas cadastradas.

## Cenários

| Alerta | Positivo | Controle |
|---|---|---|
| `AUTH_CHAIN` | Três falhas e sucesso no intervalo inclusivo de 5 min entre a primeira falha e o sucesso | Primeira falha a 5 min e 1 s; sobram duas falhas válidas |
| `OT_CONFIG` | Mudança de parâmetro às 11h UTC | A mesma mudança às 12h UTC, início da janela LAB-42 |
| `ZONE_FLOW` | Observação fictícia de `corp-01 → plc-01` | Observação fictícia de `hmi-01 → plc-01` |
| `SOURCE_GAP` | Sem novo heartbeat do coletor `cell` por 10 s | `supervision` renova heartbeat e depois encerra o exercício explicitamente |

O contador de saúde usa tempo de **chegada**, não a data antiga do log gerado. O watchdog roda sem depender de consulta ao painel. As fontes que nunca emitiram heartbeat aparecem como “não observada”; o alerta exige uma fonte previamente observada. Alertas históricos permanecem após a recuperação. Detalhes das hipóteses, limites e falsos positivos estão nos [runbooks](docs/runbooks.md).

![Painel real da execução portfolio mostrando fontes, alertas e linha do tempo](docs/painel.png)


## Roteiro manual de cinco minutos

Deixe estes passos para a revisão manual, depois das verificações automatizadas:

1. Inicie o Compose e execute `python3 lab.py demo`. Abra o painel e filtre pelo ID mostrado.
2. Expanda `OT_CONFIG`. Localize o evento pelo ID na linha do tempo; compare 11h UTC com a janela LAB-42 e confira a hora de chegada separadamente.
3. Localize o evento de controle das 12h UTC. Confirme o contexto autorizado nos detalhes do evento e a ausência de um segundo alerta OT para essa execução.
4. Confira o histórico, responsável simulado e lacunas no [exemplo de relatório](docs/incident-example.md) e no relatório recém-gerado. Nenhuma proposta é executada.
5. Opcional: execute `python3 lab.py integration`, filtre pelo novo ID e compare `cell` sem heartbeat com `supervision` em “exercício concluído”. Confira a evidência no alerta e não interprete a lacuna como atividade maliciosa do CLP.

## Testes

```bash
python3 -m pip install ruff==0.15.7   # em ambiente virtual
ruff check .
python3 -m unittest -v
docker compose config --quiet
python3 lab.py integration            # com o Compose ativo
```

O [workflow](.github/workflows/ci.yml) cobre lint, testes locais determinísticos, validação Compose e integração HTTP completa no Ubuntu. A integração consulta a API e o HTML do painel, testa duplicidade e verifica o caso persistido, incluindo a variação autorizada. Confira as [medições locais](docs/validation.md) e o status de publicação.
