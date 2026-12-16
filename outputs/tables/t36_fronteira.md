# T-36: fronteira de eficiência por UF (Opção B)

> Rótulo: **DESCRITIVO**, não causal. Período 2011–2023, cenário DPMFi, R$ de 2024. Gerado por `src/t36_fronteira.py` a partir de `t12_custo_fiscal.csv` (ranking por UF) e `painel_uf_ano.csv`.

## O que o gráfico pergunta
Para cada estado: quanto o subsídio custou por R$ 1 mil emprestado (eixo x) e quanto a economia do estado cresceu por ano (eixo y). A mediana de cada eixo divide os 27 estados em quatro grupos.

**Isto não é causa.** O painel (T-25) não encontrou efeito do crédito no emprego nem no PIB. Um estado pode crescer muito por causa de soja, petróleo ou minério, sem relação com o BNDES. O gráfico só mostra **onde o subsídio merece explicação**: no quadrante "caro e cresce pouco", o Tesouro pagou acima da mediana por real emprestado e a economia cresceu abaixo da mediana. Pode haver boas razões (um projeto de infraestrutura de prazo longo, por exemplo), mas é ali que alguém deveria perguntar.

Analogia: é como comparar lojas de uma rede pelo desconto médio que deram e pelo crescimento das vendas. Quem dá muito desconto e vende pouco não está necessariamente errando, mas é a primeira loja que o gerente visita.

## Como cada eixo foi medido

- **Subsídio por R$ 1 mil emprestado:** subsídio ÷ valor desembolsado dos contratos com custo calculado, 2011–2023, cenário DPMFi, só empresas (T-12b, D-027). Numerador e denominador vêm da mesma base (contratos). UF `IE` fora (D-011).
- **Crescimento médio anual:** de 2010 para 2023, média das 13 variações anuais em log, convertida para %. Emprego formal da RAIS (D-006); PIB real pelo IPCA (D-007).
- **Medianas:** subsídio R$ 51,7 por R$ 1 mil; emprego 2,11% a.a.; PIB real 2,58% a.a. A UF exatamente na mediana fica do lado "barato" ou "cresce muito" (regra fixada antes de olhar o gráfico).

## Resultado

- **Caro e cresce pouco no emprego e no PIB ao mesmo tempo:** PE, DF, ES, RS.
- **Quais resistem às conferências** (emprego até 2021 e PIB em volume): PE, ES, RS; DF sai em alguma delas.
- Caro e cresce pouco só no emprego: PR, RO; só no PIB: AM, CE.
- **Não há padrão entre custo e crescimento:** correlação de postos (Spearman) entre subsídio por R$ 1 mil e crescimento: 0,13 no emprego e 0,10 no PIB. Estados caros não cresceram nem mais nem menos que os baratos, o que é coerente com o nulo da T-25.

## Os quatro quadrantes

| Quadrante | Emprego formal | PIB real (IPCA) |
|---|---|---|
| caro e cresce pouco | PE, RO, PR, DF, ES, RS | PE, CE, DF, ES, RS, AM |
| caro e cresce muito | AP, PA, CE, MS, MA, GO, AM | AP, PA, MS, RO, MA, PR, GO |
| barato e cresce pouco | SE, MG, SP, BA, RN, RJ, PB | SE, MG, SP, BA, RN, RJ, PB |
| barato e cresce muito | SC, MT, TO, RR, AL, PI, AC | SC, MT, TO, RR, AL, PI, AC |

UFs em ordem decrescente de subsídio por R$ 1 mil.

## Tabela por UF

| UF | Região | Subsídio por R$ 1 mil | Emprego (% a.a.) | PIB real (% a.a.) | Quadrante (emprego) | Quadrante (PIB) |
|---|---|---:|---:|---:|---|---|
| AP | Norte | R$ 163,9 | 2,98 | 3,63 | caro e cresce muito | caro e cresce muito |
| PA | Norte | R$ 141,4 | 2,88 | 2,84 | caro e cresce muito | caro e cresce muito |
| PE | Nordeste | R$ 101,1 | 1,67 | 2,05 | caro e cresce pouco | caro e cresce pouco |
| CE | Nordeste | R$ 97,1 | 2,11 | 2,44 | caro e cresce muito | caro e cresce pouco |
| MS | Centro-Oeste | R$ 89,0 | 3,06 | 4,73 | caro e cresce muito | caro e cresce muito |
| RO | Norte | R$ 70,9 | 0,62 | 3,14 | caro e cresce pouco | caro e cresce muito |
| MA | Nordeste | R$ 64,8 | 2,96 | 3,20 | caro e cresce muito | caro e cresce muito |
| PR | Sul | R$ 60,3 | 2,04 | 2,58 | caro e cresce pouco | caro e cresce muito |
| DF | Centro-Oeste | R$ 59,0 | 0,68 | 1,32 | caro e cresce pouco | caro e cresce pouco |
| ES | Sudeste | R$ 57,4 | 1,80 | 1,08 | caro e cresce pouco | caro e cresce pouco |
| GO | Centro-Oeste | R$ 54,5 | 2,70 | 3,03 | caro e cresce muito | caro e cresce muito |
| RS | Sul | R$ 54,1 | 1,07 | 1,79 | caro e cresce pouco | caro e cresce pouco |
| AM | Norte | R$ 52,7 | 2,27 | 1,69 | caro e cresce muito | caro e cresce pouco |
| SC | Sul | R$ 51,7 | 2,60 | 3,49 | barato e cresce muito | barato e cresce muito |
| MT | Centro-Oeste | R$ 47,8 | 4,50 | 6,46 | barato e cresce muito | barato e cresce muito |
| TO | Norte | R$ 46,4 | 3,90 | 4,77 | barato e cresce muito | barato e cresce muito |
| SE | Nordeste | R$ 45,5 | 1,56 | 0,57 | barato e cresce pouco | barato e cresce pouco |
| RR | Norte | R$ 45,5 | 3,69 | 4,49 | barato e cresce muito | barato e cresce muito |
| MG | Sudeste | R$ 43,3 | 1,49 | 2,00 | barato e cresce pouco | barato e cresce pouco |
| SP | Sudeste | R$ 38,0 | 1,35 | 1,69 | barato e cresce pouco | barato e cresce pouco |
| BA | Nordeste | R$ 37,4 | 1,84 | 2,07 | barato e cresce pouco | barato e cresce pouco |
| RN | Nordeste | R$ 30,6 | 1,43 | 2,13 | barato e cresce pouco | barato e cresce pouco |
| AL | Nordeste | R$ 27,2 | 2,16 | 3,41 | barato e cresce muito | barato e cresce muito |
| PI | Nordeste | R$ 21,2 | 3,07 | 4,16 | barato e cresce muito | barato e cresce muito |
| RJ | Sudeste | R$ 19,9 | 0,48 | 1,54 | barato e cresce pouco | barato e cresce pouco |
| PB | Nordeste | R$ 5,4 | 1,62 | 2,35 | barato e cresce pouco | barato e cresce pouco |
| AC | Norte | R$ -15,5 | 2,79 | 3,03 | barato e cresce muito | barato e cresce muito |

## Conferências e limites

- **Outro denominador.** Com o crédito da base mensal (o do painel e da T-35) no lugar do valor dos contratos, a ordem dos estados fica parecida, mas não igual (Spearman 0,81): a base mensal inclui setor público e não tem `IE`.
- **Quebra da RAIS (D-013).** Com o emprego só até 2021, mudam de quadrante: PR, AM, AL, PB.
- **PIB em volume (D-015).** Com o PIB em volume no lugar do PIB pelo IPCA, mudam de quadrante: PA, RO, PR, DF, AM, PB.
- **Mediana é régua relativa.** Metade dos estados sempre fica acima. "Caro" quer dizer caro **perto dos outros estados**, não caro em termos absolutos.
- **UF do contrato.** É a UF informada no contrato, não necessariamente onde o projeto acontece (D-011).
- **Subsídio negativo (AC).** O contrato médio cobrou mais que o custo do Tesouro; não é erro (D-023).
- **Sem causa.** Crescimento depende de preços de commodities, demografia, investimento público e muito mais. Nada aqui diz que o subsídio causou (ou deixou de causar) crescimento.
