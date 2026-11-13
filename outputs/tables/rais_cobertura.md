# RAIS: cobertura do estoque de vínculos ativos em 31/12 (T-18)

> Gerado por `src/download_rais.py` em 2026-11-13. **DESCRITIVO.** Fonte: S-002, FTP do MTE, arquivos de estabelecimentos.

Vínculo ativo = um emprego formal existente em 31 de dezembro. Somamos os vínculos de todos os estabelecimentos por UF, divisão da CNAE (2 dígitos) e natureza jurídica (pública = código começa com 1).

| Ano | Estabelecimentos | Vínculos ativos | dos quais setor público | UFs | Versão da CNAE |
|---|---|---|---|---|---|
| 2002 | 5.898.612 | 28.683.913 | 6.998.140 | 27 | 1.0 |
| 2003 | 6.112.758 | 29.544.927 | 7.221.733 | 27 | 1.0 |
| 2004 | 6.345.645 | 31.407.576 | 7.340.713 | 27 | 1.0 |
| 2005 | 6.568.252 | 33.238.617 | 7.819.789 | 27 | 1.0 |
| 2006 | 6.717.110 | 35.155.249 | 8.201.052 | 27 | 2.0 |
| 2007 | 6.887.958 | 37.607.430 | 8.675.212 | 27 | 2.0 |
| 2008 | 7.143.401 | 39.441.566 | 8.737.871 | 27 | 2.0 |
| 2009 | 7.433.242 | 41.207.546 | 9.223.685 | 27 | 2.0 |
| 2010 | 7.617.197 | 44.068.355 | 9.404.463 | 27 | 2.0 |
| 2011 | 7.885.436 | 46.310.631 | 9.627.926 | 27 | 2.0 |
| 2012 | 7.900.553 | 47.458.712 | 9.466.999 | 27 | 2.0 |
| 2013 | 8.166.010 | 48.948.433 | 9.798.181 | 27 | 2.0 |
| 2014 | 8.240.846 | 49.571.510 | 9.951.872 | 27 | 2.0 |
| 2015 | 8.314.306 | 48.060.807 | 9.808.884 | 27 | 2.0 |
| 2016 | 8.205.975 | 46.060.198 | 9.438.214 | 27 | 2.0 |
| 2017 | 8.186.588 | 46.281.590 | 9.828.346 | 27 | 2.0 |
| 2018 | 8.082.088 | 46.631.115 | 9.722.077 | 27 | 2.0 |
| 2019 | 7.974.757 | 46.716.492 | 9.475.862 | 27 | 2.0 |
| 2020 | 8.196.730 | 46.236.176 | 9.254.828 | 27 | 2.0 |
| 2021 | 8.472.949 | 48.728.871 | 9.563.788 | 27 | 2.0 |
| 2022 | 8.453.190 | 52.790.864 | 9.833.056 | 27 | 2.0 |
| 2023 | 11.768.420 | 55.316.614 | 11.436.397 | 27 | 2.0 |

## Colunas encontradas em cada ano

| Ano | Separador | Vínculos | CNAE | Município | Natureza | Linhas sem UF (vínculos) |
|---|---|---|---|---|---|---|

## Armadilhas conhecidas

- **Quebra da CNAE em 2006:** até 2005 a RAIS usa a CNAE 1.0 (95); de 2006 em diante, a CNAE 2.0. As divisões de 2 dígitos **não** são comparáveis entre as duas versões sem uma tabela de conversão (tarefa da T-05).
- O total nacional deve ser conferido contra o número oficial do MTE de cada ano antes de ir para o relatório.
- **2023 tem um salto** de estabelecimentos (8,5 para 11,8 milhões) e de vínculos no setor público (9,8 para 11,4 milhões) que não aparece nos anos anteriores. Pode ser mudança no arquivo público (inclusão de MEI/CEI ou recodificação da natureza jurídica). **Conferir contra o total oficial do MTE antes de usar 2023.**
- Estabelecimentos com RAIS negativa (sem empregados) entram com zero vínculos; não distorcem a soma.
