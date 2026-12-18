# T-40: onde cada real de subsídio rende mais? (PRESCRITIVO sob incerteza, baseado em ASSOCIAÇÃO, não causal)

> **Regra de leitura, escrita antes de rodar (17/12/2026, antes de qualquer cálculo da T-40):**
> **"A divisão CVaR vira recomendação só se, em 10.000 cenários novos, ganhar da divisão atual em pelo menos 90% deles e o CVaR 10% do ganho não for negativo."**
>
> Como a regra é aplicada: separadamente para o PIB (solução que maximiza o PIB, avaliada no PIB) e para o emprego (solução que
> maximiza o emprego, avaliada no emprego), com os cenários sorteados com o erro agrupado por município (principal).
> Se passar: a diretriz 1 ganha a realocação ("mover R$ X bi do direto para o indireto, sobretudo em ..."), sempre com o rótulo de associação.
> Se não passar: a leitura é "os dados não sustentam uma realocação entre tipo e região com segurança"; a diretriz 1 ganha só o
> retorno por R$ 1 de subsídio de cada tipo, com a faixa, e o modelo de menor custo continua como a regra prática.
> VSS > 0 quer dizer que levar a incerteza em conta melhora o pior caso; VSS perto de zero quer dizer que a solução da média já era robusta.
> Robustez (cenários com o erro agrupado por UF): só descreve; não muda a leitura.

Este arquivo foi escrito e versionado (commit) **antes** de rodar. O script `src/t40_retorno.py` o reescreve depois com os
resultados, mantendo este bloco no topo sem mudar uma palavra.

## Desenho registrado antes de rodar

- **Rótulo:** PRESCRITIVO sob incerteza, construído sobre coeficientes de **ASSOCIAÇÃO** (T-39). Nada aqui é causal: o modelo diz
  como dividir o crédito *se* as associações estimadas fossem o efeito do crédito.
- **Pergunta:** com o mesmo crédito e sem aumentar o subsídio, como dividir o crédito de 2011–2017 entre tipo (DIRETO × INDIRETO
  AUTOMÁTICO, de-para da D-032) e região (5) para maximizar o PIB e o emprego associados, levando em conta a incerteza dos efeitos?
- **Coeficientes (10 por desfecho):** soma das defasagens 0–4 de cada tipo nas regressões regionais da T-39 (efeitos fixos de
  município e UF × ano, 2006–2023). As regressões são rodadas de novo **só para guardar a matriz de covariância 2 × 2** (direto,
  indireto) de cada região, com erro agrupado por município (principal) e por UF (robustez). Os coeficientes têm de bater com
  `outputs/tables/t39_direto_indireto.csv`. Regiões entre si: independentes (amostras sem município em comum). PIB e emprego
  sorteados de forma independente um do outro (são regressões separadas; a média de cada um não depende disso).
- **Unidade do efeito:** β = variação acumulada de ln(y) por desembolso de 1% do PIB do município. Para um crédito x (R$):
  - PIB associado = 100 · β · x (aumento do nível do PIB anual depois de 5 anos);
  - empregos associados = 100 · β · κ · x, em que κ = empregos formais por R$ de PIB **ponderado pelo crédito** de cada
    célula (Σ crédito · emprego/PIB ÷ Σ crédito, por município-ano, 2011–2017).
- **Crédito observado (xᵒ):** crédito de 2011–2017 por região × tipo, só o que tem município no painel (o "DIVERSOS" fica fora,
  como na T-39), em R$ de 2024 (IPCA, D-007). 10 células.
- **Subsídio por R$ 1 emprestado (fixo, T-38, cenário DPMFi, 2011–2017):** direto = subsídio ÷ crédito da forma **direta**
  (≈ 0,128); indireto automático = o da **indireta automática** (≈ 0,0997). O mesmo em todas as regiões. O FINEM repassado por banco,
  que a D-032 põe no direto, tem taxa um pouco menor (≈ 0,095); usar 0,128 para todo o direto é a premissa pedida.
- **1) Retorno por R$ 1 de subsídio, por tipo (amostra completa):** PIB por R$ 1 de subsídio = 100 · β / s; empregos por
  R$ 1 milhão de subsídio = 100 · β · κ · 10⁶ / s; faixa de 95% = β ± 1,96 · EP (por município). Custo por emprego = 1 ÷ (empregos
  por R$); se a faixa do emprego cruzar zero, escrito como "de X a sem limite".
- **2) Cenários:** S = 500 sorteios dos 10 coeficientes, normal multivariada com média e covariância estimadas (bloco 2 × 2 por
  região). Robustez: os mesmos passos com a covariância do erro por UF.
- **3) Decisão:** x = crédito por célula (região × tipo). Restrições: Σ x = Σ xᵒ; Σ s · x ≤ Σ s · xᵒ; 0,5 · xᵒ ≤ x ≤ 1,5 · xᵒ em
  cada célula; Σ x(indireto) ≥ Σ xᵒ(indireto) (mínimo para MPME). Observação feita antes de rodar: como o crédito total é fixo, o
  indireto não pode cair e o direto tem subsídio maior, a restrição do subsídio já vem implícita e pode não ficar ativa.
- **Objetivo:** ganho frente à divisão atual, G(x) = Σ 100 · β · (x − xᵒ) (no emprego, com κ). Para a média, é o mesmo que maximizar
  o nível; para o CVaR, medir o ganho faz a divisão atual valer zero em todo cenário, então a solução CVaR nunca fica abaixo de zero na amostra.
- **4) Três soluções, cada uma um programa linear (scipy, HiGHS), para o PIB e de novo para o emprego:**
  (a) determinística: maximiza G com a média dos coeficientes;
  (b) SAA, valor esperado: maximiza a média de G nos 500 cenários;
  (c) SAA, CVaR 10%: maximiza a média dos 10% piores cenários (Rockafellar–Uryasev: η livre e uma variável uₛ ≥ 0 por cenário,
  uₛ ≥ η − Gₛ(x); objetivo η − Σ uₛ ÷ (0,1 · 500)).
- **5) Avaliação fora da amostra:** (a), (b), (c) e a divisão atual em 10.000 cenários novos (semente diferente). Para cada uma:
  ganho esperado de PIB (R$ bi de 2024) e de empregos frente à divisão atual; P(ganho > 0); CVaR 10% do ganho. VSS = CVaR(c) − CVaR(a),
  os dois na amostra nova. As soluções do PIB também são avaliadas no emprego e vice-versa (só descreve).
  Gap da SAA: (b) e (c) resolvidos em 20 lotes independentes de 500 cenários; média dos ótimos de lote (otimista) × valor da solução
  principal na amostra nova (conservador); a diferença é o gap.
- **6) Ponto de equilíbrio:** efeito do direto que renderia, por R$ de subsídio, o mesmo que o indireto: β*(direto) = β(indireto) · s(direto) ÷ s(indireto)
  (no emprego, também × κ(indireto) ÷ κ(direto)); onde ele cai na faixa estimada do direto (percentil e probabilidade de o direto ser maior).
- **Limites que vão no texto:** associação, não causa; 45% do direto sem município (o direto pode estar subestimado); taxas de
  subsídio fixas; regiões com poucas UFs têm coeficientes muito incertos (é isso que o CVaR penaliza); período 2011–2017.
- **Sementes:** a do projeto (`hypotheses.SEED`) para os 500 cenários; +1 a +20 para os lotes; +100 para a amostra nova.

## Resultados (gerado depois de rodar)

> Gerado por `src/t40_retorno.py` em 2026-12-17. **PRESCRITIVO sob incerteza, baseado em ASSOCIAÇÃO** (T-39), não causal. 500 cenários para otimizar, 10.000 novos para avaliar (normal multivariada, erro agrupado por município); programas lineares no scipy (HiGHS).

### Em uma frase

**R$ 1 de subsídio no indireto anda junto com R$ 1,40 de PIB, contra R$ 0,25 no direto; a divisão que protege os piores cenários ganha da atual em mais de 99% deles.**
Pela regra registrada antes de rodar: no **PIB**, a divisão CVaR **vira** recomendação; no **emprego**, **vira**.

### 0. Conferências

- Coeficientes e EP por município iguais aos da T-39 (diferença máxima 1.1e-18).
- Subsídio por R$ 1 emprestado (T-38, DPMFi, 2011–2017): direto (forma direta) 0,1280; indireto automático 0,0997. O FINEM repassado por banco, que a D-032 põe no direto, tem 0,0945: usar a taxa da forma direta para todo o direto superestima um pouco o subsídio do direto.
- Crédito com município, 2011–2017 (R$ de 2024): direto R$ 388,4 bi, indireto R$ 816,6 bi. Soma das regiões = total: diferença 0 R$.
- Restrição do subsídio: folga de R$ 1,6 bi (PIB) e R$ 3,3 bi (emprego) na solução CVaR; como previsto, ela vem implícita nas outras (o direto não pode crescer no total).

### 1. Retorno por R$ 1 de subsídio (amostra completa)

| Tipo | Subsídio por R$ 1 emprestado | PIB por R$ 1 de subsídio | Faixa 95% (EP município) | Faixa 95% (EP UF) | Empregos por R$ 1 milhão de subsídio | Faixa 95% (EP município) | Custo por emprego (faixa) |
|---|---|---|---|---|---|---|---|
| Direto | R$ 0,128 | R$ 0,25 | −R$ 0,05 a R$ 0,56 | −R$ 0,09 a R$ 0,59 | −0,4 | −1,1 a 0,4 | de R$ 2,8 milhões a sem limite |
| Indireto automático | R$ 0,100 | R$ 1,40 | R$ 0,20 a R$ 2,59 | R$ 0,08 a R$ 2,71 | 3,9 | −0,3 a 8,1 | de R$ 124 mil a sem limite |

PIB associado = aumento do PIB anual depois de 5 anos. Empregos = vínculos formais a mais no estoque. Custo por emprego = R$ de subsídio por emprego associado; quando a faixa dos empregos cruza zero, o custo não tem teto ("sem limite").

### 2. Ponto de equilíbrio do direto

- **PIB:** para render por R$ de subsídio o mesmo que o indireto (+0,139% por desembolso de 1% do PIB), o efeito do direto teria de ser +0,179%. O estimado é +0,032% (faixa de 95% −0,007% a +0,072%). O ponto de equilíbrio fica **fora** da faixa: a chance de o direto render tanto quanto o indireto, pela distribuição estimada, é de menos de 1%.
- **Emprego:** para render por R$ de subsídio o mesmo que o indireto (+0,074% por desembolso de 1% do PIB), o efeito do direto teria de ser +0,102%. O estimado é −0,010% (faixa de 95% −0,029% a +0,010%). O ponto de equilíbrio fica **fora** da faixa: a chance de o direto render tanto quanto o indireto, pela distribuição estimada, é de menos de 1%.

### 3. Coeficientes por região (insumo dos cenários)

| Região | UFs | PIB: direto | PIB: indireto | correlação | Emprego: direto | Emprego: indireto | correlação |
|---|---|---|---|---|---|---|---|
| Norte | 7 | +0,002% (EP 0,004; UF 0,002) | −0,009% (EP 0,083; UF 0,052) | −0,01 | −0,014% (EP 0,009; UF 0,009) | −0,040% (EP 0,049; UF 0,026) | −0,07 |
| Nordeste | 9 | +0,107% (EP 0,024; UF 0,032) | +0,128% (EP 0,118; UF 0,137) | 0,09 | −0,011% (EP 0,033; UF 0,041) | +0,065% (EP 0,226; UF 0,305) | −0,03 |
| Sudeste | 4 | +0,128% (EP 0,035; UF 0,043) | +0,133% (EP 0,090; UF 0,094) | −0,15 | +0,050% (EP 0,054; UF 0,040) | +0,061% (EP 0,054; UF 0,047) | 0,08 |
| Sul | 3 | +0,003% (EP 0,013; UF 0,018) | +0,135% (EP 0,050; UF 0,150) | 0,15 | +0,016% (EP 0,013; UF 0,021) | +0,114% (EP 0,053; UF 0,034) | 0,01 |
| Centro-Oeste | 4 | +0,049% (EP 0,016; UF 0,017) | +0,510% (EP 0,141; UF 0,052) | −0,17 | −0,012% (EP 0,019; UF 0,021) | +0,153% (EP 0,133; UF 0,046) | −0,06 |

Efeito acumulado por desembolso de 1% do PIB do município. EP = erro agrupado por município; UF = agrupado por estado (robustez). Correlação entre o direto e o indireto da mesma região (erro por município).

### 4. Divisão do crédito, objetivo = PIB (R$ bi de 2024, 2011–2017)

| Região | Tipo | Atual | (a) Determinística | (b) SAA | (c) CVaR 10% | Empregos por R$ 1 mi de crédito (κ×100×β médio) |
|---|---|---|---|---|---|---|
| Norte | Direto | 32,4 | 16,2 | 16,2 | 16,2 | −0,10 |
| Norte | Indireto automático | 37,5 | 18,7 | 18,7 | 18,7 | −0,23 |
| Nordeste | Direto | 79,0 | 39,5 | 39,5 | 39,5 | −0,05 |
| Nordeste | Indireto automático | 85,9 | 42,9 | 42,9 | 96,9 | 0,43 |
| Sudeste | Direto | 187,4 | 93,7 | 93,7 | 231,1 | 0,23 |
| Sudeste | Indireto automático | 340,7 | 420,3 | 420,3 | 342,8 | 0,31 |
| Sul | Direto | 52,2 | 26,1 | 26,1 | 26,1 | 0,07 |
| Sul | Indireto automático | 258,2 | 387,3 | 387,3 | 273,4 | 0,59 |
| Centro-Oeste | Direto | 37,4 | 18,7 | 18,7 | 18,7 | −0,05 |
| Centro-Oeste | Indireto automático | 94,3 | 141,5 | 141,5 | 141,5 | 0,69 |

Por região, na solução CVaR (soma dos dois tipos): Norte 69,9 → 34,9 bi (−50%); Nordeste 164,9 → 136,4 bi (−17%); Sudeste 528,1 → 573,9 bi (+9%); Sul 310,4 → 299,5 bi (−4%); Centro-Oeste 131,7 → 160,2 bi (+22%).

### 5. Divisão do crédito, objetivo = emprego (R$ bi de 2024, 2011–2017)

| Região | Tipo | Atual | (a) Determinística | (b) SAA | (c) CVaR 10% | Empregos por R$ 1 mi de crédito (κ×100×β médio) |
|---|---|---|---|---|---|---|
| Norte | Direto | 32,4 | 16,2 | 16,2 | 16,2 | −0,10 |
| Norte | Indireto automático | 37,5 | 18,7 | 18,7 | 18,7 | −0,23 |
| Nordeste | Direto | 79,0 | 39,5 | 39,5 | 39,5 | −0,05 |
| Nordeste | Indireto automático | 85,9 | 128,8 | 128,8 | 87,8 | 0,43 |
| Sudeste | Direto | 187,4 | 93,7 | 93,7 | 171,7 | 0,23 |
| Sudeste | Indireto automático | 340,7 | 334,4 | 334,4 | 360,7 | 0,31 |
| Sul | Direto | 52,2 | 26,1 | 26,1 | 26,1 | 0,07 |
| Sul | Indireto automático | 258,2 | 387,3 | 387,3 | 344,3 | 0,59 |
| Centro-Oeste | Direto | 37,4 | 18,7 | 18,7 | 18,7 | −0,05 |
| Centro-Oeste | Indireto automático | 94,3 | 141,5 | 141,5 | 121,2 | 0,69 |

Por região, na solução CVaR (soma dos dois tipos): Norte 69,9 → 34,9 bi (−50%); Nordeste 164,9 → 127,3 bi (−23%); Sudeste 528,1 → 532,4 bi (+1%); Sul 310,4 → 370,4 bi (+19%); Centro-Oeste 131,7 → 139,9 bi (+6%).

### 6. Avaliação fora da amostra (10.000 cenários novos, erro por município)

| Objetivo | Solução | Ganho esperado de PIB | P(ganho de PIB > 0) | CVaR 10% do PIB | Ganho esperado de empregos | P(ganho de emprego > 0) | CVaR 10% do emprego |
|---|---|---|---|---|---|---|---|
| PIB | Divisão atual | R$ 0,00 bi | 0% | R$ 0,00 bi | 0,0 mil | 0% | 0,0 mil |
| PIB | (a) Determinística (média) | +R$ 29,20 bi | 98% | +R$ 5,20 bi | +99,7 mil | 88% | −48,6 mil |
| PIB | (b) SAA, valor esperado | +R$ 29,20 bi | 98% | +R$ 5,20 bi | +99,7 mil | 88% | −48,6 mil |
| PIB | (c) SAA, CVaR 10% | +R$ 28,21 bi | mais de 99% | +R$ 15,34 bi | +63,5 mil | 96% | +0,5 mil |
| Emprego | Divisão atual | R$ 0,00 bi | 0% | R$ 0,00 bi | 0,0 mil | 0% | 0,0 mil |
| Emprego | (a) Determinística (média) | +R$ 28,79 bi | 99% | +R$ 8,98 bi | +110,2 mil | 91% | −33,5 mil |
| Emprego | (b) SAA, valor esperado | +R$ 28,79 bi | 99% | +R$ 8,98 bi | +110,2 mil | 91% | −33,5 mil |
| Emprego | (c) SAA, CVaR 10% | +R$ 20,99 bi | mais de 99% | +R$ 9,76 bi | +79,4 mil | mais de 99% | +26,0 mil |

Ganho = frente à divisão atual (que vale zero em todo cenário). PIB em R$ bi de 2024 por ano, depois de 5 anos; empregos formais no estoque. As linhas do emprego avaliadas no PIB (e vice-versa) só descrevem: cada solução foi otimizada para o seu objetivo. (a) e (b) dão a mesma divisão por construção: com objetivo linear, a média dos 500 cenários é quase a média dos coeficientes, e o programa linear escolhe o mesmo vértice.

**VSS** (CVaR de (c) − CVaR de (a), na amostra nova): PIB +R$ 10,14 bi; emprego +59,6 mil.

### 7. Gap da SAA (20 lotes de 500 cenários)

| Objetivo | Critério | Média dos ótimos de lote (DP) | Valor da solução principal na amostra nova | Gap |
|---|---|---|---|---|
| PIB | valor esperado | +R$ 29,56 bi (R$ 0,67 bi) | +R$ 29,20 bi | +R$ 0,36 bi |
| PIB | CVaR 10% | +R$ 15,89 bi (R$ 0,57 bi) | +R$ 15,34 bi | +R$ 0,55 bi |
| Emprego | valor esperado | +108,4 mil (2,8 mil) | +110,2 mil | −1,8 mil |
| Emprego | CVaR 10% | +27,3 mil (2,3 mil) | +26,0 mil | +1,3 mil |

A média dos ótimos de lote é otimista (o programa escolhe olhando os mesmos cenários em que é medido); o valor na amostra nova é honesto. Gap pequeno = 500 cenários bastam.

### 8. Robustez: cenários com o erro agrupado por UF (só descreve)

| Objetivo | Solução | Ganho esperado | P(ganho > 0) | CVaR 10% |
|---|---|---|---|---|
| PIB | (a) Determinística (média) | +R$ 29,27 bi | 92% | −R$ 6,70 bi |
| PIB | (b) SAA, valor esperado | +R$ 29,27 bi | 92% | −R$ 6,70 bi |
| PIB | (c) SAA, CVaR 10% | +R$ 27,78 bi | 100% | +R$ 22,40 bi |
| Emprego | (a) Determinística (média) | +110,4 mil | 90% | −44,0 mil |
| Emprego | (b) SAA, valor esperado | +110,4 mil | 90% | −44,0 mil |
| Emprego | (c) SAA, CVaR 10% | +96,4 mil | 100% | +57,2 mil |

VSS com erro por UF: PIB +R$ 29,11 bi; emprego +101,2 mil.

### 9. Leitura pela regra registrada

- **PIB:** a divisão CVaR ganha da atual em mais de 99% dos cenários novos (régua: 90%) e o CVaR 10% do ganho é +R$ 15,34 bi (régua: não negativo). **Passa: vira recomendação.**
  Células que mais mudam: Centro-Oeste · indireto automático 94,3 → 141,5 bi; Sudeste · direto 187,4 → 231,1 bi; Nordeste · direto 79,0 → 39,5 bi; Sul · direto 52,2 → 26,1 bi; Norte · indireto automático 37,5 → 18,7 bi; Centro-Oeste · direto 37,4 → 18,7 bi.
- **Emprego:** a divisão CVaR ganha da atual em mais de 99% dos cenários novos (régua: 90%) e o CVaR 10% do ganho é +26,0 mil (régua: não negativo). **Passa: vira recomendação.**
  Células que mais mudam: Sul · indireto automático 258,2 → 344,3 bi; Nordeste · direto 79,0 → 39,5 bi; Centro-Oeste · indireto automático 94,3 → 121,2 bi; Sul · direto 52,2 → 26,1 bi; Sudeste · indireto automático 340,7 → 360,7 bi; Norte · indireto automático 37,5 → 18,7 bi.

**Cuidado ao ler o "mais de 99%".** A probabilidade é calculada supondo que os coeficientes estimados (associação) descrevem o efeito do crédito, com a incerteza do erro-padrão. Ela não inclui a dúvida maior: se a associação é causa. Também não inclui o fato de os coeficientes regionais não passarem na correção de Holm da T-39 (só 1 dos 32 testes passa). Por isso a recomendação vale como direção e é rotulada como prescritivo sobre associação, e não como ganho garantido.

### 10. Limites

- **Associação, não causa.** Os coeficientes são da T-39 (associação). O modelo diz como dividir *se* eles fossem o efeito do crédito.
- **45% do crédito direto não tem município** e fica fora da T-39 e daqui; o efeito do direto pode estar subestimado.
- **Taxas de subsídio fixas** (média de 2011–2017 por forma); a mistura de contratos mudaria com a realocação.
- **Regiões com poucas UFs** (Sul 3; Sudeste e Centro-Oeste 4) têm coeficientes muito incertos, sobretudo com o erro por UF; é isso que o CVaR penaliza.
- **Período 2011–2017**, já passado: é um "e se", não uma previsão.
- PIB e emprego sorteados de forma independente; regiões independentes entre si; normal multivariada.
