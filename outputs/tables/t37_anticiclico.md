# T-37: quando o BNDES empresta? Função de reação anticíclica

> Rótulo: **DESCRITIVO** (função de reação: como o crédito responde à economia; não é efeito causal em nenhum sentido). Gerado por `src/t37_anticiclico.py` a partir de `painel_uf_ano.csv`.

## Resposta curta

**Não há reação anticíclica clara entre os estados.** O desembolso de um estado não responde de forma distinguível de zero ao PIB ou ao emprego do estado no ano anterior.

- PIB real do estado em t−1: +0,133 (p bootstrap 0,814; IC 95% −1,04 a +1,20).
- Emprego formal do estado em t−1: −0,501 (p bootstrap 0,502; IC 95% −2,12 a +2,02).
- Como ler: um coeficiente de −1 quer dizer que um estado cujo PIB cresceu 1% a menos que o esperado (dado o estado e o ano) teria, no ano seguinte, um desembolso 1% maior. Negativo = seguro; positivo = acompanha o ciclo.

Analogia: um seguro paga quando a casa pega fogo. Se o BNDES fosse um seguro dos estados, os estados que pioraram receberiam mais no ano seguinte. É isso que o coeficiente negativo procuraria.

## O ciclo nacional (complemento)

Os efeitos fixos de ano do painel tiram o ciclo do país inteiro: o painel compara estados entre si. A pergunta "o BNDES empresta mais quando o Brasil vai mal?" fica no gráfico nacional e na especificação sem efeito de ano.

| Ano de queda do PIB | PIB em volume (%) | Desembolso real (%) | Emprego formal (%) |
|---|---:|---:|---:|
| 2009 | −0,2 | +58,0 | +4,5 |
| 2015 | −3,6 | −32,6 | −3,0 |
| 2016 | −3,3 | −47,6 | −4,2 |
| 2020 | −3,3 | +8,0 | −1,0 |

Correlação, 2003–2023 (Brasil): crescimento do desembolso com o do PIB no mesmo ano 0,45; com o do PIB do ano anterior 0,56. São só 21 anos: leitura descritiva.

**Leitura:** o BNDES agiu como seguro em **2009** (o desembolso subiu muito com o PIB parado: o PSI e os aportes do Tesouro) e, em menor escala, em **2020**. Em **2015–2016** fez o contrário: o desembolso despencou junto com o PIB (fim do PSI, ajuste fiscal). Ou seja, o comportamento anticíclico foi uma **escolha de política em crises específicas**, não uma regra automática.

Na média de 2004–2023, a especificação sem efeito de ano (que deixa o ciclo nacional dentro do coeficiente) dá +2,01 para o PIB em t−1 (p bootstrap 0,002): depois de um ano de PIB fraco, o desembolso **cresce menos**, isto é, na média o BNDES acompanhou o ciclo. Esse número mistura o ciclo com as eras de política (o fim do PSI coincide com a recessão de 2015–16): é descrição, não regra.

## Todas as especificações

| Especificação | Coeficiente | Estimativa | EP (UF) | p (bootstrap) | IC 95% (pares por UF) | N | Anos | Efeitos fixos |
|---|---|---:|---:|---:|---|---:|---|---|
| Principal: PIB e emprego em t−1 | PIB real em t−1 | +0,133 | 0,552 | 0,814 | −1,04 a +1,20 | 540 | 2004–2023 | uf + ano |
| Principal: PIB e emprego em t−1 | Emprego em t−1 | −0,501 | 0,737 | 0,502 | −2,12 a +2,02 | 540 | 2004–2023 | uf + ano |
| Com t−1 e t−2 (soma das duas defasagens) | PIB real, t−1 + t−2 | −1,099 | 0,773 | 0,215 | −2,69 a +0,43 | 513 | 2005–2023 | uf + ano |
| Com t−1 e t−2 (soma das duas defasagens) | Emprego, t−1 + t−2 | −0,942 | 1,618 | 0,575 | −6,33 a +1,80 | 513 | 2005–2023 | uf + ano |
| Robustez: PIB em volume | PIB em volume em t−1 | +0,688 | 1,050 | 0,518 | −1,79 a +2,93 | 540 | 2004–2023 | uf + ano |
| Robustez: PIB em volume | Emprego em t−1 | −0,525 | 0,789 | 0,516 | −2,36 a +2,12 | 540 | 2004–2023 | uf + ano |
| Robustez: até 2021 (quebra da RAIS) | PIB real em t−1 | +0,054 | 0,624 | 0,931 | −1,25 a +1,37 | 486 | 2004–2021 | uf + ano |
| Robustez: até 2021 (quebra da RAIS) | Emprego em t−1 | −0,423 | 0,669 | 0,543 | −2,00 a +2,09 | 486 | 2004–2021 | uf + ano |
| Robustez: sem efeito de ano (inclui o ciclo nacional) | PIB real em t−1 | +2,008 | 0,519 | 0,002 | +0,98 a +3,05 | 540 | 2004–2023 | uf |
| Robustez: sem efeito de ano (inclui o ciclo nacional) | Emprego em t−1 | +1,176 | 0,566 | 0,031 | +0,29 a +2,48 | 540 | 2004–2023 | uf |

p (bootstrap): *wild cluster bootstrap* restrito por UF, pesos de Webb, 9.999 repetições. IC 95%: bootstrap de pares por UF, 1.999 repetições (percentis 2,5 e 97,5).

## Premissas e limites

- **Não é causa.** O desembolso responde a muitas coisas ao mesmo tempo (projetos grandes que começam num ano, regras de política, demanda das empresas). O coeficiente só descreve a correlação com o passado da economia do estado.
- **Desembolso é volátil.** Um único projeto grande muda o desembolso de um estado pequeno em dezenas de por cento. Isso alarga os intervalos.
- **27 estados.** Poucos grupos: por isso o p de bootstrap é a referência, como nas outras análises.
- **Fora da família de Holm.** Esta pergunta não estava entre as hipóteses registradas (D-016, D-025): é descritiva e não entra na contagem de 18 testes.
- **PIB nacional = soma das UFs.** O PIB em volume das UFs está ancorado em preços de 2023; somar dá uma aproximação do PIB nacional em volume, suficiente para marcar os anos de queda (que batem com a lista da D-022).
