# T-39: qual crédito, e onde, anda junto com emprego? (ASSOCIAÇÃO, exploratório)

> **Regra de leitura, escrita antes de rodar (17/12/2026, antes de qualquer estimativa):**
> **"Há direção se o indireto passar em Holm e o direto não."**
>
> Como a regra é aplicada: vale para a amostra completa (todos os municípios), separadamente para o emprego formal e para o PIB municipal.
> "Passar em Holm" = p de Holm abaixo de 0,05 com o coeficiente acumulado do indireto **positivo**. Um coeficiente negativo que passe
> em Holm não conta como direção a favor do indireto: é registrado como "sinal contrário". Nos subgrupos (porte e região) a mesma regra
> é lida como descrição de onde a associação aparece, sem mudar a conclusão principal.

Este arquivo foi escrito e versionado (commit) **antes** de rodar a estimação. O script `src/t39_direto_indireto.py` o reescreve
depois com os resultados, mantendo este bloco no topo sem mudar uma palavra.

## Desenho registrado antes de rodar

- **Tudo é ASSOCIAÇÃO**, exploratório. Nada aqui é causal.
- **Unidade:** município × ano, 2006–2023, o mesmo painel da robustez municipal (`src/robustness.py`, `painel_municipio`).
- **Crédito separado em dois**, pela coluna `produto` da base mensal do BNDES (de-para no resultado):
  - **DIRETO:** BNDES FINEM e demais produtos de operação direta (Microcrédito, Máquinas e Serviços, Médias Empresas, Outros Produtos, Prestação de Garantia).
  - **INDIRETO AUTOMÁTICO:** BNDES FINAME, BNDES Automático, Cartão BNDES e demais indiretas automáticas (Crédito Rural, Crédito Digital).
  - Conferência: DIRETO + INDIRETO = crédito elegível total de cada município-ano.
- **Tratamento:** desembolso de cada tipo em % do PIB do município, defasagens de 0 a 4 anos; os dois tipos **juntos** na mesma regressão (10 variáveis).
- **Efeito de cada tipo:** soma das 5 defasagens (efeito acumulado).
- **Efeitos fixos:** município e UF × ano.
- **Erro-padrão:** agrupado por município. **p usado nas decisões:** wild cluster bootstrap restrito por UF (pesos de Webb, 9.999 repetições), o mesmo da T-10 e da T-11.
- **Desfechos:** Δln emprego formal (RAIS) e Δln PIB municipal real (IPCA, R$ de 2024).
- **Heterogeneidade (sem outros testes além destes):** (a) municípios pequenos × grandes, corte na mediana da população estimada de 2006 (IBGE, SIDRA 6579); (b) por região (Norte, Nordeste, Sudeste, Sul, Centro-Oeste). Cada subgrupo roda a mesma regressão só com os seus municípios.
- **Família de Holm (32 testes):** amostra completa (2 tipos × 2 desfechos = 4) + porte (2 grupos × 2 tipos × 2 desfechos = 8) + região (5 × 2 × 2 = 20). Holm entre os 32, sobre o p do bootstrap.
- **Limite conhecido antes de rodar:** Sul (3 UFs), Sudeste (4) e Centro-Oeste (4, com o DF) têm poucas UFs para o bootstrap por UF. Com 3 UFs há só 6³ = 216 sorteios distintos de pesos, e o menor p possível fica perto de 0,01, acima da régua de Holm para o menor p (0,05 ÷ 32 ≈ 0,0016); com 4 UFs, fica perto dessa régua. Esses testes podem descrever, mas quase não podem passar.
