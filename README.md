security-monitoring| `OT_CONFIG` | Mudança de parâmetro às 11h UTC | A mesma mudança às 12h UTC, início da janela LAB-42 |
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
