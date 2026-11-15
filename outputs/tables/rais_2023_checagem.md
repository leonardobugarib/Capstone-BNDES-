# RAIS 2023: checagem do salto (pré-requisito da T-05)

> Gerado por `src/check_rais_2023.py` em 2026-11-15. **DESCRITIVO.** Nenhum dado foi alterado. Fontes: arquivos de estabelecimentos do FTP do MTE (S-002); planilha oficial `mte_rais_tabelas_2022x2023_2026-11-15.xlsx` (MTE, divulgação de dez/2024); Nota Técnica da RAIS 2023 (MTE, 11/12/2024); Sumário Executivo da RAIS 2021 (MTE).

## Conclusão em uma frase

**2023 pode entrar no painel, mas com ajuste:** o arquivo que está no painel (versão de mai/2026, layout novo) tem 610.229 vínculos a mais que o total oficial (54.706.385); a versão "Legado" do mesmo ano, publicada pelo MTE em dez/2025, bate com o oficial até o último dígito (54.706.385). O salto de estabelecimentos é de empresas **sem nenhum empregado** (RAIS negativa) e não muda a soma de vínculos; o salto do setor público é real, mas é **quebra de série** causada pela entrada dos órgãos públicos no eSocial (confirmada pelo MTE). Proposta: D-013 (ver `DECISIONS.md`).

## 1. Total de vínculos ativos em 31/12: nosso agregado × número oficial do MTE

O que comparamos: a soma da coluna `Qtd Vínculos Ativos` de todos os estabelecimentos do arquivo público, contra o estoque divulgado pelo MTE. Se os dois batem, o arquivo está completo e foi lido certo.

| Ano / arquivo | Nosso agregado | Oficial MTE | Diferença | Dif. % | Fonte do oficial |
|---|---|---|---|---|---|
| 2021 | 48.728.871 | 48.728.871 | 0 | +0,0% | Sumário Executivo RAIS 2021 |
| 2022 | 52.790.864 | 52.790.864 | 0 | +0,0% | Tabela 1 da planilha 2022x2023 (dez/2024) |
| 2023 (arquivo no painel, mai/2026) | 55.316.614 | 54.706.385 | +610.229 | +1,1% | Tabela 1 da planilha 2022x2023 (dez/2024) |
| 2023 (arquivo Legado, dez/2025) | 54.706.385 | 54.706.385 | 0 | +0,0% | idem |

Leitura: 2021 e 2022 batem exatamente. Em 2023 a diferença vem da **versão do arquivo**, não do nosso código: o MTE trocou a ferramenta que gera os microdados e republicou 2023 em mai/2026 com outro layout (comunicado no FTP, salvo em `data/raw/rais/mte_comunicado_microdados_2026-11-15.htm`). A versão anterior ficou na pasta `Legado`.

## 2. Estabelecimentos: o salto é de empresas sem empregados

RAIS negativa = declaração de quem não teve empregado no ano. Cada uma conta como um estabelecimento com zero vínculos. Com o eSocial, muito mais empresas sem empregados passaram a aparecer no arquivo (o cadastro é automático).

| Arquivo | Estabelecimentos (total) | com RAIS negativa (0 vínculos) | declarantes com vínculo | dos quais ainda com 0 vínculos em 31/12 |
|---|---|---|---|---|
| 2022 | 8.453.190 | 4.004.271 | 4.448.919 | 518.590 |
| 2023 (painel) | 11.768.420 | 7.198.408 | 4.570.012 | 660.723 |
| 2023 (Legado) | 11.427.555 | 6.865.999 | 4.561.556 | 524.591 |
| 2022 oficial (Tabela 1 MTE) | 8.453.190 | 4.004.271 | 4.448.919 | n/d |
| 2023 oficial (Tabela 1 MTE) | 11.427.555 | 6.865.999 | 4.561.556 | n/d |

Leitura: os 3,3 milhões de estabelecimentos a mais em 2023 são quase todos RAIS negativa. O MTE mostra o mesmo (Tabela 1: 4,0 para 6,9 milhões de negativas). Para o painel, a variável correta é **estabelecimentos com vínculo** (4,45 para 4,56 milhões, +2,5%), não o total de linhas do arquivo. Em 2023 surge também o código 2 da marca de RAIS negativa (estabelecimento sem vínculo ligado a uma empresa com RAIS positiva), inexistente em 2022.

## 3. 2023 × 2022 por UF

Colunas: nosso total por UF nos dois anos, a variação, o oficial do MTE em 2023 (Tabela 2) e quanto o nosso arquivo de 2023 difere do oficial. Também separamos a variação do setor público (natureza 1xxx) e do resto.

| UF | 2022 | 2023 | Variação | Var. % | Oficial 2023 | Nosso − oficial 2023 | Var. setor público | Var. demais |
|---|---|---|---|---|---|---|---|---|
| RO (11) | 393.110 | 389.151 | -3.959 | -1,0% | 362.367 | +26.784 | -9.430 | +5.471 |
| AC (12) | 155.561 | 172.265 | +16.704 | +10,7% | 173.314 | -1.049 | +13.681 | +3.023 |
| AM (13) | 713.243 | 776.964 | +63.721 | +8,9% | 770.780 | +6.184 | +48.975 | +14.746 |
| RR (14) | 103.173 | 143.519 | +40.346 | +39,1% | 125.882 | +17.637 | +36.772 | +3.574 |
| PA (15) | 1.278.058 | 1.396.509 | +118.451 | +9,3% | 1.375.238 | +21.271 | +78.057 | +40.394 |
| AP (16) | 139.847 | 154.513 | +14.666 | +10,5% | 158.396 | -3.883 | +10.932 | +3.734 |
| TO (17) | 335.445 | 375.427 | +39.982 | +11,9% | 392.811 | -17.384 | +30.605 | +9.377 |
| MA (21) | 913.996 | 948.843 | +34.847 | +3,8% | 929.882 | +18.961 | +20.050 | +14.797 |
| PI (22) | 487.123 | 561.359 | +74.236 | +15,2% | 559.039 | +2.320 | +56.917 | +17.319 |
| CE (23) | 1.651.737 | 1.740.163 | +88.426 | +5,4% | 1.739.427 | +736 | +50.769 | +37.657 |
| RN (24) | 658.943 | 684.442 | +25.499 | +3,9% | 691.655 | -7.213 | +12.119 | +13.380 |
| PB (25) | 728.139 | 788.395 | +60.256 | +8,3% | 714.135 | +74.260 | +40.983 | +19.273 |
| PE (26) | 1.784.058 | 1.885.928 | +101.870 | +5,7% | 1.905.908 | -19.980 | +70.571 | +31.299 |
| AL (27) | 578.837 | 622.826 | +43.989 | +7,6% | 621.725 | +1.101 | +32.704 | +11.285 |
| SE (28) | 417.135 | 455.840 | +38.705 | +9,3% | 452.104 | +3.736 | +27.476 | +11.229 |
| BA (29) | 2.557.040 | 2.700.576 | +143.536 | +5,6% | 2.712.334 | -11.758 | +105.830 | +37.706 |
| MG (31) | 5.523.279 | 5.760.725 | +237.446 | +4,3% | 5.633.160 | +127.565 | +143.875 | +93.571 |
| ES (32) | 1.024.260 | 1.073.672 | +49.412 | +4,8% | 1.085.430 | -11.758 | +19.648 | +29.764 |
| RJ (33) | 4.329.999 | 4.546.747 | +216.748 | +5,0% | 4.339.847 | +206.900 | +121.249 | +95.499 |
| SP (35) | 14.891.791 | 15.301.896 | +410.105 | +2,8% | 15.318.750 | -16.854 | +189.957 | +220.148 |
| PR (41) | 3.461.341 | 3.578.069 | +116.728 | +3,4% | 3.621.254 | -43.185 | +56.639 | +60.089 |
| SC (42) | 2.665.743 | 2.730.345 | +64.602 | +2,4% | 2.750.663 | -20.318 | +24.402 | +40.200 |
| RS (43) | 3.146.981 | 3.198.144 | +51.163 | +1,6% | 3.220.568 | -22.424 | +34.431 | +16.732 |
| MS (50) | 778.494 | 817.696 | +39.202 | +5,0% | 829.312 | -11.616 | +14.980 | +24.222 |
| MT (51) | 1.043.225 | 1.129.867 | +86.642 | +8,3% | 1.162.983 | -33.116 | +62.611 | +24.031 |
| GO (52) | 1.778.328 | 1.855.073 | +76.745 | +4,3% | 1.856.886 | -1.813 | +50.184 | +26.561 |
| DF (53) | 1.250.053 | 1.526.949 | +276.896 | +22,2% | 1.201.764 | +325.185 | +258.354 | +18.542 |
| **Brasil** | 52.788.939 | 55.315.903 | +2.526.964 | +4,8% | 54.705.614 | +610.289 | +1.603.341 | +923.623 |

Leitura: a diferença de 610.229 vínculos para o oficial concentra-se em DF (53) (+325.185), RJ (33) (+206.900), MG (31) (+127.565), PB (25) (+74.260); várias UFs ficam **abaixo** do oficial (RS (43) (-22.424), MT (51) (-33.116), PR (41) (-43.185)). O padrão sugere um reprocessamento que incorporou declarações atrasadas de órgãos públicos (DF = governo federal; RJ e MG = governos estaduais); isso é hipótese, o MTE não explicou. Não é erro de leitura: a versão Legado, lida pelo mesmo código, bate com o oficial. Vínculos sem UF válida em 2023: 711.

## 4. 2023 × 2022 por grupo de natureza jurídica

`CLT` e `estatutários` são as duas colunas de contagem que o próprio arquivo traz. Estatutário = servidor público concursado, com regime próprio; CLT = contrato pela lei trabalhista comum.

| Grupo | Vínculos 2022 | Vínculos 2023 | Variação | CLT 2022 | CLT 2023 | Estatut. 2022 | Estatut. 2023 | Estab. 2022 | Estab. 2023 | Estab. 0 vínc. 2022 | Estab. 0 vínc. 2023 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 Administração pública | 9.833.056 | 11.436.397 | +1.603.341 | 1.216.879 | 2.903.531 | 8.616.177 | 8.532.866 | 30.549 | 28.761 | 11.441 | 5.953 |
| 2 Entidades empresariais | 37.667.068 | 38.424.675 | +757.607 | 37.660.024 | 38.415.015 | 7.044 | 9.660 | 6.050.126 | 8.768.977 | 2.783.987 | 5.522.979 |
| 3 Sem fins lucrativos | 3.551.726 | 3.689.819 | +138.093 | 3.551.487 | 3.689.555 | 239 | 264 | 535.987 | 667.858 | 298.709 | 431.271 |
| 4 Pessoas físicas | 426.358 | 404.510 | -21.848 | 426.355 | 404.507 | 3 | 3 | 132.591 | 124.590 | 20.252 | 22.205 |
| 5 Organizações internacionais | 2.741 | 4.418 | +1.677 | 2.741 | 4.418 | 0 | 0 | 259 | 297 | 26 | 15 |
| 9 Não classificado | 1.309.915 | 1.356.795 | +46.880 | 1.309.715 | 1.356.516 | 200 | 279 | 1.703.678 | 2.177.937 | 1.408.446 | 1.876.708 |

Oficial MTE para o **setor público** (Tabela 2, soma de federal + estadual + municipal + outros): 9.833.056 em 2022 e 10.233.587 em 2023 (+400.531, quase todo municipal: +611.340). Nosso grupo 1: 9.833.056 em 2022 (**bate**) e 11.436.397 em 2023 (**+1.202.810** acima do oficial).

O que o MTE explica na Nota Técnica da RAIS 2023: os órgãos públicos (Grupo 4 do eSocial) passaram a declarar pelo eSocial a partir do ano-base 2023; a cobertura aumentou e a forma de classificar o tipo de vínculo mudou (cerca de 800 mil servidores saíram de "estatutário" para "contrato por lei municipal/estadual"). O MTE declara **quebra de série em 2022 e em 2023** e não recomenda comparar com anos anteriores. No nosso arquivo isso aparece como +1.686.652 vínculos "CLT" dentro da administração pública.

### Códigos de natureza jurídica (4 dígitos) com maior variação de vínculos

| Código | Descrição | Vínculos 2022 | Vínculos 2023 | Estab. 2022 | Estab. 2023 | Var. vínculos | Var. estab. | Vínculos 2023 Legado |
|---|---|---|---|---|---|---|---|---|
| 1244 | Município | 800.300 | 5.507.090 | 1.196 | 5.765 | +4.706.790 | +4.569 | 5.289.472 |
| 1031 | Órgão Público do Poder Executivo Municipal | 4.630.177 | 362.368 | 8.892 | 4.290 | -4.267.809 | -4.602 | 335.052 |
| 2062 | Sociedade Empresária Limitada | 26.769.232 | 27.744.612 | 4.068.425 | 6.048.378 | +975.380 | +1.979.953 | 27.991.407 |
| 1333 |  | 136.851 | 515.829 | 3.916 | 3.800 | +378.978 | -116 | 491.478 |
| 2135 | Empresário (Individual) | 2.637.367 | 2.269.909 | 1.545.125 | 2.186.250 | -367.458 | +641.125 | 2.499.888 |
| 1023 | Órgão Público do Poder Executivo Estadual ou do DF | 2.346.868 | 2.630.150 | 3.830 | 1.686 | +283.282 | -2.144 | 2.089.995 |
| 1015 | Órgão Público do Poder Executivo Federal | 364.940 | 580.908 | 1.302 | 1.005 | +215.968 | -297 | 254.700 |
| 2054 | Sociedade Anônima Fechada | 4.480.480 | 4.641.557 | 92.815 | 105.640 | +161.077 | +12.825 | 4.659.959 |
| 1236 | Estado ou Distrito Federal | 352 | 102.362 | 32 | 104 | +102.010 | +72 | 143.822 |
| 3999 | Associação Privada | 2.241.168 | 2.318.500 | 266.547 | 345.037 | +77.332 | +78.490 | 2.329.015 |
| 1139 | Fundação Pública de Direito Público Federal | 136.979 | 85.155 | 107 | 92 | -51.824 | -15 | 86.991 |
| 2046 | Sociedade Anônima Aberta | 1.733.780 | 1.785.586 | 33.071 | 34.849 | +51.806 | +1.778 | 1.780.856 |

Códigos que existem só em 2022: 3310, 4049, 9990. Só em 2023: nenhum.

Leitura: o maior movimento é uma **recodificação dentro do setor público**: as prefeituras saem de 1031 (órgão do executivo municipal) e entram em 1244 (município). Isso já está na versão Legado, ou seja, é como o eSocial identifica o empregador, não efeito da ferramenta nova. Como agregamos por grupo (1º dígito), essa troca não afeta o painel. O crescimento de estabelecimentos concentra-se em 2062 (limitadas) e 2135 (empresário individual): são as RAIS negativas da seção 2.

## 5. As duas versões do arquivo de 2023 (Legado × novo)

| Grupo | Vínculos Legado | Vínculos novo | Diferença | Estab. Legado | Estab. novo |
|---|---|---|---|---|---|
| 1 Administração pública | 10.233.587 | 11.436.397 | +1.202.810 | 27.969 | 28.761 |
| 2 Entidades empresariais | 38.985.893 | 38.424.675 | -561.218 | 8.506.199 | 8.768.977 |
| 3 Sem fins lucrativos | 3.703.881 | 3.689.819 | -14.062 | 637.014 | 667.858 |
| 4 Pessoas físicas | 407.085 | 404.510 | -2.575 | 124.965 | 124.590 |
| 5 Organizações internacionais | 4.430 | 4.418 | -12 | 295 | 297 |
| 9 Não classificado | 1.371.509 | 1.356.795 | -14.714 | 2.131.113 | 2.177.937 |
| **Total** | 54.706.385 | 55.316.614 | +610.229 | 11.427.555 | 11.768.420 |

Códigos com maior diferença entre as versões:

| Código | Descrição | Legado | Novo | Diferença |
|---|---|---|---|---|
| 1023 | Órgão Público do Poder Executivo Estadual ou do DF | 2.089.995 | 2.630.150 | +540.155 |
| 1015 | Órgão Público do Poder Executivo Federal | 254.700 | 580.908 | +326.208 |
| 2062 | Sociedade Empresária Limitada | 27.991.407 | 27.744.612 | -246.795 |
| 2135 | Empresário (Individual) | 2.499.888 | 2.269.909 | -229.979 |
| 1244 | Município | 5.289.472 | 5.507.090 | +217.618 |
| 2305 | EIRELI (natureza empresária) | 48.491 | 2.540 | -45.951 |
| 1112 | Autarquia Estadual ou do DF | 175.200 | 220.229 | +45.029 |
| 1236 | Estado ou Distrito Federal | 143.822 | 102.362 | -41.460 |

Leitura: a versão nova acrescenta vínculos em órgãos do executivo estadual (1023) e federal (1015) e retira vínculos de empresas privadas (2062, 2135). O MTE não publicou tabelas atualizadas para essa versão; a planilha oficial continua sendo a de dez/2024, que bate com o Legado.

## 6. O layout do arquivo de 2023 mudou

| Item | 2022 (e 2023 Legado) | 2023 (arquivo no painel) | Efeito no nosso código |
|---|---|---|---|
| Extensão / separador | `.txt`, `;` | `.comt`, `,` com cabeçalho entre aspas | `download_rais.py` detecta o separador; ok |
| Nomes das colunas | `Natureza Jurídica`, `UF`, `Tipo Estab`... | mesmos nomes + sufixo ` - Código` | busca por nome tolerante; ok |
| Colunas | 24 (a coluna `Tipo Estab` aparece duas vezes: código e texto) | 23 (só o código) | nenhum |
| `CNAE 2.0 Classe` | 5 dígitos (classe) | **7 dígitos: contém a subclasse**, igual à coluna `CNAE 2.0 Subclasse` | a divisão (2 primeiros dígitos) continua certa; a classe de 5 dígitos **não** pode ser lida desta coluna |
| `Tipo Estab` | `01` CNPJ, `05` CAEPF, `06` CNO | `1`, `5`, `6` | não usado |
| `Tamanho Estabelecimento` | `01`..`10` | `1`..`10` | não usado |
| `Ind Rais Negativa` | `0`, `1` | `0`, `1`, **`2`** (novo) | não usado na soma; relevante para contar estabelecimentos |
| `Ind Atividade Ano` | `0`, `1`, `9` (quase tudo `9`) | `0`, `1` | não usado |
| Códigos de natureza jurídica | inclui 3310, 4049, 9990 | esses três desaparecem (9990 vira 9999) | só muda dentro dos grupos 3, 4 e 9 |

Colunas encontradas, na ordem do arquivo:

- **2022** (`RAIS_ESTAB_PUB.txt.txt`, separador `;`, 8.453.190 linhas): Bairros SP | Bairros Fortaleza | Bairros RJ | CNAE 2.0 Classe | CNAE 95 Classe | Distritos SP | Qtd Vínculos CLT | Qtd Vínculos Ativos | Qtd Vínculos Estatutários | Ind Atividade Ano | Ind CEI Vinculado | Ind Estab Participa PAT | Ind Rais Negativa | Ind Simples | Município | Natureza Jurídica | Regiões Adm DF | CNAE 2.0 Subclasse | Tamanho Estabelecimento | Tipo Estab | Tipo Estab | UF | IBGE Subsetor | CEP Estab
- **2023** (`RAIS_ESTAB_PUB.COMT`, separador `,`, 11.768.420 linhas): Bairros SP - Código | Bairros Fortaleza - Código | Bairros RJ - Código | CNAE 2.0 Classe - Código | CNAE 95 Classe - Código | Distritos SP - Código | Qtd Vínculos CLT | Qtd Vínculos Ativos | Qtd Vínculos Estatutários | Ind Atividade Ano - Código | Ind CEI Vinculado - Código | Ind Estab Participante PAT - Código | Ind RAIS Negativa - Código | Ind Estab Participante SIMPLES - Código | Município - Código | Natureza Jurídica - Código | Região Adm DF - Código | CNAE 2.0 Subclasse - Codigo | Tamanho Estabelecimento - Código | Tipo Estabelecimento - Código | UF - Código | IBGE Subsetor - Código | CEP Estab
- **2023_legado** (`RAIS_ESTAB_PUB.txt`, separador `;`, 11.427.555 linhas): Bairros SP | Bairros Fortaleza | Bairros RJ | CNAE 2.0 Classe | CNAE 95 Classe | Distritos SP | Qtd Vínculos CLT | Qtd Vínculos Ativos | Qtd Vínculos Estatutários | Ind Atividade Ano | Ind CEI Vinculado | Ind Estab Participa PAT | Ind Rais Negativa | Ind Simples | Município | Natureza Jurídica | Regiões Adm DF | CNAE 2.0 Subclasse | Tamanho Estabelecimento | Tipo Estab | Tipo Estab | UF | IBGE Subsetor | CEP Estab

Versões no FTP do MTE (`ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`, listagem de 2026-11-15):

| Caminho | Data no FTP | Bytes | O que é |
|---|---|---|---|
| `2023/RAIS_ESTAB_PUB.7z` | 2026-05-18 | 127.348.274 | layout novo (.comt); é o arquivo que está no painel |
| `2023/Legado/RAIS_ESTAB_PUB.7z` | 2025-12-30 | 120.943.063 | layout antigo (.txt); versão da divulgação oficial |
| `2023 Parcial/RAIS_ESTAB_PUB.7z` | 2025-08-12 | 119.171.897 | divulgação parcial (set/2024, só setor privado) |
| `2022/RAIS_ESTAB_PUB.7z` | 2025-08-12 | 91.369.253 | layout antigo (.txt) |
| `2024/RAIS_ESTAB_PUB.7z` | 2026-05-18 | 140.661.991 | layout novo (.comt); ainda não baixado (D-003: emprego até 2024) |

A pasta `Layouts/estabelecimento` do FTP só tem leiautes até 2018-2019; para 2023 não há dicionário publicado no FTP (o comunicado do MTE promete uma tabela "de-para" dos nomes de variáveis).

## 7. O que fazer com 2023 (proposta para o Leonardo decidir: D-013)

1. **Trocar o arquivo de 2023 pela versão Legado** no pipeline (`download_rais.py` passa a baixar `2023/Legado/`). Motivo: é a única versão que bate com a publicação oficial; a versão nova não tem tabela oficial para conferir.
2. **Tratar 2022 e 2023 como quebra de série**, como o próprio MTE declara: no painel, usar uma variável indicadora (dummy) para esses anos e, na robustez, reestimar só até 2021. Para o setor público, 2023 é incomparável com 2022.
3. **Medir estabelecimentos como "com vínculo"** (excluindo RAIS negativa), em todos os anos.
4. **Não ler a classe CNAE (5 dígitos) da coluna `CNAE 2.0 Classe` em 2023**; a divisão (2 dígitos) está correta.
5. O FTP já tem 2024 (versão nova, mai/2026). Vale a mesma ressalva da versão nova de 2023 até o MTE publicar as tabelas oficiais.

## Premissas e limites desta checagem

- "Setor público" = natureza jurídica começando com 1. Bate com a definição do MTE em 2022 (diferença zero), o que valida a premissa.
- O oficial de 2021 vem do Sumário Executivo (sem tabela por UF); por isso a comparação por UF só cobre 2022 e 2023.
- Não lemos os arquivos de vínculos (só os de estabelecimentos); a troca estatutário → "contrato por lei" descrita pelo MTE não é observável aqui, só o seu reflexo nas colunas CLT/estatutários.
- Nenhum arquivo da RAIS em `data/raw/` ou `data/processed/` foi modificado. O arquivo Legado e as tabelas oficiais do MTE foram salvos como novos arquivos brutos, com a data de download no nome.
