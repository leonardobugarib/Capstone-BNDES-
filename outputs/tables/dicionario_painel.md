# Dicionário de dados: `data/processed/painel_uf_ano.csv`

> Gerado por `src/build_panel.py` em 2026-11-22 (T-08). Cada linha é **um estado em um ano**. 594 linhas = 27 UFs × 22 anos (2002 a 2023). **Nenhum modelo foi rodado.** Qualquer número tirado desta tabela é **DESCRITIVO**.

## Como ler

- **Tratamento** (o que queremos saber se "faz efeito"): desembolso do BNDES, em duas versões. *Por habitante* responde "quanto chegou por pessoa"; *% do PIB* responde "quão grande é o crédito perto da economia do estado". As duas existem porque um real pesa diferente no Acre e em São Paulo.
- **Resultados**: emprego formal (RAIS) e PIB real.
- **Variação em log**: diferença dos logaritmos de um ano para o outro. Para variações pequenas é quase igual à taxa de crescimento: 0,03 ≈ +3%.
- **Defasagem** (lag): o valor de anos anteriores na mesma linha. `desemb_pc_l2` em 2010 é o desembolso por habitante de 2008. Serve para testar se o efeito do crédito aparece com atraso (uma fábrica financiada hoje contrata daqui a um ou dois anos).
- **R$ de 2024**: valores corrigidos pela inflação (IPCA) para o poder de compra médio de 2024 (D-007).

## Variáveis

| Coluna | O que é | Unidade | Fonte / construção | Vazios |
|---|---|---|---|---|
| `uf` | Sigla da Unidade da Federação | texto | IBGE | 0 |
| `regiao` | Grande região (Norte, Nordeste, Sudeste, Sul, Centro-Oeste) | texto | 1º dígito do código IBGE da UF | 0 |
| `ano` | Ano civil | ano | 2002 a 2023 (D-003) | 0 |
| `desembolso_nominal` | Desembolso do BNDES em crédito elegível no ano ("desembolso observado por UF") | R$ correntes | Base de desembolsos mensais do BNDES; exclui EXIM, não reembolsável e Mercado de Capitais (D-004, D-011) | 0 |
| `desembolso_real` | O mesmo desembolso, em reais de 2024 | R$ de 2024 | Cada mês multiplicado pelo fator do IPCA (média de 2024 ÷ índice do mês) e somado no ano (D-007) | 0 |
| `populacao` | População residente em 1º de julho | pessoas | Projeções da População, revisão 2024, IBGE (D-015) | 0 |
| `pop_fonte` | Fonte da população | texto | Igual em todos os anos (D-015) | 0 |
| `desemb_real_pc` | **Desembolso real por habitante** | R$ de 2024 por pessoa | desembolso_real ÷ populacao | 0 |
| `desemb_pct_pib` | **Desembolso em % do PIB da UF** | % do PIB | 100 × desembolso_nominal ÷ pib_nominal (nominal sobre nominal: não depende de deflator) | 0 |
| `pib_nominal` | PIB da UF a preços correntes | R$ correntes | SIDRA 5938, v37 (vem em R$ mil; × 1.000) | 0 |
| `pib_real` | PIB da UF deflacionado pelo IPCA | R$ de 2024 | pib_nominal × (IPCA médio de 2024 ÷ IPCA médio do ano). Medida principal da H2 (D-007). **Não é PIB em volume** | 0 |
| `pib_volume` | PIB da UF em volume (produção física, sem efeito de preços) | R$ a preços de 2023 | Série encadeada do volume, Contas Regionais 2002–2023 (Tabela 3), ancorada no PIB nominal de 2023. Robustez da H2 (D-015) | 0 |
| `emprego_formal` | **Emprego formal**: vínculos ativos em 31/12 | vínculos | RAIS, arquivo de estabelecimentos (D-006); 2023 = arquivo Legado (D-013) | 0 |
| `emprego_privado` | Vínculos ativos em 31/12 fora do setor público | vínculos | RAIS; natureza jurídica não começa com 1 | 0 |
| `emprego_publico` | Vínculos ativos em 31/12 no setor público | vínculos | RAIS; natureza jurídica começa com 1. Quebra forte em 2023 | 0 |
| `estab_com_vinculo` | Estabelecimentos que tiveram empregado no ano (sem RAIS negativa) | estabelecimentos | RAIS (D-013, item 3) | 0 |
| `dlog_emprego` | Variação em log do emprego formal (≈ crescimento %/100) | log | ln(emprego_t) − ln(emprego_t−1), dentro da UF; vazio em 2002 | 27 |
| `dlog_emprego_privado` | Variação em log do emprego privado | log | idem, com emprego_privado | 27 |
| `dlog_pib_real` | Variação em log do PIB real | log | idem, com pib_real | 27 |
| `dlog_pib_volume` | Variação em log do PIB em volume (≈ crescimento real oficial do IBGE) | log | idem, com pib_volume | 27 |
| `dlog_desembolso_real` | Variação em log do desembolso real | log | idem, com desembolso_real | 27 |
| `desemb_pc_l0` | Desembolso real por habitante defasado 0 ano(s) (= valor do próprio ano) | R$ de 2024 por pessoa | desemb_real_pc do ano t−0, mesma UF (D-005) | 0 |
| `desemb_pc_l1` | Desembolso real por habitante defasado 1 ano(s) | R$ de 2024 por pessoa | desemb_real_pc do ano t−1, mesma UF (D-005); vazio nos 1 primeiros anos | 27 |
| `desemb_pc_l2` | Desembolso real por habitante defasado 2 ano(s) | R$ de 2024 por pessoa | desemb_real_pc do ano t−2, mesma UF (D-005); vazio nos 2 primeiros anos | 54 |
| `desemb_pc_l3` | Desembolso real por habitante defasado 3 ano(s) | R$ de 2024 por pessoa | desemb_real_pc do ano t−3, mesma UF (D-005); vazio nos 3 primeiros anos | 81 |
| `desemb_pc_l4` | Desembolso real por habitante defasado 4 ano(s) | R$ de 2024 por pessoa | desemb_real_pc do ano t−4, mesma UF (D-005); vazio nos 4 primeiros anos | 108 |
| `desemb_pib_l0` | Desembolso em % do PIB defasado 0 ano(s) | % do PIB | desemb_pct_pib do ano t−0, mesma UF (D-005) | 0 |
| `desemb_pib_l1` | Desembolso em % do PIB defasado 1 ano(s) | % do PIB | desemb_pct_pib do ano t−1, mesma UF (D-005) | 27 |
| `desemb_pib_l2` | Desembolso em % do PIB defasado 2 ano(s) | % do PIB | desemb_pct_pib do ano t−2, mesma UF (D-005) | 54 |
| `desemb_pib_l3` | Desembolso em % do PIB defasado 3 ano(s) | % do PIB | desemb_pct_pib do ano t−3, mesma UF (D-005) | 81 |
| `desemb_pib_l4` | Desembolso em % do PIB defasado 4 ano(s) | % do PIB | desemb_pct_pib do ano t−4, mesma UF (D-005) | 108 |
| `quebra_serie_rais` | 1 em 2022 e 2023 (quebra de série da RAIS declarada pelo MTE: eSocial) | 0/1 | D-013 | 0 |
| `dep_tjlp_1517` | **Dependência de TJLP**: % do valor contratado em 2015-2017 com custo financeiro TJLP | % (fixo por UF) | Bases de operações do BNDES; reembolsável, clientes não públicos (D-004 principal); UF `IE` fora | 0 |
| `dep_tjlp_1517_com_publico` | Dependência de TJLP incluindo estados e municípios como clientes | % (fixo por UF) | Idem, robustez da D-004 | 0 |
| `contratado_1517_nominal` | Valor contratado 2015-2017 (denominador da dependência de TJLP, escopo principal) | R$ correntes | Bases de operações do BNDES | 0 |

## Checagens feitas pelo script

- Chave única: sim (uma linha por UF-ano).
- Desembolso nominal anual = soma dos meses da base mensal: conferido (o script para se não bater).
- Desembolso elegível 2002–2023: R$ 1.766,0 bi nominais = R$ 3.287,9 bi em R$ de 2024.
- Fator do IPCA para R$ de 2024 (média anual): 2002 = 3,667; 2010 = 2,232; 2018 = 1,383; 2023 = 1,044; 2024 = 1,000.
- Vazios esperados: variações em log em 2002 (não há ano anterior no painel) e defasagens nos primeiros k anos de cada UF. Com as 4 defasagens, a amostra completa começa em 2006.
- Dependência de TJLP: valor reembolsável contratado em 2015–2017 = R$ 157,4 bi, dos quais R$ 17,7 bi (11,2%) com UF `IE`, fora de todas as UFs (D-011). Incluir as variantes TJ462/TJ453/TJ6/TJ3 mudaria a medida em 0,16 ponto percentual no agregado; ficamos com a TJLP estrita. Varia de 15,6% (AP) a 96,2% (PI). Em UFs com pouco crédito contratado (RR, AC, AL) a medida se apoia em poucos contratos.

## Premissas e limites (leia antes de usar)

1. **Dois PIBs "reais".** `pib_real` deflaciona pelo IPCA (D-007, medida principal): se os preços de um estado sobem mais que o IPCA (por exemplo, um estado agrícola num ano de commodities caras), ele cresce mais do que a produção física. `pib_volume` é a produção física medida pelo IBGE (robustez, D-015). Correlação entre `dlog_pib_real` e `dlog_pib_volume`: 0,61.
2. **População projetada** (revisão 2024 do IBGE, D-015): uma fonte só, coerente com o Censo 2022, sem buracos nem degrau (Brasil: 0,4% de 2021 para 2022). Nos anos entre Censos é estimativa, não contagem.
3. **Desembolso observado por UF** (D-011): é o local registrado pelo BNDES, não necessariamente o do projeto. A base mensal não tem `IE`.
4. **O crédito elegível inclui estados e municípios**: a base mensal não separa o setor público (limite da D-004).
5. **`desemb_pct_pib` usa valores nominais nos dois lados**, por isso não depende do deflator.
6. **Quebra de série da RAIS em 2022 e 2023** (D-013): use `quebra_serie_rais` no modelo e reestime até 2021 na robustez. O emprego público é o mais afetado (entrada dos órgãos públicos no eSocial em 2023).
7. **Dependência de TJLP** mede contratos (base de operações), não desembolsos: é uma régua diferente da do tratamento (D-011). Serve como intensidade da exposição à troca TJLP→TLP; é fixa por UF.

## Dependência de TJLP por UF (2015–2017, escopo principal)

| UF | % em TJLP | % em TJLP (com setor público) | Contratado 2015–17 (R$ bi nominais) |
|---|---|---|---|
| PI | 96,2 | 96,3 | 4,4 |
| RN | 93,8 | 94,0 | 3,7 |
| BA | 90,4 | 90,3 | 10,7 |
| AC | 87,7 | 87,7 | 0,1 |
| PB | 84,0 | 84,0 | 0,6 |
| MA | 81,1 | 81,5 | 2,0 |
| DF | 79,1 | 79,1 | 0,7 |
| MT | 77,0 | 77,0 | 5,5 |
| AM | 74,8 | 75,1 | 0,6 |
| MS | 73,1 | 73,1 | 7,2 |
| RJ | 70,0 | 65,5 | 12,2 |
| CE | 69,0 | 69,6 | 6,2 |
| MG | 64,1 | 64,4 | 11,4 |
| TO | 62,1 | 62,9 | 1,0 |
| ES | 61,8 | 62,4 | 1,1 |
| AL | 61,1 | 61,1 | 0,2 |
| RS | 58,6 | 61,1 | 8,4 |
| SE | 58,5 | 58,5 | 0,3 |
| SP | 58,1 | 63,8 | 26,0 |
| PE | 57,1 | 62,5 | 3,7 |
| PA | 56,2 | 56,2 | 2,3 |
| GO | 53,8 | 54,8 | 2,4 |
| RR | 52,7 | 52,7 | 0,0 |
| SC | 52,7 | 53,0 | 8,4 |
| RO | 50,8 | 50,8 | 0,3 |
| PR | 43,6 | 44,2 | 10,8 |
| AP | 15,6 | 15,6 | 0,3 |
