# T-10: modelos do painel UF × ano

> Gerado por `src/analysis.py` em 2026-11-22. Desenhos da D-005. **Modelo 1 = ASSOCIAÇÃO** (não causal). **Modelo 2 = CAUSAL só sob a hipótese de tendências paralelas**, testada abaixo.

## Em uma frase

No painel com efeitos fixos, um desembolso de 1% do PIB num ano está associado a um emprego formal 0,00% maior quatro anos depois (p bootstrap = 0,984) e a um PIB real 0,09% maior (p bootstrap = 0,402). No estudo de evento, os estados mais dependentes de TJLP **não** perderam mais crédito depois de 2018 (p = 0,842): sem esse "primeiro estágio", o desenho não consegue dizer nada causal sobre emprego ou PIB (seção 2). Leia as limitações (seção 4) antes de citar qualquer número.

**Escala:** o desembolso elegível foi em média 2,16% do PIB da UF por ano (2006–2023); a variação típica de um estado em torno da própria média é de 2,17 p.p. "1 p.p. do PIB" é, portanto, um choque grande para um estado.

## Glossário rápido

- **Efeito fixo de UF**: compara cada estado com ele mesmo. Tira diferenças permanentes (SP é maior que AC).
- **Efeito fixo de ano**: tira o que atinge todos os estados ao mesmo tempo (recessão de 2015–16, pandemia).
- **Defasagem l0…l4**: desembolso do próprio ano (l0) até 4 anos antes (l4). A **soma** é o efeito acumulado: quanto o nível do emprego (ou do PIB) muda, 4 anos depois, para cada 1% do PIB desembolsado num ano.
- **Erro agrupado por UF**: admite que os anos de um mesmo estado não são independentes. Com só 27 estados ele pode errar; por isso a soma também tem um p-valor de **wild bootstrap** (9.999 repetições), mais confiável com poucos grupos.
- **Driscoll-Kraay**: outro erro-padrão, que admite choques comuns entre estados no mesmo ano.
- **p-valor**: abaixo de 0,05 costuma-se dizer "estatisticamente diferente de zero". Não mede tamanho nem causalidade.

## 1. Painel com efeitos fixos e defasagens 0 a 4 (ASSOCIAÇÃO)

Equação: Δln(resultado)ᵤₜ = Σₖ βₖ · desembolsoᵤ,ₜ₋ₖ + efeito da UF + efeito do ano + erro, k = 0…4. Amostra a partir de 2006 (primeiro ano com as 4 defasagens). Estimador: PanelOLS (linearmodels). `quebra_serie_rais` não entra como variável: ela marca anos inteiros e o efeito fixo de ano já a absorve; a robustez à quebra é a amostra até 2021.

### Efeito acumulado (soma das defasagens)

| Especificação | Resultado | Tratamento (unidade) | Amostra | N | Soma β | EP (UF) | p (UF) | p (Driscoll-Kraay) | p (wild bootstrap) |
|---|---|---|---|---|---|---|---|---|---|
| H1-pib | Emprego formal (H1) | 1 p.p. do PIB | 2006–2023 | 486 | 0,0000 | 0,0018 | 0,988 | 0,982 | 0,984 |
| H2-pib | PIB real, IPCA (H2) | 1 p.p. do PIB | 2006–2023 | 486 | 0,0009 | 0,0012 | 0,453 | 0,410 | 0,402 |
| H1-pc | Emprego formal (H1) | R$ 1.000 por habitante | 2006–2023 | 486 | 0,0075** | 0,0035 | 0,044 | 0,127 | 0,124 |
| H2-pc | PIB real, IPCA (H2) | R$ 1.000 por habitante | 2006–2023 | 486 | 0,0040 | 0,0043 | 0,352 | 0,540 | 0,293 |
| H1-pib-2021 | Emprego formal (H1) | 1 p.p. do PIB | 2006–2021 | 432 | 0,0012 | 0,0014 | 0,376 | 0,388 | 0,575 |
| H2-pib-2021 | PIB real, IPCA (H2) | 1 p.p. do PIB | 2006–2021 | 432 | 0,0008 | 0,0011 | 0,459 | 0,500 | 0,398 |
| H1-priv | Emprego privado | 1 p.p. do PIB | 2006–2023 | 486 | -0,0005 | 0,0010 | 0,635 | 0,550 | 0,604 |
| H2-vol | PIB em volume | 1 p.p. do PIB | 2006–2023 | 486 | 0,0019*** | 0,0006 | 0,006 | 0,012 | 0,029 |

Soma β em log: 0,01 ≈ +1%. Estrelas pelo p agrupado por UF: * < 0,10; ** < 0,05; *** < 0,01.

### Coeficientes por defasagem (especificações principais)

| Especificação | l0 | l1 | l2 | l3 | l4 | R² within |
|---|---|---|---|---|---|---|
| H1-pib | 0,0018* (0,0009) | -0,0001 (0,0008) | -0,0015* (0,0008) | 0,0005 (0,0008) | -0,0006 (0,0005) | 0,045 |
| H2-pib | 0,0024*** (0,0007) | 0,0003 (0,0010) | -0,0018 (0,0015) | -0,0002 (0,0012) | 0,0002 (0,0008) | 0,037 |
| H1-pc | 0,0061*** (0,0022) | 0,0019 (0,0036) | -0,0036 (0,0025) | 0,0014 (0,0029) | 0,0015 (0,0029) | 0,006 |
| H2-pc | 0,0081** (0,0036) | -0,0013 (0,0025) | -0,0050 (0,0054) | -0,0000 (0,0038) | 0,0024 (0,0024) | 0,030 |

Entre parênteses: erro-padrão agrupado por UF.

### Diagnósticos do modelo 1

**Placebo do futuro.** Se o desembolso do ano *seguinte* "explica" o crescimento de hoje, o crédito está seguindo o crescimento (causalidade reversa), não o contrário.

| Resultado | Coef. do desembolso em t+1 | EP | p |
|---|---|---|---|
| Emprego formal (H1) | 0,0002 | 0,0008 | 0,824 |
| PIB real, IPCA (H2) | 0,0003 | 0,0012 | 0,817 |

**Uma UF de fora por vez** (soma das defasagens, tratamento em % do PIB, 2006–2023):

| Resultado | Menor soma (UF fora) | Maior soma (UF fora) | Estimativa com todas |
|---|---|---|---|
| Emprego formal (H1) | -0,0028 (sem RO) | 0,0013 (sem TO) | 0,0000 |
| PIB real, IPCA (H2) | 0,0005 (sem PE) | 0,0029 (sem RO) | 0,0009 |

## 2. Estudo de evento: troca TJLP → TLP em 2018 (CAUSAL sob tendências paralelas)

Equação: resultadoᵤₜ = Σₐ θₐ · (dependência de TJLPᵤ/10) · 1[ano = a] + efeito da UF + efeito do ano + erro, a ≠ 2017, janela 2010–2023. θₐ = quanto um estado com +10 p.p. de dependência de TJLP se afasta, no ano a, do que era em 2017, comparado aos estados menos dependentes. Variáveis em log (0,01 ≈ 1%). Figura: `outputs/figures/t10_estudo_evento.png`.

**Como ler:** (1) antes de 2018 os θ devem ser zero (tendências paralelas; o teste conjunto deve ter p alto); (2) o desembolso deve cair mais nos estados mais dependentes depois de 2018 (é o "primeiro estágio": sem ele, a troca não mudou o crédito de forma diferente entre estados e o desenho não diz nada sobre emprego); (3) só então olhamos emprego e PIB.

| Resultado | Teste de tendências antes de 2018 (p) | Média dos θ de 2018 a 2023 | EP | p | Sem a quebra (até 2021): média | p | Com região × ano: média | p |
|---|---|---|---|---|---|---|---|---|
| ln desembolso real (BNDES) | < 0,001 | 0,0218 | 0,1079 | 0,842 | 0,0425 | 0,742 | 0,0869 | 0,471 |
| ln emprego formal | 0,003 | 0,0010 | 0,0037 | 0,783 | 0,0001 | 0,981 | 0,0030 | 0,450 |
| ln emprego privado | 0,005 | -0,0016 | 0,0030 | 0,596 | -0,0010 | 0,598 | 0,0008 | 0,766 |
| ln PIB real (IPCA) | 0,091 | -0,0012 | 0,0056 | 0,828 | -0,0012 | 0,798 | 0,0078 | 0,154 |
| ln PIB em volume | < 0,001 | -0,0011 | 0,0028 | 0,707 | -0,0028 | 0,175 | 0,0022 | 0,461 |

### Coeficientes ano a ano (θₐ, base 2017; principais variáveis)

| Ano | ln desembolso | ln emprego | ln PIB real |
|---|---|---|---|
| 2010 | -0,0532 (0,1709) | 0,0038 (0,0076) | -0,0026 (0,0089) |
| 2011 | -0,1401 (0,1337) | -0,0025 (0,0067) | -0,0056 (0,0081) |
| 2012 | -0,0501 (0,1159) | -0,0024 (0,0053) | -0,0077 (0,0064) |
| 2013 | -0,1376 (0,0856) | 0,0011 (0,0045) | -0,0101 (0,0064) |
| 2014 | -0,1038 (0,0683) | 0,0007 (0,0035) | 0,0014 (0,0053) |
| 2015 | -0,0685 (0,0619) | 0,0061* (0,0034) | 0,0016 (0,0037) |
| 2016 | -0,0881* (0,0449) | 0,0005 (0,0015) | 0,0037 (0,0026) |
| 2017 | 0 (base) | 0 (base) | 0 (base) |
| 2018 | 0,0866 (0,1067) | -0,0019 (0,0025) | 0,0021 (0,0033) |
| 2019 | -0,0241 (0,1383) | -0,0018 (0,0040) | -0,0022 (0,0029) |
| 2020 | -0,0020 (0,1388) | -0,0003 (0,0033) | -0,0038 (0,0061) |
| 2021 | 0,1097 (0,1496) | 0,0044 (0,0067) | -0,0011 (0,0108) |
| 2022 | -0,0308 (0,0694) | 0,0043 (0,0060) | 0,0024 (0,0079) |
| 2023 | -0,0087 (0,1041) | 0,0017 (0,0076) | -0,0048 (0,0087) |

## 3. O que os números dizem (e o que não dizem)

- **H1 (emprego), associação:** efeito acumulado 0,00% por 1% do PIB desembolsado; **não** distinguível de zero pelo bootstrap (p = 0,984). Rotulado como ASSOCIAÇÃO.
- **H2 (PIB real), associação:** efeito acumulado 0,09% por 1% do PIB desembolsado; **não** distinguível de zero pelo bootstrap (p = 0,402). Rotulado como ASSOCIAÇÃO.
- **Robustez H1-pc** (Emprego formal (H1), R$ 1.000 por habitante, 2006–2023): soma 0,75%; p agrupado = 0,044, p bootstrap = 0,124 — não sobrevive ao bootstrap.
- **Robustez H2-vol** (PIB em volume, 1 p.p. do PIB, 2006–2023): soma 0,19%; p agrupado = 0,006, p bootstrap = 0,029 — **sobrevive ao bootstrap**.
- **Robustez H1-pib-2021** (Emprego formal (H1), 1 p.p. do PIB, 2006–2021): soma 0,12%; p agrupado = 0,376, p bootstrap = 0,575.
- **Robustez H1-priv** (Emprego privado, 1 p.p. do PIB, 2006–2023): soma -0,05%; p agrupado = 0,635, p bootstrap = 0,604.
- **Leitura conjunta (ASSOCIAÇÃO):** não há associação robusta entre crédito do BNDES e emprego formal. Com o PIB, a associação aparece só na medida de volume (produção física) e é pequena; com o PIB deflacionado pelo IPCA (medida principal, D-007) não aparece. A diferença entre as duas medidas de PIB é, ela própria, um ponto a discutir com o orientador.
- **Placebo do futuro (Emprego formal (H1)):** p = 0,824. Sem sinal claro de causalidade reversa por este teste (o que não prova ausência de viés).
- **Placebo do futuro (PIB real, IPCA (H2)):** p = 0,817. Sem sinal claro de causalidade reversa por este teste (o que não prova ausência de viés).
- **Estudo de evento, primeiro estágio:** depois de 2018, o desembolso de um estado com +10 p.p. de dependência de TJLP ficou, em média, 2,2% acima do esperado em relação a 2017, comparado aos demais (p = 0,842). **Não há primeiro estágio:** a troca não reduziu o crédito mais onde a TJLP pesava mais, então emprego e PIB deste desenho não podem ser atribuídos ao crédito. Tendências do desembolso antes de 2018: p = < 0,001.
- **Estudo de evento, ln emprego formal:** média pós-2018 0,10% por +10 p.p. (p = 0,783); tendências antes de 2018: p = 0,003 — **as tendências pré-2018 não são paralelas; o resultado não pode ser lido como causal.**
- **Estudo de evento, ln PIB real (IPCA):** média pós-2018 -0,12% por +10 p.p. (p = 0,828); tendências antes de 2018: p = 0,091 — **as tendências pré-2018 não são paralelas; o resultado não pode ser lido como causal.**

## 4. Limitações (leia antes de citar)

1. **Modelo 1 não é causal.** O BNDES empresta mais onde há projetos e expectativa de crescimento; o efeito fixo não remove isso.
2. **27 grupos.** Erros agrupados com poucos grupos tendem a ser pequenos demais; por isso o bootstrap é a referência para a soma.
3. **Desembolso observado por UF (D-011):** registra onde o BNDES lançou o desembolso, não onde o projeto gera empregos (ex.: uma usina no Norte com fornecedores no Sudeste).
4. **Dependência de TJLP** mede contratos de 2015–2017 (outra base); ela também se correlaciona com a composição setorial de cada estado. A versão com região × ano mostra quanto o resultado depende de comparações dentro da mesma região.
5. **2022–2023:** quebra da RAIS (D-013). As colunas "até 2021" mostram se algo muda sem esses anos.
6. **Crédito elegível inclui estados e municípios** (a base mensal não separa; D-004).
7. **O teste conjunto de tendências pré-2018 tende a rejeitar demais com 27 grupos** (testa 7 coeficientes de uma vez com erros agrupados). Um p baixo ali é um alerta, não uma prova; olhe também os coeficientes ano a ano e a figura.
8. **A TLP entrou aos poucos** (convergência gradual a partir de 2018). Um choque gradual dilui a diferença ano a ano entre estados, o que pode explicar a falta de primeiro estágio.
