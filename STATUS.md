# Onde estamos (atualizado em 2026-11-13)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado).

## Em uma frase
Dados do BNDES, BCB, IBGE e Tesouro Direto baixados e conferidos; **gate de 11/11 passou**. D-011 e D-012 aprovadas. Tabela de juros pronta. **A RAIS 2002 a 2023 está baixada e agregada por estado e setor.** Só falta uma série do Tesouro (custo médio da DPMFi). Próximo passo: cruzar as bases (T-05).

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados do BNDES (operações e desembolsos) | 🟢 baixados, perfilados e conciliados | Claude |
| Juros e inflação (Selic, TJLP, TLP, IPCA, NTN-B) | 🟢 tabela mensal pronta (`data/processed/taxas_mensais.csv`); NTN-B só desde 2005 | Claude |
| PIB e população por UF | 🟢 baixados | Claude |
| Emprego (RAIS) | 🟢 22 anos agregados; totais batem com os oficiais; 2023 tem um salto a conferir | Claude |
| Custo médio da DPMFi (benchmark principal) | 🟡 não está nos dados abertos do Tesouro; site deu erro 503 em 12/11 | Claude tenta de novo |
| Pesquisa do Perplexity (T-01, T-02, revisão) | 🟢 feitas via API em 12/11; **aguardam sua conferência** | Leonardo |
| Decisões sobre geografia, escopo e RAIS (D-011, D-012) | 🟢 aprovadas em 12/11 | Leonardo |

## O que foi feito, em ordem
1. **07/11:** ambiente montado, 13 fontes baixadas, raio-X dos dados (`outputs/tables/data_profile.md`).
2. **12/11:** Perplexity rodou T-01, T-02 e a revisão do meu trabalho (respostas integrais em `research/respostas_perplexity/`). A revisão apontou 3 problemas graves, todos sobre **o que medir**, não sobre os dados.
3. **12/11 (manhã):** em resposta, produzi a tabela de conciliação (`outputs/tables/conciliacao_bndes.md`), verifiquei as fontes que o Perplexity não conseguiu abrir, baixei NTN-B e TLP, e propus as decisões D-011 e D-012.
4. **12/11 (tarde):** D-011 e D-012 aprovadas; `src/rates.py` (tabela de juros) e `src/download_rais.py` (RAIS sem Google Cloud) escritos e testados.
5. **13/11:** RAIS 2002 a 2023 concluída (`outputs/tables/rais_cobertura.md`).

## O que descobri de importante
- **84% do desembolso 2002 a 2023 (R$ 1,77 tri) é crédito elegível** pela D-004. Fora: exportação (R$ 218 bi), Mercado de Capitais (R$ 114 bi) e não reembolsável (R$ 6 bi).
- **11% do valor contratado (R$ 188 bi) não tem estado**: `uf = IE`. A revisão proibiu distribuir isso por suposição.
- **Contratado e desembolsado medem coisas diferentes.** O subsídio sai do contrato; a exposição por estado sai do desembolso. Precisam ser alinhados por decisão sua (D-011).

## O que só você pode fazer
1. **T-03: preencher os "A DEFINIR" do `PROJECT_BRIEF.md`** (prazos, orientador, pergunta). A reunião com o orientador é em 19/11.
2. **Conferir as respostas do Perplexity** (T-01 e T-02) antes de virarem definitivas.
3. Para atualizar o projeto no claude.ai, digitar **`/send-to-project`** sozinho numa mensagem.

## Próximos passos do Claude (não dependem de você)
- Tentar de novo o anexo do Relatório Mensal da Dívida (custo médio da DPMFi).
- T-05: testar o cruzamento BNDES x RAIS x IBGE por UF (inclui a conversão CNAE 1.0 -> 2.0).
- T-07: rascunhar o memorando de viabilidade.

## Onde encontrar
| O que | Onde |
|---|---|
| Resultados e tabelas | `outputs/README.md` (índice) |
| Dados prontos para análise | `data/processed/` (taxas mensais, RAIS agregada) |
| Código | `src/README.md` (ordem de execução) |
| O que o Perplexity respondeu | `research/respostas_perplexity/` |
| O que cada agente passou para o outro | `handoffs/` |
| Quadro visual | Monday, quadro "Capstone BNDES" |
