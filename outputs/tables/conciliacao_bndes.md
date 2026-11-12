# Conciliação do BNDES: o que entra e o que fica fora (D-004)

> Gerado por `src/reconcile.py`. **DESCRITIVO.** Valores nominais em R$ bilhões. Responde à revisão do Perplexity de 2026-11-12.

## 1. Desembolsos mensais, por categoria da D-004

Desembolso é o dinheiro que efetivamente saiu. A base mensal não tem natureza do cliente, então o setor público **não** pode ser separado aqui; a separação é só por produto.

| Ano | Total | crédito elegível | exportação (fora) | mercado de capitais (fora do principal) | não reembolsável (fora) | % elegível |
|---|---|---|---|---|---|---|
| 2002 | 37,4 | 24,7 | 11,8 | 0,8 | 0,1 | 66,1% |
| 2003 | 33,5 | 20,6 | 11,9 | 1,0 | 0,1 | 61,4% |
| 2004 | 39,8 | 28,1 | 11,1 | 0,6 | 0,0 | 70,4% |
| 2005 | 47,0 | 30,9 | 14,0 | 2,0 | 0,1 | 65,7% |
| 2006 | 51,3 | 34,0 | 13,9 | 3,4 | 0,1 | 66,2% |
| 2007 | 64,9 | 53,3 | 8,1 | 3,5 | 0,1 | 82,1% |
| 2008 | 90,9 | 67,5 | 12,8 | 10,5 | 0,1 | 74,3% |
| 2009 | 136,4 | 111,9 | 15,6 | 8,7 | 0,1 | 82,0% |
| 2010 | 168,4 | 115,8 | 19,7 | 32,7 | 0,2 | 68,8% |
| 2011 | 138,9 | 122,7 | 11,4 | 4,5 | 0,3 | 88,4% |
| 2012 | 156,0 | 140,1 | 10,9 | 4,6 | 0,4 | 89,8% |
| 2013 | 190,4 | 171,2 | 15,3 | 3,5 | 0,4 | 89,9% |
| 2014 | 187,8 | 171,2 | 10,3 | 5,6 | 0,7 | 91,2% |
| 2015 | 135,9 | 125,8 | 6,8 | 2,9 | 0,4 | 92,6% |
| 2016 | 88,3 | 71,6 | 14,8 | 1,4 | 0,4 | 81,1% |
| 2017 | 70,8 | 66,7 | 3,0 | 0,6 | 0,5 | 94,3% |
| 2018 | 69,3 | 64,0 | 4,2 | 0,7 | 0,4 | 92,3% |
| 2019 | 55,3 | 52,3 | 1,8 | 1,0 | 0,2 | 94,5% |
| 2020 | 64,9 | 58,3 | 5,9 | 0,4 | 0,3 | 89,8% |
| 2021 | 64,3 | 58,7 | 2,6 | 2,7 | 0,3 | 91,4% |
| 2022 | 97,5 | 88,4 | 3,3 | 5,5 | 0,3 | 90,7% |
| 2023 | 114,4 | 88,2 | 8,8 | 17,3 | 0,2 | 77,1% |
| **2002–2023** | **2.103,4** | **1.766,0** | **217,8** | **114,0** | **5,6** | **84,0%** |

## 2. Operações contratadas, por escopo da D-004 e por UF atribuível

Valor contratado é a promessa no contrato (pode ser liberado ao longo de vários anos). Aqui dá para separar o setor público. A coluna **sem UF atribuível** é o valor com `uf = IE`, que fica fora de qualquer estado até o BNDES definir o que a sigla significa.

| Ano | Contratado | Principal (empresas) | Robustez (setor público) | Não reembolsável | Sem UF atribuível (IE) | % IE |
|---|---|---|---|---|---|---|
| 2002 | 22,3 | 19,5 | 2,8 | 0,0 | 0,2 | 1,1% |
| 2003 | 18,5 | 16,1 | 2,4 | 0,0 | 0,5 | 2,8% |
| 2004 | 24,1 | 22,4 | 1,5 | 0,1 | 0,3 | 1,2% |
| 2005 | 30,7 | 28,0 | 2,7 | 0,0 | 1,2 | 3,9% |
| 2006 | 42,8 | 39,9 | 2,8 | 0,1 | 5,4 | 12,6% |
| 2007 | 71,7 | 65,7 | 5,9 | 0,1 | 6,6 | 9,3% |
| 2008 | 70,8 | 65,5 | 5,1 | 0,2 | 7,6 | 10,7% |
| 2009 | 138,4 | 100,3 | 37,9 | 0,2 | 24,1 | 17,4% |
| 2010 | 121,5 | 96,4 | 24,6 | 0,5 | 8,1 | 6,6% |
| 2011 | 119,0 | 101,8 | 16,9 | 0,4 | 12,7 | 10,7% |
| 2012 | 193,5 | 150,4 | 42,6 | 0,4 | 28,8 | 14,9% |
| 2013 | 156,8 | 122,4 | 33,6 | 0,9 | 17,0 | 10,8% |
| 2014 | 136,5 | 116,2 | 19,6 | 0,8 | 5,4 | 4,0% |
| 2015 | 64,0 | 59,5 | 4,0 | 0,5 | 3,9 | 6,1% |
| 2016 | 41,1 | 37,3 | 3,4 | 0,4 | 4,6 | 11,3% |
| 2017 | 53,4 | 46,3 | 6,8 | 0,2 | 9,6 | 18,1% |
| 2018 | 68,6 | 65,5 | 2,4 | 0,7 | 15,2 | 22,2% |
| 2019 | 40,5 | 39,8 | 0,6 | 0,1 | 3,7 | 9,1% |
| 2020 | 54,0 | 52,8 | 1,0 | 0,2 | 3,8 | 7,0% |
| 2021 | 52,9 | 45,7 | 6,9 | 0,2 | 8,0 | 15,1% |
| 2022 | 81,2 | 78,2 | 2,4 | 0,6 | 13,8 | 17,0% |
| 2023 | 77,9 | 74,4 | 3,2 | 0,3 | 7,2 | 9,2% |
| **2002–2023** | **1.680,3** | **1.444,2** | **229,0** | **7,0** | **187,8** | **11,2%** |

## 3. Desembolsado x contratado, ano a ano

As duas bases medem coisas diferentes (liberação x contrato), então não precisam bater. A tabela mostra o tamanho da diferença, que é o que a revisão pediu.

| Ano | Desembolsado total | Desembolsado elegível | Contratado (operações) | Contratado / Desemb. elegível |
|---|---|---|---|---|
| 2002 | 37,4 | 24,7 | 22,3 | 90,2% |
| 2003 | 33,5 | 20,6 | 18,5 | 90,0% |
| 2004 | 39,8 | 28,1 | 24,1 | 85,9% |
| 2005 | 47,0 | 30,9 | 30,7 | 99,4% |
| 2006 | 51,3 | 34,0 | 42,8 | 126,1% |
| 2007 | 64,9 | 53,3 | 71,7 | 134,5% |
| 2008 | 90,9 | 67,5 | 70,8 | 104,9% |
| 2009 | 136,4 | 111,9 | 138,4 | 123,7% |
| 2010 | 168,4 | 115,8 | 121,5 | 104,9% |
| 2011 | 138,9 | 122,7 | 119,0 | 97,0% |
| 2012 | 156,0 | 140,1 | 193,5 | 138,1% |
| 2013 | 190,4 | 171,2 | 156,8 | 91,6% |
| 2014 | 187,8 | 171,2 | 136,5 | 79,7% |
| 2015 | 135,9 | 125,8 | 64,0 | 50,9% |
| 2016 | 88,3 | 71,6 | 41,1 | 57,5% |
| 2017 | 70,8 | 66,7 | 53,4 | 80,0% |
| 2018 | 69,3 | 64,0 | 68,6 | 107,2% |
| 2019 | 55,3 | 52,3 | 40,5 | 77,5% |
| 2020 | 64,9 | 58,3 | 54,0 | 92,7% |
| 2021 | 64,3 | 58,7 | 52,9 | 90,0% |
| 2022 | 97,5 | 88,4 | 81,2 | 91,8% |
| 2023 | 114,4 | 88,2 | 77,9 | 88,3% |
| **2002–2023** | **2.103,4** | **1.766,0** | **1.680,3** | **95,1%** |

**Leitura:** as bases de operações cobrem só o crédito contratado (FINEM, FINAME, Automático etc.). Ficam de fora delas o Cartão BNDES, a exportação (EXIM) e o Mercado de Capitais, que aparecem apenas na base mensal. Por isso a comparação certa é com o desembolso **elegível**, e aí as duas bases ficam próximas no acumulado. As diferenças ano a ano vêm do descasamento temporal (o contrato é assinado num ano e o dinheiro sai nos seguintes) e do Cartão BNDES. Isso confirma que o subsídio calculado sobre contratos e a exposição medida por desembolsos precisam ser alinhados por uma decisão (D-011, proposta).
