# Onde estamos (atualizado em 2026-11-30)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado).

## Em uma frase
**30/11:** apresentação marcada para **15/12**. H1 (emprego) deu nula; aprovadas as hipóteses alternativas H4 a H8 (D-016), o destino do estudo de evento (D-017), o escopo final (D-018) e o eixo de contexto macro e político (D-019). Próximos: T-25 (Claude), T-24 (Perplexity), T-12 (Claude).

**Os primeiros modelos rodaram (T-10).** No painel com efeitos fixos, o crédito do BNDES **não** aparece associado ao emprego formal e só aparece, pequeno, no PIB em volume. O estudo de evento da troca TJLP→TLP não funciona como desenho causal, porque o crédito não caiu mais onde a TJLP pesava mais. Uma decisão espera você (T-23).

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados (BNDES, RAIS, IBGE, juros) | 🟢 completos e conferidos; população das Projeções do IBGE e PIB em volume (D-015) | Claude |
| Painel UF × ano (T-08) | 🟢 594 × 35, sem chave perdida | Claude |
| Modelo 1: painel com efeitos fixos (ASSOCIAÇÃO) | 🟢 rodado, com bootstrap e diagnósticos | Claude |
| Modelo 2: estudo de evento TJLP→TLP | 🔴 sem primeiro estágio: não serve como evidência causal na forma atual | Leonardo decide (T-23) |
| Custo fiscal (T-12) | ⚪ não começou | Claude |

## O que foi feito, em ordem
1. **07/11:** ambiente montado, 13 fontes baixadas, raio-X dos dados.
2. **12/11:** revisão do Perplexity; conciliação do BNDES; D-011 e D-012.
3. **13/11:** RAIS 2002 a 2023 agregada.
4. **15/11:** salto da RAIS 2023 explicado; série da DPMFi.
5. **22/11:** D-005, D-006, D-013, D-014 e D-015 aprovadas; RAIS 2023 Legado; merges (T-05); painel (T-08); gráficos (T-09); população e PIB em volume (T-22); modelos (T-10).

## O que os modelos mostram (detalhe em `outputs/tables/t10_modelos.md`)
- **Emprego (H1), ASSOCIAÇÃO:** um desembolso de 1% do PIB num ano está associado a um emprego **0,00%** maior 4 anos depois (p = 0,98). Nada muda com emprego privado, sem 2022–2023 ou com o desembolso por habitante (este dá p = 0,04 no teste simples, mas não passa no bootstrap, que é o teste confiável com só 27 estados).
- **PIB (H2), ASSOCIAÇÃO:** pelo PIB deflacionado pelo IPCA (medida principal), +0,09% (p = 0,40). Pelo PIB em volume, **+0,19% (p = 0,03)**. É o único resultado que sobrevive ao bootstrap, e é pequeno: o desembolso médio é de cerca de 2% do PIB do estado por ano.
- **Diagnósticos:** o desembolso do ano seguinte não "explica" o crescimento de hoje (placebo ok); nenhum estado sozinho muda a conclusão.
- **Estudo de evento (o desenho causal da D-005):** os estados mais dependentes de TJLP **não** perderam mais crédito depois de 2018. Sem isso, não dá para dizer que a troca afetou emprego ou PIB *por meio do crédito*. Emprego e PIB também não mudam.
- **Como contar isso na banca:** "não encontramos associação entre o crédito do BNDES e o emprego formal estadual, e o choque da TLP não gerou variação de crédito suficiente entre estados para um teste causal". Um resultado nulo bem documentado é um resultado.

## O que só você pode fazer
1. **T-23: o que fazer com o estudo de evento.** Opções: (a) reportar o nulo como está; (b) testar outra medida de exposição, por exemplo a participação em TAXA FIXA (PSI) em 2012–2014, com o fim do PSI como choque; (c) rebaixá-lo a descritivo. **Recomendo (a) agora e (b) como robustez**, registrada como decisão nova antes de rodar.
2. **H2:** citar as duas medidas de PIB lado a lado no relatório? (recomendo sim)
3. **T-03:** registrar no `PROJECT_BRIEF.md` o que foi fechado com o orientador em 19/11.
4. **Registrar no Monday** (o conector não está autorizado para o Claude). Uma linha por tarefa:
   - `T-18b | RAIS 2023 refeita com o arquivo Legado (= oficial MTE) | Feito 22/11 | Claude | outputs/tables/rais_cobertura.md`
   - `T-05 | Merges BNDES x RAIS x IBGE + conversão CNAE | Feito 22/11 | Claude | outputs/tables/t05_merges.md`
   - `T-08 | Painel UF x ano 2002-2023 + dicionário | Feito 22/11 | Claude | data/processed/painel_uf_ano.csv; outputs/tables/dicionario_painel.md`
   - `T-09 | 3 gráficos descritivos (Seaborn) | Feito 22/11 | Claude | outputs/figures/t09_*.png`
   - `T-22 | População (Projeções IBGE 2024) e PIB em volume, D-015 | Feito 22/11 | Claude | outputs/tables/t05_merges.md`
   - `T-10 | Modelos: painel FE (associação) + estudo de evento TJLP→TLP | Feito 22/11 | Claude | outputs/tables/t10_modelos.md`
   - `T-23 | Decidir o destino do estudo de evento (sem primeiro estágio) | A fazer | Leonardo | handoff 22/11`

## Próximos passos do Claude (depois da T-23)
- T-11: robustez (município, setor público, com e sem Mercado de Capitais) e, se aprovada, a medida alternativa de exposição.
- T-12: custo fiscal por contrato (D-001, D-001a, D-014), em análise separada (D-011).
- T-07: memorando de viabilidade.

## Onde encontrar
| O que | Onde |
|---|---|
| Resultados dos modelos | `outputs/tables/t10_modelos.md`, `outputs/figures/t10_estudo_evento.png` |
| Painel analítico e dicionário | `data/processed/painel_uf_ano.csv`, `outputs/tables/dicionario_painel.md` |
| Relatório dos merges | `outputs/tables/t05_merges.md` |
| Gráficos descritivos | `outputs/figures/t09_*.png` |
| Código | `src/README.md` (ordem de execução) |
| O que cada agente passou para o outro | `handoffs/` |
