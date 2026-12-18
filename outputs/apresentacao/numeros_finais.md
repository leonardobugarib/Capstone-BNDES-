# Números finais da apresentação

> Gerado por `src/numeros_finais.py` em 17/12/2026. **Não edite à mão**: rode o script depois de qualquer análise. Cada número traz o rótulo (DESCRITIVO, ASSOCIAÇÃO, PREDITIVO ou PRESCRITIVO) e o arquivo de onde saiu. p = p-valor do bootstrap por UF; Holm = p corrigido pelo número de testes. Valores em R$ de 2024.


## Dados

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| UFs × anos no painel | 27 × 22 = 594 linhas (2002–2023) | — | `data/processed/painel_uf_ano.csv` |
| Crédito do BNDES no painel, 2002–2023 | R$ 3.288 bi de 2024 | DESCRITIVO | data/processed/painel_uf_ano.csv (soma de `desembolso_real`) |
| Emprego formal em 2023 | 54,7 milhões de vínculos | DESCRITIVO | data/processed/painel_uf_ano.csv (`emprego_formal`, 2023) |
| Crédito por ano: média 2002–2006 | R$ 83 bi | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_eras)` |
| Crédito por ano: pico (2013) | R$ 319 bi | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_eras)` |
| Crédito por ano: média 2017–2023 | R$ 84 bi | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_eras)` |

## Hipóteses (efeito de 1 p.p. do PIB desembolsado, 5 anos)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Testes na família de Holm | 18 | — | outputs/tables/t25_coeficientes.csv (`tipo = familia_holm`) |
| H1 emprego formal | +0,00% (p 0,984; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H1-pib`) |
| H2 PIB real (IPCA) | +0,09% (p 0,402; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H2-pib`) |
| H2 PIB em volume | +0,19% (p 0,029; Holm 0,431) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H2-vol`) |
| H4 emprego do setor financiado | +0,58% (p 0,578; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H4`) |
| H5 PIB por trabalhador (IPCA) | +0,09% (p 0,721; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H5-ipca`) |
| H5 PIB por trabalhador (volume) | +0,19% (p 0,360; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H5-vol`) |
| H5 salário médio mensal real (CEMPRE) | +0,01% (p 0,932; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H5-sal`) |
| H7 emprego: crédito a MPME | −1,12% (p 0,275; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H7-mpme`) |
| H7 emprego: crédito a grandes | +0,05% (p 0,692; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H7-grande`) |
| H8 emprego no ano de crise (diferença) | −0,46% (p 0,165; Holm 1,000) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H8`) |
| H6 região (teste conjunto) | p 0,002; Holm 0,041 (o único que passa) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:regiao`) |
| H6: desembolso por habitante, Sul vs Sudeste (tudo o mais igual) | +79% | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:reg_Sul`, exp(b) − 1) |
| H6: desembolso por habitante, Centro-Oeste vs Sudeste (tudo o mais igual) | +35% | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:reg_Centro_Oeste`, exp(b) − 1) |
| H6: desembolso por habitante, Norte vs Sudeste (tudo o mais igual) | −52% | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:reg_Norte`, exp(b) − 1) |
| H6: desembolso por habitante, Nordeste vs Sudeste (tudo o mais igual) | −63% | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:reg_Nordeste`, exp(b) − 1) |
| H6 crescimento passado do PIB | p 0,007; Holm 0,112 | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = H6:cresc_pib_3a`) |
| PSI: 1º estágio (desembolso após 2015, +10 p.p. de exposição) | +13% (p 0,003; Holm 0,053); sinal contrário ao do desenho | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = PSI:ln_desembolso_real`) |
| PSI: emprego após 2015 | +0,45% (p 0,245) | ASSOCIAÇÃO | outputs/tables/t25_coeficientes.csv (`id = PSI:ln_emprego`) |

## Robustez (T-11)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Municípios na robustez (a) | 5.570 | — | outputs/tables/t11_robustez.csv (`id = a1`) |
| Município como unidade: emprego | −0,01% (p 0,648) | ASSOCIAÇÃO | outputs/tables/t11_robustez.csv (`id = a1`, `y = dlog_emprego`) |
| Município como unidade: PIB (IPCA) | +0,03% (p 0,086) | ASSOCIAÇÃO | outputs/tables/t11_robustez.csv (`id = a1`, `y = dlog_pib_real`) |
| Testes de H1/H2 (IPCA) em que algo muda (p < 0,05) | 0 de 14 | ASSOCIAÇÃO | `outputs/tables/t11_robustez.csv` |
| PIB em volume na base de operações (p) | 0,065 a 0,076 | ASSOCIAÇÃO | outputs/tables/t11_robustez.csv (`id = b1, b2`) |

## Custo fiscal (T-12, T-12b; R$ de 2024, empresas)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Subsídio 2011–2023, DPMFi (principal) | R$ 70 bi (5,1% de R$ 1.370 bi emprestados) | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_2011_2023`) |
| Subsídio 2011–2023, Selic / NTN-B | R$ 9 bi / R$ 70 bi | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_2011_2023`) |
| Taxa média do contrato × custo do Tesouro (DPMFi) | 8,6% × 10,5% ao ano | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_2011_2023`) |
| Subsídio 2011–2017 (com spread / sem spread) | R$ 113 bi / R$ 172 bi | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_periodos`, `grupo = 2011-2017`) |
| Subsídio 2018–2023 (com spread / sem spread) | −R$ 43 bi / −R$ 6 bi | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_periodos`, `grupo = 2018-2023`) |
| Subsídio 2011–2023 sem spread | R$ 165 bi | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = manchete_periodos`) |
| Número anterior (03/12) e efeitos da T-12b | R$ 61 bi → R$ 70 bi (soma R$ 6 bi; TJ462 R$ 3 bi) | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = mudanca_t12b`) |
| Implícito oficial do Tesouro, 2011–2023 (ordem de grandeza) | R$ 220 bi (R$ 200 bi até 2017) | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = calibracao`); fonte: Boletim do Tesouro, 5º bim. 2026, Tabela I |
| Maior subsídio por habitante (UF) | PA R$ 1.160, MS R$ 835, PR R$ 646 | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = ranking_uf`) |
| Maior subsídio em valor (UF) | SP R$ 11,6 bi | DESCRITIVO | outputs/tables/t12_custo_fiscal.csv (`tabela = ranking_uf`) |
| Cobertura do cálculo | 88,2% → 94,0% do valor | — | `outputs/tables/t12_custo_fiscal.md (seção 0)` |

## Previsão (T-32; MAE no teste 2017–2023, p.p.)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Emprego: MAE (a) média do estado / (b) sem BNDES / (c) com BNDES / (d) LightGBM | 4,28 / 3,97 / 3,86 / 4,25 | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = erro`, `alvo = dlog_emprego`) |
| Emprego: diferença (c) − (b) no RMSE [IC 95%] (revisão T-13, R-09) | −0,25 [−0,37; −0,09] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `metrica = rmse`, `alvo = dlog_emprego`, `comparacao = c − b`) |
| Emprego: diferença (c) − (b) no MAE [IC 95%] | −0,10 [−0,24; 0,07] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `alvo = dlog_emprego`, `comparacao = c − b`) |
| PIB (IPCA): MAE (a) média do estado / (b) sem BNDES / (c) com BNDES / (d) LightGBM | 3,79 / 5,10 / 4,87 / 5,28 | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = erro`, `alvo = dlog_pib_real`) |
| PIB (IPCA): diferença (c) − (b) no RMSE [IC 95%] (revisão T-13, R-09) | −0,27 [−0,41; −0,14] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `metrica = rmse`, `alvo = dlog_pib_real`, `comparacao = c − b`) |
| PIB (IPCA): diferença (c) − (b) no MAE [IC 95%] | −0,23 [−0,36; −0,12] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `alvo = dlog_pib_real`, `comparacao = c − b`) |
| PIB em volume: MAE (a) média do estado / (b) sem BNDES / (c) com BNDES / (d) LightGBM | 2,46 / 3,16 / 3,11 / 3,39 | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = erro`, `alvo = dlog_pib_volume`) |
| PIB em volume: diferença (c) − (b) no RMSE [IC 95%] (revisão T-13, R-09) | −0,08 [−0,15; −0,02] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `metrica = rmse`, `alvo = dlog_pib_volume`, `comparacao = c − b`) |
| PIB em volume: diferença (c) − (b) no MAE [IC 95%] | −0,05 [−0,10; −0,00] | PREDITIVO | outputs/tables/t32_desempenho.csv (`tabela = bootstrap`, `alvo = dlog_pib_volume`, `comparacao = c − b`) |

## Distribuição por região (2011–2023, crédito = base mensal)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Centro-Oeste: crédito por habitante; fatia do crédito × fatia da população | R$ 15.800; 12% × 8% | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_regioes, slide_mapa, painel)` |
| Centro-Oeste: se o crédito seguisse a população | −R$ 92 bi (−37%) | DESCRITIVO | `outputs/tables/t33_painel_dados.csv / painel (botão "E se o crédito seguisse a população?")` |
| Nordeste: crédito por habitante; fatia do crédito × fatia da população | R$ 5.540; 15% × 27% | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_regioes, slide_mapa, painel)` |
| Nordeste: se o crédito seguisse a população | +R$ 248 bi (+81%) | DESCRITIVO | `outputs/tables/t33_painel_dados.csv / painel (botão "E se o crédito seguisse a população?")` |
| Norte: crédito por habitante; fatia do crédito × fatia da população | R$ 8.598; 7% × 9% | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_regioes, slide_mapa, painel)` |
| Norte: se o crédito seguisse a população | +R$ 25 bi (+16%) | DESCRITIVO | `outputs/tables/t33_painel_dados.csv / painel (botão "E se o crédito seguisse a população?")` |
| Sudeste: crédito por habitante; fatia do crédito × fatia da população | R$ 9.759; 41% × 42% | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_regioes, slide_mapa, painel)` |
| Sudeste: se o crédito seguisse a população | +R$ 21 bi (+2%) | DESCRITIVO | `outputs/tables/t33_painel_dados.csv / painel (botão "E se o crédito seguisse a população?")` |
| Sul: crédito por habitante; fatia do crédito × fatia da população | R$ 16.852; 24% × 14% | DESCRITIVO | `data/processed/painel_uf_ano.csv (slide_regioes, slide_mapa, painel)` |
| Sul: se o crédito seguisse a população | −R$ 202 bi (−41%) | DESCRITIVO | `outputs/tables/t33_painel_dados.csv / painel (botão "E se o crédito seguisse a população?")` |

## Quando o BNDES empresta? (T-37, slide_anticiclico)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| 2009: variação do desembolso real × do PIB em volume (Brasil) | +58% × −0,2% | DESCRITIVO | `outputs/tables/t37_nacional.csv` |
| 2015: variação do desembolso real × do PIB em volume (Brasil) | −33% × −3,6% | DESCRITIVO | `outputs/tables/t37_nacional.csv` |
| 2016: variação do desembolso real × do PIB em volume (Brasil) | −48% × −3,3% | DESCRITIVO | `outputs/tables/t37_nacional.csv` |
| 2020: variação do desembolso real × do PIB em volume (Brasil) | +8% × −3,3% | DESCRITIVO | `outputs/tables/t37_nacional.csv` |
| Reação ao PIB do estado em t−1 [IC 95%] (p) | +0,13 [−1,04; +1,20] (p 0,814) | DESCRITIVO | outputs/tables/t37_anticiclico.csv (`espec = t1`, `teste = pib_l1`) |
| Reação ao emprego do estado em t−1 [IC 95%] (p) | −0,50 [−2,12; +2,02] (p 0,502) | DESCRITIVO | outputs/tables/t37_anticiclico.csv (`espec = t1`, `teste = emp_l1`) |
| Reação ao PIB, t−1 + t−2 [IC 95%] (p) | −1,10 [−2,69; +0,43] (p 0,215) | DESCRITIVO | outputs/tables/t37_anticiclico.csv (`espec = t12`, `teste = pib_l1+l2`) |
| Reação ao PIB em t−1, sem efeito de ano [IC 95%] (p) | +2,01 [+0,98; +3,05] (p 0,002) | DESCRITIVO | outputs/tables/t37_anticiclico.csv (`espec = sem_ano`, `teste = pib_l1`) |

## Fronteira de eficiência (T-36, slide_fronteira; 2011–2023, DPMFi)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Medianas: subsídio por R$ 1 mil; crescimento do emprego; do PIB real | R$ 51,7; 2,11%; 2,58% | DESCRITIVO | `outputs/tables/t36_fronteira.csv` |
| Caros e crescem pouco no emprego e no PIB | PE, DF, ES e RS | DESCRITIVO | `outputs/tables/t36_fronteira.csv` |
| Dos quais resistem a emprego até 2021 e PIB em volume | PE, ES e RS | DESCRITIVO | `outputs/tables/t36_fronteira.csv` |
| Correlação de postos subsídio × crescimento (emprego; PIB) | 0,13; 0,10 | DESCRITIVO | `outputs/tables/t36_fronteira.csv` |

## Para quem foi o subsídio? (T-38, slide_subsidio_porte; DPMFi, empresas)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| 2011–2017, grandes · direta: % do crédito; subsídio (% do período); por R$ 1 mil | 38%; R$ 49,3 bi (44%); R$ 127 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: nulo)` |
| 2011–2017, MPME · indireta automática: % do crédito; subsídio (% do período); por R$ 1 mil | 29%; R$ 28,0 bi (25%); R$ 93 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: positivo)` |
| 2011–2017, grandes · indireta automática: % do crédito; subsídio (% do período); por R$ 1 mil | 23%; R$ 25,9 bi (23%); R$ 108 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: misto)` |
| 2011–2017, grandes · indireta não automática: % do crédito; subsídio (% do período); por R$ 1 mil | 9%; R$ 8,5 bi (8%); R$ 95 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: nulo)` |
| 2011–2017, MPME · direta: % do crédito; subsídio (% do período); por R$ 1 mil | 1%; R$ 1,1 bi (1%); R$ 162 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: misto)` |
| 2011–2017, MPME · indireta não automática: % do crédito; subsídio (% do período); por R$ 1 mil | 0%; R$ 0,1 bi (0%); R$ 70 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: positivo)` |
| 2018–2023, MPME · indireta não automática: % do crédito; subsídio (% do período); por R$ 1 mil | 0%; −R$ 0,0 bi (0%); −R$ 100 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: positivo)` |
| 2018–2023, grandes · indireta não automática: % do crédito; subsídio (% do período); por R$ 1 mil | 1%; −R$ 0,4 bi (1%); −R$ 91 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: nulo)` |
| 2018–2023, MPME · direta: % do crédito; subsídio (% do período); por R$ 1 mil | 3%; −R$ 1,2 bi (3%); −R$ 127 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: misto)` |
| 2018–2023, grandes · indireta automática: % do crédito; subsídio (% do período); por R$ 1 mil | 16%; −R$ 2,6 bi (6%); −R$ 49 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: misto)` |
| 2018–2023, MPME · indireta automática: % do crédito; subsídio (% do período); por R$ 1 mil | 28%; −R$ 10,0 bi (23%); −R$ 104 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: positivo)` |
| 2018–2023, grandes · direta: % do crédito; subsídio (% do período); por R$ 1 mil | 52%; −R$ 29,1 bi (67%); −R$ 161 | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (literatura: nulo)` |
| 2011–2017: subsídio onde a literatura acha efeito positivo; nulo; misto | 25%; 51%; 24% | DESCRITIVO | `outputs/tables/t38_subsidio_porte.csv (leitura da literatura: research/literature_review.md)` |

## Qual crédito anda junto com emprego? (T-39, slide_direto_indireto; municípios, 2006–2023)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Todos os municípios · Emprego formal · Direto: efeito acumulado (1% do PIB) | −0,01% (p 0,427; Holm 1,000) | ASSOCIAÇÃO | `outputs/tables/t39_direto_indireto.csv` |
| Todos os municípios · Emprego formal · Indireto automático: efeito acumulado (1% do PIB) | +0,07% (p 0,053; Holm 1,000) | ASSOCIAÇÃO | `outputs/tables/t39_direto_indireto.csv` |
| Todos os municípios · PIB municipal real · Direto: efeito acumulado (1% do PIB) | +0,03% (p 0,008; Holm 0,237) | ASSOCIAÇÃO | `outputs/tables/t39_direto_indireto.csv` |
| Todos os municípios · PIB municipal real · Indireto automático: efeito acumulado (1% do PIB) | +0,14% (p 0,044; Holm 1,000) | ASSOCIAÇÃO | `outputs/tables/t39_direto_indireto.csv` |
| Testes que passam em Holm (de 32) | Municípios grandes · PIB municipal real · Indireto automático (+0,30%, Holm 0,045) | ASSOCIAÇÃO | `outputs/tables/t39_direto_indireto.csv` |

## Onde cada real de subsídio rende mais (T-40, slide_retorno; crédito de 2011–2017 com município, R$ de 2024)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Direto: PIB por R$ 1 de subsídio (faixa 95%); empregos por R$ 1 milhão de subsídio (faixa); custo por emprego | R$ 0,25 (−R$ 0,05 a R$ 0,56); −0,4 (−1,1 a 0,4); de R$ 2,8 milhões a sem limite | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |
| Indireto automático: PIB por R$ 1 de subsídio (faixa 95%); empregos por R$ 1 milhão de subsídio (faixa); custo por emprego | R$ 1,40 (R$ 0,20 a R$ 2,59); 3,9 (−0,3 a 8,1); de R$ 124 mil a sem limite | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |
| Objetivo PIB, divisão CVaR 10%: ganho esperado; P(ganho > 0); CVaR 10%; VSS; passa na regra | R$ 28,2 bi; mais de 99%; R$ 15,3 bi; R$ 10,1 bi; sim | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |
| Objetivo PIB: ponto de equilíbrio do direto (estimado; chance de render tanto quanto o indireto) | 0,179% (+0,032%; menos de 1%) | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |
| Objetivo Emprego, divisão CVaR 10%: ganho esperado; P(ganho > 0); CVaR 10%; VSS; passa na regra | 79,4 mil; mais de 99%; 26,0 mil; 59,6 mil; sim | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |
| Objetivo Emprego: ponto de equilíbrio do direto (estimado; chance de render tanto quanto o indireto) | 0,102% (−0,010%; menos de 1%) | PRESCRITIVO sobre ASSOCIAÇÃO | `outputs/tables/t40_retorno.md` |

## Para onde o crédito deveria ir? (T-35, slide_prescritivo; 2011–2023, DPMFi)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Hoje (observado): subsídio; economia vs. hoje; máx ÷ mín por habitante; fatia do Nordeste | R$ 65 bi; R$ 0 bi; 11; 15% | PRESCRITIVO | `outputs/tables/t35_prescritivo.csv` |
| Siga a população: subsídio; economia vs. hoje; máx ÷ mín por habitante; fatia do Nordeste | R$ 66 bi; −R$ 1 bi; 1; 27% | PRESCRITIVO | `outputs/tables/t35_prescritivo.csv` |
| Menor custo, piso por habitante: subsídio; economia vs. hoje; máx ÷ mín por habitante; fatia do Nordeste | R$ 59 bi; R$ 6 bi; 6; 19% | PRESCRITIVO | `outputs/tables/t35_prescritivo.csv` |
| Menor custo, piso por região (absorção ±100%): subsídio; economia vs. hoje; máx ÷ mín por habitante; fatia do Nordeste | R$ 58 bi; R$ 7 bi; 3; 27% | PRESCRITIVO | `outputs/tables/t35_prescritivo.csv` |

## O crédito ao setor ajuda a prever o emprego do setor? (T-41, slide_setor_preditivo; teste 2017–2023)

| Número | Valor | Rótulo | Origem |
|---|---|---|---|
| Todas as células: MAE (b); (c) − (b) [IC]; (d) − (b) [IC]; (d) − (d₀) [IC] | 9,75 p.p.; +0,01 p.p. [0,00 a +0,02 p.p.]; −0,31 p.p. [−0,60 a −0,01 p.p.]; +0,03 p.p. [−0,03 a +0,09 p.p.] | PREDITIVO | `outputs/tables/t41_setor_preditivo.md` |
| Células com 1.000+ empregos em 2005: MAE (b); (c) − (b) [IC]; (d) − (b) [IC]; (d) − (d₀) [IC] | 7,82 p.p.; +0,01 p.p. [0,00 a +0,02 p.p.]; −0,60 p.p. [−0,80 a −0,40 p.p.]; −0,05 p.p. [−0,09 a 0,00 p.p.] | PREDITIVO | `outputs/tables/t41_setor_preditivo.md` |
| Setores em que o crédito reduz o erro dentro do LightGBM (exploratório, sem Holm) | 4 de 18: construção, informação e comunicação, comércio, imobiliário / profissionais / administrativas | PREDITIVO | `outputs/tables/t41_setor_preditivo.md` |

## Figuras de slide (D-028)

Em `site/figuras/`, geradas por `src/slides_figuras.py`: `slide_mapa.png`, `slide_eras.png`, `slide_coeficientes.png`, `slide_custo_fases.png`, `slide_desempenho.png`, `slide_regioes.png`; `slide_prescritivo.png` (`src/prescritivo.py`), `slide_fronteira.png` (`src/t36_fronteira.py`), `slide_anticiclico.png` (`src/t37_anticiclico.py`), `slide_subsidio_porte.png` (`src/t38_subsidio_porte.py`), `slide_direto_indireto.png` (`src/t39_direto_indireto.py`), `slide_retorno.png` (`src/t40_retorno.py`), `slide_setor_preditivo.png` (`src/t41_setor_preditivo.py`). Painel: `site/painel.html` (`src/t33_painel.py`).
