# Tarefas
> Regra: no máximo **3 itens em AGORA**. Termine antes de puxar mais.
> Responsável: L = Leonardo, P = Perplexity, C = Claude.

## AGORA — Sprint 0: Viabilidade
| ID | Tarefa | Resp. | Insumo | Pronta quando | Status |
|---|---|---|---|---|---|
| T-01 | Mapear fontes de dados: URL, cobertura, granularidade, limitações | P | PROJECT_BRIEF | `source_register.csv` com todas as fontes candidatas preenchidas | A FAZER |
| T-02 | Convenções de custo fiscal na literatura e em relatórios oficiais | P | D-001 | Seção 1 do `methodology_review.md` com ≥3 métodos com fonte | A FAZER |
| T-03 | Preencher os A DEFINIR do PROJECT_BRIEF (prazos, orientador, pergunta) | L | — | Nenhum A DEFINIR em Escopo e Prazos | A FAZER |

## PRÓXIMAS
| ID | Tarefa | Resp. | Pronta quando |
|---|---|---|---|
| T-04 | Baixar dados brutos, reportar esquemas, cobertura e dados faltantes — **EM ANDAMENTO (parcial, 2026-11-07):** BNDES, BCB e IBGE feitos e perfilados; gate de taxa e prazo passa. Faltam RAIS, DPMFi, NTN-B e TLP. Ver `handoffs/analysis_to_review.md` | C | `outputs/tables/data_profile.md` existe |
| T-05 | Testar merges BNDES × RAIS × IBGE por UF e por município | C | Relatório de taxa de match por nível |
| T-06 | Avaliar D-005 (desenho do modelo) e D-006 (fonte de emprego) conforme o projeto andar | L | D-005 e D-006 APROVADAS ou REJEITADAS antes da T-10 |
| T-16 | Validar escopo e entrega (site HTML + simulador) com o Prof. Michel | L | Retorno do orientador registrado no DECISIONS |
| T-07 | Escrever o memorando de viabilidade | C rascunha, P revisa, L aprova | `outputs/feasibility_memo.md` |

## DEPOIS
- T-08 Construir o painel analítico (`src/build_panel.py`)
- T-09 Análise descritiva
- T-10 Modelo principal + diagnósticos
- T-11 Testes de robustez
- T-12 Custo fiscal por emprego / por PIB real
- T-13 Rodada de revisão independente (P)
- T-14 Redação do relatório
- T-15 Apresentação

## FEITAS
| ID | Tarefa | Data |
|---|---|---|
| T-00 | Criar repositório e estrutura | 2026-11-06 |
| — | Aprovadas D-001a, D-002, D-003, D-007, D-008, D-009 | 2026-11-06 |
| — | Aprovada D-004 (opção C) | 2026-11-07 |
| — | Aprovadas D-001 e D-010 (gráficos: Seaborn + HoloViz) | 2026-11-07 |

## Bloqueios
- T-04 (RAIS): precisa de um projeto no Google Cloud para consultar a Base dos Dados no BigQuery (decisão do Leonardo).
- T-04 (DPMFi, NTN-B, TLP): precisa das URLs da T-01 (Perplexity).
- Perguntas abertas para o Leonardo: tratamento do BNDES Mercado de Capitais e base de exposição por UF (ver handoff de 2026-11-07).
