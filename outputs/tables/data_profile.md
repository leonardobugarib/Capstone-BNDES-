# Perfil dos dados brutos (T-04)

> Gerado por `src/profile_data.py`. Não edite à mão; rode o script de novo.

**Rótulo:** DESCRITIVO. Aqui só contamos e conferimos; nenhum número mede efeito.

## BNDES: operações não automáticas (diretas e indiretas)

Arquivo: `bndes_operacoes_nao_automaticas_2026-11-07.csv` · **23.896 linhas** (cada linha é um subcrédito: a parte de um contrato com condições próprias).

### Colunas

| Coluna | Tipo | Faltantes | Valores |
|---|---|---|---|
| `cliente` | texto | 0,0% | (omitido: dado identificável) |
| `cnpj` | texto | 0,0% | (omitido: dado identificável) |
| `descricao_do_projeto` | texto | 0,0% | (omitido: dado identificável) |
| `uf` | texto | 0,0% | 28 distintos; ex.: SP (5.661); IE (2.603); RJ (2.286); MG (1.874); RS (1.706) |
| `municipio` | texto | 0,0% | mais de 300 valores distintos |
| `municipio_codigo` | número | 0,0% | mín 0,00 · máx 9.999.999,00 |
| `numero_do_contrato` | número | 0,0% | (omitido: dado identificável) |
| `data_da_contratacao` | texto | 0,0% | mais de 300 valores distintos |
| `valor_contratado_reais` | número | 0,0% | mín 0,55 · máx 9.889.997.969,99 |
| `valor_desembolsado_reais` | número | 0,0% | mín 0,00 · máx 9.889.997.969,99 |
| `fonte_de_recurso_desembolsos` | texto | 3,5% | 103 distintos; ex.: RECURSOS LIVRES - FAT CONSTITUCIONAL (5.418); RECURSOS LIVRES - FAT CONSTITUCIONAL / RECURSOS LIVRES - PRÓPRIOS / RECURSOS LIVRES - TESOURO (2.621); RECURSOS LIVRES - FAT CONSTITUCIONAL / RECURSOS LIVRES - PRÓPRIOS (2.172); RECURSOS LIVRES - FAT CONSTITUCIONAL / RECURSOS LIVRES - TESOURO (1.891); RECURSOS LIVRES - PRÓPRIOS (1.723) |
| `custo_financeiro` | texto | 0,0% | 30 distintos; ex.: TJLP (10.089); US$ / CESTA (3.157); TLP (2.568); TAXA FIXA (2.561); SEM CUSTO (1.628) |
| `juros` | número | 0,0% | mín 0,00 · máx 16,53 |
| `prazo_carencia_meses` | número | 0,0% | mín 0,00 · máx 259,00 |
| `prazo_amortizacao_meses` | número | 0,0% | mín 0,00 · máx 399,00 |
| `modalidade_de_apoio` | texto | 0,0% | 2 distintos; ex.: REEMBOLSÁVEL (22.284); NÃO REEMBOLSÁVEL (1.612) |
| `forma_de_apoio` | texto | 0,0% | 2 distintos; ex.: DIRETA (19.826); INDIRETA (4.070) |
| `produto` | texto | 0,0% | 16 distintos; ex.: BNDES FINEM (16.046); BNDES NÃO REEMBOLSÁVEL (1.612); BNDES PROJECT FINANCE (1.546); BNDES LIMITE DE CRÉDITO (1.521); BNDES FINAME (1.399) |
| `instrumento_financeiro` | texto | 0,0% | 187 distintos; ex.: OUTROS (2.466); CAPACIDADE PRODUTIVA - Demais Indústrias e Agropecuária (2.244); FUNDO DA MARINHA MERCANTE (1.823); BK AQUISIÇÃO E COMERCIALIZAÇÃO - DEMAIS (1.098); CAPACIDADE PRODUTIVA NA INDÚSTRIA,AGRICULTURA,COMÉRCIO E SERVIÇOS (978) |
| `inovacao` | texto | 0,0% | 2 distintos; ex.: NÃO (22.133); SIM (1.763) |
| `area_operacional` | texto | 0,0% | 13 distintos; ex.: AREA DE DESENVOLVIMENTO PRODUTIVO E INOVACAO (12.079); AREA DE TRANSICAO ENERGETICA E CLIMATICA (6.084); AREA DE INFRAESTRUTURA (2.850); AREA DE DESENVOLVIMENTO SOCIAL E GESTAO PUBLICA (1.586); AREA DE RELACIONAMENTO, MARKETING E CULTURA (652) |
| `setor_cnae` | texto | 0,0% | 4 distintos; ex.: COMERCIO E SERVICOS (14.541); INDUSTRIA DE TRANSFORMAÇÃO (8.276); AGROPECUÁRIA E PESCA (893); INDUSTRIA EXTRATIVA (186) |
| `subsetor_cnae_agrupado` | texto | 0,0% | 44 distintos; ex.: ELETRICIDADE E GÁS (5.235); PRODUTOS ALIMENTÍCIOS (1.810); TRANSPORTE AQUAVIÁRIO (1.638); COMÉRCIO (1.138); COQUE, PETRÓLEO E COMBUSTÍVEL (1.092) |
| `subsetor_cnae_codigo` | texto | 0,0% | mais de 300 valores distintos |
| `subsetor_cnae_nome` | texto | 0,0% | mais de 300 valores distintos |
| `setor_bndes` | texto | 0,0% | 4 distintos; ex.: INFRAESTRUTURA (9.684); INDUSTRIA (8.462); COMERCIO/SERVICOS (4.857); AGROPECUÁRIA (893) |
| `subsetor_bndes` | texto | 0,0% | 19 distintos; ex.: ENERGIA ELÉTRICA (5.107); COMÉRCIO E SERVIÇOS (4.857); QUÍMICA E PETROQUÍMICA (2.140); ALIMENTO E BEBIDA (1.947); OUTROS TRANSPORTES (1.720) |
| `porte_do_cliente` | texto | 0,0% | 4 distintos; ex.: GRANDE (20.657); MÉDIA (1.720); PEQUENA (834); MICRO (685) |
| `natureza_do_cliente` | texto | 0,0% | 5 distintos; ex.: PRIVADA (21.904); PÚBLICA INDIRETA (878); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO MUNICIPAL (620); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO ESTADUAL (485); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO FEDERAL (9) |
| `instituicao_financeira_credenciada` | texto | 83,0% | 46 distintos; ex.: ITAU UNIBANCO S.A. (1.186); BANCO DO BRASIL SA (673); BANCO BRADESCO S.A. (539); BANCO SANTANDER (BRASIL) S.A. (354); BANCO REGIONAL DE DESENVOLVIMENTO DO EXTREMO SUL (332) |
| `cnpj_da_instituicao_financeira_credenciada` | número | 83,0% | (omitido: dado identificável) |
| `tipo_de_garantia` | texto | 0,0% | 16 distintos; ex.: REAL / PESSOAL (7.312); PESSOAL (5.894); DEFINIDA PELO AGENTE FINANCEIRO (4.093); REAL (2.269); NÃO SE APLICA (1.613) |
| `tipo_de_excepcionalidade` | texto | 99,0% | 7 distintos; ex.: CONDIÇÕES DE CRÉDITO (95); CONDIÇÕES FINANCEIRAS E OPERACIONAIS (73); COBRANÇA DE COMISSÕES (47); CONDIÇÕES FINANCEIRAS E OPERACIONAIS /CONDIÇÕES DE CRÉDITO (18); GARANTIAS (3) |
| `situacao_do_contrato` | texto | 1,1% | 2 distintos; ex.: LIQUIDADO (14.187); ATIVO (9.441) |

### Custo financeiro, por valor contratado

É o indexador do contrato (TJLP, TLP, Selic, taxa fixa...). O subsídio depende dele: cada indexador precisa de uma série de juros para ser calculado.

| Custo financeiro | Subcréditos | Contratado (R$ bi, nominal) | % do valor |
|---|---|---|---|
| TJLP | 10.089 | 534,7 | 43,2% |
| TLP | 2.568 | 305,5 | 24,7% |
| TAXA FIXA | 2.561 | 113,6 | 9,2% |
| US$ / CESTA | 3.157 | 81,1 | 6,6% |
| TJ462 | 1.290 | 59,5 | 4,8% |
| SELIC | 1.415 | 43,6 | 3,5% |
| SEM CUSTO | 1.628 | 25,3 | 2,0% |
| TAXA FIXA EM US$ | 3 | 25,0 | 2,0% |
| TAXA REFERENCIAL (TR) | 649 | 18,6 | 1,5% |
| IPCA | 424 | 16,5 | 1,3% |
| CDI | 38 | 9,5 | 0,8% |
| 104,5% do CDI | 1 | 1,1 | 0,1% |
| outros 18 valores | 73 | 2,8 | 0,2% |

### Valores de UF que não são estados

| Valor no campo `uf` | Subcréditos | Contratado (R$ bi) | % do valor |
|---|---|---|---|
| IE | 2.603 | 232,4 | 18,8% |

### Teste do gate: o valor contratado tem taxa e prazo?

Para calcular o subsídio de uma operação, precisamos de três campos: custo financeiro, juros e prazo (carência + amortização). A coluna **utilizável** é a parte do valor contratado que tem os três. As duas últimas colunas mostram a parte do valor sem UF válida e sem código IBGE de município válido. Valores nominais, em R$ bilhões.

| Ano | Subcréditos | Contratado (R$ bi) | Com custo | Com juros | Com prazo | **Utilizável** | Sem UF válida | Sem município válido |
|---|---|---|---|---|---|---|---|---|
| 2002 | 878 | 15,6 | 100,0% | 100,0% | 99,9% | **99,9%** | 1,5% | 42,0% |
| 2003 | 459 | 9,7 | 100,0% | 100,0% | 99,6% | **99,6%** | 5,4% | 31,1% |
| 2004 | 632 | 13,5 | 100,0% | 100,0% | 98,9% | **98,9%** | 2,1% | 10,9% |
| 2005 | 588 | 16,9 | 100,0% | 100,0% | 99,8% | **99,8%** | 7,2% | 11,7% |
| 2006 | 747 | 28,0 | 100,0% | 100,0% | 99,7% | **99,7%** | 19,2% | 38,1% |
| 2007 | 1.173 | 47,3 | 100,0% | 100,0% | 99,8% | **99,8%** | 14,0% | 34,0% |
| 2008 | 1.137 | 41,7 | 100,0% | 100,0% | 99,6% | **99,6%** | 18,2% | 37,3% |
| 2009 | 1.842 | 99,0 | 100,0% | 100,0% | 99,8% | **99,8%** | 24,4% | 36,1% |
| 2010 | 1.529 | 60,0 | 100,0% | 100,0% | 99,2% | **99,2%** | 13,4% | 36,2% |
| 2011 | 1.477 | 67,5 | 100,0% | 100,0% | 99,5% | **99,5%** | 18,8% | 38,8% |
| 2012 | 1.850 | 129,5 | 100,0% | 100,0% | 98,1% | **98,1%** | 22,3% | 62,9% |
| 2013 | 1.592 | 86,8 | 100,0% | 100,0% | 99,0% | **99,0%** | 19,5% | 52,5% |
| 2014 | 1.354 | 75,6 | 100,0% | 100,0% | 99,0% | **99,0%** | 7,2% | 41,7% |
| 2015 | 1.184 | 40,7 | 100,0% | 100,0% | 98,9% | **98,9%** | 9,6% | 42,6% |
| 2016 | 556 | 24,1 | 100,0% | 100,0% | 98,2% | **98,2%** | 19,2% | 54,9% |
| 2017 | 771 | 31,5 | 100,0% | 100,0% | 83,3% | **83,3%** | 30,6% | 59,6% |
| 2018 | 603 | 51,2 | 100,0% | 100,0% | 98,7% | **98,7%** | 29,7% | 60,9% |
| 2019 | 291 | 29,5 | 100,0% | 100,0% | 98,3% | **98,3%** | 12,5% | 57,9% |
| 2020 | 483 | 37,5 | 100,0% | 100,0% | 99,5% | **99,5%** | 10,1% | 53,5% |
| 2021 | 608 | 34,8 | 100,0% | 100,0% | 84,7% | **84,7%** | 23,0% | 52,7% |
| 2022 | 550 | 47,2 | 100,0% | 100,0% | 97,8% | **97,8%** | 29,2% | 79,1% |
| 2023 | 557 | 43,9 | 100,0% | 100,0% | 99,3% | **99,3%** | 16,4% | 66,4% |
| 2024 | 978 | 94,5 | 100,0% | 100,0% | 98,4% | **98,4%** | 21,8% | 65,0% |
| 2025 | 1.334 | 73,5 | 100,0% | 100,0% | 95,8% | **95,8%** | 24,9% | 72,9% |
| 2026 | 723 | 37,1 | 100,0% | 100,0% | 97,2% | **97,2%** | 15,4% | 44,6% |

**Total 2002–2023:** utilizável = 98,1% do valor contratado; sem UF válida = 18,2%; sem município válido = 48,5%. Período inteiro: utilizável = 97,9%.

### Teste da D-004: dá para separar as categorias?

A D-004 pede crédito reembolsável para empresas no modelo principal e o setor público à parte. A tabela mostra se os campos de modalidade, forma de apoio e natureza do cliente fazem essa separação.

| Modalidade | Forma de apoio | Natureza do cliente | Operações | Contratado (R$ bi, nominal) |
|---|---|---|---|---|
| REEMBOLSÁVEL | DIRETA | privada | 16.592 | 876,5 |
| REEMBOLSÁVEL | DIRETA | pública (indireta/empresas públicas) | 702 | 131,6 |
| REEMBOLSÁVEL | DIRETA | administração pública direta | 920 | 114,0 |
| REEMBOLSÁVEL | INDIRETA | privada | 3.927 | 97,2 |
| NÃO REEMBOLSÁVEL | DIRETA | privada | 1.385 | 8,0 |
| REEMBOLSÁVEL | INDIRETA | administração pública direta | 50 | 4,3 |
| NÃO REEMBOLSÁVEL | DIRETA | administração pública direta | 144 | 2,3 |
| NÃO REEMBOLSÁVEL | DIRETA | pública (indireta/empresas públicas) | 83 | 1,8 |
| REEMBOLSÁVEL | INDIRETA | pública (indireta/empresas públicas) | 93 | 1,1 |

## BNDES: operações indiretas automáticas

Arquivo: `bndes_operacoes_indiretas_automaticas_2026-11-07.csv` · **2.392.704 linhas** (cada linha é um subcrédito: a parte de um contrato com condições próprias).

### Colunas

| Coluna | Tipo | Faltantes | Valores |
|---|---|---|---|
| `cliente` | texto | 0,0% | (omitido: dado identificável) |
| `cpf_cnpj` | texto | 0,0% | (omitido: dado identificável) |
| `uf` | texto | 0,0% | 27 distintos; ex.: SP (476.653); RS (339.433); PR (322.714); SC (282.278); MG (259.997) |
| `municipio` | texto | 0,0% | mais de 300 valores distintos |
| `municipio_codigo` | número | 0,0% | mín 0,00 · máx 9.999.999,00 |
| `data_da_contratacao` | texto | 0,0% | mais de 300 valores distintos |
| `valor_da_operacao_em_reais` | número | 0,0% | mín 8,00 · máx 1.000.000.000,00 |
| `valor_desembolsado_reais` | número | 1,2% | mín 8,00 · máx 999.999.999,00 |
| `fonte_de_recurso_desembolsos` | texto | 3,4% | 9 distintos; ex.: RECURSOS LIVRES - TESOURO (1.185.247); RECURSOS LIVRES - PRÓPRIOS (519.761); RECURSOS LIVRES - FAT (367.659); RECURSOS VINCULADOS - FAT DEPÓSITOS ESPECIAIS (186.987); RECURSOS LIVRES - ORGANISMOS (36.006) |
| `custo_financeiro` | texto | 0,0% | 12 distintos; ex.: TAXA FIXA (1.426.824); TJLP (563.001); TJ462 (159.598); SELIC (125.044); TLP (108.514) |
| `juros` | número | 0,0% | mín 0,33 · máx 65,88 |
| `prazo_carencia_meses` | número | 0,0% | mín 0,00 · máx 120,00 |
| `prazo_amortizacao_meses` | número | 0,0% | mín 0,00 · máx 360,00 |
| `modalidade_de_apoio` | texto | 0,0% | 1 distintos; ex.: REEMBOLSÁVEL (2.392.704) |
| `forma_de_apoio` | texto | 0,0% | 1 distintos; ex.: INDIRETA (2.392.704) |
| `produto` | texto | 0,0% | 5 distintos; ex.: BNDES FINAME (1.664.813); BNDES AUTOMÁTICO (687.253); BNDES FINAME LEASING (24.799); BNDES FINAME AGRÍCOLA (14.660); BNDES CRÉDITO RURAL (1.179) |
| `instrumento_financeiro` | texto | 0,0% | 105 distintos; ex.: PSI - BK - Ônibus e Caminhão (530.979); BK AQUISIÇÃO E COMERCIALIZAÇÃO - DEMAIS (442.156); BK AQUISIÇÃO E COMERCIALIZAÇÃO  ÔNIBUS E CAMINHÃO (227.410); PSI - BK - Demais Itens (225.933); OUTROS (184.254) |
| `inovacao` | texto | 0,0% | 2 distintos; ex.: NÃO (2.385.681); SIM (7.023) |
| `area_operacional` | texto | 0,0% | 2 distintos; ex.: AREA DE OPERACOES E CANAIS DIGITAIS (2.392.703); AREA DE DESENVOLVIMENTO PRODUTIVO E INOVACAO (1) |
| `setor_cnae` | texto | 0,0% | 4 distintos; ex.: COMERCIO E SERVICOS (1.695.065); INDUSTRIA DE TRANSFORMAÇÃO (342.393); AGROPECUÁRIA E PESCA (339.276); INDUSTRIA EXTRATIVA (15.970) |
| `subsetor_cnae_agrupado` | texto | 0,0% | 44 distintos; ex.: Transporte terrestre (885.103); Comércio (390.598); Agropecuária (339.276); Construção (123.892); Ativ imobil, profissional e adm (94.266) |
| `subsetor_cnae_codigo` | texto | 0,0% | mais de 300 valores distintos |
| `subsetor_cnae_nome` | texto | 0,0% | mais de 300 valores distintos |
| `setor_bndes` | texto | 0,0% | 4 distintos; ex.: INFRA-ESTRUTURA (955.035); COMERCIO/SERVICOS (740.030); INDUSTRIA (358.363); AGROPECUÁRIA (339.276) |
| `subsetor_bndes` | texto | 0,0% | 20 distintos; ex.: TRANSPORTE RODOVIÁRIO (884.374); COMÉRCIO E SERVIÇOS (740.030); AGROPECUÁRIA (339.276); OUTRAS (110.008); ALIMENTO E BEBIDA (93.011) |
| `porte_do_cliente` | texto | 0,0% | 4 distintos; ex.: MICRO (1.026.104); PEQUENA (532.474); MÉDIA (436.474); GRANDE (397.652) |
| `natureza_do_cliente` | texto | 0,0% | 5 distintos; ex.: PRIVADA (2.388.959); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO MUNICIPAL (3.090); PÚBLICA INDIRETA (411); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO ESTADUAL (243); ADMINISTRAÇÃO PÚBLICA DIRETA - GOVERNO FEDERAL (1) |
| `instituicao_financeira_credenciada` | texto | 0,0% | 137 distintos; ex.: BANCO BRADESCO S.A. (391.022); BANCO DO BRASIL SA (323.439); ITAU UNIBANCO S.A. (306.654); BANCO VOLKSWAGEN S.A. (277.231); BANCO MERCEDES-BENZ DO BRASIL S/A (136.606) |
| `cnpj_do_agente_financeiro` | texto | 0,0% | (omitido: dado identificável) |
| `situacao_da_operacao` | texto | 0,0% | 2 distintos; ex.: LIQUIDADA (2.122.595); ATIVA (270.109) |

### Custo financeiro, por valor contratado

É o indexador do contrato (TJLP, TLP, Selic, taxa fixa...). O subsídio depende dele: cada indexador precisa de uma série de juros para ser calculado.

| Custo financeiro | Subcréditos | Contratado (R$ bi, nominal) | % do valor |
|---|---|---|---|
| TAXA FIXA | 1.426.824 | 449,1 | 55,9% |
| TJLP | 563.001 | 172,0 | 21,4% |
| TLP | 108.514 | 80,5 | 10,0% |
| SELIC | 125.044 | 67,4 | 8,4% |
| TJ462 | 159.598 | 27,7 | 3,4% |
| US$ / CESTA | 6.216 | 4,2 | 0,5% |
| TJ453 | 2.973 | 1,1 | 0,1% |
| TAXA REFERENCIAL (TR | 258 | 0,5 | 0,1% |
| 75% da SELIC | 230 | 0,3 | 0,0% |
| 90% da SELIC | 28 | 0,0 | 0,0% |
| OUTROS | 16 | 0,0 | 0,0% |
| FAN | 2 | 0,0 | 0,0% |

### Teste do gate: o valor contratado tem taxa e prazo?

Para calcular o subsídio de uma operação, precisamos de três campos: custo financeiro, juros e prazo (carência + amortização). A coluna **utilizável** é a parte do valor contratado que tem os três. As duas últimas colunas mostram a parte do valor sem UF válida e sem código IBGE de município válido. Valores nominais, em R$ bilhões.

| Ano | Subcréditos | Contratado (R$ bi) | Com custo | Com juros | Com prazo | **Utilizável** | Sem UF válida | Sem município válido |
|---|---|---|---|---|---|---|---|---|
| 2002 | 65.726 | 6,7 | 100,0% | 99,9% | 100,0% | **99,9%** | 0,0% | 0,1% |
| 2003 | 65.297 | 8,8 | 100,0% | 99,9% | 100,0% | **99,9%** | 0,0% | 0,0% |
| 2004 | 87.467 | 10,6 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2005 | 85.205 | 13,8 | 100,0% | 100,0% | 99,9% | **99,9%** | 0,0% | 0,0% |
| 2006 | 69.429 | 14,8 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2007 | 97.439 | 24,4 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2008 | 111.238 | 29,0 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2009 | 140.111 | 39,5 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2010 | 209.476 | 61,5 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2011 | 237.983 | 51,5 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2012 | 208.995 | 63,9 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2013 | 193.584 | 70,0 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2014 | 172.938 | 60,9 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2015 | 86.293 | 23,3 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2016 | 52.833 | 17,1 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2017 | 61.364 | 21,9 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2018 | 46.405 | 17,3 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2019 | 31.167 | 11,0 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2020 | 45.975 | 16,5 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2021 | 34.793 | 18,1 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2022 | 46.451 | 34,0 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2023 | 49.374 | 34,0 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2024 | 70.296 | 46,3 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2025 | 58.621 | 54,2 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |
| 2026 | 64.244 | 53,8 | 100,0% | 100,0% | 100,0% | **100,0%** | 0,0% | 0,0% |

**Total 2002–2023:** utilizável = 100,0% do valor contratado; sem UF válida = 0,0%; sem município válido = 0,0%. Período inteiro: utilizável = 100,0%.

### Teste da D-004: dá para separar as categorias?

A D-004 pede crédito reembolsável para empresas no modelo principal e o setor público à parte. A tabela mostra se os campos de modalidade, forma de apoio e natureza do cliente fazem essa separação.

| Modalidade | Forma de apoio | Natureza do cliente | Operações | Contratado (R$ bi, nominal) |
|---|---|---|---|---|
| REEMBOLSÁVEL | INDIRETA | privada | 2.388.959 | 794,0 |
| REEMBOLSÁVEL | INDIRETA | pública (indireta/empresas públicas) | 411 | 5,2 |
| REEMBOLSÁVEL | INDIRETA | administração pública direta | 3.334 | 3,7 |

## BNDES: desembolsos mensais

Arquivo `bndes_desembolsos_mensais_2026-11-07.csv` · **3.762.192 linhas**. Desembolso é o dinheiro que efetivamente saiu, mês a mês (diferente do valor contratado, que é a promessa no contrato). A base é agregada: não tem cliente, modalidade nem natureza do cliente.

Colunas: `ano`, `mes`, `forma_de_apoio`, `produto`, `instrumento_financeiro`, `inovacao`, `porte_de_empresa`, `regiao`, `uf`, `municipio`, `municipio_codigo`, `setor_cnae`, `subsetor_cnae_agrupado`, `setor_bndes`, `subsetor_bndes`, `desembolsos_reais`

### Por ano, e conferência com o total oficial por UF

A coluna *oficial* vem de `bndes_desembolsos_por_uf` (R$ milhões). Se as duas bases batem, a diferença fica perto de zero.

| Ano | Linhas | Desembolsado (R$ bi, nominal) | Oficial (R$ bi) | Diferença | Sem município válido |
|---|---|---|---|---|---|
| 2002 | 49.382 | 37,4 | 37,4 | -0,0% | 34,9% |
| 2003 | 51.524 | 33,5 | 33,5 | 0,0% | 15,4% |
| 2004 | 35.236 | 39,8 | 39,8 | 0,0% | 32,4% |
| 2005 | 56.057 | 47,0 | 47,0 | 0,0% | 18,4% |
| 2006 | 59.561 | 51,3 | 51,3 | -0,0% | 10,0% |
| 2007 | 86.112 | 64,9 | 64,9 | -0,0% | 19,6% |
| 2008 | 95.325 | 90,9 | 90,9 | 0,0% | 13,8% |
| 2009 | 141.090 | 136,4 | 136,4 | -0,0% | 25,5% |
| 2010 | 221.898 | 168,4 | 168,4 | -0,0% | 11,2% |
| 2011 | 271.821 | 138,9 | 138,9 | -0,0% | 15,7% |
| 2012 | 305.902 | 156,0 | 156,0 | -0,0% | 24,3% |
| 2013 | 340.575 | 190,4 | 190,4 | -0,0% | 18,7% |
| 2014 | 327.776 | 187,8 | 187,8 | 0,0% | 23,7% |
| 2015 | 277.255 | 135,9 | 135,9 | 0,0% | 23,7% |
| 2016 | 199.430 | 88,3 | 88,3 | -0,0% | 19,4% |
| 2017 | 155.778 | 70,8 | 70,8 | 0,0% | 25,0% |
| 2018 | 132.229 | 69,3 | 69,3 | -0,0% | 26,7% |
| 2019 | 119.074 | 55,3 | 55,3 | 0,0% | 20,9% |
| 2020 | 111.674 | 64,9 | 64,9 | -0,0% | 19,6% |
| 2021 | 86.661 | 64,3 | 64,3 | 0,0% | 22,7% |
| 2022 | 85.564 | 97,5 | 97,5 | 0,0% | 24,6% |
| 2023 | 91.364 | 114,4 | 114,4 | -0,0% | 25,9% |
| 2024 | 111.873 | 133,7 | 133,7 | 0,0% | 17,1% |
| 2025 | 112.748 | 169,7 | 169,7 | 0,0% | 23,8% |
| 2026 | 32.014 | 36,2 | 36,2 | 0,0% | 17,3% |

### Valores do campo `uf`

| UF | Linhas | Desembolsado (R$ bi) | % do valor |
|---|---|---|---|
| SAO PAULO | 725.042 | 685,3 | 26,7% |
| RIO DE JANEIRO | 108.550 | 266,7 | 10,4% |
| RIO GRANDE DO SUL | 551.265 | 231,4 | 9,0% |
| PARANA | 484.364 | 222,9 | 8,7% |
| MINAS GERAIS | 448.176 | 219,9 | 8,6% |
| SANTA CATARINA | 382.936 | 157,3 | 6,1% |
| BAHIA | 148.312 | 105,3 | 4,1% |
| MATO GROSSO | 135.432 | 98,5 | 3,8% |
| GOIAS | 133.403 | 73,5 | 2,9% |
| PARA | 58.709 | 72,9 | 2,8% |
| PERNAMBUCO | 67.078 | 59,6 | 2,3% |
| MATO GROSSO DO SUL | 71.685 | 53,0 | 2,1% |
| ESPIRITO SANTO | 92.998 | 44,7 | 1,7% |
| CEARA | 63.616 | 40,6 | 1,6% |
| MARANHAO | 48.828 | 39,2 | 1,5% |
| DISTRITO FEDERAL | 13.689 | 38,5 | 1,5% |
| RONDONIA | 40.033 | 29,8 | 1,2% |
| RIO GRANDE DO NORTE | 27.523 | 26,8 | 1,0% |
| TOCANTINS | 33.377 | 22,3 | 0,9% |
| AMAZONAS | 20.724 | 17,6 | 0,7% |
| PIAUI | 24.078 | 17,0 | 0,7% |
| PARAIBA | 29.473 | 12,2 | 0,5% |
| ALAGOAS | 18.280 | 8,7 | 0,3% |
| SERGIPE | 17.016 | 7,2 | 0,3% |
| AMAPA | 5.397 | 6,0 | 0,2% |
| ACRE | 8.121 | 4,9 | 0,2% |
| RORAIMA | 4.087 | 1,5 | 0,1% |

### Produtos (para separar exportação e não reembolsável, D-004)

| Produto | Linhas | Desembolsado (R$ bi) | % do valor |
|---|---|---|---|
| BNDES FINEM | 48.941 | 955,4 | 37,3% |
| BNDES FINAME | 1.387.968 | 752,6 | 29,4% |
| BNDES AUTOMÁTICO | 800.022 | 322,2 | 12,6% |
| BNDES-EXIM | 10.237 | 269,3 | 10,5% |
| BNDES MERCADO DE CAPITAIS | 2.574 | 154,0 | 6,0% |
| CARTÃO BNDES | 1.481.515 | 74,8 | 2,9% |
| BNDES CRÉDITO RURAL | 12.131 | 17,9 | 0,7% |
| BNDES MÁQUINAS E SERVIÇOS | 257 | 7,3 | 0,3% |
| BNDES NÃO REEMBOLSÁVEL | 8.799 | 7,0 | 0,3% |
| BNDES MICROCRÉDITO | 183 | 1,4 | 0,1% |
| BNDES OUTROS PRODUTOS | 150 | 0,6 | 0,0% |
| BNDES CRÉDITO DIGITAL | 9.390 | 0,4 | 0,0% |
| BNDES MÉDIAS EMPRESAS | 23 | 0,1 | 0,0% |
| BNDES PRESTAÇÃO DE GARANTIA | 2 | 0,0 | 0,0% |

## BNDES: total oficial de desembolsos por UF (para conciliação)

Arquivo `bndes_desembolsos_por_uf_2026-11-07.csv` · 375 linhas (ano × mês) · 27 UFs em colunas · 1995–2026 · 0 valores vazios · 3 meses no último ano.
Unidade: R$ milhões nominais (confirmado: a soma anual bate com a base de desembolsos mensais, em reais).

| Ano | Total (soma das UFs) |
|---|---|
| 2002 | 37.419 |
| 2003 | 33.534 |
| 2004 | 39.834 |
| 2005 | 46.980 |
| 2006 | 51.318 |
| 2007 | 64.892 |
| 2008 | 90.878 |
| 2009 | 136.356 |
| 2010 | 168.423 |
| 2011 | 138.873 |
| 2012 | 155.992 |
| 2013 | 190.419 |
| 2014 | 187.837 |
| 2015 | 135.942 |
| 2016 | 88.257 |
| 2017 | 70.751 |
| 2018 | 69.303 |
| 2019 | 55.314 |
| 2020 | 64.921 |
| 2021 | 64.302 |
| 2022 | 97.521 |
| 2023 | 114.364 |
| 2024 | 133.684 |
| 2025 | 169.696 |
| 2026 | 36.235 |

## Banco Central (SGS): juros e inflação

| Série | Registros | Início | Fim | Meses faltando | Nulos | Mín | Máx |
|---|---|---|---|---|---|---|---|
| Selic acumulada no mês, % (SGS 4390) | 323 | 2000-01-01 | 2026-11-01 | 0 | 0 | 0.13 | 2.08 |
| TJLP, % a.a. (SGS 256) | 324 | 2000-01-01 | 2026-12-01 | 0 | 0 | 4.39 | 12.0 |
| IPCA, variação mensal % (SGS 433) | 321 | 2000-01-01 | 2026-09-01 | 0 | 0 | -0.68 | 3.02 |

## IBGE (SIDRA): PIB e população por UF

| Série | Registros | UFs | Anos | Anos ausentes | Nulos | Unidade |
|---|---|---|---|---|---|---|
| Produto Interno Bruto a preços correntes | 594 | 27 | 2002–2023 | nenhum | 0 | Mil Reais |
| População residente estimada | 594 | 27 | 2001–2026 | 2007, 2010, 2022, 2023 | 0 | Pessoas |
