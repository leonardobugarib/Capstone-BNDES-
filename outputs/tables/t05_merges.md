# T-05: cruzamento BNDES × RAIS × IBGE por UF e ano

> Gerado por `src/merge_bases.py` em 2026-11-22. **DESCRITIVO** (só contagens e junções). Valores do BNDES e do PIB **nominais** (R$ correntes); a deflação para R$ de 2024 (D-007) é feita no painel (T-08).

## Em uma frase

As três bases se encaixam: **594 de 594 combinações UF-ano** têm BNDES, RAIS, PIB e população, sem nenhuma chave sem par. No nível de setor, 100,0% das células do BNDES acham emprego na RAIS. A população vem da projeção revisada do IBGE (D-015), sem buracos nem degrau; a principal ressalva é a conversão da CNAE de 2002 a 2005.

## 1. Cruzamentos por UF e ano

Cada linha é uma junção. "Só esq." = linhas da base da esquerda que não acharam par na da direita (e vice-versa).

| Junção | Chave | Linhas esq. | Linhas dir. | Linhas depois | Com par | Só esq. | Só dir. |
|---|---|---|---|---|---|---|---|
| Grade 27 UFs × 22 anos × BNDES elegível | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |
| BNDES elegível × RAIS | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |
| BNDES+RAIS × IBGE (PIB+pop.) | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |
| PIB (SIDRA 5938) × População (projeção 2024) | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |
| PIB+pop. × Contas Regionais (volume) | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |
| PIB+pop.+volume × Pop. estimativas+Censo | uf + ano | 594 | 594 | 594 | 594 | 0 | 0 |

**Chaves sem par:**

- Grade 27 UFs × 22 anos × BNDES elegível: só esq. = —; só dir. = —.
- BNDES elegível × RAIS: só esq. = —; só dir. = —.
- BNDES+RAIS × IBGE (PIB+pop.): só esq. = —; só dir. = —.
- PIB (SIDRA 5938) × População (projeção 2024): só esq. = —; só dir. = —.
- PIB+pop. × Contas Regionais (volume): só esq. = —; só dir. = —.
- PIB+pop.+volume × Pop. estimativas+Censo: só esq. = —; só dir. = —.

### O que entrou do BNDES

- Arquivo `bndes_desembolsos_mensais_2026-11-07.csv`: 3.762.192 registros (todos os anos). De 2002 a 2023: 3.301.288 registros; 3.284.943 de crédito elegível (D-004/D-011).
- Nomes de UF sem sigla (fora das 27 UFs): nenhum.
- Desembolso 2002–2023 por categoria (R$ bi nominais): crédito elegível: 1.766,0; exportação (fora): 217,8; mercado de capitais (fora do principal): 114,0; não reembolsável (fora): 5,6.
- Conferência: soma do crédito elegível na base UF-ano = R$ 1.766,0 bi; na base mensal = R$ 1.766,0 bi (iguais). A soma por subsetor dá R$ 1.766,0 bi (igual).
- O valor oficial da UF `IE` ("não atribuível", D-011) só existe nas bases de operações; a base mensal não tem `IE`.

### População (D-015)

A população do painel vem das **Projeções da População, revisão 2024** do IBGE (`ibge_projecao_pop_2024_tab4_2026-11-22.xlsx`), estimada para 1º de julho de cada ano e coerente com o Censo 2022. Uma única fonte para os 22 anos, sem buracos.

**Por que trocamos** (série anterior, mantida só para comparação):

| Fonte da série anterior | Anos |
|---|---|
| Censo 2010 (SIDRA 202) | 2010 |
| Censo 2022 (SIDRA 4709) | 2022 |
| Contagem 2007 (SIDRA 793) | 2007 |
| estimativa IBGE (SIDRA 6579) | 2002, 2003, 2004, 2005, 2006, 2008, 2009, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021 |
| interpolada: média geométrica Censo 2022 x estimativa 2024 | 2023 |

Na série anterior a população do Brasil variava -4,8% de 2021 (estimativa) para 2022 (Censo), de -16,4% em AP a 3,7% em SC: um degrau de fonte, não uma queda real. Na projeção revisada a variação 2021→2022 é de 0,4%.

Diferença da projeção em relação à série anterior (menor e maior entre as UFs, em %):

| Ano | Menor | Maior |
|---|---|---|
| 2002 | -1,0% | 7,4% |
| 2007 | -0,9% | 9,9% |
| 2010 | 0,4% | 4,3% |
| 2015 | -5,7% | 5,7% |
| 2021 | -9,9% | 4,5% |
| 2022 | 1,7% | 9,7% |
| 2023 | 0,9% | 4,7% |

Leitura: as duas séries diferem em até ~10% numa UF, nos dois sentidos, e a projeção fica **acima** do Censo 2022 em todas as UFs. Hipótese, ainda não conferida: o IBGE ajusta a população do Censo pela cobertura (pessoas não recenseadas) antes de projetar. O relatório metodológico da revisão 2024 está no mesmo FTP; a conferência ficou como pergunta ao revisor. O que importa para o painel: a projeção é uma série só, suave, sem o degrau de 2022.

### PIB em volume (D-015)

Tabela 3 das Contas Regionais 2002–2023 (série encadeada do volume do PIB, 2002 = 100). Mede a variação da produção física, sem o efeito dos preços. **Mesma safra do PIB nominal:** a Tabela 1 do mesmo arquivo difere do SIDRA em no máximo 0,0000% em qualquer UF-ano.

## 2. Conversão da CNAE 1.0 para a CNAE 2.0 (RAIS 2002 a 2005)

**Por que precisa:** até 2005 a RAIS classifica as empresas pela CNAE 1.0; de 2006 em diante, pela CNAE 2.0. É como trocar a tabela de categorias de um plano de contas: sem um de-para, "indústria de alimentos" de 2005 e de 2006 não são a mesma caixa.

**Como foi feita:** o arquivo de 2006 traz as duas classificações em cada estabelecimento. Com ele, calculamos para cada classe CNAE 1.0 (564 classes) a fração dos empregos que cai em cada divisão CNAE 2.0. Essas frações redistribuem os empregos de 2002–2005. Classes que não aparecem em 2006 usam as frações da divisão CNAE 1.0 (2 dígitos). Pesos em `data/processed/cnae95_cnae20_pesos.csv`.

| Ano | Vínculos | Convertidos pela classe | pela divisão | sem conversão | Soma preservada |
|---|---|---|---|---|---|
| 2002 | 28.683.913 | 97,97% | 2,03% | 0,00% | sim |
| 2003 | 29.544.927 | 98,58% | 1,42% | 0,00% | sim |
| 2004 | 31.407.576 | 98,76% | 1,24% | 0,00% | sim |
| 2005 | 33.238.617 | 98,83% | 1,17% | 0,00% | sim |

**Teste da conversão em 2006:** aplicando os pesos às classes CNAE 1.0 de 2006 e comparando com a CNAE 2.0 observada no mesmo ano, a fração dos empregos que cairia na caixa errada é de 0,4% no nível UF x divisão e 0,2% no nível UF x subsetor BNDES. O erro vem de usar pesos nacionais para todas as UFs. No total por UF (o que o painel usa) a conversão não tem efeito nenhum: a soma é preservada.

## 3. Cruzamento por setor (UF × ano × subsetor do BNDES)

Liga o desembolso por subsetor do BNDES ao emprego dos mesmos setores na RAIS, usando o de-para oficial do BNDES (divisão CNAE 2.0 -> subsetor). Não entra no painel UF-ano; serve para saber se uma análise setorial seria viável.

| Junção | Chave | Linhas esq. | Linhas dir. | Linhas depois | Com par | Só esq. | Só dir. |
|---|---|---|---|---|---|---|---|
| BNDES elegível por subsetor × RAIS por subsetor | uf + ano + grupo_bndes | 20.023 | 26.642 | 26.642 | 20.023 | 0 | 6.619 |

- Subsetores do BNDES sem par na RAIS (em todos os anos): nenhum.
- Subsetores da RAIS sem desembolso do BNDES (em todos os anos): ['NÃO MAPEADO', 'ORGANISMOS INTERNACIONAIS'].
- Valor do BNDES em células sem emprego na RAIS: R$ 0,0 bi (0,0% do elegível). Exemplos: —.
- Empregos em células sem desembolso: 29.106.615 vínculos-ano (normal: nem todo setor recebe crédito em toda UF todo ano). Exemplos: AC 2002 AGUA, ESGOTO E LIXO, AC 2002 ALOJAMENTO E ALIMENTACAO, AC 2002 ARTES, CULTURA E ESPORTE, AC 2002 ATIV AUX TRANSPORTE E ENTREGA, AC 2002 ATIV FINANCEIRA E SEGURO, AC 2002 CELULOSE E PAPEL, AC 2002 CONFEC, VESTUARIO E ACESSORIOS, AC 2002 COURO, ARTEFATO E CALCADO … (+6611).
- Conflitos no de-para (divisão em dois subsetores): nenhum.
- Vínculos da RAIS em divisões fora do de-para (`NÃO MAPEADO`, códigos inválidos ou `??`): 2.250.
- RAIS: vínculos sem UF (município inválido), por ano: {2020: 0, 2021: 14, 2022: 1925, 2023: 771}.

## 4. Unidades

| Variável | Unidade | Nominal ou real |
|---|---|---|
| Desembolso do BNDES | R$ | nominal (deflação no painel) |
| PIB | R$ (SIDRA vem em R$ mil; multiplicado por 1.000) | nominal |
| PIB em volume | índice, 2002 = 100 (Contas Regionais) | volume (sem preços) |
| População | pessoas, em 1º de julho | — |
| Emprego (RAIS) | vínculos ativos em 31/12 | — |

## 5. Premissas e limites

- A população é **projetada** (revisão 2024), não contada: entre os Censos, o IBGE estima com base em nascimentos, óbitos e migração.
- O desembolso por UF é o "desembolso observado por UF" (D-011): o lugar registrado pelo BNDES, não necessariamente onde o projeto gerou empregos.
- A base mensal não separa setor público de empresas; o crédito elegível inclui empréstimos a estados e municípios (limite já registrado na D-004).
- A conversão da CNAE usa pesos nacionais de 2006; vale para análises setoriais, não afeta os totais por UF.
