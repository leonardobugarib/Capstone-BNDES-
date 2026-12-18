# T-41: o crédito ao setor ajuda a prever o emprego do setor? (PREDITIVO, exploratório)

> **Regra de leitura, escrita antes de rodar (17/12/2026, antes de qualquer previsão da T-41):**
> **"O crédito ajuda a prever se (c) ou (d) errar menos que (b) com intervalo que não cruza zero."**
>
> Como a regra é aplicada: no erro médio absoluto (MAE), com todas as células UF × setor (versão principal). "Errar menos com
> intervalo que não cruza zero" = diferença de MAE (c) − (b) ou (d) − (b) negativa, com o intervalo de 95% do bootstrap por UF
> inteiro abaixo de zero. A mesma regra é lida no RMSE e nas células com pelo menos 1.000 empregos em 2005, como conferência;
> se as leituras discordarem, o texto diz isso e a conclusão principal continua a de todas as células no MAE.
> Se só o (d) passar, a leitura diz também se o ganho vem do crédito ou do modelo, olhando o LightGBM sem o BNDES (descritivo, abaixo).

Este arquivo foi escrito e versionado (commit) **antes** de rodar. O script `src/t41_setor_preditivo.py` o reescreve depois
com os resultados, mantendo este bloco no topo sem mudar uma palavra.

## Desenho registrado antes de rodar

- **Rótulo:** PREDITIVO, exploratório. Prever bem não é causar; nada aqui é causal.
- **Unidade:** UF × setor × ano, o painel da hipótese de setor (`hypotheses.painel_setor`): setores do modelo ligando os
  subsetores do BNDES às seções da CNAE, emprego formal da RAIS em 31/12, desembolso do setor em % do PIB da UF.
- **Alvo:** crescimento do emprego do setor no estado, 100 × Δln(emprego), em pontos percentuais (p.p.).
- **Fora do tempo, como na T-32:** treino 2006–2016, teste 2017–2023; o modelo nunca vê os anos em que é avaliado. Sem efeito
  fixo de ano (o choque de um ano futuro não é conhecido). Células UF × setor que não aparecem no treino ficam fora do teste
  (o efeito fixo delas não existe); linhas sem alguma variável ficam fora de todos os modelos, para comparar nas mesmas linhas.
- **Variáveis conhecidas no fim do ano anterior:** crescimento do emprego do próprio setor no estado em t−1; crescimento do
  emprego formal e do PIB real do estado em t−1.
- **Quatro modelos:**
  (a) **média do setor no estado:** crescimento médio da célula UF × setor no treino;
  (b) **linear SEM BNDES:** efeito fixo de UF × setor + as três variáveis acima (MQO);
  (c) **linear COM BNDES:** (b) + desembolso do setor em % do PIB da UF, defasagens 0 a 4;
  (d) **LightGBM COM BNDES:** as variáveis de (c) + a média da célula no treino (no lugar do efeito fixo) + setor e região como
      variáveis categóricas. Parâmetros fixados agora, conservadores como na T-32: 300 árvores, taxa de aprendizado 0,03, 7 folhas,
      profundidade máxima 3, **mínimo de 50 linhas por folha** (a T-32 usava 15 com ~300 linhas; aqui há ~4.700), subamostra de 80%
      das linhas e das variáveis, regularização L2 = 1, semente da T-32. Nenhum ajuste olhando o teste.
  Descritivo, fora da regra: (d₀) o mesmo LightGBM **sem** as variáveis do BNDES, só para separar o ganho do modelo do ganho do crédito.
- **Métricas:** MAE e RMSE no teste, em p.p. Diferenças (c) − (b) e (d) − (b) (e, descritiva, (d) − (d₀)), com intervalo de 95%
  por bootstrap de UF (4.999 sorteios de estados com reposição, com todas as células e anos do estado; os modelos não são
  reestimados, como na T-32).
- **Conferência pedida:** tudo de novo só nas células com pelo menos 1.000 empregos em 2005 (o mesmo modelo treinado, avaliado
  nessas células), para tirar o ruído dos setores pequenos, em que poucos vínculos geram crescimentos enormes.
- **SHAP, só para descrever o (d):** média do valor absoluto por variável no teste; e a soma das variáveis do BNDES por setor, para
  ver se algum setor se destaca. Não é efeito.
- **Erro por setor (exploratório, sem correção de Holm):** MAE de (b), (c) e (d) em cada setor, com a diferença e o intervalo de 95%
  do bootstrap por UF. Com cerca de 17 setores, é de esperar que um intervalo fique abaixo de zero por acaso; a tabela descreve, não decide.
- **Limites conhecidos antes de rodar:** a RAIS muda de fonte em 2022–2023 (eSocial); o setor do crédito vem do subsetor do BNDES e o
  do emprego, da CNAE do estabelecimento; o estado do crédito pode ser o da sede do cliente; um só período de teste.

## Resultados (gerado depois de rodar)

> Gerado por `src/t41_setor_preditivo.py` em 2026-12-17. **PREDITIVO, exploratório.** Treino 2006–2016, teste 2017–2023; bootstrap por UF com 4.999 sorteios.

### Em uma frase

**Pela regra, o LightGBM com o crédito ao setor erra menos que o linear sem ele (−0,31 p.p.), mas o ganho é do modelo: sem o crédito, ele erra o mesmo.**

Pela regra registrada antes de rodar (MAE, todas as células): **passa, pelo LightGBM**; o linear com o crédito não passa. Conferências: RMSE com todas as células, não ajuda; MAE nas células com pelo menos 1.000 empregos em 2005, ajuda; RMSE nessas células, ajuda.

**De onde vem o ganho (leitura registrada para o caso de só o (d) passar):** o mesmo LightGBM **sem** o crédito erra 9,41 p.p., contra 9,44 p.p. com ele ((d) − (d₀) = +0,03 p.p., −0,03 a +0,09). O ganho vem do modelo (não linear, com setor, região e a média da célula), e não do crédito. No linear, o crédito não muda o erro ((c) − (b) = +0,01 p.p.). E a simples média do setor no estado (8,88 p.p.) erra menos que todos os modelos.

### 0. Dados

- Painel: 8.748 linhas UF × setor × ano em 2006–2023, 18 setores; 8.625 com crescimento do emprego definido (célula sem emprego num ano não tem crescimento).
- Treino: 5.285 linhas; teste: 3.328 linhas. Fora: 12 linhas sem alguma variável (sobretudo o primeiro ano de cada célula) e 0 linhas do teste de células que não existem no treino.
- Células com pelo menos 1.000 empregos em 2005: 2.961 linhas do teste (89%).

### 1. Erro no teste: todas as células

| Modelo | MAE (p.p.) | RMSE (p.p.) |
|---|---|---|
| (a) Média do setor no estado | 8,88 | 18,96 |
| (b) Linear SEM BNDES | 9,75 | 19,24 |
| (c) Linear COM BNDES | 9,76 | 19,25 |
| (d) LightGBM COM BNDES | 9,44 | 18,92 |
| (d₀) LightGBM SEM BNDES (descritivo) | 9,41 | 18,78 |

| Comparação | MAE: diferença | IC 95% (UF) | RMSE: diferença | IC 95% (UF) |
|---|---|---|---|---|
| (c) − (b): o crédito no linear | +0,01 p.p. | 0,00 a +0,02 | +0,01 p.p. | 0,00 a +0,02 |
| (d) − (b): LightGBM com crédito × linear sem | −0,31 p.p. | −0,60 a −0,01 | −0,33 p.p. | −1,66 a +0,83 |
| (d) − (d₀): o crédito dentro do LightGBM (descritivo) | +0,03 p.p. | −0,03 a +0,09 | +0,14 p.p. | +0,02 a +0,28 |

### 2. Erro no teste: células com pelo menos 1.000 empregos em 2005

| Modelo | MAE (p.p.) | RMSE (p.p.) |
|---|---|---|
| (a) Média do setor no estado | 7,09 | 11,93 |
| (b) Linear SEM BNDES | 7,82 | 12,38 |
| (c) Linear COM BNDES | 7,83 | 12,39 |
| (d) LightGBM COM BNDES | 7,22 | 12,02 |
| (d₀) LightGBM SEM BNDES (descritivo) | 7,27 | 12,06 |

| Comparação | MAE: diferença | IC 95% (UF) | RMSE: diferença | IC 95% (UF) |
|---|---|---|---|---|
| (c) − (b): o crédito no linear | +0,01 p.p. | 0,00 a +0,02 | +0,01 p.p. | 0,00 a +0,02 |
| (d) − (b): LightGBM com crédito × linear sem | −0,60 p.p. | −0,80 a −0,40 | −0,36 p.p. | −0,73 a −0,02 |
| (d) − (d₀): o crédito dentro do LightGBM (descritivo) | −0,05 p.p. | −0,09 a 0,00 | −0,04 p.p. | −0,12 a +0,04 |

Diferença negativa = o primeiro modelo erra menos. O intervalo sorteia estados inteiros (todas as células e anos), sem reestimar os modelos, como na T-32.

### 3. SHAP do (d), só para descrever

| Variável | Média de \|SHAP\| (p.p.) |
|---|---|
| Emprego do estado no ano anterior | 3,428 |
| Média do setor no estado (treino) | 2,330 |
| Emprego do setor no ano anterior | 1,862 |
| Setor | 0,782 |
| BNDES ao setor, % do PIB (t−3) | 0,488 |
| PIB do estado no ano anterior | 0,445 |
| BNDES ao setor, % do PIB (t−0) | 0,290 |
| BNDES ao setor, % do PIB (t−1) | 0,171 |
| BNDES ao setor, % do PIB (t−4) | 0,141 |
| Região | 0,119 |
| BNDES ao setor, % do PIB (t−2) | 0,085 |

As cinco variáveis do BNDES somam 1,174 p.p., 12% do total. Conferência: valor-base + soma dos SHAP = previsão (diferença máxima 3.6e-13).

Peso das variáveis do BNDES por setor (média de |SHAP| somada nas 5 defasagens, p.p.): Organismos internacionais 2,759; Eletricidade e gás 1,523; Extrativa 1,517; Construção 1,439; Artes 1,255; Administração pública 1,205; Agropecuária 1,204; Transporte 1,197; Finanças 1,162; Água e esgoto 1,116; Comércio 1,104; Transformação 1,036; Outros serviços / Serviços domésticos 1,034; Educação 0,972; Alojamento e alimentação 0,868; Imobiliário / Profissionais / Administrativas 0,839; Saúde 0,811; Informação e comunicação 0,719.

### 4. Erro por setor (exploratório, sem correção de Holm)

| Setor | Linhas no teste | MAE (b) | MAE (c) | MAE (d) | (c) − (b) [IC 95%] | (d) − (b) [IC 95%] | (d) − (d₀) [IC 95%] |
|---|---|---|---|---|---|---|---|
| Construção | 189 | 10,96 | 10,97 | 8,22 | +0,01 p.p. [0,00 a +0,03] | −2,74 p.p. [−3,80 a −1,74] **↓** | −0,54 p.p. [−0,78 a −0,31] **↓** |
| Informação e comunicação | 189 | 8,81 | 8,81 | 7,51 | 0,00 p.p. [−0,01 a 0,00] | −1,31 p.p. [−1,94 a −0,70] **↓** | −0,10 p.p. [−0,18 a −0,02] **↓** |
| Agropecuária | 189 | 7,42 | 7,40 | 6,28 | −0,02 p.p. [−0,05 a 0,00] | −1,15 p.p. [−1,70 a −0,64] **↓** | −0,13 p.p. [−0,31 a +0,02] |
| Educação | 189 | 13,44 | 13,44 | 12,44 | 0,00 p.p. [0,00 a 0,00] | −1,00 p.p. [−1,68 a −0,21] **↓** | −0,05 p.p. [−0,19 a +0,09] |
| Alojamento e alimentação | 189 | 8,61 | 8,60 | 7,65 | −0,01 p.p. [−0,01 a 0,00] **↓** | −0,96 p.p. [−1,45 a −0,51] **↓** | +0,16 p.p. [+0,04 a +0,27] |
| Eletricidade e gás | 189 | 11,44 | 11,55 | 10,61 | +0,11 p.p. [+0,04 a +0,19] | −0,83 p.p. [−1,52 a −0,10] **↓** | −0,08 p.p. [−0,28 a +0,11] |
| Outros serviços / Serviços domésticos | 189 | 9,56 | 9,56 | 8,86 | 0,00 p.p. [0,00 a +0,01] | −0,70 p.p. [−1,40 a −0,07] **↓** | +0,09 p.p. [−0,09 a +0,30] |
| Saúde | 189 | 6,61 | 6,62 | 6,03 | +0,01 p.p. [0,00 a +0,01] | −0,58 p.p. [−1,08 a −0,07] **↓** | −0,08 p.p. [−0,25 a +0,14] |
| Comércio | 189 | 3,44 | 3,51 | 3,03 | +0,07 p.p. [+0,05 a +0,09] | −0,41 p.p. [−0,68 a −0,15] **↓** | −0,13 p.p. [−0,22 a −0,03] **↓** |
| Extrativa | 189 | 12,73 | 12,75 | 12,53 | +0,02 p.p. [0,00 a +0,04] | −0,20 p.p. [−1,31 a +1,33] | +0,17 p.p. [−0,15 a +0,50] |
| Imobiliário / Profissionais / Administrativas | 189 | 5,65 | 5,66 | 5,53 | 0,00 p.p. [−0,01 a +0,01] | −0,13 p.p. [−0,70 a +0,54] | −0,25 p.p. [−0,49 a −0,04] **↓** |
| Transporte | 189 | 4,25 | 4,33 | 4,22 | +0,08 p.p. [+0,04 a +0,13] | −0,03 p.p. [−0,44 a +0,42] | −0,08 p.p. [−0,21 a +0,03] |
| Transformação | 189 | 4,75 | 4,70 | 4,83 | −0,06 p.p. [−0,13 a +0,02] | +0,07 p.p. [−0,40 a +0,52] | +0,03 p.p. [−0,10 a +0,17] |
| Água e esgoto | 189 | 10,67 | 10,67 | 10,78 | +0,01 p.p. [0,00 a +0,01] | +0,11 p.p. [−0,87 a +1,43] | +0,27 p.p. [−0,18 a +0,85] |
| Finanças | 189 | 5,88 | 5,88 | 6,07 | 0,00 p.p. [−0,01 a +0,01] | +0,19 p.p. [−0,38 a +0,82] | −0,01 p.p. [−0,16 a +0,14] |
| Artes | 189 | 10,90 | 10,90 | 11,43 | 0,00 p.p. [−0,01 a 0,00] | +0,54 p.p. [−0,44 a +1,72] | +0,50 p.p. [+0,27 a +0,76] |
| Administração pública | 189 | 8,90 | 8,91 | 9,63 | +0,01 p.p. [−0,03 a +0,05] | +0,72 p.p. [+0,28 a +1,14] | +0,08 p.p. [−0,12 a +0,32] |
| Organismos internacionais | 115 | 45,38 | 45,37 | 50,22 | 0,00 p.p. [−0,01 a 0,00] | +4,84 p.p. [−2,53 a +11,25] | +1,06 p.p. [+0,31 a +1,91] |

**↓** = intervalo inteiro abaixo de zero: (c) − (b) em 1, (d) − (b) em 9 e (d) − (d₀) em 4 de 18 setores. **Sem correção de Holm:** com 18 setores, é de esperar cerca de 0,5 intervalo abaixo de zero por comparação só por acaso. Onde (d) ganha de (b) mas não de (d₀), o ganho é do modelo, e não do crédito. A tabela descreve onde olhar, e não decide.

### 5. Leitura pela regra registrada

- Todas as células (principal), (c) − (b), MAE: +0,01 p.p. (0,00 a +0,02) → **não passa**.
- Todas as células (principal), (d) − (b), MAE: −0,31 p.p. (−0,60 a −0,01) → **passa**.
- Células com pelo menos 1.000 empregos em 2005 (conferência), (c) − (b), MAE: +0,01 p.p. (0,00 a +0,02) → **não passa**.
- Células com pelo menos 1.000 empregos em 2005 (conferência), (d) − (b), MAE: −0,60 p.p. (−0,80 a −0,40) → **passa**.

Descritivo: o crédito dentro do LightGBM ((d) − (d₀)) muda o MAE em +0,03 p.p. (−0,03 a +0,09).

### 6. Limites

- Preditivo, não causal: um modelo pode prever bem com uma variável que não causa nada, e o contrário.
- A RAIS muda de fonte em 2022–2023 (eSocial), dentro do teste.
- O setor do crédito vem do subsetor do BNDES; o do emprego, da CNAE do estabelecimento. O estado pode ser o da sede do cliente.
- Um só período de teste (2017–2023); o intervalo mede a incerteza sobre os estados, não sobre o ajuste do modelo.
- A tabela por setor é exploratória e sem Holm.
