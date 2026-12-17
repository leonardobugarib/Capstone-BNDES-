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

## Resultados (gerado depois de rodar)

> Gerado por `src/t39_direto_indireto.py` em 2026-12-17. **ASSOCIAÇÃO**, exploratório. p de decisão = wild cluster bootstrap restrito por UF (Webb, 9.999 repetições); Holm entre os 32 testes.

### Em uma frase

**Nenhum dos dois tipos de crédito anda junto com o emprego depois da correção; no PIB, só passa o indireto automático nos municípios grandes.** Pela regra registrada antes de rodar, **não há direção**: na amostra completa, nem o indireto nem o direto passam em Holm, no emprego ou no PIB. Dos 32 testes, 1 passa em Holm.

### 1. De-para produto → grupo

Valores desembolsados de 2002 a 2023, R$ bilhões nominais, crédito elegível (D-004/D-011). A forma de apoio é a que a base mensal do BNDES registra; o grupo sai do produto, como registrado antes de rodar.

| Produto | Forma direta | Forma indireta | Total | Grupo |
|---|---|---|---|---|
| BNDES FINEM | 730,94 | 94,81 | 825,75 | Direto |
| BNDES MICROCRÉDITO | 1,30 | 0,00 | 1,30 | Direto |
| BNDES OUTROS PRODUTOS | 0,15 | 0,00 | 0,15 | Direto |
| BNDES MÉDIAS EMPRESAS | 0,06 | 0,00 | 0,06 | Direto |
| BNDES PRESTAÇÃO DE GARANTIA | 0,02 | 0,00 | 0,02 | Direto |
| BNDES FINAME | 11,23 | 619,77 | 630,99 | Indireto automático |
| BNDES AUTOMÁTICO | 0,00 | 228,62 | 228,62 | Indireto automático |
| CARTÃO BNDES | 0,00 | 73,83 | 73,83 | Indireto automático |
| BNDES CRÉDITO RURAL | 0,00 | 5,31 | 5,31 | Indireto automático |
| **Total direto** | 732,48 | 94,81 | **827,28** | |
| **Total indireto automático** | 11,23 | 927,53 | **938,76** | |

- **Conferência:** direto + indireto = crédito elegível de cada município-ano da T-11 (diferença máxima R$ 0,000002); total R$ 1.766,0 bi = R$ 827,3 bi direto + R$ 938,8 bi indireto.
- **Duas células fora do padrão do nome do grupo:** FINEM com forma indireta (R$ 94,8 bi, a indireta não automática: o BNDES analisa o projeto e o banco repassa) fica no direto, porque o produto é FINEM; FINAME com forma direta (R$ 11,2 bi) fica no indireto automático, porque o produto é FINAME.
- **Sem município ("DIVERSOS", código 9999998), fora da regressão:** R$ 374,4 bi do direto (45%) e R$ 10,4 bi do indireto (1,1%). Quase metade do crédito direto não tem lugar no mapa; o indireto, quase todo tem.

### 2. Resultado principal: todos os municípios

Efeito acumulado = quanto o emprego (ou o PIB) do município muda, em %, no ano e nos quatro seguintes, para um desembolso daquele tipo igual a 1% do PIB do município num ano, **mantendo o outro tipo fixo**. IC 95% com o erro agrupado por município.

| Grupo | Desfecho | Crédito | N | UFs | Efeito acumulado | IC 95% (EP por município) | p (EP por município) | p (EP por UF) | p (bootstrap por UF) | p (Holm) |
|---|---|---|---|---|---|---|---|---|---|---|
| Todos os municípios | Emprego formal | Direto | 100.168 | 27 | −0,01% | −0,03% a +0,01% | 0,327 | 0,377 | 0,427 | 1,000 |
| Todos os municípios | Emprego formal | Indireto automático | 100.168 | 27 | +0,07% | −0,01% a +0,15% | 0,070 | 0,040 | 0,053 | 1,000 |
| Todos os municípios | PIB municipal real | Direto | 100.184 | 27 | +0,03% | −0,01% a +0,07% | 0,107 | 0,157 | 0,008 | 0,237 |
| Todos os municípios | PIB municipal real | Indireto automático | 100.184 | 27 | +0,14% | +0,02% a +0,26% | 0,022 | 0,047 | 0,044 | 1,000 |

✔ = passa em Holm a 5% com sinal positivo.

### 3. Heterogeneidade: porte do município e região

Corte de porte: mediana da população estimada de 2006 = 10.688 habitantes (6 municípios sem população em 2006, criados depois, ficam fora deste corte). Cada subgrupo roda a mesma regressão só com os seus municípios.

| Grupo | Desfecho | Crédito | N | UFs | Efeito acumulado | IC 95% (EP por município) | p (EP por município) | p (EP por UF) | p (bootstrap por UF) | p (Holm) |
|---|---|---|---|---|---|---|---|---|---|---|
| Municípios pequenos | Emprego formal | Direto | 50.047 | 26 | −0,01% | −0,03% a +0,01% | 0,515 | 0,550 | 0,604 | 1,000 |
| Municípios pequenos | Emprego formal | Indireto automático | 50.047 | 26 | +0,07% | −0,02% a +0,16% | 0,131 | 0,082 | 0,086 | 1,000 |
| Municípios pequenos | PIB municipal real | Direto | 50.062 | 26 | +0,03% | −0,01% a +0,06% | 0,154 | 0,246 | 0,088 | 1,000 |
| Municípios pequenos | PIB municipal real | Indireto automático | 50.062 | 26 | +0,12% | +0,00% a +0,25% | 0,050 | 0,085 | 0,056 | 1,000 |
| Municípios grandes | Emprego formal | Direto | 50.075 | 27 | −0,02% | −0,08% a +0,04% | 0,439 | 0,431 | 0,576 | 1,000 |
| Municípios grandes | Emprego formal | Indireto automático | 50.075 | 27 | +0,16% | +0,02% a +0,30% | 0,026 | 0,032 | 0,033 | 0,918 |
| Municípios grandes | PIB municipal real | Direto | 50.076 | 27 | +0,08% | +0,03% a +0,13% | 0,001 | < 0,001 | 0,006 | 0,174 |
| Municípios grandes | PIB municipal real | Indireto automático | 50.076 | 27 | +0,30% | +0,15% a +0,44% | < 0,001 | < 0,001 | 0,001 | 0,045 ✔ |
| Norte | Emprego formal | Direto | 8.089 | 7 | −0,01% | −0,03% a +0,00% | 0,127 | 0,164 | 0,311 | 1,000 |
| Norte | Emprego formal | Indireto automático | 8.089 | 7 | −0,04% | −0,14% a +0,06% | 0,409 | 0,176 | 0,490 | 1,000 |
| Norte | PIB municipal real | Direto | 8.089 | 7 | +0,00% | −0,01% a +0,01% | 0,622 | 0,475 | 0,500 | 1,000 |
| Norte | PIB municipal real | Indireto automático | 8.089 | 7 | −0,01% | −0,17% a +0,15% | 0,910 | 0,863 | 0,794 | 1,000 |
| Nordeste | Emprego formal | Direto | 32.264 | 9 | −0,01% | −0,08% a +0,05% | 0,747 | 0,800 | 0,841 | 1,000 |
| Nordeste | Emprego formal | Indireto automático | 32.264 | 9 | +0,06% | −0,38% a +0,51% | 0,775 | 0,837 | 0,892 | 1,000 |
| Nordeste | PIB municipal real | Direto | 32.280 | 9 | +0,11% | +0,06% a +0,15% | < 0,001 | 0,010 | 0,019 | 0,551 |
| Nordeste | PIB municipal real | Indireto automático | 32.280 | 9 | +0,13% | −0,10% a +0,36% | 0,278 | 0,378 | 0,378 | 1,000 |
| Sudeste | Emprego formal | Direto | 30.024 | 4 | +0,05% | −0,06% a +0,16% | 0,351 | 0,303 | 0,685 | 1,000 |
| Sudeste | Emprego formal | Indireto automático | 30.024 | 4 | +0,06% | −0,04% a +0,17% | 0,256 | 0,284 | 0,226 | 1,000 |
| Sudeste | PIB municipal real | Direto | 30.024 | 4 | +0,13% | +0,06% a +0,20% | < 0,001 | 0,057 | 0,177 | 1,000 |
| Sudeste | PIB municipal real | Indireto automático | 30.024 | 4 | +0,13% | −0,04% a +0,31% | 0,140 | 0,254 | 0,205 | 1,000 |
| Sul | Emprego formal | Direto | 21.405 | 3 | +0,02% | −0,01% a +0,04% | 0,232 | 0,530 | 0,392 | 1,000 |
| Sul | Emprego formal | Indireto automático | 21.405 | 3 | +0,11% | +0,01% a +0,22% | 0,030 | 0,078 | 0,095 | 1,000 |
| Sul | PIB municipal real | Direto | 21.405 | 3 | +0,00% | −0,02% a +0,03% | 0,830 | 0,889 | 0,809 | 1,000 |
| Sul | PIB municipal real | Indireto automático | 21.405 | 3 | +0,13% | +0,04% a +0,23% | 0,007 | 0,462 | 0,362 | 1,000 |
| Centro-Oeste | Emprego formal | Direto | 8.386 | 4 | −0,01% | −0,05% a +0,03% | 0,536 | 0,619 | 0,610 | 1,000 |
| Centro-Oeste | Emprego formal | Indireto automático | 8.386 | 4 | +0,15% | −0,11% a +0,41% | 0,250 | 0,045 | 0,149 | 1,000 |
| Centro-Oeste | PIB municipal real | Direto | 8.386 | 4 | +0,05% | +0,02% a +0,08% | 0,003 | 0,059 | 0,596 | 1,000 |
| Centro-Oeste | PIB municipal real | Indireto automático | 8.386 | 4 | +0,51% | +0,23% a +0,79% | < 0,001 | 0,002 | 0,093 | 1,000 |

✔ = passa em Holm a 5% com sinal positivo.

### 4. Aplicação da regra

- **Emprego formal:** indireto +0,07% (Holm 1,000); direto −0,01% (Holm 1,000). **Sem direção.**
- **PIB municipal real:** indireto +0,14% (Holm 1,000); direto +0,03% (Holm 0,237). **Sem direção.**
- **Nos subgrupos** (descrição de onde aparece, sem mudar a conclusão): o indireto passa e o direto não em: pib municipal real nos municípios grandes.

### 5. Comparação com Ehrl, Pereira e Zanchi (2022)

O estudo (resumido em `research/literature_review.md`, seção 2b) usa GMM sistêmico em 3.360 municípios, 2007–2016, e acha efeito significativo do crédito **indireto** do BNDES no PIB per capita, nenhum do **direto**, e efeitos maiores em municípios pequenos.

- **Onde concorda:** no PIB, o coeficiente do indireto (+0,14% por 1% do PIB) é maior que o do direto (+0,03%); sozinho, o indireto tem p 0,044. A direção dos números é a mesma do estudo.
- **Onde não concorda:** com a régua de muitos testes, nenhum dos dois passa na amostra completa (Holm do indireto 1,000; do direto 0,237). E o indireto no PIB é maior nos municípios **grandes** (+0,12% nos pequenos × +0,30% nos grandes), o contrário do que o estudo acha.
- **No emprego**, que o estudo não mede, nenhum dos dois tipos passa em Holm em nenhum grupo.
- **Por que podem diferir:** eles usam GMM (que trata o crédito como endógeno com instrumentos internos), nível de PIB per capita e crédito per capita, 2007–2016; nós usamos efeitos fixos, crescimento e crédito em % do PIB, 2006–2023, e corrigimos para 32 testes. As magnitudes não são comparáveis diretamente (unidades diferentes); a comparação é de direção e de onde o efeito aparece.

### 6. Premissas, falhas e limites

1. **ASSOCIAÇÃO.** O BNDES e os bancos emprestam mais onde já há projeto; os efeitos fixos tiram o nível de cada município e o choque de cada UF em cada ano, mas não isso.
2. **O direto está mal localizado.** 45% dele não tem município, e o que tem é o município registrado no desembolso (provavelmente a sede do cliente). Um efeito do direto onde a obra acontece pode não aparecer aqui. Por isso o nulo do direto pesa menos que o do indireto.
3. **Desenho diferente da robustez municipal da T-11 (a)**, como pedido: efeito fixo de UF × ano (lá era de ano) e erro agrupado por município (lá o p principal era por UF). O p de decisão continua o bootstrap por UF.
4. **Tratamento muito assimétrico:** o direto chega a mais de 2.000% do PIB num município-ano (uma obra grande num município pequeno). Não cortamos extremos porque isso seria um teste a mais, fora do registro.
5. **Região:** Sul (3 UFs), Sudeste (4) e Centro-Oeste (4) quase não conseguem passar em Holm com bootstrap por UF (limite registrado antes).
6. **Dois desfechos, 32 testes, Holm entre todos.** A família é só da T-39; não entra na família de 18 testes da D-025.
7. Período 2006–2023 (defasagens desde 2002); PIB municipal pelo IPCA, R$ de 2024; emprego formal da RAIS (quebra em 2022–2023, D-013).
