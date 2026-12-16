# T-38: para quem foi o subsídio? Porte da empresa e forma de apoio

> Gerado por `src/t38_subsidio_porte.py` em 2026-12-16. **DESCRITIVO**: quanto do subsídio estimado (T-12b, cenário DPMFi, R$ de 2024, empresas) foi para cada grupo. A coluna da literatura resume **outros estudos** (`research/literature_review.md`); não é uma estimativa nossa de efeito.

## Resumo em uma tela

- **Em 2011–2017, 44% do subsídio (R$ 49,3 bi) foi para grandes empresas em operações diretas**, o grupo em que a literatura acha efeito nulo. Esse grupo levou 38% do crédito: recebeu mais subsídio que crédito, porque cada R$ 1 mil emprestado a ele custou R$ 127 ao Tesouro.
- **Onde a literatura acha efeito positivo** (MPME atendidas por bancos repassadores): 25% do subsídio de 2011–2017 (R$ 28,1 bi) e 29% do crédito.
- **Onde ela acha efeito nulo** (grandes, em operação direta ou indireta não automática): 51% do subsídio (R$ 57,8 bi).
- **Grandes empresas, todas as formas:** 74% do subsídio de 2011–2017.
- **Desde 2018 o sinal se inverte** em todos os grupos: com a TLP, o contrato mais o spread passa a cobrar acima do custo do Tesouro. Em 2018–2023, as grandes em operação direta respondem por 67% desse excedente.

**Por que isso importa.** O painel não acha efeito do crédito no emprego nem no PIB do estado. A literatura acha efeito numa fatia específica: empresas pequenas atendidas pelos bancos. Se a maior parte do subsídio foi para a fatia em que ninguém acha efeito, um total perto de zero no estado é o esperado. E a política tem onde melhorar sem gastar mais: concentrar o subsídio onde há evidência.

## Como foi feito

- **Mesmo cálculo da T-12b**, contrato a contrato: (custo de captação do Tesouro − taxa do contrato) × saldo devedor, mês a mês, trazido a valor presente na contratação. Cenário DPMFi (principal). Só empresas e só contratos com custo calculado: a mesma base da manchete.
- **Porte:** a classificação do próprio BNDES (`porte_do_cliente`, pela receita bruta anual). MPME = micro + pequena + média.
- **Forma de apoio:** *direta* = o BNDES empresta à empresa; *indireta não automática* = um banco repassa, com análise do BNDES caso a caso; *indireta automática* = o banco repassa por linhas padronizadas (nesta base: Finame, BNDES Automático e Crédito Rural; o Cartão BNDES não está nela), sem análise prévia do BNDES.
- **Subsídio por R$ 1 mil** = subsídio ÷ crédito do grupo × 1.000. Positivo: o Tesouro deixou de ganhar; negativo: o contrato cobrou acima do custo do Tesouro.
- **% do subsídio** = parte do subsídio líquido do período. Em 2018–2023 o total é negativo e todos os grupos também; ali, a % é a parte de cada grupo no excedente cobrado.

## 2011–2017

| Grupo | Crédito (R$ bi) | % do crédito | Subsídio (R$ bi) | % do subsídio | Subsídio por R$ 1 mil | O que a literatura acha |
|---|---:|---:|---:|---:|---:|---|
| MPME · direta | 7,0 | 0,7% | 1,1 | 1,0% | R$ 162 | **misto**: Nenhum estudo isola MPME em operação direta: o porte sugere efeito, a forma direta é nula no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta automática | 300,4 | 29,3% | 28,0 | 24,8% | R$ 93 | **positivo**: Efeito positivo no emprego da firma, de +1,4% a +5,8% (avaliação BNDES/Sebrae; Martini et al.; Grimaldi et al., 2018), e no PIB municipal pelo crédito indireto (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta não automática | 1,3 | 0,1% | 0,1 | 0,1% | R$ 70 | **positivo**: Porte com efeito positivo nos estudos de firma, mas a evidência vem das linhas automáticas; grupo quase sem crédito. |
| Grandes · direta | 387,0 | 37,7% | 49,3 | 43,6% | R$ 127 | **nulo**: Sem efeito: Lazzarini et al. (2015) e Bonomo, Brito e Martins (2015) em grandes empresas; crédito direto não significativo no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| Grandes · indireta automática | 240,6 | 23,4% | 25,9 | 23,0% | R$ 108 | **misto**: Porte grande sem efeito nos estudos de firma (Bonomo, Brito e Martins, 2015), mas a forma indireta tem efeito no PIB municipal (Ehrl, Pereira e Zanchi, 2022) e o Finame gera R$ 0,73 de investimento por R$ 1 (Barboza e Vasconcelos, 2019). |
| Grandes · indireta não automática | 90,1 | 8,8% | 8,5 | 7,6% | R$ 95 | **nulo**: Financiamento não automático a firmas maiores: nulo (Gonçalves, 2013, na revisão de Barboza et al., 2023); grandes sem efeito (Bonomo, Brito e Martins, 2015). |
| *Grandes, todas as formas* | 717,7 | 69,9% | 83,8 | 74,1% | R$ 117 |  |
| *MPME, todas as formas* | 308,7 | 30,1% | 29,2 | 25,9% | R$ 95 |  |
| *Todos os portes, direta* | 394,0 | 38,4% | 50,4 | 44,6% | R$ 128 |  |
| *Todos os portes, indireta automática* | 541,0 | 52,7% | 53,9 | 47,7% | R$ 100 |  |
| *Todos os portes, indireta não automática* | 91,4 | 8,9% | 8,6 | 7,6% | R$ 95 |  |
| **Total** | 1.026,5 | 100,0% | 113,0 | 100,0% | R$ 110 |  |

## 2018–2023

| Grupo | Crédito (R$ bi) | % do crédito | Subsídio (R$ bi) | % do subsídio | Subsídio por R$ 1 mil | O que a literatura acha |
|---|---:|---:|---:|---:|---:|---|
| MPME · direta | 9,1 | 2,7% | -1,2 | 2,7% | −R$ 127 | **misto**: Nenhum estudo isola MPME em operação direta: o porte sugere efeito, a forma direta é nula no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta automática | 96,2 | 28,0% | -10,0 | 23,1% | −R$ 104 | **positivo**: Efeito positivo no emprego da firma, de +1,4% a +5,8% (avaliação BNDES/Sebrae; Martini et al.; Grimaldi et al., 2018), e no PIB municipal pelo crédito indireto (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta não automática | 0,1 | 0,0% | -0,0 | 0,0% | −R$ 100 | **positivo**: Porte com efeito positivo nos estudos de firma, mas a evidência vem das linhas automáticas; grupo quase sem crédito. |
| Grandes · direta | 180,5 | 52,5% | -29,1 | 67,2% | −R$ 161 | **nulo**: Sem efeito: Lazzarini et al. (2015) e Bonomo, Brito e Martins (2015) em grandes empresas; crédito direto não significativo no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| Grandes · indireta automática | 54,0 | 15,7% | -2,6 | 6,1% | −R$ 49 | **misto**: Porte grande sem efeito nos estudos de firma (Bonomo, Brito e Martins, 2015), mas a forma indireta tem efeito no PIB municipal (Ehrl, Pereira e Zanchi, 2022) e o Finame gera R$ 0,73 de investimento por R$ 1 (Barboza e Vasconcelos, 2019). |
| Grandes · indireta não automática | 4,0 | 1,2% | -0,4 | 0,8% | −R$ 91 | **nulo**: Financiamento não automático a firmas maiores: nulo (Gonçalves, 2013, na revisão de Barboza et al., 2023); grandes sem efeito (Bonomo, Brito e Martins, 2015). |
| *Grandes, todas as formas* | 238,5 | 69,3% | -32,1 | 74,1% | −R$ 135 |  |
| *MPME, todas as formas* | 105,5 | 30,7% | -11,2 | 25,9% | −R$ 106 |  |
| *Todos os portes, direta* | 189,6 | 55,1% | -30,3 | 69,9% | −R$ 160 |  |
| *Todos os portes, indireta automática* | 150,3 | 43,7% | -12,7 | 29,2% | −R$ 84 |  |
| *Todos os portes, indireta não automática* | 4,1 | 1,2% | -0,4 | 0,9% | −R$ 92 |  |
| **Total** | 344,0 | 100,0% | -43,3 | 100,0% | −R$ 126 |  |

## 2011–2023 (os dois períodos somados)

| Grupo | Crédito (R$ bi) | % do crédito | Subsídio (R$ bi) | % do subsídio | Subsídio por R$ 1 mil | O que a literatura acha |
|---|---:|---:|---:|---:|---:|---|
| MPME · direta | 16,1 | 1,2% | -0,0 | -0,0% | −R$ 2 | **misto**: Nenhum estudo isola MPME em operação direta: o porte sugere efeito, a forma direta é nula no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta automática | 396,7 | 28,9% | 18,0 | 25,8% | R$ 45 | **positivo**: Efeito positivo no emprego da firma, de +1,4% a +5,8% (avaliação BNDES/Sebrae; Martini et al.; Grimaldi et al., 2018), e no PIB municipal pelo crédito indireto (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta não automática | 1,5 | 0,1% | 0,1 | 0,1% | R$ 55 | **positivo**: Porte com efeito positivo nos estudos de firma, mas a evidência vem das linhas automáticas; grupo quase sem crédito. |
| Grandes · direta | 567,5 | 41,4% | 20,2 | 28,9% | R$ 36 | **nulo**: Sem efeito: Lazzarini et al. (2015) e Bonomo, Brito e Martins (2015) em grandes empresas; crédito direto não significativo no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| Grandes · indireta automática | 294,6 | 21,5% | 23,3 | 33,4% | R$ 79 | **misto**: Porte grande sem efeito nos estudos de firma (Bonomo, Brito e Martins, 2015), mas a forma indireta tem efeito no PIB municipal (Ehrl, Pereira e Zanchi, 2022) e o Finame gera R$ 0,73 de investimento por R$ 1 (Barboza e Vasconcelos, 2019). |
| Grandes · indireta não automática | 94,1 | 6,9% | 8,2 | 11,8% | R$ 87 | **nulo**: Financiamento não automático a firmas maiores: nulo (Gonçalves, 2013, na revisão de Barboza et al., 2023); grandes sem efeito (Bonomo, Brito e Martins, 2015). |
| *Grandes, todas as formas* | 956,2 | 69,8% | 51,6 | 74,1% | R$ 54 |  |
| *MPME, todas as formas* | 414,2 | 30,2% | 18,0 | 25,9% | R$ 43 |  |
| *Todos os portes, direta* | 583,6 | 42,6% | 20,1 | 28,9% | R$ 34 |  |
| *Todos os portes, indireta automática* | 691,3 | 50,4% | 41,3 | 59,2% | R$ 60 |  |
| *Todos os portes, indireta não automática* | 95,5 | 7,0% | 8,3 | 11,9% | R$ 87 |  |
| **Total** | 1.370,4 | 100,0% | 69,7 | 100,0% | R$ 51 |  |

## Por que um real emprestado a uma grande em operação direta custou mais

| Grupo | Taxa média do contrato (% a.a.) | Custo do Tesouro (% a.a.) | Prazo médio (anos) | Subsídio sem spread (R$ bi) |
|---|---:|---:|---:|---:|
| MPME · direta | 7,79 | 11,96 | 11,6 | 1,7 |
| MPME · indireta automática | 7,27 | 11,10 | 5,3 | 37,6 |
| MPME · indireta não automática | 9,26 | 10,91 | 9,1 | 0,2 |
| Grandes · direta | 8,01 | 11,16 | 11,6 | 81,3 |
| Grandes · indireta automática | 7,00 | 11,16 | 5,5 | 31,2 |
| Grandes · indireta não automática | 8,80 | 11,04 | 13,9 | 19,6 |

2011–2017. O subsídio por real cresce com a diferença entre o custo do Tesouro e a taxa do contrato **e** com o prazo: o mesmo desconto, cobrado por mais anos, custa mais. Médias ponderadas pelo valor.

## O que a literatura acha, grupo a grupo

| Grupo | Leitura | Estudos |
|---|---|---|
| MPME · indireta automática | a literatura acha efeito positivo | Efeito positivo no emprego da firma, de +1,4% a +5,8% (avaliação BNDES/Sebrae; Martini et al.; Grimaldi et al., 2018), e no PIB municipal pelo crédito indireto (Ehrl, Pereira e Zanchi, 2022). |
| MPME · indireta não automática | a literatura acha efeito positivo | Porte com efeito positivo nos estudos de firma, mas a evidência vem das linhas automáticas; grupo quase sem crédito. |
| MPME · direta | evidência mista ou ausente | Nenhum estudo isola MPME em operação direta: o porte sugere efeito, a forma direta é nula no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| Grandes · direta | a literatura acha efeito nulo | Sem efeito: Lazzarini et al. (2015) e Bonomo, Brito e Martins (2015) em grandes empresas; crédito direto não significativo no PIB municipal (Ehrl, Pereira e Zanchi, 2022). |
| Grandes · indireta não automática | a literatura acha efeito nulo | Financiamento não automático a firmas maiores: nulo (Gonçalves, 2013, na revisão de Barboza et al., 2023); grandes sem efeito (Bonomo, Brito e Martins, 2015). |
| Grandes · indireta automática | evidência mista ou ausente | Porte grande sem efeito nos estudos de firma (Bonomo, Brito e Martins, 2015), mas a forma indireta tem efeito no PIB municipal (Ehrl, Pereira e Zanchi, 2022) e o Finame gera R$ 0,73 de investimento por R$ 1 (Barboza e Vasconcelos, 2019). |

Resumo da literatura: efeito positivo em MPME e no crédito indireto; nulo em grandes e no crédito direto. Detalhe e links em `research/literature_review.md`.

## Conferências e limites

- **A soma bate com a T-12b:** diferença máxima de 0,000 R$ milhão em crédito e subsídio, nos três períodos.
- **Cobertura por grupo (2011–2023, parte do crédito com custo calculado):** Grandes · direta 91%; Grandes · indireta automática 99%; Grandes · indireta não automática 99%; MPME · direta 65%; MPME · indireta automática 99%; MPME · indireta não automática 100%. A MPME em operação direta tem a menor cobertura (mais contratos em moeda estrangeira ou indexadores sem fórmula).
- **O porte é o do BNDES**, na data do contrato, pela receita bruta. Uma empresa média pode pertencer a um grupo grande.
- **A literatura é de outros estudos**, com outros desenhos (firma, município). Não testamos aqui se o efeito existe em cada grupo; o nosso teste por porte (associação, H7) não achou efeito no emprego do estado nem para MPME nem para grandes.
- **Sem causa.** Esta tabela diz para onde foi o subsídio, não o que ele produziu.
