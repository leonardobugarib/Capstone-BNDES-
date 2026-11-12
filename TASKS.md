# Tarefas
> Regra: no máximo **3 itens em AGORA**. Termine antes de puxar mais.
> Responsável: L = Leonardo, P = Perplexity, C = Claude.
> Visão de uma página: `STATUS.md`.

## AGORA — Sprint 0: Viabilidade
| ID | Tarefa | Resp. | Insumo | Pronta quando | Status |
|---|---|---|---|---|---|
| T-03 | Preencher os A DEFINIR do PROJECT_BRIEF (prazos, orientador, pergunta) | L | — | Nenhum A DEFINIR em Escopo e Prazos | A FAZER |
| T-04 | Baixar dados brutos, reportar esquemas, cobertura e dados faltantes | C | handoff 2026-11-12 | `outputs/tables/data_profile.md` existe | EM ANDAMENTO: BNDES, BCB, IBGE, NTN-B e TLP feitos. Faltam custo médio da DPMFi (site do Tesouro instável) e RAIS (espera D-012) |
| T-17 | Aprovar ou rejeitar D-011 (unidade da exposição, `IE`, Mercado de Capitais) e D-012 (caminho da RAIS) | L | DECISIONS.md, `outputs/tables/conciliacao_bndes.md` | D-011 e D-012 com status final | A FAZER |

## PRÓXIMAS
| ID | Tarefa | Resp. | Pronta quando |
|---|---|---|---|
| T-18 | Baixar e agregar a RAIS por UF e CNAE (`src/download_rais.py`) | C | `data/processed/rais_uf_cnae_ano.csv` + relatório de cobertura |
| T-19 | Montar a série NTN-B de 5 anos e a série da TLP (`src/rates.py`) | C | `data/processed/taxas_mensais.csv` com DPMFi, Selic, NTN-B 5a, TJLP, TLP |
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
| T-01 | Mapear fontes de dados (Perplexity via API + verificação do Claude na fonte). `source_register.csv` com 13 fontes, 9 verificadas. **Aguarda conferência do Leonardo** | 2026-11-12 |
| T-02 | Convenções de custo fiscal: Seção 1 do `methodology_review.md` com 4 métodos e fontes (Perplexity via API). **Aguarda conferência do Leonardo** | 2026-11-12 |
| — | Revisão do Perplexity sobre o handoff de 07/11 (6 problemas: 3 A, 3 M) e resposta do Claude (conciliação, D-011, D-012) | 2026-11-12 |

## Bloqueios
- T-04 (RAIS): espera a D-012. Sem ela, o Claude não baixa os arquivos do FTP.
- T-04 (DPMFi): o anexo do Relatório Mensal da Dívida deu erro 503 em 12/11; o Claude tenta de novo. Enquanto isso, o cenário principal da D-001a não pode ser fechado.
- Modelagem (T-08 em diante): espera a D-011. A revisão proibiu rodar especificação causal antes de definir a unidade do tratamento.
