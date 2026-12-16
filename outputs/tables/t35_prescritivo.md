# T-35: para onde o crédito deveria ir? Um modelo PRESCRITIVO de alocação (D-029)

> Rótulo: **PRESCRITIVO**. Período 2011–2023, cenário DPMFi, R$ de 2024. Gerado por `src/prescritivo.py` a partir de `t33_painel_dados.csv`.

## A pergunta e por que ela é esta
O painel (T-25) não encontrou associação entre o crédito e o emprego ou o PIB dos estados. Por isso o modelo **não** otimiza empregos: seria otimizar um número que os dados não mostram. Ele otimiza o que a política diz querer (cobertura regional) contra o que ela custa (subsídio).

Analogia: é a conta de um distribuidor que precisa atender todas as regiões com o mesmo caminhão, gastando o mínimo de combustível. Ninguém fica sem entrega, mas a rota muda.

## Premissas

1. A taxa de subsídio de cada UF (subsídio ÷ crédito) fica fixa: é a mistura histórica de contratos do estado.
2. Absorção: cada UF recebe entre 50% e 150% do que tomou de fato.
3. Piso: cada UF recebe pelo menos 70% da média nacional por habitante. Quando o piso passa da banda de absorção, o piso vence (o estado é levado até lá).
4. Mesmo volume total: só redistribui.

## Resultado

| Política | Subsídio (R$ bi) | Economia vs. hoje (R$ bi) | Mín. por hab. | Máx. por hab. | Máx ÷ mín |
|---|---:|---:|---:|---:|---:|
| Hoje (observado) | 64,9 | 0,0 | R$ 2.298 | R$ 26.070 | 11,3 |
| Siga a população | 66,2 | -1,2 | R$ 10.002 | R$ 10.002 | 1,0 |
| Menor custo, piso por habitante | 58,8 | 6,1 | R$ 7.001 | R$ 39.106 | 5,6 |
| Menor custo, piso por região | 58,1 | 6,9 | R$ 7.001 | R$ 24.352 | 3,5 |

## Fatia de cada região (%)

| Região | População | Hoje | Siga a população | Menor custo, piso por hab. | Menor custo, piso por região |
|---|---:|---:|---:|---:|---:|
| Norte | 9 | 7 | 9 | 7 | 9 |
| Nordeste | 27 | 15 | 27 | 19 | 27 |
| Centro-Oeste | 8 | 12 | 8 | 16 | 8 |
| Sudeste | 42 | 41 | 42 | 46 | 42 |
| Sul | 14 | 24 | 14 | 12 | 14 |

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

- Hoje o estado que mais recebe por habitante recebe 11 vezes o que recebe o que menos recebe.
- **Por que R$ 64,9 bi e não a manchete da T-12?** A manchete da T-12 (R$ 69,65 bi, 2011–2023, DPMFi, empresas) = R$ 4,70 bi de contratos com UF `IE` (não atribuível a nenhum estado, D-011) + R$ 64,95 bi de contratos com UF. O modelo parte desta segunda parcela (R$ 64,95 bi; diferença de R$ 0,00 bi): só dá para redistribuir o que tem estado. Nenhuma outra exclusão (setor público e indexadores sem fórmula já estão fora da manchete). As economias da tabela são calculadas com valores não arredondados; por isso a subtração dos números impressos pode diferir em R$ 0,1 bi.
- O piso por região (cada região com pelo menos a sua fatia da população) é **inviável** com a banda de ±50%: o Nordeste teria de tomar cerca de 80% mais crédito do que tomou. A restrição não é dinheiro, é demanda (projetos elegíveis). A política 'piso por região' da tabela usa banda de ±100%.
- A economia de subsídio vem de mover crédito de estados com contratos caros (muito PSI e TJLP, prazo longo) para estados com contratos baratos. Isso **não** é um juízo sobre as empresas do estado.
- Limites: taxas fixas (a mistura de contratos mudaria com a realocação); sem efeito em emprego ou PIB (coerente com a T-25); período já passado (o exercício é 'e se', não previsão).
