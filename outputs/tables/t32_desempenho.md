# T-32: o crédito do BNDES melhora a previsão do crescimento por UF?

> Gerado por `src/t32_predicao.py` em 2026-12-16. **PREDITIVO, não causal.** Pergunta de previsão, exigida pelo edital: sabendo quanto o BNDES emprestou a um estado, prevemos melhor quanto o emprego e o PIB dele vão crescer? Um modelo pode prever bem com uma variável que não causa nada; por isso nada aqui é efeito do crédito.

## Resumo em uma tela

**Como.** Treinamos cada modelo com 2006–2016 e medimos o erro em 2017–2023, anos que o modelo nunca viu (validação **fora do tempo**, como numa previsão de verdade). Quatro modelos, do mais simples ao mais flexível:

- **(a) Ingênuo: média do estado**: repete a média de crescimento do estado no treino. É a régua mínima.
- **(b) Painel linear SEM BNDES**: efeito fixo de UF + crescimento do emprego e do PIB no ano anterior.
- **(c) Painel linear COM BNDES**: o mesmo de (b) + o desembolso do BNDES em % do PIB do estado, do ano e dos 4 anteriores (as variáveis da D-005).
- **(d) LightGBM COM BNDES**: árvores de decisão em conjunto (aprende combinações e efeitos não lineares) com as mesmas variáveis de (c). Configuração fixa e conservadora, escolhida antes de olhar o teste.

**Como ler o erro.** MAE = quanto o modelo erra, em média, o crescimento de um estado num ano, em pontos percentuais (p.p.). Ex.: MAE de 2,0 quer dizer que, se o emprego cresceu 3%, o modelo costuma dizer algo entre 1% e 5%. RMSE é parecido, mas pesa mais os erros grandes (como 2020).

**Dois exercícios (revisão T-13, R-10).** A versão principal usa o desembolso do BNDES **do próprio ano** que se quer prever. Esse número só se conhece no fim do ano, então ela mede quanto o crédito ajuda a estimar o ano corrente (*nowcast*), não a prever com antecedência. A **previsão antecipada** (*ex ante*) é a versão que usa só os desembolsos dos 4 anos anteriores (seção 3). Nela, a diferença de erro com e sem o BNDES (MAE, c − b) é: Emprego formal: −0,08 p.p. [−0,23; +0,13]; PIB real (IPCA): −0,21 p.p. [−0,37; −0,07]; PIB em volume: −0,06 p.p. [−0,12; −0,00].

- **Emprego formal:** pelo MAE (o erro típico), o BNDES no modelo linear **não muda** o erro de forma distinguível de zero (−0,10 p.p., IC 95% [−0,24; +0,07]); o LightGBM com o BNDES erra **mais** que o linear sem ele. Pelo RMSE (que pesa mais os erros grandes), a diferença com e sem o BNDES é −0,25 p.p. (IC 95% [−0,37; −0,09]), distinguível de zero: **a conclusão depende da métrica** (o BNDES ajuda a evitar alguns erros grandes, mas não o erro típico). MAE: (a) 4,28 p.p.; (b) 3,97; (c) 3,86; (d) 4,25.
- **PIB real (IPCA):** pelo MAE (o erro típico), o BNDES no modelo linear **reduz um pouco** o erro (−0,23 p.p., IC 95% [−0,36; −0,12], ou 5% do erro sem ele); o LightGBM com o BNDES não se distingue do linear sem ele. **Nenhum modelo bate o ingênuo** (a média do estado: 3,79 p.p.). Pelo RMSE (que pesa mais os erros grandes), a diferença com e sem o BNDES é −0,27 p.p. (IC 95% [−0,41; −0,14]), distinguível de zero. MAE: (a) 3,79 p.p.; (b) 5,10; (c) 4,87; (d) 5,28.
- **PIB em volume:** pelo MAE (o erro típico), o BNDES no modelo linear **reduz um pouco** o erro (−0,05 p.p., IC 95% [−0,10; −0,00], ou 2% do erro sem ele); o LightGBM com o BNDES não se distingue do linear sem ele. **Nenhum modelo bate o ingênuo** (a média do estado: 2,46 p.p.). Pelo RMSE (que pesa mais os erros grandes), a diferença com e sem o BNDES é −0,08 p.p. (IC 95% [−0,15; −0,02]), distinguível de zero. MAE: (a) 2,46 p.p.; (b) 3,16; (c) 3,11; (d) 3,39.

**Em uma frase:** no teste de 2017–2023, saber quanto o BNDES emprestou quase não melhora a previsão do crescimento dos estados. O ganho, quando existe, é de décimos de ponto percentual, e no PIB a simples média histórica do estado prevê melhor que qualquer modelo com mais variáveis. O modelo mais flexível (LightGBM) não acha nada que o linear não ache, o que é compatível com sobreajuste num treino tão pequeno. A conclusão vale para essa janela; não testamos outras origens de previsão (seção 5).

## 1. Erro no teste (2017–2023) por modelo

| Resultado | Modelo | MAE (p.p.) | RMSE (p.p.) | N treino | N teste |
|---|---|---|---|---|---|
| Emprego formal | (a) Ingênuo: média do estado | 4,28 | 5,37 | 297 | 189 |
| Emprego formal | (b) Painel linear SEM BNDES | 3,97 | 5,59 | 297 | 189 |
| Emprego formal | (c) Painel linear COM BNDES | 3,86 | 5,35 | 297 | 189 |
| Emprego formal | (d) LightGBM COM BNDES | 4,25 | 5,80 | 297 | 189 |
| PIB real (IPCA) | (a) Ingênuo: média do estado | 3,79 | 5,32 | 297 | 189 |
| PIB real (IPCA) | (b) Painel linear SEM BNDES | 5,10 | 6,90 | 297 | 189 |
| PIB real (IPCA) | (c) Painel linear COM BNDES | 4,87 | 6,63 | 297 | 189 |
| PIB real (IPCA) | (d) LightGBM COM BNDES | 5,28 | 6,98 | 297 | 189 |
| PIB em volume | (a) Ingênuo: média do estado | 2,46 | 3,35 | 297 | 189 |
| PIB em volume | (b) Painel linear SEM BNDES | 3,16 | 4,07 | 297 | 189 |
| PIB em volume | (c) Painel linear COM BNDES | 3,11 | 3,98 | 297 | 189 |
| PIB em volume | (d) LightGBM COM BNDES | 3,39 | 4,12 | 297 | 189 |

## 2. O BNDES melhora a previsão? Diferença de erro com intervalo de 95%

Diferença = erro do primeiro modelo − erro do segundo. **Negativa = o primeiro erra menos.** Intervalo por bootstrap por UF (4.999 sorteios de 27 estados com reposição). "P(menor)" = em quantos sorteios o primeiro errou menos. As linhas que respondem à pergunta são **c − b** (o BNDES no modelo linear) e **d − b** (o BNDES num modelo flexível).

**O que o intervalo mede (R-12).** Sorteamos os 27 estados com reposição e recalculamos a diferença de erro com as previsões já feitas; os modelos não são reestimados a cada sorteio. O intervalo capta a incerteza sobre quais estados entraram no teste, mas não os choques comuns a todos os estados num mesmo ano. Por isso a seção 2b repete a conta sorteando anos.

**Principal e exploratório.** A comparação fixada antes de rodar é **c − b pelo MAE**, uma por resultado. As demais (d − b, d − c, b − a, o RMSE e as robustezes) são exploratórias: os intervalos não são corrigidos para múltiplas comparações e servem para ver se a resposta principal é frágil.

| Resultado | Comparação | Métrica | Diferença (p.p.) | IC 95% | P(menor) |
|---|---|---|---|---|---|
| Emprego formal | c − b: linear com BNDES vs sem | MAE | −0,10 | [−0,24; +0,07] | 90% |
| Emprego formal | c − b: linear com BNDES vs sem | RMSE | −0,25 | [−0,37; −0,09] | 100% |
| Emprego formal | d − b: LightGBM com BNDES vs linear sem | MAE | +0,29 | [+0,00; +0,58] | 2% |
| Emprego formal | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,21 | [−0,13; +0,61] | 13% |
| Emprego formal | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,39 | [+0,06; +0,70] | 1% |
| Emprego formal | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,46 | [+0,01; +0,91] | 2% |
| Emprego formal | b − a: linear sem BNDES vs ingênuo | MAE | −0,31 | [−0,55; −0,06] | 99% |
| Emprego formal | b − a: linear sem BNDES vs ingênuo | RMSE | +0,23 | [−0,25; +0,67] | 20% |
| PIB real (IPCA) | c − b: linear com BNDES vs sem | MAE | −0,23 | [−0,36; −0,12] | 100% |
| PIB real (IPCA) | c − b: linear com BNDES vs sem | RMSE | −0,27 | [−0,41; −0,14] | 100% |
| PIB real (IPCA) | d − b: LightGBM com BNDES vs linear sem | MAE | +0,18 | [−0,51; +0,70] | 27% |
| PIB real (IPCA) | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,09 | [−0,71; +0,64] | 36% |
| PIB real (IPCA) | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,41 | [−0,19; +0,86] | 7% |
| PIB real (IPCA) | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,36 | [−0,33; +0,85] | 14% |
| PIB real (IPCA) | b − a: linear sem BNDES vs ingênuo | MAE | +1,31 | [+0,70; +2,04] | 0% |
| PIB real (IPCA) | b − a: linear sem BNDES vs ingênuo | RMSE | +1,57 | [+0,96; +2,35] | 0% |
| PIB em volume | c − b: linear com BNDES vs sem | MAE | −0,05 | [−0,10; −0,00] | 98% |
| PIB em volume | c − b: linear com BNDES vs sem | RMSE | −0,08 | [−0,15; −0,02] | 100% |
| PIB em volume | d − b: LightGBM com BNDES vs linear sem | MAE | +0,23 | [−0,09; +0,48] | 7% |
| PIB em volume | d − b: LightGBM com BNDES vs linear sem | RMSE | +0,05 | [−0,40; +0,42] | 38% |
| PIB em volume | d − c: LightGBM vs linear, ambos com BNDES | MAE | +0,28 | [−0,00; +0,51] | 3% |
| PIB em volume | d − c: LightGBM vs linear, ambos com BNDES | RMSE | +0,14 | [−0,27; +0,47] | 22% |
| PIB em volume | b − a: linear sem BNDES vs ingênuo | MAE | +0,70 | [+0,31; +1,15] | 0% |
| PIB em volume | b − a: linear sem BNDES vs ingênuo | RMSE | +0,72 | [+0,27; +1,25] | 0% |

## 2b. Choques comuns: erro por ano e intervalo sorteando anos (R-12)

MAE de cada modelo em cada ano do teste (p.p.). Mostra se um ano só, como a pandemia, decide a comparação.

| Resultado | Ano | (a) | (b) | (c) | (d) | c − b |
|---|---|---|---|---|---|---|
| Emprego formal | 2017 | 2,34 | 3,05 | 2,53 | 4,52 | −0,52 |
| Emprego formal | 2018 | 3,03 | 1,83 | 2,11 | 2,59 | +0,27 |
| Emprego formal | 2019 | 4,29 | 2,38 | 3,19 | 3,01 | +0,81 |
| Emprego formal | 2020 | 5,24 | 3,60 | 4,56 | 3,48 | +0,97 |
| Emprego formal | 2021 | 4,33 | 6,53 | 5,49 | 7,08 | −1,04 |
| Emprego formal | 2022 | 6,28 | 5,21 | 4,33 | 4,53 | −0,88 |
| Emprego formal | 2023 | 4,41 | 5,15 | 4,81 | 4,55 | −0,34 |
| PIB real (IPCA) | 2017 | 2,45 | 4,77 | 4,44 | 5,38 | −0,33 |
| PIB real (IPCA) | 2018 | 3,38 | 3,16 | 3,26 | 3,90 | +0,10 |
| PIB real (IPCA) | 2019 | 3,33 | 2,56 | 2,41 | 2,98 | −0,15 |
| PIB real (IPCA) | 2020 | 4,69 | 4,61 | 4,23 | 4,76 | −0,38 |
| PIB real (IPCA) | 2021 | 5,09 | 8,67 | 7,57 | 8,27 | −1,10 |
| PIB real (IPCA) | 2022 | 4,86 | 7,18 | 7,12 | 7,02 | −0,06 |
| PIB real (IPCA) | 2023 | 2,73 | 4,74 | 5,03 | 4,61 | +0,29 |
| PIB em volume | 2017 | 1,99 | 4,45 | 4,45 | 5,39 | −0,00 |
| PIB em volume | 2018 | 1,19 | 1,63 | 1,72 | 2,72 | +0,09 |
| PIB em volume | 2019 | 1,76 | 1,81 | 1,66 | 2,46 | −0,15 |
| PIB em volume | 2020 | 5,76 | 3,47 | 3,58 | 3,15 | +0,12 |
| PIB em volume | 2021 | 2,65 | 5,40 | 5,11 | 5,29 | −0,28 |
| PIB em volume | 2022 | 1,98 | 2,72 | 2,60 | 2,25 | −0,12 |
| PIB em volume | 2023 | 1,93 | 2,67 | 2,65 | 2,48 | −0,01 |

Diferença c − b (MAE) com o intervalo sorteando estados e sorteando os 7 anos do teste:

| Resultado | Diferença (p.p.) | IC 95% sorteando estados | IC 95% sorteando anos | Anos em que c erra menos que b | Estados em que c erra menos que b |
|---|---|---|---|---|---|
| Emprego formal | −0,10 | [−0,24; +0,07] | [−0,65; +0,46] | 4 de 7 | 21 de 27 |
| PIB real (IPCA) | −0,23 | [−0,36; −0,12] | [−0,57; +0,05] | 5 de 7 | 21 de 27 |
| PIB em volume | −0,05 | [−0,10; −0,00] | [−0,15; +0,04] | 5 de 7 | 19 de 27 |

Com só 7 anos, o intervalo sorteando anos é grosseiro; ele serve para mostrar se a incerteza cresce quando os choques comuns entram na conta. O erro de cada estado está no CSV (`tabela = erro_uf`).

## 3. Robustez (MAE, diferença c − b e d − b)

- **Só defasagens 1 a 4 (previsão antecipada):** tira o desembolso do próprio ano e usa só o que se sabe antes de o ano começar.
- **Teste até 2021:** tira 2022–2023, anos de quebra da RAIS (D-013).

| Resultado | Versão | MAE (b) | MAE (c) | MAE (d) | c − b [IC 95%] | d − b [IC 95%] |
|---|---|---|---|---|---|---|
| Emprego formal | Principal | 3,97 | 3,86 | 4,25 | −0,10 [−0,24; +0,07] | +0,29 [+0,00; +0,58] |
| Emprego formal | Só defasagens 1–4 | 3,97 | 3,89 | 4,37 | −0,08 [−0,23; +0,13] | +0,40 [+0,12; +0,69] |
| Emprego formal | Teste até 2021 | 3,48 | 3,58 | 4,14 | +0,10 [−0,10; +0,36] | +0,66 [+0,34; +0,98] |
| PIB real (IPCA) | Principal | 5,10 | 4,87 | 5,28 | −0,23 [−0,36; −0,12] | +0,18 [−0,51; +0,70] |
| PIB real (IPCA) | Só defasagens 1–4 | 5,10 | 4,89 | 5,46 | −0,21 [−0,37; −0,07] | +0,37 [−0,35; +0,90] |
| PIB real (IPCA) | Teste até 2021 | 4,75 | 4,38 | 5,06 | −0,37 [−0,52; −0,24] | +0,31 [−0,41; +0,89] |
| PIB em volume | Principal | 3,16 | 3,11 | 3,39 | −0,05 [−0,10; −0,00] | +0,23 [−0,09; +0,48] |
| PIB em volume | Só defasagens 1–4 | 3,16 | 3,10 | 3,33 | −0,06 [−0,12; −0,00] | +0,17 [−0,15; +0,42] |
| PIB em volume | Teste até 2021 | 3,35 | 3,30 | 3,80 | −0,05 [−0,10; +0,01] | +0,45 [+0,17; +0,70] |

## 4. SHAP: o que o LightGBM usa para prever (DESCRITIVO)

SHAP reparte cada previsão entre as variáveis, como dividir a conta de um jantar pelo que cada um pediu. **O número da tabela:** para cada linha do teste (estado e ano), o SHAP de uma variável é quanto ela desloca a previsão em relação ao valor-base (a previsão média do modelo no treino), em p.p. de crescimento anual. A tabela traz a **média do valor absoluto** desses deslocamentos. **Não é efeito causal**: mostra só em que o modelo se apoia. O LightGBM se apoia bastante nas variáveis do BNDES e, ainda assim, erra mais que o linear sem elas. Isso é compatível com sobreajuste (o modelo achar no treino padrões que não se repetem no teste), mas não o demonstra.

Conferência: Emprego formal: valor-base 3,67 p.p., 189 linhas, valor-base + soma dos SHAP = previsão (diferença de menos de 0,001 p.p.); PIB real (IPCA): valor-base 4,66 p.p., 189 linhas, valor-base + soma dos SHAP = previsão (diferença de menos de 0,001 p.p.); PIB em volume: valor-base 2,73 p.p., 189 linhas, valor-base + soma dos SHAP = previsão (diferença de menos de 0,001 p.p.).

| Variável | Emprego formal | PIB real (IPCA) | PIB em volume |
|---|---|---|---|
| Crescimento do emprego no ano anterior | 2,68 | 3,92 | 2,82 |
| BNDES, % do PIB (t−0) | 1,80 | 1,82 | 0,86 |
| BNDES, % do PIB (t−3) | 0,84 | 0,85 | 0,14 |
| BNDES, % do PIB (t−2) | 0,84 | 0,80 | 0,35 |
| BNDES, % do PIB (t−1) | 0,74 | 0,22 | 0,23 |
| Média do estado no treino | 0,54 | 0,71 | 0,36 |
| Crescimento do PIB no ano anterior | 0,38 | 0,86 | 0,25 |
| BNDES, % do PIB (t−4) | 0,34 | 0,55 | 0,56 |

## 5. Premissas, falhas e limites

1. **PREDITIVO, não causal.** Se o BNDES ajudasse a prever, isso não provaria efeito (o BNDES pode ir para onde já se espera crescimento, H6). Se não ajuda, isso é coerente com o nulo da H1/H2, mas também não prova ausência de efeito.
2. **Poucos dados.** Cerca de 297 linhas de treino e 189 de teste (27 UFs × 7 anos). Por isso o LightGBM tem configuração fixa e rasa (árvores de até 3 níveis), e é exploratório (D-026).
3. **2020.** A pandemia é um choque que nenhum modelo com estas variáveis prevê; ela domina o RMSE. Isso vale para os quatro modelos igualmente.
4. **Sem efeito de ano.** Numa previsão real não se sabe o choque nacional do ano seguinte; por isso os modelos não têm efeito fixo de ano, ao contrário do modelo da D-005. O erro inclui o ciclo nacional.
5. **Defasagem 0.** O desembolso do próprio ano entra no principal porque é a variável da D-005. Atenção: ele é dividido pelo PIB **do mesmo ano**, então, nos alvos de PIB, carrega um pedaço do que se quer prever (vazamento mecânico, achado depois de rodar). A versão "só defasagens 1–4" não tem esse problema e dá a mesma conclusão (seção 3).
6. **2022–2023** são quebra da RAIS (D-013); o teste até 2021 mostra se isso pesa.
7. **Hiperparâmetros do LightGBM** (fixos): n_estimators=300, learning_rate=0.03, num_leaves=7, max_depth=3, min_child_samples=15, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0, random_state=20261212.
8. **Uma janela só (R-12).** Treino 2006–2016 e teste 2017–2023. Não fizemos origem móvel (treinar até 2012 e testar 2013, até 2013 e testar 2014, e assim por diante); a conclusão vale para essa janela e não garante desempenho em outros períodos. O intervalo por estado não capta choques comuns de ano (seção 2b).
