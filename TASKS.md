# Tarefas
> Regra: no máximo **3 itens em AGORA**. Termine antes de puxar mais.
> Responsável: L = Leonardo, P = Perplexity, C = Claude.
> Visão de uma página: `STATUS.md`.

## AGORA: Sprint 0, Viabilidade
| ID | Tarefa | Resp. | Insumo | Pronta quando | Status |
|---|---|---|---|---|---|
| T-05 | Testar merges BNDES × RAIS × IBGE por UF (inclui conversão CNAE 1.0 -> 2.0 e conferência do salto de 2023 na RAIS) | C | T-18, T-19 | Relatório de taxa de match por nível | A FAZER |
| T-03 | Fechar com o orientador, em 19/11, os itens da pauta no fim do PROJECT_BRIEF (pergunta x D-011, H3, D-005/D-006, prazos) | L | — | Nenhum A DEFINIR em Escopo e Prazos | A FAZER |

## PRÓXIMAS
| ID | Tarefa | Resp. | Pronta quando |
|---|---|---|---|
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
| T-18 | RAIS 2002 a 2023 baixada do FTP do MTE e agregada por UF, CNAE e natureza: `data/processed/rais_uf_cnae_ano.csv` (65.860 linhas) + `outputs/tables/rais_cobertura.md` | 2026-11-13 |
| T-19 | Tabela mensal de juros `data/processed/taxas_mensais.csv` (Selic, TJLP, TLP, IPCA, NTN-B 5 anos; DPMFi vazia) | 2026-11-12 |
| T-04 | Dados brutos baixados e perfilados (BNDES, BCB, IBGE, NTN-B, TLP) em `outputs/tables/data_profile.md`. RAIS virou T-18; custo médio da DPMFi segue em Bloqueios | 2026-11-12 |
| T-17 | Aprovadas D-011 (exposição por desembolso; IE não atribuível; Mercado de Capitais fora do principal) e D-012 (RAIS via FTP do MTE) | 2026-11-12 |
| — | Revisão do Perplexity sobre o handoff de 07/11 (6 problemas: 3 A, 3 M) e resposta do Claude (conciliação, D-011, D-012) | 2026-11-12 |

## Bloqueios
- T-04 (DPMFi): o anexo do Relatório Mensal da Dívida deu erro 503 em 12/11; o Claude tenta de novo. Enquanto isso, o cenário principal da D-001a não pode ser fechado.
- `data/processed/` está no .gitignore: a tabela de juros e a RAIS agregada (4 MB) não vão para o GitHub. Leonardo decide se passam a ser versionadas.
