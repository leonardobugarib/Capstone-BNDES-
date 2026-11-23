# RAIS: cobertura do estoque de vínculos ativos em 31/12 (T-18; 2023 refeito na T-05)

> Gerado por `src/download_rais.py` em 2026-11-22. **DESCRITIVO.** Fonte: S-002, FTP do MTE, arquivos de estabelecimentos. 2023 usa o arquivo **Legado** (D-013, aprovada em 22/11).

Vínculo ativo = um emprego formal existente em 31 de dezembro. Somamos os vínculos de todos os estabelecimentos por UF, divisão da CNAE (2 dígitos) e natureza jurídica (pública = código começa com 1). "Com vínculo" = estabelecimento que **não** entregou RAIS negativa, ou seja, teve algum empregado no ano (D-013).

| Ano | Estabelecimentos (todos) | com vínculo | Vínculos ativos | dos quais setor público | UFs | CNAE | Arquivo bruto |
|---|---|---|---|---|---|---|---|
| 2002 | 5.898.612 | 2.447.865 | 28.683.913 | 6.998.140 | 27 | 1.0 | `RAIS_ESTAB_2002.zip` |
| 2003 | 6.112.758 | 2.527.285 | 29.544.927 | 7.221.733 | 27 | 1.0 | `RAIS_ESTAB_2003.zip` |
| 2004 | 6.345.645 | 2.626.176 | 31.407.576 | 7.340.713 | 27 | 1.0 | `RAIS_ESTAB_2004.zip` |
| 2005 | 6.568.252 | 2.724.172 | 33.238.617 | 7.819.789 | 27 | 1.0 | `RAIS_ESTAB_2005.zip` |
| 2006 | 6.717.110 | 2.833.567 | 35.155.249 | 8.201.052 | 27 | 2.0 | `RAIS_ESTAB_2006.zip` |
| 2007 | 6.887.958 | 2.935.448 | 37.607.430 | 8.675.212 | 27 | 2.0 | `RAIS_ESTAB_2007.7z` |
| 2008 | 7.143.401 | 3.085.470 | 39.441.566 | 8.737.871 | 27 | 2.0 | `RAIS_ESTAB_2008.7z` |
| 2009 | 7.433.242 | 3.223.514 | 41.207.546 | 9.223.685 | 27 | 2.0 | `RAIS_ESTAB_2009.7z` |
| 2010 | 7.617.197 | 3.403.448 | 44.068.355 | 9.404.463 | 27 | 2.0 | `RAIS_ESTAB_2010.7z` |
| 2011 | 7.885.436 | 3.590.616 | 46.310.631 | 9.627.926 | 27 | 2.0 | `RAIS_ESTAB_2011.7z` |
| 2012 | 7.900.553 | 3.695.735 | 47.458.712 | 9.466.999 | 27 | 2.0 | `RAIS_ESTAB_2012.7z` |
| 2013 | 8.166.010 | 3.836.771 | 48.948.433 | 9.798.181 | 27 | 2.0 | `RAIS_ESTAB_2013.7z` |
| 2014 | 8.240.846 | 3.949.979 | 49.571.510 | 9.951.872 | 27 | 2.0 | `RAIS_ESTAB_2014.7z` |
| 2015 | 8.314.306 | 3.971.108 | 48.060.807 | 9.808.884 | 27 | 2.0 | `RAIS_ESTAB_2015.7z` |
| 2016 | 8.205.975 | 3.921.448 | 46.060.198 | 9.438.214 | 27 | 2.0 | `RAIS_ESTAB_2016.7z` |
| 2017 | 8.186.588 | 3.887.449 | 46.281.590 | 9.828.346 | 27 | 2.0 | `RAIS_ESTAB_2017.7z` |
| 2018 | 8.082.088 | 3.866.258 | 46.631.115 | 9.722.077 | 27 | 2.0 | `RAIS_ESTAB_2018.7z` |
| 2019 | 7.974.757 | 3.833.287 | 46.716.492 | 9.475.862 | 27 | 2.0 | `RAIS_ESTAB_2019.7z` |
| 2020 | 8.196.730 | 3.780.031 | 46.236.176 | 9.254.828 | 27 | 2.0 | `RAIS_ESTAB_2020.7z` |
| 2021 | 8.472.949 | 3.884.193 | 48.728.871 | 9.563.788 | 27 | 2.0 | `RAIS_ESTAB_2021.7z` |
| 2022 | 8.453.190 | 4.448.919 | 52.790.864 | 9.833.056 | 27 | 2.0 | `RAIS_ESTAB_2022.7z` |
| 2023 | 11.427.555 | 4.561.556 | 54.706.385 | 10.233.587 | 27 | 2.0 | `RAIS_ESTAB_2023_legado_2026-11-15.7z` |

## Conferência com os números oficiais do MTE

Fonte oficial: Sumário Executivo RAIS 2021 e `data/raw/mte_rais_tabelas_2022x2023_2026-11-15.xlsx` (Tabela 1 e Tabela 2).

| Ano | Item | Nosso agregado | Oficial MTE | Diferença |
|---|---|---|---|---|
| 2021 | vínculos ativos | 48.728.871 | 48.728.871 | 0 |
| 2022 | vínculos ativos | 52.790.864 | 52.790.864 | 0 |
| 2023 | vínculos ativos | 54.706.385 | 54.706.385 | 0 |
| 2022 | estabelecimentos (todos) | 8.453.190 | 8.453.190 | 0 |
| 2022 | estabelecimentos com vínculo | 4.448.919 | 4.448.919 | 0 |
| 2023 | estabelecimentos (todos) | 11.427.555 | 11.427.555 | 0 |
| 2023 | estabelecimentos com vínculo | 4.561.556 | 4.561.556 | 0 |
| 2022 | vínculos por UF (27 UFs) | — | — | todas iguais |
| 2023 | vínculos por UF (27 UFs) | — | — | todas iguais |

## Colunas encontradas em cada ano

| Ano | Separador | Vínculos | CNAE | Município | Natureza | RAIS negativa | Linhas sem UF (vínculos) |
|---|---|---|---|---|---|---|---|
| 2002 | `;` | Qtd Vínculos Ativos | CNAE 95 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2003 | `;` | Qtd Vínculos Ativos | CNAE 95 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2004 | `;` | Qtd Vínculos Ativos | CNAE 95 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2005 | `;` | Qtd Vínculos Ativos | CNAE 95 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2006 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2007 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2008 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2009 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2010 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2011 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2012 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2013 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2014 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2015 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2016 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2017 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2018 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2019 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2020 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 0 |
| 2021 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 14 |
| 2022 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 1.925 |
| 2023 | `;` | Qtd Vínculos Ativos | CNAE 2.0 Classe | Município | Natureza Jurídica | Ind Rais Negativa | 771 |

## Armadilhas conhecidas

- **Quebra da CNAE em 2006:** até 2005 a RAIS usa a CNAE 1.0 (95); de 2006 em diante, a CNAE 2.0. A conversão para CNAE 2.0 é feita em `src/merge_bases.py` (T-05) com pesos de emprego do arquivo de 2006, que traz as duas classificações em cada estabelecimento.
- **Quebra de série em 2022 e 2023** (Nota Técnica RAIS 2023; D-013): entrada de empresas e órgãos públicos no eSocial. O painel marca esses anos com uma variável indicadora.
- **2023 tem duas versões no FTP.** Usamos a `Legado` (dez/2025), que bate com o oficial. A republicação de mai/2026 (`RAIS_ESTAB_2023.7z`, +611 mil vínculos) fica em `data/raw/rais/`, sem uso. Detalhes: `outputs/tables/rais_2023_checagem.md`.
- O salto de estabelecimentos em 2023 é de RAIS negativa (empresas sem empregado). Por isso a coluna **com vínculo** é a que deve ser usada.
