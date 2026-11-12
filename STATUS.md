# Onde estamos (atualizado em 2026-11-12)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado).

## Em uma frase
Os dados do BNDES, do BCB, do IBGE e do Tesouro Direto estão baixados e conferidos. **O gate de 11/11 passou:** dá para calcular o subsídio por operação. O que trava agora são **três decisões suas** e uma série do Tesouro que ainda não achei.

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados do BNDES (operações e desembolsos) | 🟢 baixados, perfilados e conciliados | Claude |
| Juros e inflação (Selic, TJLP, TLP, IPCA, NTN-B) | 🟢 baixados; falta só o custo médio da DPMFi | Claude |
| PIB e população por UF | 🟢 baixados | Claude |
| Emprego (RAIS) | 🟡 fonte achada no FTP do Ministério do Trabalho, sem Google Cloud; falta baixar | Claude, depois da sua decisão |
| Custo médio da DPMFi (benchmark principal) | 🟡 não está nos dados abertos do Tesouro; site deu erro 503 em 12/11 | Claude tenta de novo |
| Pesquisa do Perplexity (T-01, T-02, revisão) | 🟢 feitas via API em 12/11; **aguardam sua conferência** | Leonardo |
| Decisões sobre geografia, escopo e RAIS (D-011, D-012) | 🔴 propostas, esperando você | Leonardo |

## O que foi feito, em ordem
1. **07/11:** ambiente montado, 13 fontes baixadas, raio-X dos dados (`outputs/tables/data_profile.md`).
2. **12/11:** Perplexity rodou T-01, T-02 e a revisão do meu trabalho (respostas integrais em `research/respostas_perplexity/`). A revisão apontou 3 problemas graves, todos sobre **o que medir**, não sobre os dados.
3. **12/11:** em resposta, produzi a tabela de conciliação (`outputs/tables/conciliacao_bndes.md`), verifiquei as fontes que o Perplexity não conseguiu abrir, baixei NTN-B e TLP, e propus as decisões D-011 e D-012.

## O que descobri de importante
- **84% do desembolso 2002–2023 (R$ 1,77 tri) é crédito elegível** pela D-004. Fora: exportação (R$ 218 bi), Mercado de Capitais (R$ 114 bi) e não reembolsável (R$ 6 bi).
- **11% do valor contratado (R$ 188 bi) não tem estado**: `uf = IE`. A revisão proibiu distribuir isso por suposição.
- **Contratado e desembolsado medem coisas diferentes.** O subsídio sai do contrato; a exposição por estado sai do desembolso. Precisam ser alinhados por decisão sua (D-011).

## Três decisões que só você pode tomar (DECISIONS.md, propostas)
1. **D-011 — Unidade da exposição e tratamento de `IE` e Mercado de Capitais.** Recomendo: desembolso observado por UF como tratamento; subsídio por contrato em análise separada; `IE` como "não atribuível"; Mercado de Capitais fora do principal e dentro da conciliação.
2. **D-012 — Caminho da RAIS.** Recomendo o FTP do Ministério do Trabalho (arquivo de estabelecimentos por ano), que não precisa de Google Cloud.
3. **T-03 — Preencher os "A DEFINIR" do `PROJECT_BRIEF.md`** (prazos, orientador, pergunta).

## Próximos passos do Claude (não dependem de você)
- Tentar de novo o anexo do Relatório Mensal da Dívida (custo médio da DPMFi).
- Montar a série NTN-B de 5 anos a partir do arquivo do Tesouro Direto.
- Preparar o script de download e agregação da RAIS (roda assim que a D-012 for aprovada).

## Onde encontrar
| O que | Onde |
|---|---|
| Resultados e tabelas | `outputs/README.md` (índice) |
| Código | `src/README.md` (ordem de execução) |
| O que o Perplexity respondeu | `research/respostas_perplexity/` |
| O que cada agente passou para o outro | `handoffs/` |
| Quadro visual | Monday, quadro "Capstone BNDES" |
