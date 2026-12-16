# T-12: custo fiscal (subsídio implícito) dos contratos do BNDES, 2002 a 2023

> Gerado por `src/fiscal_cost.py` em 2026-12-16. **DESCRITIVO**: uma estimativa contábil de quanto o crédito do BNDES custou ao Tesouro, não um efeito causal. Regras: D-001, D-001a (três cenários sempre juntos), D-004, D-007, D-011, D-014 e D-023. Análise separada do modelo de emprego (D-011): aqui não há razão custo por emprego. **Atualizado na T-12b (D-027):** TJ462 entra como TJLP + 1% a.a. e o custo do contrato é o indexador **somado** aos juros; a seção 0 mostra o que mudou.

## Resumo em uma tela

**A pergunta.** Quanto o Tesouro deixou de ganhar ao emprestar, via BNDES, mais barato do que o próprio custo de captação? Um exemplo simples: quem toma dinheiro a 12% ao ano e empresta a 7% arca com a diferença, 5% ao ano sobre o saldo, enquanto houver dívida.

**Como.** Para cada contrato: (custo de oportunidade do Tesouro − taxa do contrato) × saldo devedor, mês a mês, trazido a valor presente na data da contratação. O custo de oportunidade tem três versões (D-001a): **DPMFi** (o custo médio a que o Tesouro emitiu dívida nos 12 meses anteriores; é a régua oficial do Tesouro e a principal), **Selic** (juro de curto prazo) e **NTN-B de 5 anos** (juro real de longo prazo mais a inflação esperada).

**Manchete (2011 a 2023, empresas, cenário DPMFi).** Contratos com R$ 1.370 bi desembolsados (R$ de 2024) geraram, pela nossa estimativa, um subsídio implícito de **R$ 70 bi**, ou **5,1% do valor emprestado**. É uma estimativa: quanto o Tesouro deixou de ganhar, dado o custo de captação do cenário. Não é um gasto do Orçamento observado nem o custo que a União registra pelo empréstimo ao BNDES (esse aparece na calibração). Nos outros cenários: Selic R$ 9 bi (0,6%); NTN-B R$ 70 bi (5,1%).

**Por que esse tamanho.** Em média, o contrato cobrava 8,6% ao ano, enquanto o Tesouro captava a 10,5% (DPMFi). O prazo médio foi de 9,4 anos, mas o saldo cai durante a amortização.

| Cenário | Subsídio 2011–2023 (R$ bi de 2024) | % do valor | Saldo cheio até o fim, contrafactual (R$ bi) | Taxa média do contrato (% a.a.) | Custo de oportunidade médio (% a.a.) |
|---|---|---|---|---|---|
| DPMFi (principal) | 69,7 | 5,1 | 101,5 | 8,62 | 10,46 |
| Selic | 8,5 | 0,6 | 7,9 | 8,62 | 9,47 |
| NTN-B 5 anos | 70,5 | 5,1 | 103,0 | 8,62 | 10,47 |

**Atenção: o total líquido esconde dois períodos opostos.** Até 2017 os contratos (PSI, TJLP) cobravam menos que o custo do Tesouro. A partir de 2018, com a TLP, a taxa do contrato passa a ficar **acima** do custo do Tesouro, porque inclui o spread: a margem que o BNDES e o banco repassador cobram pelo risco de calote e pelo trabalho. Esse spread não é lucro do Tesouro; é o preço do risco. Por isso mostramos também a versão **sem spread** (só o indexador contra o custo do Tesouro), que isola a parte que é política de juros.

| Período | Desembolsado (R$ bi) | DPMFi | Selic | NTN-B | DPMFi sem spread | Selic sem spread | NTN-B sem spread |
|---|---|---|---|---|---|---|---|
| 2011–2017 | 1.026 | 113,0 | 76,2 | 108,0 | 171,6 | 137,6 | 167,6 |
| 2018–2023 | 344 | -43,3 | -67,7 | -37,5 | -6,3 | -28,1 | -1,1 |
| 2011–2023 | 1.370 | 69,7 | 8,5 | 70,5 | 165,3 | 109,5 | 166,5 |

Valores em R$ bi de 2024, empresas. "Sem spread" é robustez: a D-001 manda usar a taxa do contrato, que é a versão principal.

Período inteiro (2002–2023, só Selic e NTN-B têm cobertura antes de dez/2010): Selic R$ 96 bi; NTN-B R$ 150 bi (este só desde dez/2004).

## 0. O que mudou desde 03/12 (T-12b, D-027)

Duas mudanças, aprovadas pelo Leonardo em 12/12, ambas para seguir a definição do próprio BNDES em vez de uma escolha nossa:

1. **Soma em vez de composição.** O dicionário de dados do BNDES (p. 1) define o custo total do cliente como a **soma** do custo financeiro (o indexador) com os juros. Até 03/12 nós **compúnhamos** as duas taxas, como se faz com juros sobre juros. Exemplo: TJLP de 6% e juros de 2% dão 8,00% na soma e 8,12% na composição. A soma cobra um pouco **menos** do cliente, então o subsídio sobe um pouco.
2. **TJ462 volta para a conta** como TJLP + 1% a.a. (Circular BNDES nº 52/2009). Ela era 6% do valor e ficava fora por falta de definição verificada. Quase toda é de 2009 a 2012, a fase mais subsidiada.

**Conferência pedida pela D-027: o 1% já estava dentro de `juros`?** Não, pelo que os dados mostram. Comparamos contratos TJ462 e TJLP do mesmo canal (mesma base, produto, instrumento e ano; 20 células com pelo menos 20 contratos de cada, 33% do valor TJ462). Se o 1% estivesse embutido, o `juros` da TJ462 ficaria cerca de 1 p.p. acima. A diferença mediana é de **0,12 p.p.** (ponderada pelo valor: 0,34 p.p.; metade das células entre 0,00 e 0,43 p.p.). Ou seja, o spread é o mesmo, e o 1% está no indexador. Somá-lo não conta nada duas vezes. Detalhe: `data/processed/t12b_tj462_juros.csv`.

**Cobertura.** Passa de 88,2% para **94,0%** do valor reembolsável das empresas (2002–2023).

| Período | Cenário | Até 03/12 (composição, sem TJ462) | Efeito da soma | Efeito da TJ462 | Agora (T-12b) | Sem spread até 03/12 | Sem spread agora |
|---|---|---|---|---|---|---|---|
| 2011–2017 | DPMFi (principal) | 106,8 | 3,2 | 2,9 | **113,0** | 162,1 | 171,6 |
| 2011–2017 | Selic | 73,0 | 3,4 | -0,1 | **76,2** | 130,9 | 137,6 |
| 2011–2017 | NTN-B 5 anos | 103,0 | 3,3 | 1,7 | **108,0** | 159,2 | 167,6 |
| 2018–2023 | DPMFi (principal) | -46,2 | 2,9 | 0,0 | **-43,3** | -6,3 | -6,3 |
| 2018–2023 | Selic | -70,7 | 3,0 | 0,0 | **-67,7** | -28,1 | -28,1 |
| 2018–2023 | NTN-B 5 anos | -40,3 | 2,8 | 0,0 | **-37,5** | -1,1 | -1,1 |
| 2011–2023 | DPMFi (principal) | 60,6 | 6,1 | 2,9 | **69,7** | 155,8 | 165,3 |
| 2011–2023 | Selic | 2,2 | 6,4 | -0,1 | **8,5** | 102,9 | 109,5 |
| 2011–2023 | NTN-B 5 anos | 62,7 | 6,1 | 1,7 | **70,5** | 158,1 | 166,5 |

**Em linguagem simples.** No cenário principal (DPMFi, 2011–2023), o subsídio líquido passa de R$ 61 bi para R$ 70 bi. A troca da composição pela soma acrescenta R$ 6 bi: em cada contrato a diferença é de décimos de ponto percentual, mas ela se repete por anos em centenas de bilhões de reais. A TJ462 acrescenta R$ 3 bi (no cenário DPMFi, que só começa em 2011, fica de fora a TJ462 de 2009 e 2010). Os números de 03/12 continuam no histórico do repositório; a partir daqui, valem os desta versão.

## Calibração: o nosso número ao lado do oficial (D-001, D-027)

> **Ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa.** Não é um teste de acerto: as duas contas medem elos diferentes da mesma corrente.

**O que é cada coluna.** O **implícito oficial** é o que o Tesouro publica no Boletim de Subsídios (Tabela I, "Empréstimo da União ao BNDES"): quanto a União deixou de ganhar, **no ano**, por ter emprestado ao BNDES a uma taxa abaixo do próprio custo de captação. O **nosso** é, para os contratos **assinados** naquele ano, o valor presente de toda a diferença entre o custo do Tesouro e a taxa cobrada da **empresa**. Analogia: o oficial é a conta de luz de cada mês; o nosso é o custo de todos os aparelhos comprados naquele mês, pela vida útil deles. A **equalização** (subsídio explícito do PSI) é paga à parte pelo Tesouro e não entra no implícito.

| Ano | Nosso, DPMFi (com spread) | Nosso, DPMFi sem spread | Implícito oficial (União → BNDES) | Equalização do PSI ao BNDES (explícito) |
|---|---|---|---|---|
| 2011 | 21,4 | 32,2 | 22,1 | 10,9 |
| 2012 | 33,4 | 49,3 | 24,5 | 9,1 |
| 2013 | 23,9 | 32,0 | 19,9 | 11,2 |
| 2014 | 22,8 | 29,1 | 37,4 | 13,8 |
| 2015 | 6,7 | 12,7 | 30,6 | 15,4 |
| 2016 | 3,8 | 8,3 | 43,2 | 13,5 |
| 2017 | 0,9 | 8,1 | 22,5 | 8,7 |
| 2018 | -9,6 | -1,1 | 7,0 | 5,1 |
| 2019 | -5,9 | 0,5 | 2,9 | 3,0 |
| 2020 | -12,3 | -2,4 | 1,9 | 1,4 |
| 2021 | -9,4 | -3,3 | 2,4 | 0,8 |
| 2022 | -4,4 | -0,5 | 3,8 | 0,6 |
| 2023 | -1,8 | 0,5 | 2,1 | 0,3 |
| **2011–2017** | **113** | **172** | **200** | **83** |
| **2018–2023** | **-43** | **-6** | **20** | **11** |
| **2011–2023** | **70** | **165** | **220** | **94** |

R$ bi de 2024 (o oficial, em R$ correntes no Boletim, foi levado a 2024 pelo IPCA médio do ano, a mesma régua do nosso). Fonte oficial: Boletim de Subsídios do Tesouro Nacional ao BNDES e à FINEP, 5º bimestre de 2026, Tabela I, p. 4 (`data/raw/`).

**Leitura.** Em 2011–2023, o implícito oficial soma R$ 220 bi; o nosso, R$ 70 bi com spread e R$ 165 bi sem spread. De 2011 a 2014 as duas séries ficam na mesma faixa (R$ 20 a 37 bi por ano). De 2015 a 2017 o nosso cai (R$ 1 a 7 bi), porque olha só os contratos **novos**, que ficaram menores e mais caros, enquanto o oficial continua alto (R$ 22 a 43 bi), porque cobra juros sobre o **estoque** que a União já tinha emprestado ao BNDES. De 2018 em diante o oficial cai para poucos bilhões e o nosso fica negativo. Três motivos para não baterem: (1) o oficial é o fluxo de cada ano sobre o **estoque** emprestado ao BNDES (inclusive contratos antigos); o nosso põe todo o custo futuro no ano da assinatura; (2) o oficial cobre só o dinheiro que o Tesouro emprestou ao BNDES, e não o FAT nem os recursos próprios do banco; (3) depois de 2018 o nosso fica negativo porque o spread cobrado da empresa passa o custo do Tesouro, enquanto o oficial continua medindo o elo União → BNDES.

## Como o valor presente é calculado (R-07)

**A fórmula.** Para cada contrato e cada cenário, com taxas anuais convertidas em mensais equivalentes ((1 + taxa)^(1/12) − 1):

subsídio = Σ_m (b − r) × saldo_m × (1 + b)^−m, para m = 1, …, carência + amortização

- **b** é o custo de oportunidade do cenário no mês da contratação: DPMFi (principal), Selic ou NTN-B de 5 anos mais o IPCA esperado pelo Focus. **A taxa de desconto é o próprio b**: cada cenário desconta pelo seu custo de captação (D-023). Não há uma taxa de desconto separada.
- **r** é a taxa do contrato: indexador + juros (D-027). Indexador e b ficam fixos pela vida do contrato (visão na contratação).
- **saldo_m** é o saldo no início do mês m: o valor inteiro durante a carência e, na amortização, parcelas iguais (o saldo cai em linha reta).
- **Convenção de tempo:** a diferença do mês m é paga no fim do mês m e descontada por m meses até a data da contratação. O resultado sai em R$ da data da contratação e vai para R$ de 2024 pelo IPCA acumulado desde aquele mês.
- **Fórmula fechada:** o código usa a soma geométrica equivalente (`fator_saldo`), conferida contra a soma mês a mês nos testes.

**Um contrato de exemplo (ilustrativo, com as taxas reais de 06/2013).** R$ 10 milhões em TJLP + 1,5% a.a. = 6,50% a.a.; 24 meses de carência e 96 de amortização. No cenário DPMFi, b = 9,29% a.a.

| Mês | Saldo no início (R$ mil) | b − r ao mês (%) | Subsídio do mês (R$ mil) | Fator de desconto | Valor presente do mês (R$ mil) |
|---|---|---|---|---|---|
| 1 | 10.000,0 | 0,2169 | 21,69 | 0,9926 | 21,53 |
| 2 | 10.000,0 | 0,2169 | 21,69 | 0,9853 | 21,37 |
| 24 | 10.000,0 | 0,2169 | 21,69 | 0,8372 | 18,16 |
| 25 | 10.000,0 | 0,2169 | 21,69 | 0,8310 | 18,02 |
| 26 | 9.895,8 | 0,2169 | 21,46 | 0,8249 | 17,70 |
| 120 | 104,2 | 0,2169 | 0,23 | 0,4113 | 0,09 |

| Cenário | b (% a.a.) | Soma sem desconto (R$ mil) | Valor presente mês a mês (R$ mil) | Valor presente pela fórmula fechada (R$ mil) | % do valor |
|---|---|---|---|---|---|
| DPMFi (principal) | 9,29 | 1.572,3 | 1.176,1 | 1.176,1 | 11,8 |
| Selic | 7,57 | 607,7 | 477,4 | 477,4 | 4,8 |
| NTN-B 5 anos | 10,85 | 2.436,3 | 1.746,2 | 1.746,2 | 17,5 |

A soma mês a mês e a fórmula fechada dão o mesmo valor (diferença de menos de R$ 0,01). Em R$ de 2024, o subsídio do exemplo no cenário DPMFi é de R$ 2.200,3 mil. As 120 linhas de cada cenário estão em `outputs/tables/t12_exemplo_contrato.csv`.

## 1. O que entrou na conta (cobertura)

Reembolsável de 2002 a 2023: R$ 2.979 bi desembolsados (R$ de 2024), dos quais R$ 433 bi com o setor público (fora do principal pela D-004; entra na robustez, seção 5). Para empresas: R$ 2.546 bi.

| Situação | R$ bi de 2024 | % |
|---|---|---|
| calculado | 2.393,1 | 94,0 |
| fora: indexador sem fórmula | 153,3 | 6,0 |
| fora: taxa do indexador ausente no mês | 0,1 | 0,0 |

Indexadores fora da conta (D-023: sem fórmula verificada; nenhum valor inventado):

| Indexador | R$ bi de 2024 | % do valor das empresas |
|---|---|---|
| US$ / CESTA | 135,3 | 5,32 |
| CDI | 10,4 | 0,41 |
| 104,5% DO CDI | 2,9 | 0,11 |
| TJ453 | 2,6 | 0,10 |
| TAXA REFERENCIAL (TR) | 0,8 | 0,03 |
| TJ6 | 0,6 | 0,02 |
| 75% DA SELIC | 0,5 | 0,02 |
| OUTROS | 0,1 | 0,00 |
| TJ3 | 0,1 | 0,00 |
| 90% DA SELIC | 0,0 | 0,00 |
| TAXA REFERENCIAL (TR | 0,0 | 0,00 |
| FAN | 0,0 | 0,00 |

As bases de operações não têm exportação (EXIM) nem Mercado de Capitais: esses itens só existem na base mensal de desembolsos (D-004, D-011).

## 2. Por ano de contratação

O subsídio fica no ano em que o contrato foi assinado, mesmo que o custo se espalhe pelos anos seguintes (visão na contratação, D-023). Antes de 2011 não há DPMFi (D-014) e antes de 2005 não há NTN-B: aparece "—".

| Ano | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B |
|---|---|---|---|---|---|---|---|
| 2002 | 61,8 | — | 12,0 | — | — | 19,4 | — |
| 2003 | 46,2 | — | 6,8 | — | — | 14,7 | — |
| 2004 | 59,1 | — | 3,4 | — | — | 5,7 | — |
| 2005 | 72,5 | — | 8,1 | 2,7 | — | 11,2 | 3,7 |
| 2006 | 93,2 | — | 8,2 | 7,4 | — | 8,8 | 7,9 |
| 2007 | 151,4 | — | 10,7 | 9,3 | — | 7,1 | 6,1 |
| 2008 | 142,4 | — | 14,8 | 19,0 | — | 10,4 | 13,3 |
| 2009 | 207,1 | — | 10,0 | 19,3 | — | 4,8 | 9,3 |
| 2010 | 188,8 | — | 13,9 | 21,7 | — | 7,3 | 11,5 |
| 2011 | 191,6 | 21,4 | 18,8 | 19,4 | 11,2 | 9,8 | 10,1 |
| 2012 | 257,4 | 33,4 | 4,8 | 18,6 | 13,0 | 1,8 | 7,2 |
| 2013 | 207,0 | 23,9 | 20,1 | 34,1 | 11,5 | 9,7 | 16,5 |
| 2014 | 179,6 | 22,8 | 22,6 | 29,1 | 12,7 | 12,6 | 16,2 |
| 2015 | 81,8 | 6,7 | 8,4 | 8,4 | 8,2 | 10,3 | 10,3 |
| 2016 | 47,5 | 3,8 | 3,9 | 1,3 | 8,0 | 8,3 | 2,7 |
| 2017 | 61,6 | 0,9 | -2,4 | -3,0 | 1,5 | -3,9 | -4,9 |
| 2018 | 74,8 | -9,6 | -16,2 | -7,6 | -12,8 | -21,6 | -10,1 |
| 2019 | 48,9 | -5,9 | -12,3 | -7,7 | -12,2 | -25,2 | -15,8 |
| 2020 | 61,4 | -12,3 | -25,3 | -9,1 | -19,9 | -41,2 | -14,8 |
| 2021 | 49,8 | -9,4 | -11,6 | -3,8 | -18,9 | -23,3 | -7,6 |
| 2022 | 58,7 | -4,4 | -1,3 | -4,7 | -7,5 | -2,2 | -7,9 |
| 2023 | 50,4 | -1,8 | -1,0 | -4,6 | -3,5 | -2,0 | -9,2 |

Leitura: o subsídio se concentra em 2009 a 2015 (PSI, taxa fixa baixa, e TJLP bem abaixo do custo do Tesouro). Depois de 2018 a TLP aproxima a taxa do contrato do custo de mercado, e o subsídio cai perto de zero ou fica negativo. Ver o gráfico `outputs/figures/t12_subsidio_ano.png`.

## 3. Por indexador (2011–2023)

Onde está o subsídio. Taxa fixa (PSI) e TJLP eram bem mais baratas que o custo do Tesouro. A TLP foi desenhada para acompanhar o custo de mercado (a NTN-B). Por isso, no cenário NTN-B, o subsídio da TLP **sem o spread** (só o indexador contra a NTN-B) fica perto de zero (−R$ 1,3 bi), como a D-001a previa. **Com o spread** (a margem de risco e de trabalho do banco, somada à TLP), o contrato cobra mais que a NTN-B e o subsídio fica negativo: −R$ 29,8 bi (−14,3% do valor). Revisão T-13 (R-04), 16/12.

| Indexador | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B | Taxa média do contrato (% a.a.) |
|---|---|---|---|---|---|---|---|---|
| TAXA FIXA | 504,7 | 66,9 | 55,6 | 70,7 | 13,3 | 11,0 | 14,0 | 6,05 |
| TJLP | 481,0 | 42,2 | 17,1 | 33,9 | 8,8 | 3,6 | 7,0 | 8,98 |
| TJ462 | 79,8 | 2,9 | -0,1 | 1,7 | 3,7 | -0,1 | 2,1 | 10,21 |
| IPCA | 6,6 | 0,3 | 0,1 | 0,3 | 5,0 | 1,9 | 4,9 | 9,13 |
| SELIC | 90,0 | -7,5 | -8,6 | -6,3 | -8,4 | -9,6 | -7,0 | 13,39 |
| TLP | 208,3 | -35,2 | -55,6 | -29,8 | -16,9 | -26,7 | -14,3 | 11,32 |

## 4. Ranking por UF (2011–2023, empresas)

UF = a informada no contrato (não necessariamente onde o projeto acontece). Contratos com UF `IE` (não atribuível, D-011) ficam fora do ranking: R$ 4,7 bi de subsídio DPMFi sobre R$ 130 bi. Por habitante = subsídio total do período dividido pela população média do período (D-015).

| UF | Posição | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio DPMFi por habitante (R$) | % do valor, DPMFi | Selic (R$ bi) | NTN-B (R$ bi) |
|---|---|---|---|---|---|---|---|
| SP | 1 | 305,5 | 11,6 | 260 | 3,8 | 3,0 | 15,7 |
| PA | 2 | 67,6 | 9,6 | 1.160 | 14,1 | 0,2 | 5,6 |
| PR | 3 | 120,8 | 7,3 | 646 | 6,0 | 3,1 | 7,8 |
| MG | 4 | 119,1 | 5,2 | 250 | 4,3 | 0,1 | 5,4 |
| RS | 5 | 94,7 | 5,1 | 461 | 5,4 | 1,0 | 4,5 |
| SC | 6 | 78,1 | 4,0 | 564 | 5,2 | 2,0 | 4,1 |
| PE | 7 | 30,0 | 3,0 | 327 | 10,1 | 1,6 | 3,1 |
| BA | 8 | 70,7 | 2,6 | 181 | 3,7 | -0,8 | 2,0 |
| MS | 9 | 25,4 | 2,3 | 835 | 8,9 | 1,6 | 1,9 |
| CE | 10 | 22,8 | 2,2 | 248 | 9,7 | 1,8 | 2,2 |
| RJ | 11 | 97,4 | 1,9 | 114 | 2,0 | -2,6 | 3,1 |
| MT | 12 | 38,6 | 1,8 | 536 | 4,8 | 0,9 | 1,7 |
| GO | 13 | 29,9 | 1,6 | 239 | 5,4 | 0,8 | 1,6 |
| MA | 14 | 22,8 | 1,5 | 215 | 6,5 | 0,8 | 1,7 |
| ES | 15 | 16,9 | 1,0 | 249 | 5,7 | 0,4 | 1,0 |
| RO | 16 | 13,0 | 0,9 | 548 | 7,1 | -0,3 | 1,2 |
| RN | 17 | 28,5 | 0,9 | 260 | 3,1 | -1,0 | 1,2 |
| AP | 18 | 3,0 | 0,5 | 643 | 16,4 | 0,2 | 0,4 |
| DF | 19 | 8,2 | 0,5 | 170 | 5,9 | 0,3 | 0,7 |
| TO | 20 | 8,5 | 0,4 | 262 | 4,6 | 0,2 | 0,5 |
| AM | 21 | 6,8 | 0,4 | 91 | 5,3 | 0,2 | 0,4 |
| PI | 22 | 15,3 | 0,3 | 99 | 2,1 | -0,8 | 0,5 |
| SE | 23 | 3,1 | 0,1 | 65 | 4,6 | 0,1 | 0,2 |
| AL | 24 | 4,6 | 0,1 | 40 | 2,7 | -0,2 | 0,1 |
| PB | 25 | 6,9 | 0,0 | 9 | 0,5 | -0,6 | -0,1 |
| RR | 26 | 0,5 | 0,0 | 42 | 4,5 | 0,0 | 0,0 |
| AC | 27 | 1,4 | -0,0 | -25 | -1,5 | -0,1 | 0,0 |

## 5. Robustez (2011–2023)

A linha do saldo cheio até o fim mostra quanto pesa a premissa do saldo. É um contrafactual, não um limite superior: ela muda o peso de cada mês, e como há contratos com subsídio negativo, o total líquido pode subir ou cair (no cenário Selic, cai). O setor público (estados e municípios) entra só como teste (D-004).

| Versão | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) |
|---|---|---|---|---|
| Principal (empresas; saldo cai na amortização) | 1.370,4 | 69,7 | 8,5 | 70,5 |
| Saldo cheio até o fim ("valor × prazo"), contrafactual | 1.370,4 | 101,5 | 7,9 | 103,0 |
| Sem spread (só o indexador contra o custo do Tesouro) | 1.370,4 | 165,3 | 109,5 | 166,5 |
| Com o setor público (D-004, robustez) | 1.588,5 | 108,4 | 29,3 | 105,9 |
| Só o setor público | 218,0 | 38,8 | 20,8 | 35,4 |

## 6. Premissas, falhas e limites

1. **DESCRITIVO.** É uma estimativa do custo para o Tesouro, não o efeito do crédito na economia. Não há razão custo por emprego (D-011).
2. **Visão na contratação (D-023).** As taxas do mês da contratação valem pela vida inteira do contrato. Se depois a Selic caiu, o custo realizado foi menor; se subiu, maior. É o padrão de "subsídio na concessão".
3. **Saldo (D-023).** Liberação inteira no mês da contratação, carência só com juros e amortização constante. A base não traz o cronograma real de liberações e pagamentos. O contrafactual com saldo cheio (seção 5) mostra o peso dessa premissa.
4. **Taxa do contrato (D-027).** Indexador + juros, somados, como define o dicionário do BNDES (p. 1). Na TAXA FIXA, `juros` é a taxa cheia (confirmado no mesmo dicionário, p. 1, na T-30). TJ462 = TJLP + 1% a.a. O spread (`juros`) inclui a margem de risco do BNDES e, nas indiretas, a remuneração do banco repassador. Ele paga risco e trabalho, não é ganho do Tesouro, e por isso faz o subsídio parecer **menor** (e negativo na era da TLP). A versão sem spread (resumo e seção 5) mostra o tamanho disso.
5. **Custo de oportunidade.** A DPMFi mede bem o custo do dinheiro que o Tesouro emprestou ao BNDES. Para recursos do FAT ou próprios do banco, é uma premissa (D-001a). A troca de metodologia da DPMFi em jan/2021 está marcada na tabela de juros.
6. **Inflação esperada (D-023).** Focus do BCB, IPCA 12 meses à frente, usado para TLP, IPCA e NTN-B, mesmo em contratos longos.
7. **Cobertura (D-023, D-027).** Com a TJ462, a conta cobre 94,0% do valor. Moeda estrangeira e outros códigos continuam fora (seção 1). A conferência de que o 1% da TJ462 não está em `juros` usa só as células com contratos dos dois indexadores; nas demais, é premissa.
8. **Risco de crédito não entra.** Calote e perdas esperadas não estão na conta; o spread cobrado em parte cobre esse risco.
9. **UF do contrato.** Pode ser a sede do cliente, não o local do investimento (D-011).
10. **Calibração (D-027).** Feita como ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa (seção logo depois da 0). Ela mostra se a ordem de grandeza e o desenho no tempo fazem sentido; não prova que o nosso número está certo.
