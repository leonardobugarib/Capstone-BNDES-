# Onde estamos (atualizado em 2026-11-22)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado).

## Em uma frase
Todas as bases estão baixadas e conferidas, inclusive a série do custo médio da DPMFi (benchmark principal). **O salto da RAIS em 2023 foi explicado**: o arquivo em uso é uma republicação de mai/2026 que não bate com o oficial; a versão "Legado" bate. **D-013 e D-014 aprovadas em 22/11.** Próximo passo: refazer a RAIS 2023 com o arquivo Legado e cruzar as bases (T-05).

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados do BNDES (operações e desembolsos) | 🟢 baixados, perfilados e conciliados | Claude |
| Juros e inflação (Selic, TJLP, TLP, IPCA, NTN-B, **DPMFi**) | 🟢 tabela mensal completa (`data/processed/taxas_mensais.csv`); DPMFi só desde dez/2010 | Claude |
| PIB e população por UF | 🟢 baixados | Claude |
| Emprego (RAIS) | 🟡 22 anos agregados; 2021 e 2022 batem com o oficial; **2023 precisa trocar de arquivo (D-013)** | Claude / Leonardo |
| Custo médio da DPMFi (benchmark principal) | 🟡 série baixada e preenchida (dez/2010 a dez/2025); **não existe antes de dez/2010 (D-014)** | Leonardo decide |
| Pesquisa do Perplexity (T-01, T-02, revisão) | 🟢 feitas via API em 12/11; **aguardam sua conferência** | Leonardo |
| Decisões D-013 (RAIS 2023) e D-014 (benchmark 2002 a 2010) | 🟢 aprovadas em 22/11 | Leonardo |

## O que foi feito, em ordem
1. **07/11:** ambiente montado, 13 fontes baixadas, raio-X dos dados (`outputs/tables/data_profile.md`).
2. **12/11:** Perplexity rodou T-01, T-02 e a revisão; conciliação do BNDES; D-011 e D-012 aprovadas; tabela de juros e download da RAIS.
3. **13/11:** RAIS 2002 a 2023 concluída (`outputs/tables/rais_cobertura.md`).
4. **15/11:** checagem do salto da RAIS 2023 (`outputs/tables/rais_2023_checagem.md`) e série da DPMFi (`src/dpmfi.py`). Propostas D-013 e D-014.
5. **22/11:** D-005, D-006, D-013 e D-014 aprovadas. Todas as decisões do projeto estão fechadas.

## O que descobri de importante em 15/11
- **RAIS 2023 tem duas versões no FTP do MTE.** A que baixamos (mai/2026, layout novo) soma 55,3 milhões de vínculos; o oficial é 54,7 milhões. A versão `Legado` (dez/2025) bate até o último dígito. Diferença concentrada em DF, RJ e MG (órgãos públicos).
- **O salto de estabelecimentos (8,5 para 11,8 milhões) é de empresas sem nenhum empregado** (RAIS negativa). Não muda a soma de vínculos. Estabelecimentos com vínculo subiram só 2,5%.
- **O salto do setor público é quebra de série**, não erro: os órgãos públicos entraram no eSocial em 2023. O próprio MTE diz para não comparar 2022 e 2023 com os anos anteriores.
- **A série da DPMFi só começa em dez/2010.** Para contratos de 2002 a 2010 não há benchmark principal; proponho reportar só Selic e NTN-B nesse trecho, sem inventar número (D-014). Desde jan/2021 o Tesouro calcula a série com metodologia nova (marcado na coluna `dpmfi_metodologia`).
- O site do Tesouro Transparente está fora desde 12/11; o anexo veio da cópia arquivada (Wayback) do arquivo oficial de dez/2025. A edição set/2026 não foi baixada.

## O que só você pode fazer
2. **T-03: fechar com o orientador, em 19/11, a pauta do fim do `PROJECT_BRIEF.md`** (pergunta x D-011, H3, D-005/D-006, prazos).
3. **Conferir as respostas do Perplexity** (T-01 e T-02).
4. **Registrar no Monday** (o conector não estava autorizado para o Claude). Linhas sugeridas, uma por tarefa:
   - `T-20 | Checagem do salto da RAIS 2023 | Feito 15/11 | Claude | outputs/tables/rais_2023_checagem.md; proposta D-013`
   - `T-04 (DPMFi) | Série do custo médio da DPMFi baixada e preenchida (dez/2010 a dez/2025) | Feito 15/11 | Claude | buraco 2002 a 2010: proposta D-014`

## Próximos passos do Claude (depois das decisões)
- Se D-013 aprovada: refazer 2023 com o arquivo Legado (~10 min) e seguir para a T-05 (merges BNDES x RAIS x IBGE, conversão CNAE 1.0 -> 2.0).
- Quando o site do Tesouro voltar: trocar o anexo pela edição mais recente (set/2026 ou posterior).
- T-07: rascunhar o memorando de viabilidade.

## Onde encontrar
| O que | Onde |
|---|---|
| Resultados e tabelas | `outputs/README.md` (índice) |
| Dados prontos para análise | `data/processed/` (taxas mensais, DPMFi, RAIS agregada) |
| Código | `src/README.md` (ordem de execução) |
| O que o Perplexity respondeu | `research/respostas_perplexity/` |
| O que cada agente passou para o outro | `handoffs/` |
| Quadro visual | Monday, quadro "Capstone BNDES" |
