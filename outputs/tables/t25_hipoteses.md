# T-25 e T-26: hipóteses alternativas H4 a H8 (D-016, D-025) e estudo de evento do PSI (D-017)

> Gerado por `src/hypotheses.py` em 2026-12-16. **Tudo é ASSOCIAÇÃO**, menos o estudo de evento, que só poderia ser lido como causal se passasse nos testes, e **não passa** (seção 4). Erros agrupados por UF; p-valor principal = wild cluster bootstrap por UF (9.999 repetições), como na T-10.

## Resumo em uma tela

Cada linha é o teste principal de uma hipótese. Duas colunas de p-valor:

- **p (bootstrap):** chance de ver um número tão grande quanto o nosso se o efeito verdadeiro fosse zero. Abaixo de 0,05 costuma-se dizer "estatisticamente diferente de zero".
- **p (Holm):** o mesmo p-valor corrigido porque fizemos **18 testes** ao mesmo tempo (as hipóteses deste relatório mais H1 e H2 da T-10). Analogia: quem compra muitos bilhetes de rifa tem muito mais chance de ganhar algum por puro acaso. Holm sobe a régua de cada teste para compensar. Só chamamos de associação o que passa nesta régua.
- **IC 95%:** o intervalo de valores compatíveis com os dados (erro-padrão agrupado por UF, valor crítico t com 26 graus de liberdade). "Não se distingue de zero" quer dizer que o intervalo inclui o zero, e não que o efeito seja zero: o intervalo mostra até onde um efeito positivo ou negativo ainda caberia nos dados. Quando o p do bootstrap e o intervalo discordam perto de 0,05, vale o bootstrap.

| Hipótese (resultado) | O que o número diz | IC 95% | p (bootstrap) | p (Holm) | Leitura |
|---|---|---|---|---|---|
| H1 emprego formal (T-10) | +0,00% por 1 p.p. do PIB, 5 anos | [−0,36%; +0,37%] | 0,984 | 1,000 | não se distingue de zero |
| H2 PIB real, IPCA (T-10) | +0,09% por 1 p.p. do PIB, 5 anos | [−0,16%; +0,34%] | 0,402 | 1,000 | não se distingue de zero |
| H2 PIB em volume (T-10) | +0,19% por 1 p.p. do PIB, 5 anos | [+0,06%; +0,32%] | 0,029 | 0,431 | sinal fraco (só sem correção) |
| H4 emprego do setor financiado | +0,58% por 1 p.p. do PIB, 5 anos | [−0,44%; +1,61%] | 0,578 | 1,000 | não se distingue de zero |
| H5 PIB estadual (IPCA) por trabalhador formal | +0,09% por 1 p.p. do PIB, 5 anos | [−0,41%; +0,59%] | 0,721 | 1,000 | não se distingue de zero |
| H5 PIB estadual em volume por trabalhador formal | +0,19% por 1 p.p. do PIB, 5 anos | [−0,23%; +0,61%] | 0,360 | 1,000 | não se distingue de zero |
| H5 salário médio mensal real (CEMPRE) | +0,01% por 1 p.p. do PIB, 5 anos | [−0,17%; +0,19%] | 0,932 | 1,000 | não se distingue de zero |
| H6 PIB por habitante (ano anterior) | -0,039 (elasticidade: +1% de PIB por habitante no ano anterior) | [-0,649; 0,570] | 0,933 | 1,000 | não se distingue de zero |
| H6 crescimento passado do emprego | -0,007 (+1 p.p. de crescimento médio do emprego nos 3 anos anteriores) | [-0,093; 0,078] | 0,963 | 1,000 | não se distingue de zero |
| H6 crescimento passado do PIB | 0,068 (+1 p.p. de crescimento médio do PIB real nos 3 anos anteriores) | [0,029; 0,107] | 0,007 | 0,112 | sinal fraco (só sem correção) |
| H6 região (4 regiões vs Sudeste) | teste conjunto | — | 0,002 | 0,041 | **associação** (sobrevive a Holm) |
| H7 emprego: crédito a MPME | −1,12% por 1 p.p. do PIB, 5 anos | [−3,13%; +0,89%] | 0,275 | 1,000 | não se distingue de zero |
| H7 emprego: crédito a grandes | +0,05% por 1 p.p. do PIB, 5 anos | [−0,30%; +0,40%] | 0,692 | 1,000 | não se distingue de zero |
| H8 emprego: diferença no ano de crise | −0,46% no ano de crise vs anos normais, por 1 p.p. do PIB, 5 anos | [−1,15%; +0,22%] | 0,165 | 1,000 | não se distingue de zero |
| D-017 taxa fixa (proxy do PSI): desembolso (1º estágio) | +13,35% após 2015 por +10 p.p. de exposição à taxa fixa | [+5,18%; +21,52%] | 0,003 | 0,053 | sinal **contrário** ao que o desenho precisa (ver seção 4) |
| D-017 taxa fixa (proxy do PSI): emprego | +0,45% após 2015 por +10 p.p. de exposição à taxa fixa | [−0,36%; +1,26%] | 0,245 | 1,000 | não se distingue de zero |
| D-017 taxa fixa (proxy do PSI): PIB (IPCA) | −0,08% após 2015 por +10 p.p. de exposição à taxa fixa | [−1,44%; +1,28%] | 0,893 | 1,000 | não se distingue de zero |
| D-017 taxa fixa (proxy do PSI): PIB em volume | +0,51% após 2015 por +10 p.p. de exposição à taxa fixa | [−0,34%; +1,36%] | 0,203 | 1,000 | não se distingue de zero |

**Em uma frase:** na direção que a hipótese previa, sobrevive à correção de Holm só: H6 região (4 regiões vs Sudeste). Nenhum teste sobre emprego e produção passa na correção (não passar não é o mesmo que provar efeito zero; ver os intervalos), e o primeiro estágio da exposição à taxa fixa (proxy do PSI) tem o sinal contrário ao que o desenho precisa.

**O que o resultado sem associação permite dizer.** Na H1, o intervalo do emprego vai de −0,36% a +0,37% por 1 p.p. do PIB desembolsado. Os dados são compatíveis com um efeito pequeno nos dois sentidos, mas tornam pouco plausível um efeito acima de +0,37% no emprego do estado. É isso que "não aparece" quer dizer neste relatório: não um zero provado, e sim um efeito que, se existe, cabe dentro desse intervalo.

**Como contar na banca:** "Testamos, com regras registradas antes de rodar, vários lugares onde o efeito do BNDES poderia estar escondido (setor, PIB por trabalhador, salário, porte da empresa, anos de crise e o fim do PSI medido pela exposição à taxa fixa). O que encontramos de mais claro não é sobre emprego, e sim sobre **para onde o dinheiro vai**." Ver a seção 3.

## 1. H4: setor (o emprego do setor financiado cresce?)

**Pergunta.** Talvez o BNDES não mexa no emprego total do estado, mas mexa no emprego **do setor que recebeu o dinheiro**. Analogia: avaliar uma campanha de marketing pelas vendas do produto anunciado, e não pelo faturamento da empresa inteira.

**Como.** Painel UF × setor × ano. Desembolso do setor no estado (em % do PIB do estado, defasagens 0 a 4) contra o crescimento do emprego formal do mesmo setor. Efeito fixo de UF × setor (cada setor de cada estado comparado com ele mesmo) e de setor × ano (tira o ciclo nacional de cada setor, por exemplo o boom da construção).

**Setores.** As seções da CNAE (a classificação oficial de atividades do IBGE, com letras de A a U). O BNDES usa 44 subsetores próprios; o de-para oficial do BNDES liga cada um a códigos CNAE. Quando um subsetor do BNDES cobre mais de uma seção, as seções foram fundidas nos dois lados, para que o dinheiro e o emprego falem do mesmo setor. Fusões: L+M+N (por: ATIV IMOBIL, PROFISSIONAL E ADM); S+T (por: OUTRAS ATIV SERVICOS). Resultado: 18 setores: A (Agropecuária), B (Extrativa), C (Transformação), D (Eletricidade e gás), E (Água e esgoto), F (Construção), G (Comércio), H (Transporte), I (Alojamento e alimentação), J (Informação e comunicação), K (Finanças), L+M+N (Imobiliário/Profissionais/Administrativas), O (Administração pública), P (Educação), Q (Saúde), R (Artes), S+T (Outros serviços/Serviços domésticos), U (Organismos internacionais).

**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB do estado desembolsado num setor está associado a um emprego **+0,58%** nesse setor (p bootstrap = 0,578). Não dá para distinguir de zero: mesmo olhando o setor que recebeu o dinheiro, o emprego não acompanha o crédito.

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| Principal: UF×setor e setor×ano, 2006–2023 | 8.625 | +0,58% | 0,50 | 0,252 | 0,578 |
| Até 2021 (sem a quebra da RAIS) | 7.678 | +0,34% | 0,56 | 0,548 | 0,763 |
| Sem administração pública (seção O) | 8.139 | +0,67% | 0,51 | 0,204 | 0,570 |
| Só células com ≥ 1.000 empregos em 2005 | 7.614 | +0,92% | 0,33 | 0,010 | 0,184 |
| Com efeito fixo extra de UF×ano (tira choques do estado) | 8.625 | +0,33% | 0,45 | 0,462 | 0,596 |

Coeficientes por defasagem (principal): t−0: +0,56%; t−1: −0,45%; t−2: −0,14%; t−3: +0,09%; t−4: +0,53%.

**Checagens.**
- Grade completa: 10.692 células (27 UFs × 18 setores × 22 anos); 486 pares UF × setor na amostra principal; N = 8.625.
- Desembolso por setor somado = desembolso do painel UF × ano? sim (R$ 1.766,0 bi nos setores; R$ 0,0 bi sem setor no de-para: nenhum).
- Empregos da RAIS sem setor (divisão sem seção): 2.250 vínculos-ano.
- Células com emprego zero (sem crescimento calculável, ficam fora): 131.
- O estimador por projeções alternadas (usado no bootstrap) reproduz o PanelOLS: diferença máxima de 1.2e-17 nos coeficientes.

**Limites.** (1) O desembolso é registrado pelo setor do cliente; uma fábrica pode comprar caminhões, e o emprego gerado pode estar em outro setor. (2) Setores pequenos em estados pequenos oscilam muito de um ano para outro; a linha "≥ 1.000 empregos" mostra se isso pesa. (3) A RAIS de 2002 a 2005 usa a CNAE antiga, convertida com pesos de 2006 (T-05); a amostra começa em 2006.

## 2. H5: PIB estadual por trabalhador formal (a produção do estado cresce mais que o emprego?)

**Pergunta.** O crédito pode financiar máquinas que aumentam a produção **sem** contratar mais gente. Se for isso, o emprego não muda, mas o PIB do estado por trabalhador formal sobe.

**O que o indicador mede, e o que não mede.** É o PIB do estado inteiro dividido pelo emprego formal do estado inteiro. Não é a produtividade das empresas financiadas pelo BNDES: o numerador inclui toda a produção (também a informal e a de empresas sem crédito do banco), e o denominador só o emprego com carteira. Serve como indicador agregado e aproximado. Um resultado aqui diria que o estado produz mais por trabalhador formal, e não que os clientes do BNDES ficaram mais produtivos.

**Como.** Mesmo modelo da D-005 (efeitos fixos de UF e de ano, defasagens 0 a 4, desembolso em % do PIB), trocando o resultado por **PIB por trabalhador formal**. Pela D-017, sempre com as duas medidas de PIB lado a lado: deflacionado pelo IPCA (principal) e em volume (produção física).

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| PIB real (IPCA) por trabalhador formal, 2006–2023 | 486 | +0,09% | 0,24 | 0,713 | 0,721 |
| PIB em volume por trabalhador formal, 2006–2023 | 486 | +0,19% | 0,21 | 0,367 | 0,360 |
| PIB real (IPCA) por trabalhador, até 2021 | 432 | −0,04% | 0,16 | 0,797 | 0,820 |
| PIB em volume por trabalhador, até 2021 | 432 | +0,08% | 0,20 | 0,703 | 0,700 |

**Resultado (ASSOCIAÇÃO).** IPCA: +0,09% (p bootstrap 0,721). Volume: +0,19% (p bootstrap 0,360). Como o emprego (H1) não se distingue de zero, o PIB por trabalhador praticamente repete o PIB (H2): o pequeno sinal no PIB em volume reaparece aqui, e nada no IPCA. Nenhuma das duas medidas se distingue de zero.

### 2b. H5 salário (T-29, D-027)

**Pergunta.** Se o crédito deixa as empresas mais produtivas, parte disso pode aparecer no **salário**, mesmo sem mais vagas. Também é uma média do estado, e não dos clientes do BNDES.

**Medida.** O **salário médio mensal** publicado pelo IBGE no CEMPRE (Cadastro Central de Empresas; variável 10143; tabela 1685 para 2006–2021 e 9509 para 2022–2023), levado a R$ de 2024 pelo IPCA médio do ano (D-007). O IBGE calcula essa média dividindo a massa salarial do ano pelo número médio de assalariados e por 13 (inclui o 13º). A D-027 trocou a razão anual da D-020 por esta medida porque é a que qualquer leitor confere no SIDRA. Mesmo modelo da D-005. O CEMPRE inclui administração pública e entidades sem fins lucrativos, como a RAIS.

| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|
| Salário médio mensal real (CEMPRE), 2007–2023 | 459 | +0,01% | 0,09 | 0,935 | 0,932 |
| Salário médio mensal real, até 2021 (sem a quebra do CEMPRE) | 405 | +0,03% | 0,09 | 0,701 | 0,696 |

**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB desembolsado está associado a um salário médio real **+0,01%** (p bootstrap 0,932). Não dá para distinguir de zero: o crédito também não aparece no salário. Até 2021, sem a quebra: +0,03% (p bootstrap 0,696).

**Checagens.**
- 27 UFs × 18 anos (2006–2023) do CEMPRE, sem célula em sigilo; 0 UF-ano do painel sem salário em 2006–2023.
- A fórmula do IBGE (salários ÷ assalariado médio ÷ 13) reproduz a variável 10143: diferença máxima de 0,0006% (só arredondamento).
- Exemplo: RO, 2023: salário médio mensal do IBGE R$ 3.277,32; a razão antiga da D-020 dividida por 12 daria R$ 3.526,15. As variações anuais das duas medidas têm correlação de 0,61.
- Mediana entre as UFs do salário real: R$ 2.699 em 2006 e R$ 3.420 em 2023 (R$ de 2024).

**Quebra de 2022.** O CEMPRE mudou de metodologia em 2022 (nova tabela, 9509) e, em 2023, o setor público passou a declarar pelo eSocial. O degrau atinge todos os estados no mesmo ano, e o efeito fixo de ano o absorve; o que sobra (o degrau ser diferente entre estados) é o que a versão até 2021 testa. 2002–2005 não foram reconstruídos (D-027).

## 3. H6: focalização (para onde vai o dinheiro?)

**Pergunta.** O BNDES empresta mais para estados mais pobres (papel de desenvolvimento regional) ou para os que já são ricos e crescem (onde há mais projetos)? Isso importa para ler a H1: se o crédito segue o crescimento, a associação com emprego fica contaminada; se não segue, não encontrar associação é mais informativo.

**Como.** Uma regressão do desembolso real por habitante (em log) de cada estado em cada ano contra: PIB por habitante do ano anterior (em log), crescimento médio do emprego e do PIB nos 3 anos anteriores, e a região (Sudeste como referência). Efeito fixo de ano (tira o "tamanho do BNDES" em cada ano). Uma segunda versão compara cada estado com ele mesmo (efeito fixo de UF; aí a região sai, porque não muda no tempo).

| Versão | Variável | Unidade | Coeficiente | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| ln desembolso por habitante; efeito de ano + região | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | -0,039 | 0,296 | 0,896 | 0,933 |
| ln desembolso por habitante; efeito de ano + região | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | -0,007 | 0,041 | 0,858 | 0,963 |
| ln desembolso por habitante; efeito de ano + região | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | 0,068 | 0,019 | 0,001 | 0,007 |
| ln desembolso por habitante; efeito de ano + região | reg_Norte | Norte vs Sudeste | -0,724 | 0,318 | 0,031 | 0,097 |
| ln desembolso por habitante; efeito de ano + região | reg_Nordeste | Nordeste vs Sudeste | -0,985 | 0,323 | 0,005 | 0,087 |
| ln desembolso por habitante; efeito de ano + região | reg_Sul | Sul vs Sudeste | 0,581 | 0,053 | < 0,001 | < 0,001 |
| ln desembolso por habitante; efeito de ano + região | reg_Centro_Oeste | Centro-Oeste vs Sudeste | 0,299 | 0,206 | 0,158 | 0,249 |
| ln desembolso por habitante; efeito de ano + região | região (conjunto) | teste conjunto das 4 regiões vs Sudeste | — | — | < 0,001 | 0,002 |
| Desembolso em % do PIB; efeito de ano + região | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | -1,313 | 0,625 | 0,046 | 0,179 |
| Desembolso em % do PIB; efeito de ano + região | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | -0,019 | 0,117 | 0,873 | 0,948 |
| Desembolso em % do PIB; efeito de ano + região | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | 0,092 | 0,035 | 0,016 | 0,035 |
| Desembolso em % do PIB; efeito de ano + região | reg_Norte | Norte vs Sudeste | 0,165 | 0,761 | 0,830 | 0,856 |
| Desembolso em % do PIB; efeito de ano + região | reg_Nordeste | Nordeste vs Sudeste | -1,007 | 0,583 | 0,096 | 0,175 |
| Desembolso em % do PIB; efeito de ano + região | reg_Sul | Sul vs Sudeste | 0,905 | 0,144 | < 0,001 | 0,002 |
| Desembolso em % do PIB; efeito de ano + região | reg_Centro_Oeste | Centro-Oeste vs Sudeste | 0,991 | 0,381 | 0,015 | 0,026 |
| Dentro do estado: efeitos de UF e de ano (sem região) | ln_pib_pc_l1 | elasticidade: +1% de PIB por habitante no ano anterior | 2,444 | 0,775 | 0,004 | 0,004 |
| Dentro do estado: efeitos de UF e de ano (sem região) | cresc_emp_3a | +1 p.p. de crescimento médio do emprego nos 3 anos anteriores | 0,034 | 0,030 | 0,263 | 0,196 |
| Dentro do estado: efeitos de UF e de ano (sem região) | cresc_pib_3a | +1 p.p. de crescimento médio do PIB real nos 3 anos anteriores | -0,020 | 0,025 | 0,437 | 0,450 |

**Como ler.** Na versão principal o resultado está em log: um coeficiente de 0,5 na região significa cerca de e^0,5 − 1 ≈ 65% a mais de desembolso por habitante do que o Sudeste, com o mesmo PIB por habitante e o mesmo crescimento passado. No PIB por habitante, o coeficiente é uma elasticidade: 1,0 = um estado 10% mais rico recebe 10% a mais por habitante.

R² da versão principal: 0,41. Desembolso médio: R$ 810 por habitante por ano (R$ de 2024).

**Leitura (ASSOCIAÇÃO).**

(1) **Renda:** entre estados, o desembolso por habitante não acompanha o PIB por habitante (elasticidade -0,04, p 0,933): não há evidência de que o BNDES empreste mais, por pessoa, aos estados mais ricos ou aos mais pobres (IC 95% da elasticidade: [-0,649; 0,570]). O intervalo é largo, então isso não prova que a renda não pese.

(2) **Região:** o que separa os estados é a região (teste conjunto: p 0,002). Diferença de desembolso por habitante em relação ao Sudeste, com renda e crescimento iguais: Norte −52% (p 0,097); Nordeste −63% (p 0,087); Sul +79% (p < 0,001); Centro-Oeste +35% (p 0,249). O Sul é o caso mais nítido.

(3) **Crescimento passado:** estados cujo PIB cresceu mais nos 3 anos anteriores recebem mais (+6,8% de desembolso por habitante para cada 1 p.p. de crescimento médio, p 0,007); o emprego passado não pesa (p 0,963). Esse sinal não passa na correção de Holm, mas aponta na direção que preocupa: o crédito tende a ir para onde a economia já estava acelerando.

(4) **Dentro do mesmo estado:** em anos em que o estado está mais rico do que o normal para ele, recebe mais crédito por habitante (elasticidade 2,44, p 0,004). É coerente com o item 3: o crédito acompanha o ciclo do estado (associação; a direção não é testada). Isso **não** entra na família de Holm (é robustez).

**Por que importa para a H1:** se o crédito vai para onde a economia já ia bem, uma associação positiva com emprego seria suspeita; não encontrar associação mesmo assim é coerente com o resultado da H1, embora não prove que o efeito seja zero.

## 4. D-017: estudo de evento pela exposição prévia à taxa fixa (proxy do PSI)

**Em uma frase.** Este exercício mede a exposição de cada estado a contratos de taxa fixa em 2012–2014, e não a participação no PSI. A taxa fixa é o melhor indicador aproximado do programa nas bases públicas, mas também inclui contratos fora dele. Por isso, nenhuma diferença encontrada aqui pode ser atribuída ao PSI como mecanismo.

**Pergunta.** O desenho causal da D-005 (troca TJLP→TLP em 2018) não teve primeiro estágio: o crédito não caiu mais onde a TJLP pesava mais (T-10). A D-017 manda testar outro choque: o **fim do PSI** (Programa de Sustentação do Investimento), que emprestava a **taxa fixa** subsidiada e encolheu a partir de 2015. Se a taxa fixa medir bem o PSI, os estados que dependiam mais dela em 2012–2014 deveriam ter perdido mais crédito depois.

**Exposição.** % do valor contratado em 2012–2014 com custo financeiro TAXA FIXA (reembolsável, clientes não públicos, como na dependência de TJLP). Varia de 12,1% (PA) a 85,6% (TO); mediana 59,2%. Valor contratado no período: R$ 388,9 bi, dos quais R$ 37,2 bi com UF `IE` (fora, D-011). Checagem do rótulo "PSI": 76,9% do valor em taxa fixa veio de recursos do Tesouro, que é como o PSI era financiado. A taxa fixa **não é sinônimo** de PSI: cerca de um quarto dela veio de outras fontes e pode estar fora do programa. É a melhor marca disponível nas bases públicas (D-017).

**Como.** ln(resultado) = Σ θ_ano · (exposição/10) · 1[ano] + efeitos fixos de UF e de ano; base = 2015 (último ano em que o PSI podia contratar: o prazo geral acabou em 31/12/2015, pela Lei 12.096; ver T-24); janela 2010–2023. Cada θ diz quanto um estado com +10 p.p. de exposição se afastou, naquele ano, do que era no ano-base, em relação aos menos expostos. **Primeiro estágio** = o crédito cair mais nos estados mais expostos depois de 2015. Sem isso, não há canal para levar o choque ao emprego.

| Ano-base | Resultado | Média dos θ depois do ano-base (+10 p.p. de exposição à taxa fixa) | IC 95% | p (EP agrupado) | p (bootstrap) | Tendência antes do ano-base: p (Wald) | p (bootstrap) |
|---|---|---|---|---|---|---|---|
| 2015 (principal) | Desembolso real (primeiro estágio) | +13,35% | [+5,18%; +21,52%] | 0,002 | 0,003 | 0,002 | 0,079 |
| 2015 (principal) | Emprego formal | +0,45% | [−0,36%; +1,26%] | 0,262 | 0,245 | 0,237 | 0,462 |
| 2015 (principal) | PIB real (IPCA) | −0,08% | [−1,44%; +1,28%] | 0,903 | 0,893 | 0,877 | 0,920 |
| 2015 (principal) | PIB em volume | +0,51% | [−0,34%; +1,36%] | 0,224 | 0,203 | 0,607 | 0,699 |
| 2014 (robustez) | Desembolso real (primeiro estágio) | +4,74% | [−6,31%; +15,79%] | 0,386 | 0,389 | 0,133 | 0,331 |
| 2014 (robustez) | Emprego formal | +0,90% | [+0,02%; +1,78%] | 0,045 | 0,038 | 0,945 | 0,962 |
| 2014 (robustez) | PIB real (IPCA) | −0,12% | [−1,83%; +1,59%] | 0,890 | 0,882 | 0,774 | 0,832 |
| 2014 (robustez) | PIB em volume | +0,58% | [−0,31%; +1,47%] | 0,192 | 0,167 | 0,907 | 0,916 |

**Não há primeiro estágio na direção esperada.** O desenho precisa que os estados mais expostos à taxa fixa percam **mais** crédito quando o PSI acaba. Aconteceu o contrário ou nada: a média depois de 2015 é +13,4% (p bootstrap 0,003). Ano a ano, a diferença entre os grupos é pequena e imprecisa de 2016 a 2019 (média +6,9%), e os mais expostos só se descolam **para cima** em 2020–2023 (média +19,8%), na era da pandemia, que não tem a ver com o PSI. Com ano-base 2015 o número fica maior porque 2015 já foi um ano de queda para os mais expostos (o PSI encolheu antes de acabar): comparar com um ano ruim faz todo o resto parecer melhor. Por isso mostramos também o ano-base 2014. Conclusão: como na TJLP→TLP, a queda do crédito do BNDES depois de 2015 foi geral e fica no efeito de ano. Como a exposição é à taxa fixa, e não ao PSI, a leitura vale para a taxa fixa como indicador aproximado do programa. **Nenhum resultado desta seção pode ser lido como causal**, nem atribuído ao PSI como mecanismo (D-017).

Gráfico: `outputs/figures/t25_evento_psi.png` (com as eras da linha do tempo ao fundo).

## 5. H7: porte (o crédito a micro, pequenas e médias empresas pesa diferente?)

**Pergunta.** Talvez o crédito a empresas menores, que dependem mais de financiamento, apareça no emprego, e o crédito a grandes, não. Analogia: R$ 1 milhão para uma padaria que quer abrir outra loja tende a virar contratação; para uma siderúrgica, pode virar só uma máquina nova.

**Como (D-025).** O mesmo modelo da H1 (efeitos fixos de UF e de ano, defasagens de 0 a 4), mas com o desembolso separado em dois: MPME (micro, pequena e média) e grandes, cada um em % do PIB do estado, no mesmo modelo. Base mensal (a mesma da H1): MPME + grandes = exatamente o desembolso da H1 (diferença de menos de R$ 0,01 por UF-ano). As MPMEs ficam com 38,2% do valor de 2002 a 2023.

**Resultado (ASSOCIAÇÃO).** Crédito a MPME: −1,12% de emprego por 1 p.p. do PIB, somando 5 anos (p bootstrap 0,275; não dá para distinguir de zero); crédito a grandes: +0,05% de emprego por 1 p.p. do PIB, somando 5 anos (p bootstrap 0,692; não dá para distinguir de zero). Diferença entre os dois: −1,17% (p bootstrap 0,272).

| Especificação | Parte | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| Emprego formal, 2006–2023 (base mensal) | MPME | 486 | −1,12% | 0,98 | 0,262 | 0,275 |
| Emprego formal, 2006–2023 (base mensal) | grandes | 486 | +0,05% | 0,17 | 0,765 | 0,692 |
| Emprego formal, 2006–2023 (base mensal) | diferença MPME − grandes | 486 | −1,17% | 1,01 | 0,258 | 0,272 |
| PIB real (IPCA), 2006–2023 | MPME | 486 | +0,62% | 0,94 | 0,518 | 0,544 |
| PIB real (IPCA), 2006–2023 | grandes | 486 | +0,08% | 0,11 | 0,448 | 0,375 |
| PIB real (IPCA), 2006–2023 | diferença MPME − grandes | 486 | +0,53% | 0,95 | 0,581 | 0,608 |
| PIB em volume, 2006–2023 | MPME | 486 | +0,12% | 0,67 | 0,860 | 0,861 |
| PIB em volume, 2006–2023 | grandes | 486 | +0,17% | 0,06 | 0,010 | 0,030 |
| PIB em volume, 2006–2023 | diferença MPME − grandes | 486 | −0,06% | 0,69 | 0,936 | 0,939 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | MPME | 432 | −0,49% | 1,21 | 0,685 | 0,696 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | grandes | 432 | +0,15% | 0,14 | 0,278 | 0,522 |
| Emprego formal, até 2021 (sem a quebra da RAIS) | diferença MPME − grandes | 432 | −0,65% | 1,26 | 0,611 | 0,623 |
| Emprego formal, base de operações sem setor público | MPME | 486 | −2,22% | 1,32 | 0,104 | 0,112 |
| Emprego formal, base de operações sem setor público | grandes | 486 | +0,07% | 0,14 | 0,639 | 0,722 |
| Emprego formal, base de operações sem setor público | diferença MPME − grandes | 486 | −2,29% | 1,33 | 0,097 | 0,101 |

Na base de operações sem o setor público (robustez), as MPMEs ficam com 32,0% do valor; o valor fica no ano do contrato, não no da liberação.

**Leitura.** Nenhum dos dois tipos de crédito acompanha o emprego do estado, e a diferença entre eles também não se distingue de zero. Ou seja, a falta de associação na H1 não vem de uma parte que puxa para cima e outra que puxa para baixo. O resultado vale também até 2021 e na base de operações sem o setor público. Nas robustezes, o pequeno sinal do PIB em volume que já aparecia na H2 vem do crédito a grandes (+0,17%, p bootstrap 0,030); é robustez, fora da família de Holm.

## 6. H8: amortecedor de crise (o crédito segura o emprego nos anos ruins?)

**Pergunta.** Talvez o crédito do BNDES não mude o emprego em anos normais, mas ajude a segurar empregos quando a economia cai. Analogia: um seguro que não faz diferença no dia a dia, só no acidente.

**Como (D-025).** O modelo da H1 mais a interação de cada defasagem do desembolso com o ano de queda do PIB anual (2009, 2015, 2016, 2020; D-022). O efeito fixo de ano já tira a queda geral daquele ano; a interação pergunta se, **dentro** do ano de crise, os estados que tinham recebido mais crédito perderam menos emprego. O teste é a soma das 5 interações.

**Resultado (ASSOCIAÇÃO).** No ano de crise, a associação entre o crédito dos 5 anos anteriores e o emprego muda em −0,46% por 1 p.p. do PIB, em relação a anos normais (p bootstrap 0,165). O sinal é negativo, o oposto de um amortecedor (um amortecedor daria um número positivo: mais crédito, menos emprego perdido). Não dá para distinguir de zero: não há sinal de amortecedor. Em anos normais, a associação é +0,02% (p bootstrap 0,903).

| Especificação | Parte | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |
|---|---|---|---|---|---|---|
| Emprego formal, 2006–2023 | a mais no ano de crise (interação) | 486 | −0,46% | 0,33 | 0,176 | 0,165 |
| Emprego formal, 2006–2023 | anos normais | 486 | +0,02% | 0,15 | 0,909 | 0,903 |
| PIB real (IPCA), 2006–2023 | a mais no ano de crise (interação) | 486 | +0,63% | 0,40 | 0,126 | 0,137 |
| PIB real (IPCA), 2006–2023 | anos normais | 486 | −0,02% | 0,12 | 0,880 | 0,880 |
| PIB em volume, 2006–2023 | a mais no ano de crise (interação) | 486 | −0,37% | 0,20 | 0,079 | 0,080 |
| PIB em volume, 2006–2023 | anos normais | 486 | +0,21% | 0,10 | 0,039 | 0,026 |
| Emprego formal, sem 2020 (pandemia) | a mais no ano de crise (interação) | 459 | −0,31% | 0,35 | 0,382 | 0,489 |
| Emprego formal, sem 2020 (pandemia) | anos normais | 459 | +0,01% | 0,17 | 0,971 | 0,972 |
| Emprego formal, até 2021 | a mais no ano de crise (interação) | 432 | −0,42% | 0,33 | 0,212 | 0,210 |
| Emprego formal, até 2021 | anos normais | 432 | +0,14% | 0,12 | 0,259 | 0,447 |

A linha "anos normais" é o efeito acumulado fora da crise no mesmo modelo; a linha "interação" é o que muda no ano de crise.

## 7. A família de testes e a correção de Holm

Família = o teste principal de cada pergunta: H1 e H2 (T-10, p do bootstrap de lá), H4, H5 (PIB por trabalhador nas duas medidas e salário, T-29), H6 (três variáveis contínuas e a região em conjunto), H7 (MPME e grandes), H8 (interação com a crise; fase 2, D-025) e D-017 (primeiro estágio, emprego e as duas medidas de PIB). Total: 18 testes. As especificações de robustez **não** entram na família: elas servem para ver se o teste principal é frágil, não para dar mais chances de achar algo.

Holm, em uma frase: ordena os p-valores do menor para o maior e multiplica o 1º pelo número de testes (18), o 2º por 17, e assim por diante, sem deixar a ordem inverter.

## 8. Premissas, falhas e limites

1. **ASSOCIAÇÃO em tudo.** O BNDES escolhe onde emprestar; nenhum desses coeficientes diz "o crédito causou".
2. **H4:** o setor do crédito é o do cliente, não o do emprego gerado; fusões de seções para casar as duas classificações (listadas acima).
3. **H5:** o salário (T-29) é o salário médio mensal do CEMPRE, que mede outra população que a RAIS (unidades locais do cadastro do IBGE) e começa em 2006; 2022–2023 são quebra. O PIB por trabalhador usa o emprego **formal** no denominador; mudanças na formalização mexem no indicador. As versões até 2021 evitam a quebra da RAIS (D-013).
4. **H6:** crescimento passado medido como média de 3 anos (t−1 a t−3) para não depender de um ano atípico. Escolha nossa; o PIB por habitante usa a população projetada (D-015).
5. **D-017:** taxa fixa como indicador aproximado do PSI (mede exposição à taxa fixa, não ao programa); ano-base 2015 (robustez: 2014). O fim do PSI coincide com a recessão de 2015–2016 e com a TLP em 2018, então o pós-choque mistura eventos. A linha do tempo (T-24) mostra esses marcos.
6. **H7:** na base mensal, o setor público entra como "grande" (na base de operações, cerca de 18% do porte grande é setor público); a robustez com a base de operações sem setor público mostra o tamanho disso. O porte é o informado pelo BNDES na liberação.
7. **H8:** só 4 anos de crise (2009, 2015, 2016, 2020; D-022) e 27 UFs: pouca informação para separar o efeito da crise. A pandemia (2020) é uma crise de outra natureza; a versão sem 2020 mostra se ela domina o resultado.
8. **Bootstrap:** 27 grupos; o teste conjunto (Wald) com poucos grupos tende a rejeitar demais, por isso o bootstrap é o p de referência.
9. **Não rejeitar não é provar zero (R-01).** Os intervalos de 95% do resumo usam o erro-padrão agrupado com valor crítico t; são aproximados e servem para mostrar o tamanho dos efeitos que os dados ainda admitem.

## 9. Decisões já tomadas e pendências

- **Ano-base do PSI (D-021):** 2015 como principal e 2014 como robustez.
- **Salário da H5 (D-020, D-027):** salário médio mensal do CEMPRE (variável 10143), 2006–2023, com versão até 2021; rodado na T-29.
- **Desenho da fase 2 (D-025):** H7 pela base mensal, H8 como interação com o ano de crise, uma família de Holm só.
