# T-35: para onde o crédito deveria ir? Um modelo PRESCRITIVO de alocação (D-029)

> Rótulo: **PRESCRITIVO**. Período 2011–2023, cenário DPMFi, R$ de 2024. Gerado por `src/prescritivo.py` a partir de `t33_painel_dados.csv`.

## A pergunta
O objetivo é o definido na D-029: cumprir uma meta de cobertura regional (crédito por habitante) ao menor custo fiscal (subsídio implícito). O modelo não estima efeitos em emprego ou PIB e não supõe que esses efeitos sejam zero. Ele responde só quanto custa cada regra de distribuição.

O painel (T-25) não encontrou associação distinguível de zero entre o crédito e o emprego ou o PIB dos estados, de modo que não há um efeito estimado para pôr no objetivo.

## Premissas

1. A taxa de subsídio de cada UF (subsídio ÷ crédito) fica fixa: é a mistura histórica de contratos do estado.
2. Absorção: cada UF recebe entre 50% e 150% do que tomou de fato.
3. Piso: cada UF recebe pelo menos 70% da média nacional por habitante. Quando o piso passa da banda de absorção, o piso vence (o estado é levado até lá).
4. Mesmo volume total: só redistribui.

**As restrições, por escrito (R-14).** Para cada UF i, com crédito observado c_i, população p_i e média nacional m = Σc ÷ Σp:

- limite inferior: x_i ≥ max{(1 − δ)·c_i ; α·m·p_i};
- limite superior: x_i ≤ max{(1 + δ)·c_i ; limite inferior};
- volume: Σx_i = Σc_i (igualdade);
- piso por região (só na política que o tem): para cada região, Σx_i ≥ fatia da população × Σc_i.

Ordem de precedência: o volume total e os pisos são obrigatórios. Se o piso por habitante de um estado passa do teto da banda, o teto sobe até o piso (o piso vence). O piso por região não afrouxa a banda: se não cabe nela, a política é inviável, e é por isso que ela aparece com δ = 100%. α e δ de cada política estão na tabela de resultados.

## Resultado

| Política | Banda de absorção (δ) | Piso por habitante (α) | Piso por região | Crédito total (R$ bi) | Subsídio (R$ bi) | Economia vs. hoje (R$ bi) | Mín. por hab. | Máx. por hab. | Máx ÷ mín |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Hoje (observado) | — | — | não | 2.047,8 | 64,9 | 0,0 | R$ 2.298 | R$ 26.070 | 11,3 |
| Siga a população | — | — | sim (por construção) | 2.047,8 | 66,2 | -1,2 | R$ 10.002 | R$ 10.002 | 1,0 |
| Menor custo, piso por habitante | ±50% | 70% da média | não | 2.047,8 | 58,8 | 6,1 | R$ 7.001 | R$ 39.106 | 5,6 |
| Menor custo, piso por região | ±100% | 70% da média | sim | 2.047,8 | 58,1 | 6,9 | R$ 7.001 | R$ 24.352 | 3,5 |

Em todas as políticas, o crédito total é o observado, R$ 2.047,77 bi (a soma por UF bate com o total, com diferença de menos de R$ 1 mil).

## Fatia de cada região (%)

| Região | População | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região |
|---|---:|---:|---:|---:|---:|
| Norte | 9 | 7 | 9 | 7 | 9 |
| Nordeste | 27 | 15 | 27 | 19 | 27 |
| Centro-Oeste | 8 | 12 | 8 | 16 | 8 |
| Sudeste | 42 | 41 | 42 | 46 | 42 |
| Sul | 14 | 24 | 14 | 12 | 14 |

## Alocação por UF (R-16)

Crédito de 2011–2023 em R$ bi de 2024. Taxa de subsídio = subsídio ÷ crédito do estado (cenário DPMFi), fixa em todas as políticas. As duas últimas colunas dizem em que restrição cada estado parou na solução de menor custo.

| UF | Região | População (mi) | Taxa de subsídio | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região | Situação (piso por hab., δ = ±50%) | Situação (piso por região, δ = ±100%) |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| AC | Norte | 0,84 | -0,5% | 4,6 | 8,4 | 6,9 | 9,2 | no limite superior da banda (150%) | no limite superior da banda (200%) |
| AM | Norte | 3,95 | 3,4% | 10,5 | 39,5 | 27,7 | 27,7 | piso acima da banda: o piso vence | piso acima da banda: o piso vence |
| AP | Norte | 0,76 | 8,4% | 5,8 | 7,6 | 5,3 | 5,3 | no piso por habitante | no piso por habitante |
| PA | Norte | 8,25 | 11,6% | 82,2 | 82,5 | 57,7 | 57,7 | no piso por habitante | no piso por habitante |
| RO | Norte | 1,68 | 3,2% | 28,8 | 16,8 | 14,4 | 36,0 | no limite inferior da banda (50%) | dentro da banda (124,9% do observado) |
| RR | Norte | 0,58 | 1,8% | 1,3 | 5,8 | 4,0 | 4,0 | piso acima da banda: o piso vence | piso acima da banda: o piso vence |
| TO | Norte | 1,50 | 2,2% | 17,7 | 15,0 | 26,6 | 35,5 | no limite superior da banda (150%) | no limite superior da banda (200%) |
| AL | Nordeste | 3,19 | 1,6% | 8,1 | 31,9 | 22,3 | 22,3 | piso acima da banda: o piso vence | piso acima da banda: o piso vence |
| BA | Nordeste | 14,57 | 2,8% | 94,2 | 145,7 | 102,0 | 188,4 | no piso por habitante | no limite superior da banda (200%) |
| CE | Nordeste | 8,92 | 5,7% | 38,5 | 89,2 | 62,4 | 62,4 | piso acima da banda: o piso vence | no piso por habitante |
| MA | Nordeste | 6,87 | 3,2% | 46,4 | 68,7 | 48,1 | 76,2 | no piso por habitante | dentro da banda (164,1% do observado) |
| PB | Nordeste | 3,98 | 0,3% | 12,4 | 39,8 | 27,9 | 27,9 | piso acima da banda: o piso vence | piso acima da banda: o piso vence |
| PE | Nordeste | 9,29 | 5,7% | 52,9 | 92,9 | 65,0 | 65,0 | no piso por habitante | no piso por habitante |
| PI | Nordeste | 3,29 | 1,8% | 18,4 | 32,9 | 27,6 | 36,8 | no limite superior da banda (150%) | no limite superior da banda (200%) |
| RN | Nordeste | 3,35 | 2,8% | 30,8 | 33,5 | 23,4 | 61,6 | no piso por habitante | no limite superior da banda (200%) |
| SE | Nordeste | 2,21 | 2,2% | 6,6 | 22,1 | 15,4 | 15,4 | piso acima da banda: o piso vence | piso acima da banda: o piso vence |
| DF | Centro-Oeste | 2,84 | 1,0% | 46,9 | 28,4 | 70,4 | 69,1 | no limite superior da banda (150%) | dentro da banda (147,4% do observado) |
| GO | Centro-Oeste | 6,79 | 2,7% | 60,8 | 67,9 | 91,3 | 47,5 | no limite superior da banda (150%) | no piso por habitante |
| MS | Centro-Oeste | 2,71 | 4,4% | 51,8 | 27,1 | 25,9 | 19,0 | no limite inferior da banda (50%) | no piso por habitante |
| MT | Centro-Oeste | 3,44 | 2,1% | 89,8 | 34,4 | 134,7 | 24,1 | no limite superior da banda (150%) | no piso por habitante |
| ES | Sudeste | 3,89 | 2,8% | 34,4 | 38,9 | 27,3 | 27,3 | no piso por habitante | no piso por habitante |
| MG | Sudeste | 20,67 | 2,8% | 186,4 | 206,7 | 144,7 | 144,7 | no piso por habitante | no piso por habitante |
| RJ | Sudeste | 17,03 | 1,0% | 188,6 | 170,3 | 283,0 | 377,0 | no limite superior da banda (150%) | dentro da banda (199,9% do observado) |
| SP | Sudeste | 44,62 | 2,7% | 431,9 | 446,3 | 484,8 | 312,4 | dentro da banda (112,3% do observado) | no piso por habitante |
| PR | Sul | 11,27 | 3,6% | 199,9 | 112,7 | 99,9 | 78,9 | no limite inferior da banda (50%) | no piso por habitante |
| RS | Sul | 11,11 | 3,0% | 172,2 | 111,1 | 86,1 | 166,1 | no limite inferior da banda (50%) | dentro da banda (96,5% do observado) |
| SC | Sul | 7,16 | 3,2% | 125,7 | 71,6 | 62,9 | 50,1 | no limite inferior da banda (50%) | no piso por habitante |

Conferência: todas as UFs respeitam as restrições impressas. Exceção prevista pela regra de precedência: em AL, AM, CE, PB, RR, SE, o piso por habitante passa do teto da banda de ±50%, e o estado é levado até o piso.

## Sensibilidade (política com piso por região)

| Piso por hab. (alfa) | Banda de absorção (delta) | Viável | Subsídio (R$ bi) | Economia (R$ bi) |
|---:|---:|---|---:|---:|
| 50% | ±25% | não | — | — |
| 50% | ±50% | não | — | — |
| 50% | ±100% | sim | 56,2 | 8,8 |
| 70% | ±25% | não | — | — |
| 70% | ±50% | não | — | — |
| 70% | ±100% | sim | 58,1 | 6,9 |
| 90% | ±25% | não | — | — |
| 90% | ±50% | não | — | — |
| 90% | ±100% | sim | 63,3 | 1,6 |

## Como ler

- Hoje, o crédito por habitante do estado mais atendido é 11 vezes o do estado menos atendido.
- **Por que R$ 64,9 bi e não a manchete da T-12?** A manchete da T-12 (R$ 69,65 bi, 2011–2023, DPMFi, empresas) = R$ 4,70 bi de contratos com UF `IE` (não atribuível a nenhum estado, D-011) + R$ 64,95 bi de contratos com UF. O modelo parte desta segunda parcela (R$ 64,95 bi; diferença de R$ 0,00 bi): só dá para redistribuir o que tem estado. Nenhuma outra exclusão (setor público e indexadores sem fórmula já estão fora da manchete). As economias da tabela são calculadas com valores não arredondados; por isso a subtração dos números impressos pode diferir em R$ 0,1 bi.
- O piso por região (cada região com pelo menos a sua fatia da população) é **inviável** com a banda de ±50%: o Nordeste teria de tomar cerca de 80% mais crédito do que tomou. A restrição não é dinheiro, é demanda (projetos elegíveis). A política 'piso por região' da tabela usa banda de ±100%.
- A economia de subsídio vem de mover crédito de estados com contratos caros (muito PSI e TJLP, prazo longo) para estados com contratos baratos. Isso **não** é um juízo sobre as empresas do estado.
- Limites: taxas fixas (a mistura de contratos mudaria com a realocação); sem efeito em emprego ou PIB (coerente com a T-25); período já passado (o exercício é 'e se', não previsão).
