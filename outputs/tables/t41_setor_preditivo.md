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
