# Capstone BNDES - Custo Fiscal, Emprego Formal e PIB

Capstone da pós-graduação em Data Science e Decisão do Insper. Equipe: **Leonardo** (decide), **Perplexity** (pesquisa + revisão), **Claude** (código + análise).

## Onde estou? (leia isto no início de toda sessão)
0. **`STATUS.md`** tem a visão de uma página: o que foi feito, o que falta e o que está esperando decisão.
1. Abra o `TASKS.md` → veja **AGORA** (no máximo 3 itens).
2. Confira o `DECISIONS.md` → há algo **ABERTO** bloqueando você?
3. Faça a tarefa. Salve o resultado na pasta certa (mapa abaixo).
4. Atualize o status no `TASKS.md` e registre em `handoffs/` se for passar o trabalho para outro agente.

## Mapa de pastas
| Pasta / arquivo | O que vai lá | Responsável |
|---|---|---|
| `PROJECT_BRIEF.md` | Pergunta, hipóteses, escopo, prazos | Leonardo |
| `DECISIONS.md` | Toda escolha metodológica aprovada | Leonardo |
| `STATUS.md` | Visão de uma página: semáforo, decisões pendentes, onde encontrar | Claude |
| `TASKS.md` | Kanban: AGORA / PRÓXIMAS / DEPOIS / FEITAS | Leonardo |
| `CLAUDE.md` | Regras que o Claude deve seguir | Leonardo |
| `PERPLEXITY.md` | Regras que o Perplexity deve seguir | Leonardo |
| `research/` | Fontes, literatura, críticas de método | Perplexity |
| `data/raw/` | Downloads originais, nunca editados | Claude |
| `data/processed/` | Dados limpos gerados por `src/` | Claude |
| `src/` | Scripts Python (pipeline) | Claude |
| `notebooks/` | Só exploração no Colab, não a lógica final | Claude / Leonardo |
| `tests/` | Checagens de dados (merges, unidades, totais) | Claude |
| `outputs/` | Tabelas e figuras geradas pelo código | Claude |
| `handoffs/` | Mensagens entre agentes | quem passa o trabalho |

## Agentes
| Agente | Papel | Instruções | Onde roda |
|---|---|---|---|
| Perplexity | Pesquisa + revisão | `PERPLEXITY.md` | Space do Perplexity "BNDES Capstone - Pesquisa" (cole as instruções e anexe brief, decisões e tarefas) |
| Claude | Código + análise + reprodutibilidade | `CLAUDE.md` | Claude Code no VS Code sobre um clone deste repositório (lê o `CLAUDE.md` automaticamente) e o Project "Capstone Project Insper (Final)" no claude.ai |

Os agentes se comunicam só pelos arquivos em `handoffs/`. O Leonardo leva os handoffs entre eles e aprova as decisões.

## Divisão de trabalho entre os agentes
| Etapa | Perplexity (pesquisa e crítica) | Claude (execução e reprodutibilidade) |
|---|---|---|
| Desenho da pesquisa | Encontra a literatura relevante e questiona a estratégia de identificação | Transforma o desenho aprovado num plano de análise executável |
| Dados | Localiza as bases originais, a documentação, as definições e os limites de cobertura | Baixa os dados, perfila as colunas, limpa os registros e monta a base analítica |
| Economia | Investiga as convenções de custo fiscal, premissas alternativas e objeções de método | Implementa as fórmulas aprovadas e os cenários de sensibilidade |
| Análise | Revisa se as interpretações batem com as evidências e com a literatura citada | Roda a análise descritiva, os modelos econométricos, os diagnósticos e os testes de robustez |
| Redação | Verifica afirmações factuais e referências | Redige métodos, resultados, tabelas e apêndice técnico |
| Controle de qualidade | Critica os resultados de forma independente | Reproduz os cálculos e corrige os problemas documentados |

O Leonardo decide em todas as etapas. Nenhum agente aprova o próprio trabalho.

## O ciclo
```
Leonardo aprova → Perplexity pesquisa → handoffs/research_to_analysis.md
→ Claude implementa → handoffs/analysis_to_review.md → Perplexity revisa
→ Leonardo aprova as correções → Claude corrige (no máximo 2 rodadas; depois o Leonardo decide)
```

## Regras de ouro
- Nenhuma decisão vive só num chat. Se importa, vai para o `DECISIONS.md`.
- Dados brutos são somente leitura.
- Números do relatório vêm de `outputs/`, nunca digitados à mão.
- Descritivo não é causal. Rotule cada resultado.
- Tudo em português (D-009); nomes no código podem ficar em inglês.

## Como rodar (Google Colab + Drive)
```python
from google.colab import drive; drive.mount('/content/drive')
%cd /content/drive/MyDrive/bndes-capstone
!pip install -r requirements.txt
```
