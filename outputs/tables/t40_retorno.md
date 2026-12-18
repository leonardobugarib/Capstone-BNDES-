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
