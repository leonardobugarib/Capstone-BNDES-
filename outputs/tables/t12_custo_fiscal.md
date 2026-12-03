# T-12: custo fiscal (subsídio implícito) dos contratos do BNDES, 2002 a 2023

> Gerado por `src/fiscal_cost.py` em 2026-12-03. **DESCRITIVO**: uma estimativa contábil de quanto o crédito do BNDES custou ao Tesouro, não um efeito causal. Regras: D-001, D-001a (três cenários sempre juntos), D-004, D-007, D-011, D-014 e D-023. Análise separada do modelo de emprego (D-011): aqui não há razão custo por emprego.

## Resumo em uma tela

**A pergunta.** Quanto o Tesouro deixou de ganhar ao emprestar, via BNDES, mais barato do que o próprio custo de captação? Analogia: um pai que pega dinheiro no banco a 12% ao ano e empresta ao filho a 7%. O custo para o pai é a diferença, 5% ao ano sobre o saldo, enquanto o filho estiver devendo.

**Como.** Para cada contrato: (custo de oportunidade do Tesouro − taxa do contrato) × saldo devedor, mês a mês, trazido a valor presente na data da contratação. O custo de oportunidade tem três versões (D-001a): **DPMFi** (o custo médio a que o Tesouro emitiu dívida nos 12 meses anteriores; é a régua oficial do Tesouro e a principal), **Selic** (juro de curto prazo; costuma ser o teto) e **NTN-B de 5 anos** (juro real de longo prazo mais a inflação esperada).

**Manchete (2011 a 2023, empresas, cenário DPMFi).** Contratos com R$ 1.291 bi desembolsados (R$ de 2024) geraram um subsídio de **R$ 61 bi**, ou **4,7% do valor emprestado**. Nos outros cenários: Selic R$ 2 bi (0,2%); NTN-B R$ 63 bi (4,9%).

**Por que esse tamanho.** Em média, o contrato cobrava 8,7% ao ano, enquanto o Tesouro captava a 10,4% (DPMFi). O prazo médio foi de 9,6 anos, mas o saldo cai durante a amortização.

| Cenário | Subsídio 2011–2023 (R$ bi de 2024) | % do valor | Teto: saldo cheio até o fim (R$ bi) | Taxa média do contrato (% a.a.) | Custo de oportunidade médio (% a.a.) |
|---|---|---|---|---|---|
| DPMFi (principal) | 60,6 | 4,7 | 88,4 | 8,65 | 10,40 |
| Selic | 2,2 | 0,2 | -1,2 | 8,65 | 9,43 |
| NTN-B 5 anos | 62,7 | 4,9 | 91,9 | 8,65 | 10,45 |

**Atenção: o total líquido esconde dois períodos opostos.** Até 2017 os contratos (PSI, TJLP) cobravam menos que o custo do Tesouro. A partir de 2018, com a TLP, a taxa do contrato passa a ficar **acima** do custo do Tesouro, porque inclui o spread: a margem que o BNDES e o banco repassador cobram pelo risco de calote e pelo trabalho. Esse spread não é lucro do Tesouro; é o preço do risco. Por isso mostramos também a versão **sem spread** (só o indexador contra o custo do Tesouro), que isola a parte que é política de juros.

| Período | Desembolsado (R$ bi) | DPMFi | Selic | NTN-B | DPMFi sem spread | Selic sem spread | NTN-B sem spread |
|---|---|---|---|---|---|---|---|
| 2011–2017 | 947 | 106,8 | 73,0 | 103,0 | 162,1 | 130,9 | 159,2 |
| 2018–2023 | 344 | -46,2 | -70,7 | -40,3 | -6,3 | -28,1 | -1,1 |
| 2011–2023 | 1.291 | 60,6 | 2,2 | 62,7 | 155,8 | 102,9 | 158,1 |

Valores em R$ bi de 2024, empresas. "Sem spread" é robustez: a D-001 manda usar a taxa do contrato, que é a versão principal.

Período inteiro (2002–2023, só Selic e NTN-B têm cobertura antes de dez/2010): Selic R$ 87 bi; NTN-B R$ 138 bi (este só desde dez/2004).

## 1. O que entrou na conta (cobertura)

Reembolsável de 2002 a 2023: R$ 2.979 bi desembolsados (R$ de 2024), dos quais R$ 433 bi com o setor público (fora do principal pela D-004; entra na robustez, seção 5). Para empresas: R$ 2.546 bi.

| Situação | R$ bi de 2024 | % |
|---|---|---|
| calculado | 2.246,6 | 88,2 |
| fora: indexador sem fórmula | 299,7 | 11,8 |
| fora: taxa do indexador ausente no mês | 0,1 | 0,0 |

Indexadores fora da conta (D-023: sem fórmula verificada; nenhum valor inventado):

| Indexador | R$ bi de 2024 | % do valor das empresas |
|---|---|---|
| TJ462 | 146,4 | 5,75 |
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
| outros (16 códigos) | 0,0 | 0,00 |

As bases de operações não têm exportação (EXIM) nem Mercado de Capitais: esses itens só existem na base mensal de desembolsos (D-004, D-011).

## 2. Por ano de contratação

O subsídio fica no ano em que o contrato foi assinado, mesmo que o custo se espalhe pelos anos seguintes (visão na contratação, D-023). Antes de 2011 não há DPMFi (D-014) e antes de 2005 não há NTN-B: aparece "—".

| Ano | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B |
|---|---|---|---|---|---|---|---|
| 2002 | 61,8 | — | 11,7 | — | — | 18,9 | — |
| 2003 | 46,2 | — | 6,4 | — | — | 13,9 | — |
| 2004 | 59,1 | — | 2,8 | — | — | 4,8 | — |
| 2005 | 72,5 | — | 7,6 | 2,1 | — | 10,5 | 2,9 |
| 2006 | 93,2 | — | 7,6 | 6,8 | — | 8,1 | 7,3 |
| 2007 | 151,4 | — | 9,9 | 8,5 | — | 6,5 | 5,6 |
| 2008 | 142,4 | — | 14,1 | 18,3 | — | 9,9 | 12,8 |
| 2009 | 163,2 | — | 11,0 | 18,4 | — | 6,8 | 11,3 |
| 2010 | 166,2 | — | 13,9 | 20,7 | — | 8,4 | 12,5 |
| 2011 | 149,5 | 19,2 | 17,3 | 17,9 | 12,8 | 11,6 | 11,9 |
| 2012 | 231,1 | 31,9 | 5,2 | 18,3 | 13,8 | 2,3 | 7,9 |
| 2013 | 197,8 | 23,3 | 19,7 | 33,0 | 11,8 | 10,0 | 16,7 |
| 2014 | 177,6 | 22,4 | 22,1 | 28,6 | 12,6 | 12,5 | 16,1 |
| 2015 | 81,4 | 6,3 | 8,0 | 7,9 | 7,7 | 9,8 | 9,7 |
| 2016 | 47,5 | 3,5 | 3,6 | 0,9 | 7,3 | 7,6 | 1,9 |
| 2017 | 61,6 | 0,4 | -2,9 | -3,6 | 0,7 | -4,8 | -5,8 |
| 2018 | 74,8 | -10,3 | -16,9 | -8,3 | -13,7 | -22,6 | -11,0 |
| 2019 | 48,9 | -6,4 | -12,8 | -8,2 | -13,1 | -26,2 | -16,7 |
| 2020 | 61,4 | -12,8 | -25,9 | -9,6 | -20,8 | -42,2 | -15,6 |
| 2021 | 49,8 | -9,9 | -12,1 | -4,2 | -19,9 | -24,3 | -8,5 |
| 2022 | 58,7 | -4,9 | -1,7 | -5,1 | -8,3 | -3,0 | -8,7 |
| 2023 | 50,4 | -2,0 | -1,3 | -4,9 | -4,0 | -2,5 | -9,7 |

Leitura: o subsídio se concentra em 2009 a 2015 (PSI, taxa fixa baixa, e TJLP bem abaixo do custo do Tesouro). Depois de 2018 a TLP aproxima a taxa do contrato do custo de mercado, e o subsídio cai perto de zero ou fica negativo. Ver o gráfico `outputs/figures/t12_subsidio_ano.png`.

## 3. Por indexador (2011–2023)

Onde está o subsídio. Taxa fixa (PSI) e TJLP eram bem mais baratas que o custo do Tesouro; a TLP foi desenhada para acompanhar o custo de mercado (por isso, no cenário NTN-B, o subsídio da TLP fica perto de zero, como a D-001a previa).

| Indexador | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) | % do valor, DPMFi | % Selic | % NTN-B | Taxa média do contrato (% a.a.) |
|---|---|---|---|---|---|---|---|---|
| TAXA FIXA | 504,7 | 66,9 | 55,6 | 70,7 | 13,3 | 11,0 | 14,0 | 6,05 |
| TJLP | 481,0 | 39,2 | 14,0 | 30,8 | 8,2 | 2,9 | 6,4 | 9,16 |
| IPCA | 6,6 | 0,3 | 0,1 | 0,3 | 4,4 | 1,3 | 4,3 | 9,33 |
| SELIC | 90,0 | -8,3 | -9,4 | -7,1 | -9,2 | -10,4 | -7,9 | 13,75 |
| TLP | 208,3 | -37,5 | -58,0 | -32,1 | -18,0 | -27,9 | -15,4 | 11,56 |

## 4. Ranking por UF (2011–2023, empresas)

UF = a informada no contrato (não necessariamente onde o projeto acontece). Contratos com UF `IE` (não atribuível, D-011) ficam fora do ranking: R$ 2,7 bi de subsídio DPMFi sobre R$ 113 bi. Por habitante = subsídio total do período dividido pela população média do período (D-015).

| UF | Posição | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio DPMFi por habitante (R$) | % do valor, DPMFi | Selic (R$ bi) | NTN-B (R$ bi) |
|---|---|---|---|---|---|---|---|
| SP | 1 | 287,1 | 9,7 | 218 | 3,4 | 1,6 | 14,0 |
| PA | 2 | 66,8 | 9,1 | 1.109 | 13,7 | -0,2 | 5,1 |
| PR | 3 | 115,9 | 6,8 | 606 | 5,9 | 2,8 | 7,4 |
| RS | 4 | 89,9 | 4,6 | 417 | 5,1 | 0,7 | 4,2 |
| MG | 5 | 114,0 | 4,6 | 221 | 4,0 | -0,3 | 4,8 |
| SC | 6 | 75,0 | 3,8 | 526 | 5,0 | 1,7 | 3,9 |
| PE | 7 | 27,4 | 2,8 | 303 | 10,3 | 1,5 | 2,9 |
| MS | 8 | 24,9 | 2,1 | 792 | 8,6 | 1,5 | 1,8 |
| CE | 9 | 21,2 | 2,1 | 236 | 9,9 | 1,7 | 2,0 |
| BA | 10 | 67,0 | 2,1 | 144 | 3,1 | -1,2 | 1,5 |
| MT | 11 | 37,9 | 1,6 | 478 | 4,3 | 0,7 | 1,5 |
| GO | 12 | 28,7 | 1,5 | 223 | 5,3 | 0,8 | 1,5 |
| MA | 13 | 21,9 | 1,3 | 196 | 6,1 | 0,7 | 1,6 |
| RJ | 14 | 87,2 | 1,1 | 66 | 1,3 | -2,8 | 2,5 |
| ES | 15 | 16,0 | 0,9 | 233 | 5,6 | 0,3 | 0,9 |
| RO | 16 | 12,9 | 0,8 | 493 | 6,5 | -0,4 | 1,1 |
| RN | 17 | 27,9 | 0,6 | 191 | 2,3 | -1,2 | 1,0 |
| AP | 18 | 2,9 | 0,5 | 625 | 16,1 | 0,2 | 0,4 |
| DF | 19 | 7,9 | 0,4 | 157 | 5,7 | 0,3 | 0,7 |
| TO | 20 | 8,0 | 0,4 | 245 | 4,6 | 0,2 | 0,5 |
| AM | 21 | 6,2 | 0,3 | 84 | 5,3 | 0,2 | 0,3 |
| PI | 22 | 15,2 | 0,2 | 66 | 1,4 | -1,0 | 0,4 |
| SE | 23 | 2,9 | 0,1 | 60 | 4,6 | 0,1 | 0,2 |
| AL | 24 | 4,4 | 0,1 | 33 | 2,4 | -0,2 | 0,1 |
| RR | 25 | 0,5 | 0,0 | 40 | 4,4 | 0,0 | 0,0 |
| PB | 26 | 6,5 | 0,0 | 0 | 0,0 | -0,6 | -0,2 |
| AC | 27 | 1,4 | -0,0 | -34 | -2,1 | -0,1 | 0,0 |

## 5. Robustez (2011–2023)

O teto mostra quanto a premissa do saldo pesa: se ninguém amortizasse antes do fim, o subsídio seria maior. O setor público (estados e municípios) entra só como teste (D-004).

| Versão | Desembolsado (R$ bi) | Subsídio DPMFi (R$ bi) | Subsídio Selic (R$ bi) | Subsídio NTN-B (R$ bi) |
|---|---|---|---|---|
| Principal (empresas; saldo cai na amortização) | 1.290,6 | 60,6 | 2,2 | 62,7 |
| Teto: saldo cheio até o fim ("valor × prazo") | 1.290,6 | 88,4 | -1,2 | 91,9 |
| Sem spread (só o indexador contra o custo do Tesouro) | 1.290,6 | 155,8 | 102,9 | 158,1 |
| Com o setor público (D-004, robustez) | 1.486,1 | 96,4 | 21,6 | 95,8 |
| Só o setor público | 195,5 | 35,7 | 19,4 | 33,1 |

## 6. Premissas, falhas e limites

1. **DESCRITIVO.** É uma estimativa do custo para o Tesouro, não o efeito do crédito na economia. Não há razão custo por emprego (D-011).
2. **Visão na contratação (D-023).** As taxas do mês da contratação valem pela vida inteira do contrato. Se depois a Selic caiu, o custo realizado foi menor; se subiu, maior. É o padrão de "subsídio na concessão".
3. **Saldo (D-023).** Liberação inteira no mês da contratação, carência só com juros e amortização constante. A base não traz o cronograma real de liberações e pagamentos. O teto (seção 5) mostra o tamanho dessa premissa.
4. **Taxa do contrato.** (1 + indexador) × (1 + juros) − 1. Na TAXA FIXA, `juros` é tratado como a taxa cheia (premissa conferida nos dados: a mediana segue as taxas do PSI, como 3% em 2013, e depois as de mercado; falta confirmação no dicionário do BNDES). O spread (`juros`) inclui a margem de risco do BNDES e, nas indiretas, a remuneração do banco repassador. Ele paga risco e trabalho, não é ganho do Tesouro, e por isso faz o subsídio parecer **menor** (e negativo na era da TLP). A versão sem spread (resumo e seção 5) mostra o tamanho disso.
5. **Custo de oportunidade.** A DPMFi mede bem o custo do dinheiro que o Tesouro emprestou ao BNDES. Para recursos do FAT ou próprios do banco, é uma premissa (D-001a). A troca de metodologia da DPMFi em jan/2021 está marcada na tabela de juros.
6. **Inflação esperada (D-023).** Focus do BCB, IPCA 12 meses à frente, usado para TLP, IPCA e NTN-B, mesmo em contratos longos.
7. **Cobertura (D-023).** TJ462, moeda estrangeira e outros códigos ficam fora (seção 1). TJ462 é quase todo de 2009 a 2012, a fase mais subsidiada: o total de 2009–2012 está subestimado.
8. **Risco de crédito não entra.** Calote e perdas esperadas não estão na conta; o spread cobrado em parte cobre esse risco.
9. **UF do contrato.** Pode ser a sede do cliente, não o local do investimento (D-011).
10. **Calibração (D-001) ainda não feita.** Os números oficiais do Tesouro (Boletim de Subsídios) estão só em PDF e medem outra coisa (o subsídio dos empréstimos do Tesouro ao BNDES e a equalização do PSI, ano a ano, não o subsídio na concessão de cada contrato). A comparação de ordem de grandeza depende de extrair essa série (tarefa do Perplexity).
