# Handoff: Análise → Revisão (Claude → Perplexity)
> Handoff mais recente no topo. Envie as evidências, não só um resumo.

---
## 2026-12-17 (4) · T-41: o crédito ao setor ajuda a prever o emprego do setor? (preditivo, exploratório)
**Data:** 2026-12-17
**IDs das tarefas:** T-41 (pedida pelo Leonardo no chat), T-14/T-15
**Decisões usadas:** D-026 (preditivo exploratório, como a T-32), D-013 (RAIS 2022–2023), D-016 (painel de setor da H4)
**Commit / branch:** main (`2d2762e` registro prévio; commit seguinte com os resultados)
**Pedido ao revisor:** (1) a regra foi aplicada como escrita? (2) a leitura "passa, mas o ganho é do modelo" está bem sustentada pelo (d₀), que foi registrado antes como descritivo? (3) o texto do site deixa claro que a tabela por setor é exploratória?

**O que foi feito**
1. Registro antes de rodar: regra ("O crédito ajuda a prever se (c) ou (d) errar menos que (b) com intervalo que não cruza zero"), aplicada ao MAE com todas as células; RMSE e células com 1.000+ empregos como conferência; (d₀) LightGBM sem o BNDES registrado como descritivo, para separar modelo de crédito; parâmetros do LightGBM fixados (os da T-32, com 50 linhas por folha).
2. `src/t41_setor_preditivo.py`: painel de `hypotheses.painel_setor` (8.625 linhas com alvo, 18 setores); treino 5.285 linhas, teste 3.328; 12 linhas sem variável; nenhuma célula do teste sem treino.
3. Bootstrap por UF (4.999), SHAP do (d) e erro por setor com intervalo, sem Holm.
4. Parágrafo "E por setor?" no fim de "O BNDES melhora a previsão?"; slide no apêndice do deck; bloco `setor_prev`; `numeros_finais.md`.

**Principais resultados (PREDITIVO)**
- MAE: (a) 8,88 p.p., (b) 9,75 p.p., (c) 9,76 p.p., (d) 9,44 p.p., (d₀) 9,41 p.p..
- (c) − (b) +0,01 p.p. [0,00 a +0,02 p.p.]: não passa. (d) − (b) −0,31 p.p. [−0,60 a −0,01 p.p.]: **passa**. (d) − (d₀) +0,03 p.p. [−0,03 a +0,09 p.p.]: o crédito não reduz o erro dentro do LightGBM.
- Células com 1.000+ empregos: (d) − (b) −0,60 p.p. [−0,80 a −0,40 p.p.]; (d) − (d₀) −0,05 p.p. [−0,09 a 0,00 p.p.].
- RMSE com todas as células: (d) − (b) −0,33 p.p. [−1,66 a +0,83 p.p.], não passa.
- SHAP: as variáveis do BNDES somam 12% do total; a que mais pesa é emprego do estado no ano anterior.
- Por setor (sem Holm): o crédito reduz o erro do LightGBM em 4 de 18 setores (construção, informação e comunicação, comércio, imobiliário / profissionais / administrativas); piora em alguns (alojamento, artes, organismos internacionais).

**Premissas adotadas**
- Variáveis conhecidas em t−1: crescimento do emprego do setor no estado, do emprego e do PIB do estado (a T-32 usava as duas do estado).
- Efeito fixo de UF × setor no linear; média da célula, setor e região no LightGBM.
- O mesmo modelo treinado é avaliado nas células com 1.000+ empregos (não foi retreinado nelas).

**Falhas / o que não foi feito**
- A regra, como escrita, dá "ajuda" por causa do LightGBM; a leitura com o (d₀) mostra que o ganho é do modelo. O título e o texto dizem isso, mas é uma leitura em duas camadas.
- A RAIS muda de fonte em 2022–2023, dentro do teste; não rodei "até 2021".
- O setor "organismos internacionais" é minúsculo e tem erro enorme; ficou na tabela.

**Perguntas para o Leonardo**
1. Registrar a T-41 como D-034?
2. A construção se destaca por setor. Vale um teste confirmatório só da construção, com regra escrita antes, ou fica como exploratório?

## 2026-12-17 (3) · T-40: onde cada real de subsídio rende mais (prescritivo sob incerteza sobre a T-39)
**Data:** 2026-12-17
**IDs das tarefas:** T-40 (pedida pelo Leonardo no chat), T-14/T-15 (relatório e deck)
**Decisões usadas:** D-032 (de-para e regressões da T-39), D-031 e D-023 (subsídio por forma, DPMFi), D-029 (modelo de menor custo, que vira a segunda camada), D-007 (IPCA)
**Commit / branch:** main (`da33403` registro prévio; commit seguinte com os resultados e a integração)
**Pedido ao revisor:** (1) a regra foi aplicada como escrita? (2) medir o CVaR sobre o **ganho** frente à divisão atual (e não sobre o nível) é defensável? (3) o texto do site deixa claro que o "mais de 99%" supõe que a associação é efeito?

**O que foi feito**
1. **Registro antes de rodar:** regra ("A divisão CVaR vira recomendação só se, em 10.000 cenários novos, ganhar da divisão atual em pelo menos 90% deles e o CVaR 10% do ganho não for negativo"), desenho, unidades, restrições, sementes e limites, no topo de `outputs/tables/t40_retorno.md`, commitados em `da33403`. O script confere que o bloco não mudou (teste).
2. **Covariâncias:** as 12 regressões da T-39 (amostra completa e 5 regiões, PIB e emprego) rodadas de novo só para guardar a covariância 2 × 2 (direto, indireto), com erro por município e por UF (`outputs/tables/t40_coeficientes_vcov.csv`). Coeficientes e EP batem com a T-39 (diferença ~1e-18). Não foi preciso supor independência entre direto e indireto.
3. **Insumos:** crédito com município de 2011–2017 por região × tipo em R$ de 2024 (`t40_celulas.csv`: direto R$ 388,4 bi, indireto R$ 816,6 bi); κ = empregos por R$ de PIB ponderado pelo crédito; subsídio por R$ (T-38): direta R$ 0,128, indireta automática R$ 0,100.
4. **Programas lineares** (`src/t40_retorno.py`, scipy/HiGHS): (a) média, (b) SAA com 500 cenários, (c) CVaR 10% de Rockafellar–Uryasev, para o PIB e para o emprego; avaliação em 10.000 cenários novos; VSS; gap em 20 lotes; robustez com o erro por UF.
5. **Integração:** subseção "Onde cada real de subsídio rende mais" no início de "Para onde o crédito deveria ir?" (o modelo de menor custo virou "E se não soubermos o retorno"); slide antes do prescritivo; número na diretriz 1 (relatório e deck); SAA, CVaR e VSS no glossário; bloco `retorno` e `_gerado/tabela_retorno.md`; `numeros_finais.md`.

**Checagens**
| Checagem | Resultado |
|---|---|
| Coeficientes = T-39 | diferença máxima ~1e-18 (teste) |
| Soma das regiões = total | diferença R$ 0 |
| Soluções respeitam as restrições | crédito total, banda 50–150%, indireto ≥ atual, subsídio ≤ atual (teste em todas as 16 soluções) |
| CVaR com cenários iguais = média; CVaR evita célula arriscada | testes com dado simulado |
| Registro prévio intacto | igual ao do commit `da33403` (teste) |
| Gap da SAA | PIB CVaR +R$ 0,5 bi; emprego CVaR +1,3 mil: 500 cenários bastam |
| Testes | todos passam (`python -m pytest tests`) |

**Principais resultados (PRESCRITIVO sobre ASSOCIAÇÃO)**
- Por R$ 1 de subsídio: indireto R$ 1,40 de PIB por ano (R$ 0,20 a R$ 2,59); direto R$ 0,25 (−R$ 0,05 a R$ 0,56). Emprego: faixa cruza zero; custo por emprego de R$ 124 mil a sem limite (indireto), de R$ 2,8 milhões a sem limite (direto).
- Equilíbrio: o direto precisaria de 0,179% (estimado +0,032%; chance menos de 1%).
- PIB, divisão CVaR: move R$ 56,8 bi para o indireto; ganho +R$ 28,2 bi/ano; P(ganho > 0) mais de 99%; CVaR +R$ 15,3 bi; pela média +R$ 29,2 bi com CVaR +R$ 5,2 bi; VSS +R$ 10,1 bi. Regiões: Norte −50%, Nordeste −17%, Sudeste +9%, Sul −4%, Centro-Oeste +22%.
- Emprego, divisão CVaR: +79,4 mil; P mais de 99%; CVaR +26,0 mil; pela média, CVaR −33,5 mil; VSS +59,6 mil.
- **Pela regra, passa no PIB e no emprego.** Robustez com erro por UF: P(ganho > 0) 100% (PIB) e 100% (emprego).

**Premissas adotadas**
- Coeficientes de associação tratados como efeito dentro do modelo (é o que "prescritivo sobre associação" quer dizer); a incerteza sorteada é só a estatística (normal multivariada).
- CVaR medido sobre o ganho frente à divisão atual (registrado antes): a divisão atual vale zero em todo cenário.
- Subsídio por R$ da forma direta (0,128) para todo o direto, como pedido; o FINEM repassado por banco tem 0,095.
- κ ponderado pelo crédito de cada célula; PIB e emprego sorteados de forma independente; regiões independentes.
- "PIB a mais por ano" = soma, sobre os anos de crédito, do aumento do PIB anual associado a cada ano de crédito depois de 5 anos.

**Falhas / o que não foi feito**
- A probabilidade alta não inclui a dúvida causal nem o fato de os coeficientes regionais não passarem em Holm na T-39; o texto diz isso, mas a banca pode ler "mais de 99%" como garantia.
- (a) e (b) dão a mesma divisão por construção (objetivo linear); está explicado no texto.
- A divisão que rende mais corta Norte e Nordeste, o oposto do piso regional da segunda camada. Não há um modelo que junte os dois objetivos.

**Perguntas para o Leonardo**
1. ~~Registrar a T-40 como D-033?~~ **Respondida em 17/12:** sim, registrada e aprovada como D-033.
2. O conflito "render mais × chegar a quem tem menos" merece uma frase no Resumo e na Conclusão do relatório? Hoje está só na subseção, no slide e na diretriz 1.
3. Quer um terceiro programa que maximize o retorno **com** o piso regional da D-029? Responderia quanto PIB associado custa a cobertura regional.

## 2026-12-17 (2) · T-39: qual crédito, e onde, anda junto com emprego (direto × indireto automático por município)
**Data:** 2026-12-17
**IDs das tarefas:** T-39 (pedida pelo Leonardo no chat), T-14/T-15 (relatório e deck)
**Decisões usadas:** D-032 (registro desta tarefa), D-002 (município como robustez), D-004/D-011 (crédito elegível da base mensal), D-007 (IPCA), D-013 (RAIS 2022–2023), D-031 (leitura da literatura por forma de apoio)
**Commit / branch:** main (`0985794` registro prévio; commit seguinte com os resultados e a integração)
**Pedido ao revisor:** (1) a regra foi aplicada como escrita? (2) o de-para por produto (FINEM indireta no direto; FINAME direta no indireto) é defensável? (3) algum texto do site sugere causa ou direção que a regra não autoriza?

**O que foi feito**
1. **Registro antes de rodar:** regra ("Há direção se o indireto passar em Holm e o direto não"), desenho, família de 32 testes e o limite das regiões com poucas UFs, escritos no topo de `outputs/tables/t39_direto_indireto.md` e commitados em `0985794`, antes de qualquer estimativa. O script mantém esse bloco e acrescenta os resultados embaixo (teste confere).
2. **Dados:** população estimada por município em 2006 (SIDRA 6579, `data/raw/ibge_pop_municipios_2006_2026-12-17.json`, nova fonte em `src/download.py`). Base mensal do BNDES agregada por ano × município × produto × forma (`data/processed/bndes_desembolso_mun_produto_ano.csv`).
3. **Estimação** (`src/t39_direto_indireto.py`): painel municipal da T-11 (`robustness.painel_municipio`) + direto e indireto em % do PIB do município, defasagens 0–4, os dois na mesma regressão; efeitos fixos de município e UF × ano; EP agrupado por município; p de decisão = wild cluster bootstrap restrito por UF (Webb, 9.999). Bootstrap reescrito em conta por UF (`wild_bootstrap_rapido`), com p idêntico ao de `hypotheses.wild_bootstrap` (teste).
4. **Integração:** subseção "Qual crédito anda junto com emprego" em "Onde o efeito poderia estar escondido"; slide logo depois do de coeficientes; bloco `dirind` e tabela `_gerado/tabela_direto_indireto.md` (`src/site_numeros.py`); números em `numeros_finais.md`; comparação em `research/literature_review.md` (2b). **Diretriz 1 sem linha nova**, porque não há direção.

**Checagens**
| Checagem | Resultado |
|---|---|
| Direto + indireto = crédito elegível por município-ano (T-11) | diferença máxima R$ 0,000002; merge outer sem chave sem par |
| Total 2002–2023 | R$ 1.766,0 bi = R$ 827,3 bi direto + R$ 938,8 bi indireto (nominais) |
| Sem município ("DIVERSOS") | direto R$ 374,4 bi (45%); indireto R$ 10,4 bi (1,1%) |
| População 2006 | 5.571 códigos; 6 municípios do painel sem valor (criados depois), fora do corte de porte; mediana 10.688 hab. |
| Estimador com dado simulado | recupera −0,2 e +0,5 (teste) |
| Bootstrap rápido × original | p idênticos (teste) |
| Testes | 78 passam (`python -m pytest tests`) |
| Quarto | `quarto render site` sem avisos; nenhuma variável pendente; slide conferido no Edge headless a 1280 × 720 |

**Principais resultados (ASSOCIAÇÃO)**
- Todos os municípios: emprego direto −0,01% (p 0,427), indireto +0,07% (p 0,053; Holm 1,000); PIB direto +0,03% (p 0,008; Holm 0,237), indireto +0,14% (p 0,044; Holm 1,000). Por desembolso de 1% do PIB do município, efeito acumulado em 5 anos.
- Dos 32 testes, só 1 passa em Holm: indireto no PIB dos municípios grandes (+0,30%, Holm 0,045). Direto no PIB dos grandes: p 0,006, Holm 0,174.
- **Regra: sem direção** (no emprego e no PIB). Contra Ehrl, Pereira e Zanchi (2022): números do PIB na mesma direção, mas não passam na correção, e aparecem nos municípios grandes, não nos pequenos.

**Premissas adotadas**
- Grupo pelo produto, como pedido: FINEM com forma indireta (R$ 94,8 bi, indireta não automática) conta como direto; FINAME com forma direta (R$ 11,2 bi) conta como indireto automático. Na D-031 a indireta não automática é um grupo à parte.
- Efeito fixo de UF × ano e EP por município, como pedido (a T-11 (a) usava efeito de ano e EP por UF).
- "Passar" = Holm < 0,05 **com sinal positivo** (um negativo seria "sinal contrário"); escrito no registro prévio.
- Heterogeneidade por amostras separadas (equivale a interagir tudo, inclusive os efeitos fixos).
- IC da figura com EP por município (pedido); é mais estreito que o bootstrap por UF, por isso o ponto cheio (Holm) é o que vale.

**Falhas / o que não foi feito**
- O direto é mal localizado: 45% sem município e o resto no município do cliente. O nulo do direto diz pouco.
- Tratamento muito assimétrico (direto chega a > 2.000% do PIB num município-ano); não cortamos extremos porque seria teste fora do registro.
- Sul (3 UFs), Sudeste e Centro-Oeste (4) quase não conseguem passar em Holm com bootstrap por UF (limite registrado antes).

**Perguntas para o Leonardo**
1. ~~A T-39 vira decisão registrada (D-032)?~~ **Respondida em 17/12:** sim, registrada e aprovada como D-032.
2. Quer uma frase na conclusão do deck sobre o achado do PIB nos municípios grandes, ou fica só no slide e na subseção (minha recomendação: só no slide, porque não muda nenhuma diretriz)?

---
## 2026-12-17 · Selic anual na linha do tempo e rótulos de análise sem caixa alta
**IDs das tarefas:** T-14/T-15 (deck, relatório e site)
**Pedido ao revisor:** ver se a frase nova do relatório sobre 2008–2009 × 2026 (Selic) está correta e equilibrada.

**O que foi feito**
1. **Selic do ano na faixa de economia** da figura "Por que agora" (`src/slide_contexto.py`, `selic_anual()`): taxa mensal do BCB (SGS 4390, `data/raw/bcb_selic_mensal_2026-11-07.json`) acumulada nos meses completos; o mês do download fica fora; 2026 = janeiro a outubro, anualizada (ponto vazio). A meta do Copom de dez/2026 (13,75%) fica na mesma escala, em âmbar. Valores marcados: máximo (2003, 23,3%), 2009 (9,9%) e mínimo (2020, 2,8%). Os rótulos de texto "Crise global", "Recessão 2014–2016" e "Pandemia" saíram da figura (`figura = 0` no CSV), porque repetiam o nome das eras; o PIB do 3º tri/2026 desceu para a linha de baixo.
2. **Bloco `contexto`** ganhou `selic_2008`, `selic_2009`, `selic_2025`, `selic_atual` e o período. O relatório e as notas do slide dizem o que se repete de 2009 (economia fraca, BNDES em expansão, linhas abaixo do mercado) e o que não se repete (os juros hoje estão mais altos).
3. **Rótulos sem caixa alta** em tudo o que é público: "DESCRITIVO" → "Análise descritiva", "PREDITIVO" → "Análise preditiva", "PRESCRITIVO" → "Análise prescritiva", "ASSOCIAÇÃO" → "Associação", "CAUSAL" → "Leitura causal". Mudou nos `.qmd`, nas linhas de código que escrevem legendas, tabelas e o painel (`site_numeros`, `slides_figuras`, `slide_contexto`, `t33_painel`, `t36`, `t37`, `t38`, `prescritivo`, `t12_figures`, `analysis`) e nas duas figuras com texto embutido (`t10_estudo_evento.png`, `t12_subsidio_ano.png`). Selos de bloco, etiquetas dos cartões e cabeçalhos de tabela deixaram de ser maiúsculos no CSS do deck e do site. Os `.md` internos em `outputs/tables/` mantêm o rótulo antigo.

**Checagens**
| Checagem | Resultado |
|---|---|
| Números mudaram? | Não: tabelas de t33, t35, t36, t37 e t38 regeradas idênticas (na t38 só mudava a data de geração; o arquivo foi restaurado) |
| Rótulos em maiúsculas | nenhum nos `.qmd`, `_gerado`, `_variables.yml`, painel, `figuras_textos.json` e páginas renderizadas; teste novo `test_rotulos_de_analise_sem_caixa_alta` |
| Selic | teste `test_selic_anual` (12 meses nos anos fechados; 2009 entre 9% e 11%; 2020 entre 2% e 3,5%) |
| Tela | Edge sem interface a 1280 × 720: slides 3, 4, 12 e 20 sem corte |
| Testes | 73 passam |

**Premissas, falhas e perguntas**
- Selic do ano = taxa acumulada no ano (efetiva), não a meta. A meta só aparece no ponto de dez/2026.
- **O título contrasta com os dados de juros:** a Selic de 2009 (9,9%) foi mais baixa que a de 2026 (14,2%). Em 2008 foi 12,5%. O título pedido ("Juros altos, economia fraca e BNDES em expansão: a combinação de 2009 está de volta") foi mantido; o Leonardo decide se troca.

---
## 2026-12-16 (8) · "Por que agora" (linha do tempo 2002–2026), "Como o BNDES decide hoje × critério proposto", sexta diretriz
**Data:** 2026-12-16
**IDs das tarefas:** T-14/T-15 (deck, relatório e site)
**Insumos:** `research/criterios_e_contexto.md` e `research/contexto_macro.md` (eras aprovadas na D-022)
**Pedido ao revisor:** (1) conferir os números de 2024–2026 na fonte primária (Relatório Anual 2025 do BNDES, Copom, Agência Gov), porque vários vêm de imprensa; (2) ver se a frase do TCU e o resumo do estudo da RCF (2026) estão fiéis às fontes; (3) ver se o critério proposto diz mais do que a evidência sustenta.

**O que foi feito**
1. **Dados da linha do tempo, com fonte em cada linha:** `research/contexto_2002_2023.csv` (10 marcos dentro do período dos dados) e `research/contexto_2024_2026.csv` (8 marcos fora dele: NIB, recorde de 2025, Plano Brasil Soberano e a 3ª etapa, Selic de dez/2026, PIB do 3º tri/2026, LCD). Os rótulos usam `{v1}`/`{v2}`: todo número sai das colunas `valor`/`unidade`. Colunas de desenho (`tipo`, `linha`, `alinha`, `figura`) explicadas no docstring.
2. **`src/slide_contexto.py`** → `site/figuras/slide_contexto.png`: três faixas (economia; política e programas; o BNDES), as sete eras de `timeline.py` ao fundo, anos de recessão (CODACE) e de queda do PIB (IBGE) também de `timeline.py`, e 2024–2026 num painel à direita, em outra cor, marcado "fora dos dados". Título, legenda e fonte vão para `figuras_textos.json` (estilo da casa: título fora da imagem). `valores()` alimenta o bloco `contexto` do `_variables.yml` (via `site_numeros.py`).
3. **Deck:** slide "Por que agora" logo depois do slide da pergunta (bloco 1), com o título pedido; slide "Como o BNDES decide hoje × critério proposto" no bloco 6, depois do painel e antes das diretrizes (três filtros, frase do TCU 494/2019 e os 44% do bloco porte, à esquerda; as três faixas, à direita); uma frase por era nas notas do slide das eras; **sexta diretriz também no deck** (título passou a "seis diretrizes"), para o deck e o relatório dizerem a mesma coisa. CSS novo `.decide` em `site/tema/tema.scss`.
4. **Relatório:** capítulo "Contexto: 2002 a 2026" depois de "A pergunta" (figura, tabela das eras com links, 2024–2026 com links); seção "Como o crédito é alocado hoje e um critério proposto" antes das diretrizes (tabela dos filtros, TCU, estudo da RCF, tabela das três faixas com a evidência do projeto, limites); sexta diretriz; "cinco" → "seis" no resumo e na abertura das diretrizes.
5. **Glossário:** Adicionalidade, Copom, FGE, LCD, NIB, Plano Brasil Soberano, Política de Dinamização Regional, Políticas Operacionais.
6. Script registrado em `src/README.md`, no notebook de reprodução e na página "Dados e código". Deck autônomo refeito.

**Checagens**
| Checagem | Resultado |
|---|---|
| Códigos internos no site (D-0xx, T-xx, R-xx, H1–H8) | grep nos `.qmd`, `_variables.yml`, `_gerado`, painel e `figuras_textos.json`: nenhum fora da página do percurso; `test_sem_codigos.py` passa |
| Eleição ou governo no slide "Por que agora" | teste novo (`test_slide_contexto.py`) procura eleição, governo, presidente, posse no título, nos rótulos e no slide: nada |
| Números antigos mudaram? | Não: o `_variables.yml` só ganhou o bloco `contexto` e o texto da figura nova |
| Slides novos cabem na tela | prints no Edge sem interface a 1280 × 720 dos slides 3 (por que agora), 20 (decide hoje × proposto) e 21 (seis diretrizes): nada cortado |
| `quarto render site` | sem avisos; publicado no `gh-pages` |
| Testes | 71 passam (novo: `test_slide_contexto.py`, 4 testes) |

**Premissas adotadas**
- Eixo anual: cada ano ocupa de ano − 0,5 a ano + 0,5, como nas outras figuras; um marco mensal cai na fração do ano.
- Plano Brasil Soberano: a fonte diz "meados de 2025"; a figura usa ago/2025 (marcado como aproximado no CSV). FGI PEAC: posição anual (2020–2022).
- Os valores de 2024–2026 estão em R$ correntes e não se comparam com a série do projeto (R$ de 2024, só crédito elegível); isso está na legenda, nas notas e no relatório.
- O critério proposto não traz parâmetros numéricos (teto por R$ 1 mil, gatilho, prazo da faixa de crise), como pede a pergunta 3 de `criterios_e_contexto.md`.
- O deck diz "programas do governo" no filtro 1 (texto pedido); a regra "nada sobre eleição ou governo" foi aplicada ao slide "Por que agora".

**Falhas / o que não foi feito**
- Nenhum número de 2024–2026 foi conferido na fonte primária nesta sessão: eles vêm da pesquisa de 16/12 (`criterios_e_contexto.md`), que tem fontes de imprensa.
- A figura mostra a Selic só em 2026. O título compara com 2009, mas a figura não mostra a Selic de 2008–2009; a semelhança com 2009 aparece pela crise, pela queda do PIB, pelos empréstimos do Tesouro e pelo PSI.
- A letra da figura nova fica pequena no slide (cerca de 11 px a 1280 × 720), como nas outras figuras de slide.

**Perguntas para o Leonardo**
1. O critério proposto (três faixas e quatro condições) vira uma decisão registrada, ou fica só como proposta no relatório e no deck?
2. Quer a Selic anual de 2002–2026 na faixa de economia, para o "juros altos" do título aparecer também em 2009? (A série está em `data/processed/taxas_mensais.csv`.)
3. A sexta diretriz entrou também no deck. Mantém, ou prefere o deck com cinco?

---
## 2026-12-16 (5) · D-031 registrada e rodapé do deck removido

**O que foi feito**
- `DECISIONS.md`: D-031 (subsídio por porte e forma de apoio, T-38), APROVADA, na tabela-resumo e no detalhamento. A tabela de decisões da página percurso foi refeita.
- Deck: tirado o `footer` ("Capstone PADS · Insper · 2026") de `site/apresentacao.qmd` e a regra `.footer` de `site/tema/tema.scss`. O rodapé ficava por cima do conteúdo no slide do painel (iframe que rola).

**Como foi conferido**
- `quarto render site`: o texto do rodapé não aparece mais em `apresentacao.html` nem no deck autônomo. Prints em Edge sem interface (1280 × 720) dos slides de custo por fase, de porte e do painel.
- 67 testes passam. Nenhum número mudou.

**Premissas, falhas e perguntas**
- Nenhuma pergunta nova. O número do slide e as setas continuam no canto inferior direito, fora da área de conteúdo.

## 2026-12-16 (4) · T-38 (subsídio por porte e forma de apoio), site sem códigos internos, deck e relatório com diretrizes
**Data:** 2026-12-16
**IDs das tarefas:** T-38 (nova), T-14/T-15 (site e deck)
**Decisões usadas:** D-001, D-001a, D-014, D-023, D-024, D-027 (o cálculo da T-12b, sem mudança), D-029 (prescritivo, citado nas diretrizes)
**Commit / branch:** main (`fd46353` T-38; `6eb1ed5` limpeza dos códigos; `1a2f6b4` deck; `45ad902` relatório; e o commit de documentação)
**Pedido ao revisor:** (1) conferir se a leitura da literatura por grupo (coluna "o que a literatura acha") é fiel a `research/literature_review.md`, sobretudo os grupos "misto"; (2) ver se alguma das cinco diretrizes diz mais do que a evidência sustenta.

**O que foi feito**
1. **T-38 (`src/t38_subsidio_porte.py`).** `fiscal_cost.calcula_chunk` passou a aceitar as chaves de agregação (padrão: as da T-12) e a ler `porte_do_cliente` e `forma_de_apoio`. Porte: MPME = micro + pequena + média; grande = grande (classificação do BNDES). Forma: base não automática → `DIRETA` = direta, `INDIRETA` = indireta não automática; base automática = indireta automática. Agregado ano × porte × forma × público × status em `data/processed/t38_subsidio_porte_forma.csv`. Tabela (6 grupos + subtotais por porte e por forma + total) nos dois períodos e em 2011–2023, com crédito (R$ bi e %), subsídio (R$ bi e %), subsídio por R$ 1 mil, taxa média, custo do Tesouro, prazo e a leitura da literatura.
2. **Limpeza de códigos internos** em `site/*.qmd`, notas do apresentador, `_variables.yml`, `_gerado/*.md`, títulos, legendas e rótulos das figuras (`slides_figuras`, `t36`, `t37`, `prescritivo`, `t12_figures`, `t25_figures`, `analysis`, `mapa_uf`) e no painel (`t33_painel`). Exceção: a página "Como chegamos aqui", que explica o registro numerado e mostra a tabela de decisões e o registro de fontes. `analysis.py --so-figura` redesenha o estudo de evento a partir do CSV salvo.
3. **Deck:** "O que este trabalho traz de novo" (bloco 1), "Os modelos, em uma tela" (bloco 3: PanelOLS + bootstrap + Holm; estudo de evento; previsão com LightGBM; custo contrato a contrato; programação linear HiGHS), slide da T-38 (bloco 4) e as cinco diretrizes (bloco 7).
4. **Relatório:** seções "O que este trabalho traz de novo", "Para quem foi o subsídio" (figura e tabela da T-38) e "Diretrizes para o BNDES"; linha "Para quem" no resumo. `numeros_finais.py` ganhou o bloco da T-38 (89 números).

**Checagens**
| Checagem | Resultado |
|---|---|
| T-38 × T-12b | soma dos 6 grupos = manchete: R$ 113,0 bi (2011–2017), −R$ 43,3 bi (2018–2023), R$ 69,7 bi (2011–2023); crédito idem; diferença 0 |
| Agregado da T-12 com o código novo | refeito do zero e comparado com o salvo: 4.106 linhas, diferença máxima 0 |
| Porte e forma sem classificação | nenhum contrato em "não informado" |
| Cobertura por grupo (2011–2023) | 88% a 100%, exceto MPME em operação direta (69%: moeda estrangeira e indexadores sem fórmula) |
| Números mudaram com a limpeza? | Não: CSVs de t36, t37, t35 e t33 regerados idênticos; só textos e rótulos |
| Códigos no site renderizado | 0 em `site/_site/*.html`, exceto `percurso.html` (45); `search.json` só no percurso; deck autônomo só tem coincidências dentro de base64 |
| Slides novos cabem na tela | conferidos a 1280 × 720 com o Edge sem cabeça (renderização do Quarto) |
| Testes | 67 passam (novos: `test_t38.py`, `test_sem_codigos.py`) |

**Principais resultados** (DESCRITIVO)
- 2011–2017: grandes · direta 38% do crédito, 44% do subsídio (R$ 49,3 bi), R$ 127 por R$ 1 mil; MPME · indireta automática 29% e 25% (R$ 28,0 bi), R$ 93; grandes · indireta automática 23% e 23%; grandes · indireta não automática 9% e 8%; MPME · direta 1% e 1% (R$ 162 por R$ 1 mil, o maior).
- Por leitura da literatura: positivo 25% do subsídio, nulo 51%, misto 24%. Grandes, todas as formas: 70% do crédito e 74% do subsídio.
- 2018–2023: todos os grupos negativos; grandes · direta responde por 67% do excedente cobrado (−R$ 161 por R$ 1 mil).

**Premissas adotadas**
- O porte é o do BNDES na data do contrato; uma empresa média de um grupo grande conta como média.
- A coluna da literatura é uma leitura de outros estudos (firma, município), não uma estimativa nossa. Grupos com evidência contraditória (grandes · indireta automática; MPME · direta) ficaram como "misto".
- A figura da T-38 é 16:9 (8,4 × 4,725 pol), a pedido; as demais figuras de slide seguem `estilo.TAM`.
- A diretriz 2 ("o custo veio de manter o PSI até 2015") se apoia no subsídio concentrado em 2011–2017; o cenário DPMFi não cobre 2009–2010 (D-014).

**Falhas / o que não foi feito**
- A verificação de "cabe na tela" foi feita no HTML renderizado pelo Quarto, aberto no Edge sem cabeça a 1280 × 720, e não pelo `quarto preview` interativo (mesmo HTML).
- `tabela_fontes.md` (registro de fontes) mantém códigos no campo "uso"; aparece só na página do percurso, a exceção combinada.
- `outputs/figures/t25_coeficientes.png` e `t31_mapa_uf.png` ainda têm códigos nos rótulos, mas não são usadas no site (o código do mapa já foi limpo; a figura sai limpa na próxima rodada do `mapa_uf`).

**Perguntas para o Leonardo**
1. ~~A classificação "misto" para grandes em indireta automática está boa, ou prefere "nulo"?~~ Respondida em 16/12: fica **misto**.
2. ~~A T-38 merece uma decisão própria no `DECISIONS.md`?~~ Respondida em 16/12: registrada como **D-031** (APROVADA).

---
## 2026-12-16 (3) · Os 8 itens M restantes da T-13 e D-030 aprovada
**Data:** 2026-12-16
**IDs das tarefas:** T-13 (fechada), T-25, T-12, T-32, T-35, T-14/T-15 (site e deck)
**Decisões usadas:** D-001, D-017, D-023, D-026, D-029, D-030 (aprovada pelo Leonardo em 16/12)
**Commit / branch:** main
**Pedido ao revisor:** conferir se as correções resolvem R-01, R-02, R-03, R-07, R-11, R-12, R-14 e R-16, e se alguma frase nova diz mais do que o número sustenta.

**O que foi feito**
1. **R-01 (`src/hypotheses.py`):** IC 95% com o EP agrupado por UF e valor crítico t com 26 g.l. (`ic95`) no resumo, na tabela do estudo de evento, no CSV (`ic_lo`, `ic_hi`), no site e no slide de coeficientes. A leitura "nulo" virou "não se distingue de zero"; um parágrafo diz o que o intervalo da H1 permite afirmar (emprego: −0,36% a +0,37% por 1 p.p. do PIB). Textos da H6 e da H1 deixam de dizer "zero".
2. **R-02:** H5 = "PIB estadual por trabalhador formal", com um parágrafo sobre o que o indicador mede e não mede (relatório, família de Holm, site).
3. **R-03:** seção 4 = "exposição prévia à taxa fixa (proxy do PSI)"; rótulos da família, figura, conclusão e site dizem que nenhuma diferença pode ser atribuída ao PSI como mecanismo.
4. **R-07 (`src/fiscal_cost.py`):** seção "Como o valor presente é calculado": fórmula, taxa de desconto = o custo de oportunidade do próprio cenário, convenção de tempo e conversão para R$ de 2024. `exemplo_contrato()` refaz um contrato ilustrativo (TJLP + 1,5% a.a., R$ 10 milhões, 24 + 96 meses, taxas reais de 06/2013) mês a mês nos três cenários (`outputs/tables/t12_exemplo_contrato.csv`); a soma bate com a fórmula fechada.
5. **R-11 (`src/t32_predicao.py`):** "compatível com sobreajuste, mas não o demonstra"; SHAP = média do valor absoluto por linha do teste, em p.p.; conferência valor-base + soma dos SHAP = previsão (diferença < 0,001 p.p.).
6. **R-12:** o procedimento do bootstrap está escrito (sorteia UFs e não reestima os modelos); seção 2b com o erro por ano, o número de UFs e de anos em que c erra menos que b, e o intervalo sorteando os 7 anos do teste; comparação principal (c − b, MAE) separada das exploratórias; limite da janela única declarado.
7. **R-14 (`src/prescritivo.py`):** banda, piso por habitante, piso por região e crédito total em cada linha da tabela; restrições e precedência escritas formalmente; linhas de banda e piso na tabela do site.
8. **R-16:** tabela das 27 UFs (população, taxa de subsídio, crédito em cada política e a restrição em que cada estado parou); total conferido; exceções listadas (AL, AM, CE, PB, RR e SE: o piso passa do teto da banda de ±50%).

**Checagens**
| Checagem | Resultado |
|---|---|
| Números mudaram? | Não. `t25_coeficientes.csv`, `t32_desempenho.csv` e `t35_prescritivo.csv` comparados com a versão anterior: diferença máxima 0 em todas as colunas numéricas; só entram colunas novas |
| Soma mês a mês × fórmula fechada (R-07) | diferença < R$ 0,01 nos três cenários |
| SHAP (R-11) | valor-base + soma = previsão, diferença < 0,001 p.p. |
| Restrições por UF (R-16) | nenhuma UF fora; total igual ao observado (diferença < R$ 1 mil) |
| Testes | 61 passam (novos: `test_hipoteses_ic.py`, exemplo da T-12, restrições da T-35, bootstrap por ano) |

**Achado novo, para o revisor olhar**
- No PIB real, a melhora da previsão com o BNDES (c − b, MAE −0,23 p.p.) é distinguível de zero sorteando estados ([−0,36; −0,12]), mas não sorteando os anos do teste ([−0,57; +0,05]). O relatório e o deck passaram a dizer isso.

**Falhas / o que não foi feito**
- Origem móvel da T-32 (treinar até t e testar t + 1, para vários t) não foi feita; está declarada como limite.
- O IC da T-25 usa o EP agrupado com t; o p de referência continua sendo o do bootstrap. Perto de 0,05 os dois podem discordar (ex.: H6 crescimento passado do PIB).

**Perguntas em aberto**
- Nenhuma decisão pendente do Leonardo para a T-13.

---
## 2026-12-16 (2) · Correções R-05, R-06, R-10, R-13 (T-13), reforma visual e novo deck (D-030, proposta)
**Data:** 2026-12-16
**IDs das tarefas:** T-13 (rodada 1, itens M pedidos pelo Leonardo), T-14/T-15 (site e deck), D-030 (proposta)
**Decisões usadas:** D-001, D-023, D-024, D-027, D-028, D-029
**Commit / branch:** main
**Pedido ao revisor:** (1) conferir se as quatro correções resolvem R-05, R-06, R-10 e R-13; (2) ler o deck e o relatório procurando frase que diga mais do que o número sustenta.

**O que foi feito**
1. **R-05:** "teto" virou "saldo cheio até o fim, contrafactual" (`src/fiscal_cost.py`), com a explicação de por que não é limite superior. Só o rótulo mudou no CSV.
2. **R-06:** a manchete da T-12, o site e o deck dizem "estimativa do subsídio implícito" e separam isso do gasto do Orçamento e do número do Tesouro.
3. **R-10:** a T-32 (`src/t32_predicao.py`), o relatório e as notas do deck separam a estimativa do ano corrente (desembolso do próprio ano) da previsão antecipada (só defasagens 1–4), com os números de cada uma (`prev.*_exante` em `site_numeros.py`).
4. **R-13:** o objetivo do prescritivo é atribuído à D-029 (`src/prescritivo.py`, relatório, deck, percurso); o nulo da T-25 aparece como contexto.
5. **Identidade visual (D-030, proposta):** `src/estilo.py` com paleta única (conferida para daltonismo em Python: distância OKLab ≥ 12 entre as três cores de série nas três simulações) e a fonte Public Sans (OFL, em `site/tema/fontes/`). As figuras não trazem mais título dentro da imagem: o título é escrito a partir dos números e gravado em `outputs/apresentacao/figuras_textos.json`, que vira variável do site (`fig.*`). Tema do site e do deck refeitos; painel refeito (paleta, fonte embutida em base64, cabeçalho).
6. **Deck** reescrito em 7 blocos e 17 slides, mais apêndice. **Relatório** reorganizado na mesma ordem, com a literatura regional. **Escrita** revisada em todas as páginas (sem "Analogia:", sem rótulos de efeito, frases diretas).
7. **Deck autônomo:** `python -m src.apresentacao_offline` gera `outputs/apresentacao/apresentacao.html` (5,4 MB, figuras e fontes embutidas) e copia o `painel.html` ao lado.

**Checagens**
| Checagem | Resultado |
|---|---|
| Números mudaram com as correções? | Não: `t12_custo_fiscal.csv` só mudou o rótulo de uma linha; `t32_desempenho.csv` idêntico |
| Testes | 56 passam; teste das figuras agora confere o formato do `estilo.TAM` e os títulos gravados |
| Painel | teste do JavaScript contra o Python passa (Edge sem internet) |
| Quarto | site sem avisos e sem variável pendente |
| Deck autônomo | aberto de outra pasta com a rede bloqueada: figuras, fontes e painel carregam; nenhuma variável pendente |

**Falhas / o que não foi feito**
- Itens M da T-13 ainda abertos: R-01, R-02, R-03, R-07, R-11, R-12, R-14, R-16. O R-02 e o R-03 foram tratados no texto do relatório (PIB por trabalhador como indicador do estado; PSI medido pela exposição a taxa fixa), mas não nos arquivos gerados em `outputs/`.
- Os relatórios gerados em `outputs/tables/*.md` mantêm a redação antiga (com "Analogia:" e afins); a revisão de escrita foi feita no site e no deck.
- O validador de paleta da skill de visualização é em JavaScript e não há Node nesta máquina; as mesmas checagens foram refeitas em Python.

**Perguntas para o Leonardo**
1. Aprova a D-030 (paleta, fonte e a ordem do deck com o bloco "o crédito gera emprego?" antes das consequências)?
2. Os 8 itens M restantes entram antes de sexta?
---
## 2026-12-16 · T-36 (fronteira de eficiência), T-37 (função de reação anticíclica), integração no site e correções da T-13
**Data:** 2026-12-16
**IDs das tarefas:** T-35 (fechada: D-029 registrada), T-36, T-37, T-13 (rodada 1), T-14/T-15 (site e deck)
**Decisões usadas:** D-001a, D-005, D-007, D-011, D-013, D-014, D-015, D-022, D-023, D-027, D-028, D-029
**Commit / branch:** main (`bed03fe` D-029; `a00ad97` T-36; `1308106` T-37 e testes; `14af2fd` site; `918c7a0` T-13)
**Pedido ao revisor:** (1) conferir se algum texto da T-36 ou da T-37 sugere causa; (2) dizer se a regra de leitura da T-37, fixada antes de rodar, é razoável; (3) rodada 2 da T-13 só sobre os itens M que o Leonardo mandar corrigir.

**O que foi feito**
1. **D-029** registrada no `DECISIONS.md` (tabela e detalhamento), como aprovada pelo Leonardo em 16/12; T-35 marcada como feita; tabela de decisões do site regenerada (`src/site_percurso.py`).
2. **T-36** (`src/t36_fronteira.py`): para cada UF, subsídio por R$ 1 mil emprestado (2011–2023, DPMFi, empresas; = 10 × "% do valor, DPMFi" do ranking por UF da T-12b, mesma base no numerador e no denominador) contra o crescimento médio anual de 2010 para 2023 do emprego formal e do PIB real (IPCA). Quadrantes pela mediana das 27 UFs (regra fixada antes: a UF exatamente na mediana fica no lado "barato"/"cresce muito"). Figura `site/figuras/slide_fronteira.png`, tabela `outputs/tables/t36_fronteira.md` (+ `.csv`).
3. **T-37** (`src/t37_anticiclico.py`): Δln desembolso real da UF em t contra Δln PIB real e Δln emprego em t−1 (e t−1 + t−2), efeitos fixos de UF e de ano. p por wild cluster bootstrap restrito por UF (Webb, 9.999), como na T-10/T-25; IC 95% por bootstrap de pares por UF (1.999). Robustez: PIB em volume, até 2021, sem efeito de ano. Complemento nacional: desembolso total e soma do PIB em volume das UFs, com 2009, 2015–16 e 2020 sombreados. Figura `site/figuras/slide_anticiclico.png`, tabelas `outputs/tables/t37_anticiclico.md`, `t37_anticiclico.csv`, `t37_nacional.csv`.
4. **Site:** seção "Quando o BNDES empresta?" no relatório, antes do custo fiscal, com as duas figuras e as duas tabelas; deck com slide `.figura` do anticíclico no bloco 2 (depois das eras) e da fronteira no bloco 4 (antes do mapa). Números novos no bloco `ciclo` de `src/site_numeros.py` (e `prev`, para a correção R-09); nada digitado à mão. `src/numeros_finais.py` ganhou T-35, T-36 e T-37 (76 números). `src/README.md` e o notebook de reprodução passaram a incluir `prescritivo`, `t36_fronteira`, `t37_anticiclico` e `site_percurso`.
5. **T-13:** pergunta com o texto integral dos quatro arquivos (t25, t12, t32, t35) enviada ao `perplexity_reason` (nome do aluno trocado por "o aluno" no que saiu da máquina). Resposta integral em `research/respostas_perplexity/2026-12-16_T13_revisao_resultados.md` (JSON bruto ao lado). Registro com status em `research/methodology_review.md`.

**Checagens**
| Checagem | Resultado |
|---|---|
| T-36: merge subsídio (27 UFs do ranking, sem `IE`) × painel | 27 × 27, nenhuma chave sem par (o script para se faltar) |
| T-36: R$ por mil = 10 × % do valor da T-12 | igual (teste) |
| T-36: crescimento médio = (emprego 2023 ÷ 2010)^(1/13) − 1 | igual (teste, SP) |
| T-37: regressão com dummies recupera coeficiente conhecido em dado simulado | −0,70 (teste) |
| T-37: N | 540 (27 × 2004–2023); 513 com t−2; 486 até 2021 |
| T-37: anos de queda da soma do PIB em volume das UFs | 2009, 2015, 2016, 2020 = lista da D-022 (teste) |
| Ponte T-12 × T-35 (R-08) | R$ 69,65 bi = R$ 4,70 bi (UF `IE`) + R$ 64,95 bi (UFs); resíduo < R$ 1 mil (teste) |
| Correções da T-13 mudaram números? | Não: `t12_custo_fiscal.csv` e `t32_desempenho.csv` idênticos; `t35_prescritivo.csv` difere em 3e-16 (ponto flutuante) |
| Testes | 56 passam (`python -m pytest tests`) |
| Quarto | `quarto render site` sem avisos; nenhuma variável pendente (`?var`) no HTML |
| Slides novos cabem na tela | conferido no HTML renderizado com o Edge headless em 1280×720 e 1920×1080 (título, figura, rodapé e navegação visíveis) |

**Principais resultados**
- **T-36 (DESCRITIVO):** "caro e cresce pouco" no emprego e no PIB: **PE, DF, ES e RS**; com o emprego até 2021 e o PIB em volume, ficam PE, ES e RS (DF sai). Medianas: R$ 51,7 por R$ 1 mil; emprego 2,11% a.a.; PIB 2,58% a.a. Correlação de postos custo × crescimento: 0,13 (emprego) e 0,10 (PIB). Não é causa: mostra onde o subsídio merece explicação.
- **T-37 (DESCRITIVO, função de reação):** pela regra fixada antes de rodar, **não há reação anticíclica clara entre os estados**: PIB t−1 +0,13 (p 0,814; IC −1,04 a +1,20), emprego t−1 −0,50 (p 0,502). Nenhuma robustez com efeito de ano muda isso. **Sem efeito de ano**, PIB t−1 = +2,01 (p 0,002): na média nacional, depois de um ano de PIB fraco o desembolso cresce menos (acompanha o ciclo), mas isso mistura o ciclo com as eras de política. Nacional: 2009 +58% com PIB −0,2%; 2015 −33% e 2016 −48% com PIB −3,6% e −3,3%; 2020 +8% com PIB −3,3%.

**Premissas adotadas**
- T-36: denominador do subsídio = valor dos contratos com custo calculado (não o desembolso da base mensal); com a base mensal no denominador, Spearman 0,81 com a ordem usada. Crescimento pelo PIB real IPCA (D-007).
- T-37: o efeito fixo de ano tira o ciclo nacional (pergunta entre estados); o nacional fica no gráfico e na especificação sem efeito de ano. "PIB do Brasil" no gráfico = soma do PIB em volume das UFs (aproximação; confere com a lista de recessões da D-022). Fora da família de Holm (não estava entre as hipóteses registradas).
- Variações do gráfico nacional em % = exp(Δln) − 1 (2016: −48%, não −65%).

**Falhas / o que não foi feito**
- **Itens M da T-13 sem correção** (todos de redação, rótulo ou tabela a mais; nenhum muda número): R-01 (linguagem "nulo" × "efeito zero" e ICs na t25), R-02 (H5 "produtividade" é PIB estadual ÷ emprego formal), R-03 (estudo de evento do "PSI" mede exposição a taxa fixa), R-05 ("teto" não é limite superior do líquido), R-06 (manchete do custo como estimativa de subsídio implícito, não gasto observado), R-07 (taxa de desconto explícita e contrato de exemplo mês a mês), R-10 (T-32 principal é nowcast; defasagens 1–4 como previsão ex ante), R-11 ("sinal clássico de sobreajuste" e unidade do SHAP), R-12 (uma janela só; choques comuns de ano), R-13 (objetivo da T-35 atribuído à D-029, não ao nulo), R-14 (banda de absorção em cada linha da T-35), R-16 (alocação por UF no `.md` da T-35).
- O revisor leu só os relatórios, não o código: a revisão não reproduz estimativas.
- Os comandos em segundo plano do terminal não rodaram nesta máquina (saíram sem executar); a chamada à Perplexity foi feita em primeiro plano (1 min 42 s).
- `quarto preview` não foi aberto (sessão sem janela); a conferência visual foi feita no HTML renderizado com o Edge headless.

**Perguntas para o Leonardo**
1. Quais itens M da T-13 corrigir antes de sexta (18/12)? Recomendo R-05, R-06 e R-13 (só texto, mudam como a banca lê manchetes) e R-10 (um rótulo).
2. O título do slide anticíclico ("O BNDES não é um seguro automático: foi em 2009, não em 2015–16, e não reage à economia de cada estado") é a mensagem que você quer?
3. Na fronteira, prefere destacar os 4 estados (PE, DF, ES, RS) ou só os 3 que resistem às conferências?
---
## 2026-12-12 (6) · Insumos do deck (D-028): figuras de slide, números finais e notebook de reprodução
**Data:** 2026-12-12
**IDs das tarefas:** T-14/T-15 (insumos), reprodutibilidade
**Decisões usadas:** D-008 (Colab), D-024, D-026, D-028
**Commit / branch:** main
**Pedido ao revisor:** conferir se algum título de slide diz mais do que o número sustenta.

**O que foi feito**
1. `src/slides_figuras.py` → `site/figuras/slide_mapa.png`, `slide_eras.png`, `slide_coeficientes.png`, `slide_custo_fases.png`, `slide_desempenho.png`, `slide_regioes.png`. 16:9 (2000 × 1125 px), fonte grande, título = a mensagem, escrito a partir dos números. `site/apresentacao.qmd` **não** foi tocado.
2. `src/numeros_finais.py` → `outputs/apresentacao/numeros_finais.md`: 57 números, cada um com rótulo (DESCRITIVO, ASSOCIAÇÃO ou PREDITIVO) e arquivo/linha de origem.
3. `notebooks/00_reproduzir_tudo.ipynb` (Colab): clona o repositório, instala `requirements.txt` e chama `python -m src.<script>` na ordem de `src/README.md`, com os testes no fim. `src/README.md` foi reordenado pelas dependências reais (antes, `site_numeros.py` aparecia antes do custo fiscal de que depende; as ferramentas da Perplexity estavam no meio do pipeline).
4. `src/download.py` tenta `curl` quando o `requests` falha (o CDN do Tesouro não respondeu ao `requests` em 12/12).

**Checagens**
- 39 testes passam (`python -m pytest tests`), incluindo: figuras 16:9 e com os 6 nomes; fatias por região somam 100%; números finais com origem preenchida e família de Holm igual à tabela; o notebook chama exatamente os scripts do README, na mesma ordem, e toda célula compila.
- Cada figura de slide foi aberta e lida depois de gerada (títulos, sobreposições, cortes).

**Premissas**
- Nas figuras de mapa e de regiões, crédito = desembolso da base mensal (o mesmo do painel e do modelo), 2011–2023; o mapa da T-31 usa o valor dos contratos calculados, por isso os números por habitante diferem um pouco.
- No slide de coeficientes, o intervalo é ±1,96 × erro agrupado por UF; a régua de decisão continua sendo o p do bootstrap com Holm.

**Falhas / o que não foi feito**
- O notebook **não foi rodado do início ao fim** (≈ 2 h e GBs de download). Testei a função que chama os scripts com os últimos passos e a validade de todas as células.
- O slide de coeficientes mostra o PIB em volume com intervalo que não cruza o zero; o título diz "nenhuma passa na régua" (Holm), e o subtítulo explica o sinal fraco. Na fala, isso precisa ser dito.
- O Quarto continua sem renderizar nesta máquina.

**Perguntas para o Leonardo**
1. As seis mensagens dos títulos são as que você quer na banca? Em especial: "Sul e Centro-Oeste recebem cerca de 3 vezes mais crédito por habitante que o Nordeste".
2. O notebook clona `github.com/leonardobugarib/Capstone-BNDES-`. O repositório estará público no dia, ou a banca vai rodar a partir de uma cópia?

**Respostas do Leonardo (12/12, no chat com o Claude):** (1) manter o PIB em volume no slide de coeficientes, com o título e o subtítulo como estão; (2) o repositório estará público, então o notebook pode clonar do GitHub.
---
## 2026-12-12 (5) · T-33 (painel interativo em um arquivo só)
**Data:** 2026-12-12
**IDs das tarefas:** T-33 (C)
**Decisões usadas:** D-001a (3 cenários), D-010 (HoloViz/Panel, com a saída prevista), D-011 (crédito e subsídio de bases diferentes), D-014, D-015, D-026 (simulador de custo e distribuição, sem empregos), D-027, D-028 (painel embutido no slide da demonstração)
**Commit / branch:** main
**Pedido ao revisor:** abrir `site/painel.html` no computador e no celular; conferir se algum texto sugere efeito causal.

**O que foi feito**
- `src/t33_painel.py` gera `outputs/tables/t33_painel_dados.csv` (UF × ano × cenário: crédito, subsídio, população; 1.782 linhas) e `site/painel.html` (**2,0 MB**, um arquivo, abre direto do disco, sem servidor nem internet).
- Conteúdo: (a) mapa por UF, crédito ou subsídio por habitante, período livre (de/até) e atalhos (2011–2023, 2011–2017, 2018–2023, 2002–2023); (b) ranking com filtro de região; (c) simulador: cenário DPMFi, Selic ou NTN-B e período → subsídio total, por região e por habitante, e os outros dois cenários ao lado; (d) botão "E se o crédito seguisse a população?" → quanto cada região ganharia ou perderia, em R$ e em %, no crédito e no subsídio do cenário escolhido.
- Link direto para um estado (útil no slide): `painel.html#cenario=selic&de=2018&ate=2023&medida=subsidio&regiao=Sul&populacao=1`.

**Por que Bokeh com CustomJS e não Panel (D-010)**
Testei Panel 1.11 com `embed=True`: um protótipo mínimo (mapa + 4 controles com 144 combinações fixas, **sem** simulador e **sem** o botão da população) deu **14,9 MB** e levou 36 s para exportar. O painel pedido (período livre, 3 cenários, 2 medidas, 6 regiões, botão) exigiria milhares de combinações pré-calculadas, muito acima de 15 MB. O HTML do Panel também chama CSS, ícones e módulos de CDN (cdn.holoviz.org, cdn.jsdelivr.net), e os controles não quebram linha no celular. Com Bokeh + CustomJS, os dados vão embutidos e o navegador refaz as contas a cada clique. (As URLs de CDN que aparecem dentro do código do Bokeh são de recursos opcionais não usados: Google Maps, MathJax e ícones.)

**Checagens**
| Checagem | Resultado |
|---|---|
| Subsídio 2011–2023 por cenário no CSV × ranking por UF da T-12 | Igual (DPMFi R$ 64,9 bi; Selic R$ 12,0 bi; NTN-B R$ 66,5 bi; sem os contratos "IE") |
| JavaScript × Python (3 estados: DPMFi 2011–2023, Selic 2018–2023, NTN-B 2002–2010) | Iguais: subsídio total, 3 primeiros do ranking e ganho/perda por região (`tests/test_t33.py`, roda o Edge sem internet) |
| Redistribuição pela população | Soma dos ganhos e perdas = 0 |
| Aberto direto do disco, sem rede (Edge, `--host-resolver-rules=MAP * ~NOTFOUND`) | Renderiza e calcula |
| Celular (375 px, dentro de um iframe) e desktop (1280 px) | Sem rolagem lateral; controles quebram linha; tabelas com rolagem própria |

**Premissas adotadas**
- Crédito = desembolso de crédito elegível da base mensal (o tratamento do modelo, D-011). O mapa da T-31 usa o valor dos contratos calculados; por isso os números por habitante diferem um pouco entre os dois.
- Por habitante = total do período ÷ população média do período. No subsídio, só os anos que o cenário cobre.
- Ano sem custo de oportunidade do cenário (DPMFi antes de 2011, NTN-B antes de 2005) aparece como "sem dado", nunca como zero; o painel avisa.

**Falhas / limites**
- Não testei num celular físico; o teste de 375 px é por iframe no Edge.
- "E se seguisse a população" é uma conta de distribuição, não recomendação; com subsídio negativo (2018–2023), a coluna do subsídio fica pouco intuitiva.
- Rótulos de UF do Nordeste se sobrepõem no mapa pequeno (o toque/hover mostra o valor).

**Perguntas para o Leonardo**
1. Os atalhos de período (2011–2017 PSI/TJLP e 2018–2023 TLP) são os certos para a demonstração?
2. Quer que o painel abra direto em algum estado específico no slide (por exemplo, subsídio, 2011–2017, com o botão da população aberto)?
---
## 2026-12-12 (4) · T-32 (desempenho preditivo: o BNDES melhora a previsão?)
**Data:** 2026-12-12
**IDs das tarefas:** T-32 (C), reformulada pelo Leonardo em 12/12
**Decisões usadas:** D-005 (variáveis do BNDES), D-013 (quebra da RAIS), D-017 (duas medidas de PIB), D-026 (LightGBM + SHAP exploratório, fora do tempo)
**Commit / branch:** main
**Pedido ao revisor:** entra na T-13. Olhar se o desenho fora do tempo vaza informação e se a leitura respeita o rótulo PREDITIVO.

**O que foi feito**
`src/t32_predicao.py`: crescimento (Δlog, em %) do emprego formal, do PIB pelo IPCA e do PIB em volume por UF. Treino 2006–2016, teste 2017–2023. Quatro modelos: (a) média do estado no treino; (b) MQO com efeito fixo de UF + crescimento do emprego e do PIB no ano anterior; (c) = (b) + desembolso em % do PIB, defasagens 0–4; (d) LightGBM com as variáveis de (c) e a média do estado (hiperparâmetros fixos e rasos, escolhidos antes de rodar). MAE e RMSE no teste; diferenças com IC 95% por bootstrap por UF (4.999 sorteios). SHAP para descrever o (d). Robustez: só defasagens 1–4; teste até 2021.

**Principais resultados (PREDITIVO, não causal; MAE em p.p. de crescimento)**
| Alvo | (a) ingênuo | (b) sem BNDES | (c) com BNDES | (d) LightGBM | c − b [IC 95%] |
|---|---|---|---|---|---|
| Emprego | 4,28 | 3,97 | 3,86 | 4,25 | −0,10 [−0,24; +0,07] |
| PIB (IPCA) | **3,79** | 5,10 | 4,87 | 5,28 | −0,23 [−0,36; −0,12] |
| PIB em volume | **2,46** | 3,16 | 3,11 | 3,39 | −0,05 [−0,10; −0,00] |

- Emprego: o BNDES não muda o erro; o LightGBM erra mais que o linear sem o BNDES (sobreajuste).
- PIB: o BNDES reduz um pouco o erro do linear (5% no IPCA; 2% no volume), o que se mantém sem a defasagem 0 e até 2021. Mas a média do estado erra menos que todos os modelos.
- Leitura para a banca: "saber quanto o BNDES emprestou quase não melhora a previsão do crescimento dos estados".

**Premissas adotadas**
- Sem efeito fixo de ano (numa previsão real, o choque nacional do ano seguinte não é conhecido).
- Defasagem 0 no principal porque é a variável da D-005.

**Falhas / o que não funcionou**
- **Vazamento achado depois de rodar:** a defasagem 0 é desembolso ÷ PIB **do mesmo ano**; nos alvos de PIB, ela carrega um pedaço do que se quer prever. A versão só com defasagens 1–4 dá a mesma conclusão (c − b no PIB: −0,21 [−0,36; −0,08]). Está escrito no relatório; não troquei o principal depois de ver o resultado.
- Poucos dados (297 linhas de treino, 189 de teste); 2020 domina o RMSE de todos os modelos.
- O linear (b) erra mais que o ingênuo no PIB: o crescimento do ano anterior parece atrapalhar fora da amostra (a dinâmica de 2006–2016, com a recessão de 2015–2016, não se repete).

**Perguntas para o Leonardo**
1. A manchete do slide pode ser "com ou sem o BNDES, o erro de previsão quase não muda (no máximo 5% menor)"? Ela vem do próprio gráfico.
2. Mostrar o SHAP na banca? Recomendo só no apêndice: ele mostra que o LightGBM usa o BNDES e mesmo assim erra mais, o que é bom para explicar sobreajuste, mas pode confundir com "efeito".
---
## 2026-12-12 (3) · T-29 (H5 salário) e T-12b (custo fiscal com TJ462, soma e calibração)
**Data:** 2026-12-12
**IDs das tarefas:** T-29, T-12b (C); decisões da T-34 registradas como D-027 e D-028
**Decisões usadas:** D-005, D-007, D-013, D-016, D-020, D-023, D-024, D-025, D-027
**Commit / branch:** main
**Pedido ao revisor:** entra na T-13. Na T-29, olhar o tratamento da quebra do CEMPRE em 2022. Na T-12b, olhar a conferência de que o 1% da TJ462 não está em `juros` e o texto da calibração.

**O que foi feito**
1. **T-29.** CEMPRE baixado do SIDRA (tabelas 1685 e 9509; variáveis 708, 5944, 662 e 10143; `data/raw/ibge_cempre_*_2026-12-12.json`, no manifesto). Salário médio mensal (v10143) levado a R$ de 2024 pelo IPCA médio do ano. Mesmo modelo da D-005. Principal 2007–2023 (a variação precisa do ano anterior); robustez até 2021. Entrou na família de Holm (18 testes).
2. **T-12b.** Em `src/fiscal_cost.py`: (a) taxa do contrato = indexador + juros (soma), com a composição antiga calculada ao lado só para medir a diferença; (b) TJ462 = TJLP + 1% a.a.; (c) conferência da TJ462 nos dados (`checa_tj462`); (d) Tabela I do Boletim do Tesouro lida do PDF oficial (`data/raw/tesouro_boletim_subsidios_bndes_5bim2026_2026-12-12.pdf`, baixado com curl porque o CDN não respondeu ao requests) e posta ao lado do nosso número, ano a ano. Figura com a série oficial em cinza tracejado. `src/mapa_uf.py` refeito como módulo (malha oficial do IBGE no lugar de um GeoJSON externo sem origem) e rodado de novo. `src/site_numeros.py` e o relatório do site atualizados (a apresentação não foi tocada, D-028).

**Principais resultados**
| | Antes | Agora |
|---|---|---|
| H5 salário (ASSOCIAÇÃO) | não rodado | +0,01% por 1 p.p. do PIB, 5 anos (p bootstrap 0,932; até 2021: +0,03%, p 0,696). Nulo |
| Holm | 17 testes; região 0,039; PSI 1º estágio "ao contrário" 0,0496 | 18 testes; região **0,041** (continua passando); PSI 1º estágio **0,053** (deixa de passar) |
| Subsídio 2011–2023, DPMFi (DESCRITIVO) | R$ 61 bi | **R$ 70 bi** (soma: +R$ 6 bi; TJ462: +R$ 3 bi) |
| 2011–2017 / 2018–2023 | +R$ 107 bi / −R$ 46 bi | +R$ 113 bi / −R$ 43 bi |
| Sem spread | R$ 156 bi | R$ 165 bi |
| Selic / NTN-B | R$ 2 bi / R$ 63 bi | R$ 9 bi / R$ 70 bi |
| Cobertura | 88,2% | 94,0% |
| Implícito oficial 2011–2023 (R$ de 2024) | — | R$ 220 bi (R$ 200 bi até 2017; R$ 20 bi depois) |

**Checagens de dados**
- CEMPRE: 27 UFs × 18 anos, nenhuma célula em sigilo ou vazia; a fórmula do IBGE (salários ÷ assalariado médio ÷ 13) reproduz a v10143 (diferença só de arredondamento); RO 2023 = R$ 3.277,32, como na conferência da T-28; o merge com o painel não perde nem cria linhas.
- TJ462: em 20 células com ≥ 20 contratos TJ462 e TJLP (mesma base, produto, instrumento e ano; 33% do valor TJ462), a diferença mediana de `juros` é 0,12 p.p. (ponderada 0,34 p.p.). Se o 1% estivesse em `juros`, seria perto de 1 p.p.
- A composição antiga, recalculada no código novo, reproduz exatamente o número de 03/12 (R$ 60,6 bi; −R$ 46,2 bi em 2018–2023).
- Boletim: 2015 e 2023 conferidos contra o PDF dentro do código (teste automático).

**Premissas adotadas**
- A quebra de 2022 do CEMPRE atinge todas as UFs no mesmo ano; o efeito fixo de ano absorve o degrau nacional. O que sobra (degrau diferente por UF) é testado pela versão até 2021.
- "Sem spread" para a TJ462 = TJLP + 1% (o 1% é parte do custo financeiro, segundo a Circular 52/2009, e não do spread).
- O oficial foi levado a R$ de 2024 pelo IPCA médio do ano (nossa régua), não pela coluna do Boletim atualizada até 31/10/2026.

**Falhas / o que não funcionou**
- A conferência da TJ462 cobre só 33% do valor (células com os dois indexadores). No resto, "o 1% não está em `juros`" é premissa.
- A Circular 52/2009 fala da TJ462 nos produtos FINAME, mas a base usa o código também em FINEM, PEC, Project Finance etc. Tratamos todo TJ462 como TJLP + 1%.
- Com o 18º teste, o primeiro estágio "ao contrário" do PSI deixa de passar em Holm (0,053). A leitura não muda (sem primeiro estágio na direção esperada, não há desenho causal), mas o STATUS dizia "passa no limite".
- `t31`: o "crédito por habitante" é o valor dos contratos **calculados**; com a TJ462 ele subiu (Sul: R$ 9.506 → R$ 9.936).

**Perguntas para o Leonardo**
1. A frase "o PSI também passa em Holm, no limite" sai da narrativa (agora é 0,053)?
2. Para a banca: manchete "R$ 70 bi em 2011–2023 (R$ 113 bi até 2017, −R$ 43 bi depois)" ao lado de "oficial: R$ 220 bi"? Recomendo mostrar a figura com as duas séries e dizer que medem elos diferentes.
---
## 2026-12-12 (2) · T-14/T-15 (rascunho do site, relatório e slides)
**Data:** 2026-12-12
**IDs das tarefas:** T-14/T-15 (C rascunha, L aprova)
**Decisões usadas:** D-008 (Quarto), D-010, D-011 (efeito e custo separados), D-024 (custo com e sem spread, dois períodos), D-026 (7 blocos, simulador sem empregos)
**Commit / branch:** main
**Pedido ao revisor:** entra na T-13. Conferir se o texto diz algo que os números não sustentam, sobretudo linguagem causal.

**O que foi feito**
1. `src/site_numeros.py`: lê `outputs/tables/` e escreve `site/_variables.yml` (82 números já no formato brasileiro), 4 tabelas curtas em `site/_gerado/` e copia 8 figuras para `site/figuras/`.
2. `site/`: `index.qmd` (resumo em uma tela), `relatorio.qmd` (relatório curto), `apresentacao.qmd` (reveal.js, 7 blocos do orientador, com notas de fala), `reprodutibilidade.qmd`.

**Checagens**
- Toda variável, include, figura e link usados nas páginas existe (script de checagem; 0 falhas).
- Os textos alternativos das figuras foram escritos depois de ver cada figura.
- **Não renderizado:** o Quarto não está instalado nesta máquina, e rodar o Quarto portátil baixado foi bloqueado pela permissão automática.

**Premissas / falhas**
- Os slides ficaram em `site/apresentacao.qmd`, não em `outputs/apresentacao/` como dizia o plano, para usar as mesmas variáveis do site.
- O bloco 5 (demonstração) tem um slide provisório até o painel da T-33.
- O custo fiscal ainda é o da T-12 (sem TJ462); muda depois da T-34 e da T-12b.

**Perguntas para o Leonardo**
1. O tom e a ordem dos slides servem para a banca? Os 7 blocos estão com 2 a 5 slides cada.
2. Quer a frase final ("para que e para onde deve ir o subsídio?") como fechamento?

---
## 2026-12-12 (1) · T-11 (robustez da H1 e da H2)
**Data:** 2026-12-12
**IDs das tarefas:** T-11 (C)
**Decisões usadas:** D-002 (município como robustez), D-004 (setor público como robustez), D-005, D-007, D-011 (Mercado de Capitais fora do principal), D-013 (até 2021)
**Commit / branch:** main
**Pedido ao revisor:** entra na T-13. Olhar sobretudo o desenho do teste por município e o tratamento do setor público (b).

**O que foi feito**
1. RAIS reagregada por município × ano a partir dos mesmos brutos da T-18 (`src/rais_municipio.py`).
2. PIB dos Municípios baixado do SIDRA (tabela 5938, n6, 2002–2023; `data/raw/ibge_pib_municipios_2026-12-12.json`, no manifesto).
3. Base mensal do BNDES agregada por código do município (mesmo filtro de crédito elegível do principal).
4. Cinco testes de robustez, cada um mudando uma escolha, com H1 (emprego), H2 (PIB pelo IPCA) e, por UF, o PIB em volume. Regra de "muda?" escrita no código antes de rodar.

**Arquivos produzidos**
- Código: `src/robustness.py`, `src/rais_municipio.py` (novos); `src/download.py` (fonte `ibge_pib_municipios`). Testes: `tests/test_robustness.py` (o estimador por município bate com o PanelOLS em painel desbalanceado; regra do veredito). 21 de 21 passam.
- Tabelas: `outputs/tables/t11_robustez.md`, `t11_robustez.csv`. Intermediários: `data/processed/rais_mun_ano.csv`, `painel_mun_ano.csv`, `bndes_desembolso_mun_ano.csv`, `bndes_operacoes_uf_ano_publico.csv`.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| RAIS por município × RAIS por UF (soma por ano) | Igual; diferença máxima 1.925 vínculos (2022) = vínculos com município inválido, já registrados na T-05. 2021–2023 batem com o oficial do MTE |
| BNDES por município × painel por UF | Total igual (R$ 1.766,0 bi nominais); **21,8% (R$ 384,8 bi) está no código 9999998 "DIVERSOS"** (projeto em vários municípios) e fica fora do teste (a); 12% a 39% conforme o ano |
| RAIS × PIB municipal | 0,00% dos vínculos sem PIB municipal; 74 município-ano sem RAIS |
| Linha principal × T-10 | Idêntica (H1 +0,00%, p 0,984; H2 +0,09%, p 0,402; volume +0,19%, p 0,029) |
| Crédito elegível + Mercado de Capitais × painel | Elegível bate com o painel (diferença 0,0); Mercado de Capitais = R$ 114 bi (6,1%) |
| Setor público na base de operações | 12,9% do valor desembolsado reembolsável sem `IE` (R$ 178 bi nominais) |
| Tratamento por município | 16% dos município-ano com zero; p99 = 15,1% do PIB; máximo 2.371% |

**Especificações rodadas**
- Por UF: o mesmo modelo e o mesmo código da T-10 (PanelOLS, EP agrupado por UF, wild bootstrap WCR por UF, 9.999 repetições), trocando só o tratamento ou a amostra.
- Por município: Δln(y)ₘₜ = Σₖ βₖ·desembolsoₘ,ₜ₋ₖ (% do PIB municipal) + αₘ + λₜ + ε, 2006–2023; efeitos fixos por projeções alternadas; EP agrupado por UF (e por município, ao lado); bootstrap por UF. Variante com o tratamento limitado ao percentil 99 (sensibilidade que **não** estava na D-002, marcada como extra).

**Principais resultados (ASSOCIAÇÃO)**
1. H1 e H2 (IPCA) não mudam em nenhum dos 14 testes. Por município: emprego −0,01% (p bootstrap 0,648), PIB +0,03% (p 0,086).
2. Setor público: só empresas e com setor público dão quase o mesmo número (diferença < 0,05 p.p.).
3. O sinal fraco do PIB em volume se mantém com Mercado de Capitais, sem SP/RJ/DF e até 2021, mas cai para p 0,076 (só empresas) e 0,065 (com setor público) na base de operações, com efeito parecido (+0,16%, +0,15%).

**Premissas adotadas**
- "Com setor público" só é testável na base de operações (valor no ano do contrato), porque a base mensal não tem a natureza do cliente; a base mensal já contém o setor público.
- "Sem Mercado de Capitais" é o próprio principal; a robustez o inclui.
- Município do BNDES = `municipio_codigo` da base mensal; "DIVERSOS" fora.

**Falhas / o que não funcionou**
- 22% do crédito não tem município: o teste (a) olha só o crédito com município definido, que pode ser diferente (projetos menores e mais locais).
- O município do BNDES provavelmente é o do cliente (regra geográfica não documentada; revisão de 12/11).
- PIB em volume não existe por município.

**Perguntas para o revisor (Perplexity, T-13)**
1. Agrupar o erro por UF num painel de municípios é a escolha conservadora certa? A literatura de crédito do BNDES por município (ex.: estudos com RAIS municipal) agrupa como?
2. Há documentação do BNDES sobre o código 9999998 "DIVERSOS" e sobre a regra do município na base mensal?
3. A sensibilidade com o tratamento limitado ao percentil 99 é defensável, ou a literatura usa outra normalização (por habitante, por emprego inicial)?

**Perguntas para o Leonardo**
1. A tabela do relatório e dos slides deve mostrar o PIB em volume como "frágil" (cai na base de operações), como está no texto da T-11?

---
## 2026-12-03 (3) · T-26 (H7 porte e H8 crise, fase 2 da D-016)
**Data:** 2026-12-03
**IDs das tarefas:** T-26 (C)
**Decisões usadas:** D-005, D-011, D-013, D-016, D-022, D-025 (D-025 aprovada pelo Leonardo em 03/12: H7 pela base mensal, H8 como interação com o ano de crise, uma família de Holm com 17 testes)
**Commit / branch:** main (commit autorizado pelo Leonardo em 12/12)
**Reprodução em 12/12:** `python -m src.hypotheses` refeito do zero: `t25_coeficientes.csv` idêntico ao de 03/12 (181 linhas, diferença máxima 0,0); relatório idêntico exceto a data. 19 de 19 testes passam. Corrigido só o `print` final, que quebrava no console do Windows (cp1252) depois de gravar as saídas.
**Nota sobre a base da H7:** a D-016 dizia "base de operações"; a D-025 (aprovada depois) pôs a base mensal como principal (MPME + grandes = tratamento da H1) e a base de operações sem setor público como robustez. Seguimos a D-025; as duas versões estão na tabela e ambas são nulas (operações: MPME −2,22%, p 0,112).
**Pedido ao revisor:** entra na T-13. Atenção: os p de Holm da T-25 mudaram, porque a família passou de 14 para 17 testes; os coeficientes da T-25 não mudaram (conferido: diferença 0,0 em todas as 139 linhas antigas).

**O que foi feito**
1. Desembolso de crédito elegível da base mensal por ano × UF × porte (MPME = micro + pequena + média; grandes), com o mesmo filtro da T-05.
2. Robustez da H7: base de operações, reembolsável, sem setor público e sem UF `IE`, valor desembolsado no ano do contrato.
3. H7 e H8 no mesmo módulo e relatório da T-25, com a família de Holm única.

**Arquivos produzidos**
- Código: `src/hypotheses_fase2.py` (novo), `src/hypotheses.py` (relatório e família), `src/t25_figures.py` (H7 e H8 no painel A). Testes: 19 de 19 passam.
- Tabelas: `outputs/tables/t25_hipoteses.md` (seções 5 e 6 novas; Holm atualizado), `t25_coeficientes.csv`; intermediários `data/processed/bndes_desembolso_uf_ano_porte.csv` e `bndes_operacoes_uf_ano_porte.csv`.
- Figura: `outputs/figures/t25_coeficientes.png`.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| MPME + grandes = desembolso do painel (H1) | Sim, diferença máxima < R$ 0,01 por UF-ano; total R$ 1.766,0 bi nominais; nenhum valor sem porte |
| Participação das MPME | 38,2% na base mensal (2002–2023); 32,0% na base de operações sem setor público; 58% em 2020 e 50% em 2023 |
| Setor público no porte "grande" | Na base de operações, 18,3% do porte grande é setor público; na base mensal não dá para separar |
| Anos de crise na amostra | 2009, 2015, 2016, 2020 (4 anos; D-022) |

**Especificações rodadas**
- H7: Δln(emprego)ᵤₜ = Σₖ βₖ·MPMEᵤ,ₜ₋ₖ + Σₖ γₖ·Grandesᵤ,ₜ₋ₖ + αᵤ + λₜ + ε, k = 0 a 4, em % do PIB da UF; 2006–2023. Testes: Σβ e Σγ (principais), Σβ − Σγ (robustez). Robustez: PIB IPCA e volume, até 2021, base de operações.
- H8: Δln(emprego)ᵤₜ = Σₖ βₖ·Dᵤ,ₜ₋ₖ + Σₖ δₖ·Dᵤ,ₜ₋ₖ·Criseₜ + αᵤ + λₜ + ε. Teste: Σδ. Robustez: PIB IPCA e volume, sem 2020, até 2021.
- EP agrupado por UF; wild cluster bootstrap restrito (Webb, 9.999 repetições) com a restrição linear de cada teste; Holm sobre 17 testes.

**Principais resultados (ASSOCIAÇÃO)**
1. **H7:** MPME −1,12% por 1 p.p. do PIB, 5 anos (p bootstrap 0,275; Holm 1); grandes +0,05% (p 0,692; Holm 1); diferença −1,17% (p 0,272). Nulo também até 2021 e na base de operações (MPME −2,22%, p 0,112).
2. **H7, robustez:** o sinal fraco do PIB em volume da H2 vem do crédito a grandes (+0,17%, p 0,030), fora da família.
3. **H8:** no ano de crise, −0,46% em relação a anos normais (p 0,165; Holm 1); o sinal é o oposto de um amortecedor. Sem 2020: −0,31% (p 0,489).
4. **Holm com 17 testes:** região (H6) 0,039, ainda passa; 1º estágio do PSI 0,0496 (sinal contrário); crescimento passado do PIB (H6) 0,105; H2 volume 0,402.

**Premissas adotadas**
- As da D-025. Porte = o informado pelo BNDES na liberação (base mensal) ou no contrato (operações).
- Família de Holm = só o teste principal de cada pergunta; robustezes fora.

**Falhas / o que não funcionou**
- Na base mensal, o setor público entra como "grande" (sem como separar); a robustez com a base de operações cobre isso só em parte (valor no ano do contrato).
- H8 tem só 4 anos de crise: pouca informação.

**Perguntas para o revisor (Perplexity, T-13)**
1. Há literatura sobre o efeito do crédito do BNDES por porte (MPME vs grandes) no emprego, em nível estadual ou municipal? O que ela encontra?
2. Interagir as defasagens do desembolso com o ano de queda do PIB (com efeito fixo de ano) é um desenho aceitável para "amortecedor de crise"? Que alternativa a literatura usa?
3. A família de Holm com 17 testes (só o principal de cada pergunta) é defensável para a banca?

**Perguntas para o Leonardo**
1. ~~Posso commitar a T-26?~~ Sim (12/12).
2. A H7 fica com a base mensal como principal (D-025) ou você quer inverter para a base de operações? Os dois resultados são nulos; inverter só muda qual linha é a manchete e entra na família de Holm.

---
## 2026-12-03 (2) · T-12 (custo fiscal nos três cenários)
**Data:** 2026-12-03
**IDs das tarefas:** T-12 (C); pede a T-30 (P)
**Decisões usadas:** D-001, D-001a, D-004, D-007, D-011, D-014, D-015, D-023 (D-023 aprovada pelo Leonardo em 03/12, com as 4 escolhas de método)
**Commit / branch:** main (commit de 03/12)
**Pedido ao revisor:** entra na T-13. Confira as premissas da seção 6 do relatório e as evidências abaixo, não só a manchete.

**O que foi feito**
1. Perfil das duas bases de operações (2002–2023, reembolsável): valor por indexador e ano; spread, carência e prazo por indexador. Daí saíram as 4 perguntas da D-023.
2. Nova fonte: Focus do BCB (mediana do IPCA esperado 12 meses à frente, diária, desde dez/2001), em `data/raw/bcb_focus_ipca_12m_2026-12-03.json`; coluna `ipca_esperado_12m` em `taxas_mensais.csv` (as demais colunas ficaram idênticas).
3. `src/fiscal_cost.py`: subsídio de cada contrato nos três cenários; `src/t12_figures.py`: gráfico por ano com as eras.

**Arquivos produzidos**
- Código: `src/fiscal_cost.py`, `src/t12_figures.py`; mudanças em `src/download.py` e `src/rates.py`; testes `tests/test_fiscal_cost.py` (19 de 19 passam no total).
- Tabelas: `outputs/tables/t12_custo_fiscal.md`, `t12_custo_fiscal.csv`; intermediário `data/processed/t12_subsidio_agregado.csv`.
- Figura: `outputs/figures/t12_subsidio_ano.png` (DESCRITIVO).

**Especificação**
- Subsídio do contrato = V · Σₘ saldoₘ · (b − r)ₘ · qᵐ, com V = valor desembolsado em R$ de 2024 (IPCA do mês da contratação), b e r em taxa mensal equivalente, q = 1/(1 + b mensal).
- Saldo: 1 durante a carência; depois 1 − (k−1)/A na k-ésima de A parcelas. Teto: saldo 1 durante carência + amortização.
- r = (1 + indexador) × (1 + juros) − 1; TAXA FIXA: r = juros. TLP: (1 + parte real) × (1 + Focus) − 1. IPCA: Focus.
- b: DPMFi (custo médio de emissão em 12 meses, desde dez/2010); Selic; NTN-B 5 anos × (1 + Focus).
- Fórmulas fechadas das somas conferidas contra a soma mês a mês (`tests/test_fiscal_cost.py`).

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Escopo | Reembolsável 2002–2023: R$ 2.979 bi de 2024 desembolsados; setor público R$ 433 bi (fora do principal, D-004) |
| Cobertura (empresas) | 88,2% calculado; 11,8% com indexador sem fórmula (TJ462 5,75%; US$/cesta 5,32%; CDI e outros 0,7%); 0,0% sem taxa no mês |
| Exportação e Mercado de Capitais | Não existem nas bases de operações (só na base mensal) |
| TAXA FIXA | `juros` é a taxa cheia: mediana de 3,0% em 2013, 5,1% em 2009 e 16,3% em 2023 (segue PSI e depois mercado). Premissa, falta o dicionário do BNDES |
| Teste de sanidade | TLP sem spread contra NTN-B, 2018–2023: −R$ 1,1 bi (quase zero), como a D-001a previa |
| Unidades | Tudo em R$ de 2024; valor presente na data da contratação |

**Principais resultados (DESCRITIVO)**
1. 2011–2023, empresas, DPMFi: **R$ 60,6 bi** líquidos (4,7% do valor). Selic R$ 2,2 bi; NTN-B R$ 62,7 bi.
2. Por período: 2011–2017 **+R$ 106,8 bi**; 2018–2023 **−R$ 46,2 bi**. Sem spread: +R$ 162,1 bi e −R$ 6,3 bi.
3. Por indexador (DPMFi): taxa fixa +R$ 66,9 bi (13,3% do valor), TJLP +R$ 39,2 bi, TLP −R$ 37,5 bi, Selic −R$ 8,3 bi.
4. Por UF: SP lidera em valor (R$ 9,7 bi); por habitante, PA (R$ 1.109), MS (R$ 792) e AP (R$ 625). UF `IE` fora do ranking (R$ 2,7 bi).
5. Robustez: teto R$ 88,4 bi; sem spread R$ 155,8 bi; com setor público R$ 96,4 bi.

**Premissas adotadas**
- As da D-023 (visão na contratação, saldo com amortização constante, Focus, cobertura).
- Valor desembolsado liberado no mês da contratação; desconto pelo próprio cenário; subsídio negativo mantido.
- Composição multiplicativa de indexador e spread.

**Falhas / o que não funcionou**
- **Calibração (D-001) não feita.** O Tesouro só publica os boletins em PDF (no catálogo de dados, até 2018) e eles medem outra coisa: subsídio dos empréstimos do Tesouro ao BNDES e equalização do PSI, ano a ano. Pedido: T-30.
- TJ462 fora (D-023): o subsídio de 2009–2012 está subestimado.
- Sem risco de crédito, sem cronograma real de liberações e pagamentos.

**Perguntas para o revisor (Perplexity, T-13 e T-30)**
1. Extraia a série anual oficial do subsídio ao BNDES (explícito e implícito, 2008–2023) dos Boletins de Subsídios e do Orçamento de Subsídios da União, com URL e página. Diga como comparar com a nossa visão na contratação (ordem de grandeza por período, por exemplo).
2. Confirme no BNDES: o que é `juros` quando `custo_financeiro` = TAXA FIXA (taxa cheia ou spread)? O que é TJ462?
3. Comparar a taxa do contrato com spread contra o custo do Tesouro (D-001) é a convenção certa, ou a literatura usa só o custo financeiro (sem spread)? O spread do BNDES volta ao Tesouro em parte, via dividendos.
4. A visão na contratação com taxas fixas pela vida do contrato é aceitável para contratos em TJLP e Selic, cujo indexador varia?

**Perguntas para o Leonardo**
Respondidas em 03/12: D-024 aprovada (principal com spread, sempre ao lado da versão sem spread e separado por período); commit autorizado.

---
## 2026-12-03 · Conferência e reprodução da T-24 e da T-25 (complemento da entrada de 30/11)
**Data:** 2026-12-03
**IDs das tarefas:** T-24 (P), T-25 (C)
**Decisões usadas:** as mesmas da entrada de 30/11 (D-005, D-011, D-013, D-015, D-016, D-017, D-019)
**Commit / branch:** main (commit de 03/12, junto com a entrada de 30/11)
**Pedido ao revisor (T-13):** leia esta entrada junto com a de 30/11, logo abaixo. Os números não mudaram; mudaram o texto, um gráfico e a prova de origem da T-24.

**O que foi feito**
1. **Reprodução.** Rodei do zero `python -m src.timeline`, `python -m src.hypotheses` (9.999 repetições) e `python -m src.t25_figures`. Os 153 números de `outputs/tables/t25_coeficientes.csv` são **idênticos** aos de 30/11 (diferença máxima 0,0; a semente do bootstrap é fixa) e `linha_do_tempo.csv` também. Tempo total: cerca de 1 minuto (os READMEs diziam ~15 min; corrigido). Testes: 15 de 15 passam.
2. **Origem da T-24 conferida.** O texto de `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md` contém, palavra por palavra, a resposta da ferramenta `perplexity_research`. As 7 eras do CSV (nome, descrição e fontes) estão literalmente na seção B da resposta. O JSON bruto da chamada, que só existia numa pasta temporária, foi guardado em `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo_bruto.json`.

**Correções (sem mudar nenhum número)**
| Onde | Antes | Depois | Por quê |
|---|---|---|---|
| `research/contexto_macro.md`, seção 5 | Dizia "seção E copiada sem edição", mas trazia só 2 dos 4 parágrafos | Seção E inteira, literal (os 2 parágrafos de Fato entram) | O pedido era não editar a conclusão do Perplexity; cortar parágrafos também é editar |
| `t25_hipoteses.md`, resumo, e STATUS | "Sobrevive a Holm só: H6 região" | "Na direção prevista, só H6 região"; o 1º estágio do PSI também passa (Holm 0,040), mas com sinal contrário | A frase antiga era falsa ao pé da letra |
| `t25_hipoteses.md`, seção 4 | "se afastou do que era em 2014" | "do que era no ano-base" | O ano-base principal é 2015 |
| `t25_coeficientes.png`, painel B | A região, o achado principal, não aparecia (o teste conjunto não tem um coeficiente único) | As 4 regiões vs Sudeste, cada uma com o p dela sozinha; a legenda diz que o teste registrado é o conjunto (p Holm 0,032) e que a cor segue o p do bootstrap | O gráfico deve mostrar o coeficiente de cada hipótese |

**Checagens de dados:** as mesmas da entrada de 30/11; nada mudou nos dados.

**Premissas adotadas:** as mesmas de 30/11.

**Falhas / o que não funcionou**
- H5 salário médio real continua sem rodar: nenhuma base baixada tem salário. Depende da D-020 (T-27).
- As eras ainda não foram aprovadas pelo Leonardo; estão nos gráficos como proposta do Perplexity.

**Perguntas para o revisor (Perplexity, T-13):** as 5 da entrada de 30/11, mais:
6. No painel B do gráfico de coeficientes, Norte e Nordeste têm intervalo pelo erro agrupado que não cruza o zero, mas p do bootstrap acima de 0,05. Mostrar os dois critérios lado a lado é claro o bastante para a banca, ou o intervalo deveria vir do bootstrap também?

**Perguntas para o Leonardo:** respondidas em 03/12: D-020 (salário pelo CEMPRE), D-021 (ano-base 2015 + 2014) e D-022 (7 eras; H8 com os 4 anos de queda do PIB anual) aprovadas; commit autorizado.

---
## 2026-11-30 · T-25 (hipóteses H4 a H6 e estudo de evento do PSI) e T-24 (linha do tempo, pesquisa do Perplexity)
**Data:** 2026-11-30
**IDs das tarefas:** T-25 (C), T-24 (P; chamada feita pelo Claude via `perplexity_research`)
**Decisões usadas:** D-005, D-011, D-013, D-015, D-016, D-017, D-019 (D-016 a D-019 aprovadas pelo Leonardo em 30/11)
**Commit / branch:** main (commitado em 03/12)
**Pedido ao revisor:** esta entrada é o insumo da **T-13** (revisão independente). Confira as evidências abaixo, não só o resumo.

**O que foi feito**
1. **T-24:** pergunta enviada ao `perplexity_research` com o `PERPLEXITY.md` como instrução de sistema. Resposta integral sem edição em `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md`; resumo em `research/contexto_macro.md`; 7 eras em `data/processed/linha_do_tempo.csv` (`src/timeline.py`, transcrição da seção B da resposta).
2. **T-25:** H4 setor, H5 produtividade, H6 focalização (D-016) e estudo de evento com exposição à TAXA FIXA/PSI (D-017), com p-valor de Holm sobre 14 testes. Gráficos em Seaborn com as eras ao fundo.

**Arquivos produzidos**
- Código: `src/hypotheses.py`, `src/t25_figures.py`, `src/timeline.py`, `src/perplexity_mcp.py`; testes `tests/test_hypotheses.py` (15 de 15 passam no total).
- Tabelas: `outputs/tables/t25_hipoteses.md`, `outputs/tables/t25_coeficientes.csv`; intermediário `data/processed/bndes_taxa_fixa_uf_2012_2014.csv`.
- Figuras: `outputs/figures/t25_desembolso_eras.png` (DESCRITIVO), `t25_coeficientes.png`, `t25_evento_psi.png`.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| H4: grade UF × setor × ano | 27 × 18 × 22 = 10.692 células; 486 pares UF × setor; N = 8.625 (2006–2023) |
| H4: desembolso por setor = desembolso do painel | Sim, R$ 1.766,0 bi nominais; R$ 0 sem setor no de-para |
| H4: emprego sem setor | 2.250 vínculos-ano com CNAE "??" na RAIS; 131 células com emprego zero (fora) |
| H4: fusão de seções | L+M+N (subsetor "Ativ imobil, profissional e adm") e S+T ("Outras ativ serviços"), nos dois lados |
| Estimador | Projeções alternadas (bootstrap) = PanelOLS, diferença máxima 1,2e-17; teste contra dummies em painel desbalanceado |
| D-017: exposição | Taxa fixa 2012–2014 de 12,1% (PA) a 85,6% (TO); R$ 388,9 bi contratados, R$ 37,2 bi com UF `IE` (fora); 76,9% da taxa fixa com recursos do Tesouro |
| Unidades | H4/H5 em Δlog por 1 p.p. do PIB da UF (nominal/nominal); H6 em ln de R$ de 2024 por habitante; evento em log por +10 p.p. de exposição |

**Especificações rodadas**
- H4: Δln(emprego do setor)ᵤₛₜ = Σₖ₌₀⁴ βₖ·(desembolso do setor / PIB da UF)ᵤₛ,ₜ₋ₖ + αᵤₛ + λₛₜ + ε. Robustez: até 2021; sem seção O; só células com ≥ 1.000 empregos em 2005; com efeito UF × ano.
- H5: modelo da D-005 com Δln(PIB/emprego formal), IPCA e volume; também até 2021.
- H6: ln(desembolso real por habitante)ᵤₜ = ln(PIB pc)ᵤ,ₜ₋₁ + crescimento médio do emprego e do PIB em t−1..t−3 + região + efeito de ano. Variantes: % do PIB; efeito de UF.
- D-017: ln(y)ᵤₜ = Σ θₐ·(exp. PSI/10)·1[t = a] + αᵤ + λₜ; janela 2010–2023; base 2015 (fim do prazo do PSI em 31/12/2015, Lei 12.096, achado da T-24) e 2014 como robustez.
- Todos: EP agrupado por UF; wild cluster bootstrap restrito por UF (Webb, 9.999 repetições), generalizado para teste conjunto (Wald); Holm sobre o teste principal de cada pergunta (14, inclusive H1/H2 da T-10).

**Principais resultados**
1. **ASSOCIAÇÃO, H4:** +0,58% de emprego do setor por 1 p.p. do PIB desembolsado no setor (p bootstrap 0,58; Holm 1). Nulo em todas as robustezes.
2. **ASSOCIAÇÃO, H5:** PIB por trabalhador +0,09% (IPCA, p 0,72) e +0,19% (volume, p 0,36). Nulo. **Salário médio real não rodado** (não há salário nos dados baixados).
3. **ASSOCIAÇÃO, H6:** o único teste **na direção prevista** que passa em Holm é a **região** (o 1º estágio do PSI também passa, mas com sinal contrário; ver item 4; corrigido em 03/12) (p bootstrap 0,002; Holm 0,032): o Sul recebe +79% por habitante que o Sudeste, com renda e crescimento iguais. Renda do estado: nada (elasticidade −0,04, p 0,93). Crescimento passado do PIB: +6,8% por 1 p.p. (p 0,007; Holm 0,084). Dentro do estado, anos mais ricos que o normal recebem mais (elasticidade 2,44, p 0,004; robustez, fora de Holm).
4. **D-017, estudo de evento:** **sem primeiro estágio na direção esperada.** Com base 2015, os mais expostos ganharam **mais** crédito depois (+13,4%, p 0,003, Holm 0,040), puxado por 2020–2023 e por 2015 ser um ano de queda para eles; com base 2014, +4,7% (p 0,39). Emprego e PIB nulos depois de Holm. **Nada aqui é causal.**

**Premissas adotadas**
- Setor do crédito = setor do cliente; fusão de seções para casar as classificações (L+M+N; S+T).
- Crescimento passado na H6 = média de 3 anos; região com Sudeste como referência.
- TAXA FIXA como marca do PSI (é proxy, não sinônimo).
- Família de Holm = teste principal de cada pergunta; robustezes fora.
- Eras da T-24 usadas só nos gráficos; ainda sem aprovação explícita do Leonardo.

**Falhas / o que não funcionou**
- Salário médio real da H5: falta a variável (estabelecimentos da RAIS não têm salário; Contas Regionais não têm remuneração).
- O estudo de evento do PSI, como o da TLP, não tem primeiro estágio; há indício de tendência prévia no desembolso com base 2015 (Wald p 0,002; bootstrap 0,079).
- O teste de Wald com 27 grupos rejeita demais; o bootstrap é a referência.

**Perguntas para o revisor (Perplexity, T-13)**
1. A fusão de seções CNAE (L+M+N; S+T) e a escolha "setor do cliente" são aceitáveis para um painel setorial? Há trabalhos com BNDES por setor e UF que tratam isso de outro jeito?
2. TAXA FIXA nas bases de operações é uma marca razoável do PSI? Existe uma marca oficial do programa nas bases abertas (produto, programa, fonte de recurso)?
3. A literatura sobre o fim do PSI (2015) usa exposição regional? Há registro de que o crédito caiu menos onde o PSI pesava mais (por exemplo, por migração para TJLP/TLP ou para garantias em 2020)?
4. A família de Holm (14 testes, só o principal de cada pergunta) é defensável, ou a banca vai esperar outra correção (por exemplo, por bloco de hipóteses)?
5. Verifique a T-24: as fases do PSI depois de 2012, a conciliação das devoluções de 2015/2016 e a série do PIB anual para 2002, 2022 e 2023 (marcadas NÃO VERIFICADO na resposta).

**Perguntas para o Leonardo**
1. **H5 salário (precisa de D-020):** (a) RAIS vínculos do FTP do MTE (mesma fonte; cerca de um dia); (b) CEMPRE do IBGE via SIDRA (rápido, outra fonte, verificar com o Perplexity); (c) tirar o salário da H5. Recomendo (b).
2. **Ano-base do PSI:** 2015 (fim legal do PSI) como principal e 2014 como robustez. Confirma?
3. **Eras e H8:** aprova as 7 eras da T-24 para os gráficos? A H8 (T-26) fica com 2009, 2015, 2016 e 2020 rotulados como "anos de queda do PIB anual", ou usa a lista do CODACE (que inclui 2003, 2008 e 2014)?

---
## 2026-11-22 (2) · T-22 (população e PIB em volume, D-015) e T-10 (modelos)
**Data:** 2026-11-22
**IDs das tarefas:** T-22, T-10
**Decisões usadas:** D-005, D-007, D-011, D-013, D-015 (aprovada hoje pelo Leonardo)
**Commit / branch:** main
**O que foi feito:** (1) população trocada pelas Projeções da População do IBGE (revisão 2024) em todos os anos; PIB em volume (Contas Regionais, Tabela 3) acrescentado como robustez; painel refeito (594 × 35). (2) Modelos da D-005: painel com efeitos fixos de UF e ano e defasagens 0 a 4 (8 especificações), estudo de evento da troca TJLP→TLP (5 variáveis, 3 versões) e diagnósticos.

**Arquivos produzidos**
- `src/analysis.py` (novo), `tests/test_analysis.py` (3 testes; 10 de 10 passam), `src/merge_bases.py` e `src/build_panel.py` (D-015), `src/download.py` (+2 fontes), `requirements.txt` (+`xlrd`).
- `outputs/tables/t10_modelos.md`, `outputs/tables/t10_coeficientes.csv`, `outputs/figures/t10_estudo_evento.png`; `t05_merges.md`, `dicionario_painel.md` e figuras da T-09 regenerados.
- Brutos: `data/raw/ibge_projecao_pop_2024_tab4_2026-11-22.xlsx`, `data/raw/ibge_contas_regionais_especiais_2002_2023_2026-11-22.zip` (com hash no manifesto).

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | Todas as junções 594 → 594, inclusive projeção de população e Contas Regionais |
| Chaves sem par | Nenhuma |
| Safra do PIB | Tabela 1 das Contas Regionais = SIDRA 5938 (diferença máxima 0,0000%): volume e nominal são da mesma edição |
| População | Variação Brasil 2021→2022: −4,8% na série antiga, +0,4% na projeção. A projeção fica 1,7% a 9,7% acima do Censo 2022, conforme a UF |
| Estimador | Coeficientes do PanelOLS = OLS com dupla remoção de médias (conferido); estatística t igual até a 2ª casa decimal (diferença de graus de liberdade) |
| Unidades | Tratamento em p.p. do PIB (principal) e R$ mil de 2024 por habitante; resultados em Δlog (painel) e log (estudo de evento) |

**Especificações rodadas**
- Modelo 1: Δln(y)ᵤₜ = Σₖ₌₀⁴ βₖ·desembolsoᵤ,ₜ₋ₖ + αᵤ + λₜ + ε; PanelOLS; amostra 2006–2023 (N = 486) e 2006–2021 (N = 432); EP agrupado por UF (debiased), Driscoll-Kraay e wild cluster bootstrap restrito (Webb, 9.999 repetições) para H0: Σβ = 0. Placebo com desembolso em t+1; leave-one-UF-out.
- Modelo 2: yᵤₜ = Σₐ≠₂₀₁₇ θₐ·(dep. TJLPᵤ/10)·1[t = a] + αᵤ + λₜ + ε; janela 2010–2023; EP por UF; teste de Wald conjunto dos θ pré-2018; versões até 2021 e com região × ano.

**Principais resultados**
1. **ASSOCIAÇÃO, H1:** efeito acumulado de 1 p.p. do PIB desembolsado sobre o emprego formal = 0,00% (p bootstrap 0,98). Nulo também em emprego privado, até 2021 e por habitante (p 0,04 pelo EP agrupado, mas 0,12 no bootstrap).
2. **ASSOCIAÇÃO, H2:** PIB real (IPCA) +0,09% (p bootstrap 0,40). PIB em volume +0,19% (p bootstrap 0,029): o único resultado que sobrevive ao bootstrap.
3. **Diagnósticos:** placebo do futuro nulo (p 0,82 e 0,82); retirando uma UF por vez, a soma do emprego vai de −0,28% (sem RO) a +0,13% (sem TO).
4. **Estudo de evento (desenho causal da D-005):** sem primeiro estágio. O desembolso não caiu mais depois de 2018 nos estados mais dependentes de TJLP (média +2,2% por +10 p.p., p 0,84), e há tendências pré-2018 no próprio desembolso (p < 0,001). Emprego e PIB: médias pós-2018 próximas de zero (p 0,78 e 0,83). **Nenhum resultado pode ser lido como causal.**

**Premissas adotadas**
- Tratamento principal em % do PIB (comparável entre estados de tamanhos muito diferentes); por habitante como alternativa. Ambos reportados.
- `quebra_serie_rais` fora da regressão (absorvida pelo efeito fixo de ano); robustez pelo corte em 2021.
- Dependência de TJLP escalada em +10 p.p. para leitura.

**Falhas / o que não funcionou**
- O estudo de evento, como especificado na D-005, não tem primeiro estágio. Hipóteses: a TLP entrou de forma gradual; a exposição medida em contratos 2015–2017 não prevê o desembolso; a queda do BNDES depois de 2015 foi geral (absorvida pelo efeito de ano).
- O teste de Wald com 27 grupos tende a rejeitar demais; os p baixos de pré-tendência são um alerta, não uma prova.

**Perguntas para o revisor (Perplexity)**
1. Na literatura sobre o BNDES e a TLP (por exemplo, trabalhos que usam a troca de 2018 ou o fim do PSI como choque), qual medida de exposição regional gerou primeiro estágio? Participação de contratos em TJLP, em TAXA FIXA (PSI) ou outra?
2. A projeção de população do IBGE (revisão 2024) parte do Censo 2022 ajustado pela cobertura? Isso explica ela ficar 2% a 10% acima do Censo?
3. Faz sentido reportar a associação com o PIB em volume (que sobrevive ao bootstrap) quando a medida principal (IPCA) não mostra nada? Como a literatura trata essa divergência?

**Perguntas para o Leonardo**
1. T-23: o estudo de evento fica como resultado nulo documentado, testamos outra medida de exposição (minha sugestão: a participação em TAXA FIXA/PSI de 2012–2014, com o fim do PSI em 2015–2016 como choque) ou ele vira só descritivo? Recomendo reportar o nulo agora e testar a alternativa como robustez, com uma nova decisão registrada antes.
2. A H2 passa a citar as duas medidas de PIB lado a lado?

---
## 2026-11-22 · RAIS 2023 Legado, merges (T-05), painel (T-08) e gráficos descritivos (T-09)
**Data:** 2026-11-22
**IDs das tarefas:** T-05, T-08, T-09 (+ refação da RAIS 2023 pela D-013)
**Decisões usadas:** D-003, D-004, D-005, D-006, D-007, D-010, D-011, D-013 (D-005, D-006, D-013 e D-014 aprovadas pelo Leonardo em 22/11)
**Commit / branch:** main (não commitado; aguarda o Leonardo)
**O que foi feito:** (1) RAIS 2023 refeita com o arquivo Legado e as 22 bases anuais reagregadas, agora com "estabelecimentos com vínculo" e com a classe CNAE 95 de 2002–2006; (2) BNDES (crédito elegível) × RAIS × PIB × população cruzados por UF e ano, mais um teste no nível de setor com a CNAE 1.0 convertida para 2.0; (3) painel UF × ano 2002–2023 com dicionário; (4) três gráficos descritivos. **Nenhum modelo foi rodado.**

**Arquivos produzidos**
- Código: `src/merge_bases.py` (novo, T-05), `src/build_panel.py` (novo, T-08), `src/descriptive_figures.py` (novo, T-09), `src/download_rais.py` (Legado em 2023, estabelecimentos com vínculo, classe CNAE 95, conferência com o MTE, `--refazer`), `src/download.py` (+3 fontes de população), `tests/test_merge_bases.py` (3 testes; 7 de 7 passam).
- Tabelas: `outputs/tables/t05_merges.md`, `outputs/tables/dicionario_painel.md`, `outputs/tables/rais_cobertura.md` (regenerada, com a conferência oficial).
- Figuras: `outputs/figures/t09_desembolso_pc_uf.png`, `t09_emprego_uf.png`, `t09_desembolso_x_emprego.png`.
- Dados: `data/processed/painel_uf_ano.csv` (594 × 33) e insumos intermediários (`base_uf_ano_t05.csv`, `bndes_desembolso_uf_mes.csv`, `bndes_desembolso_uf_ano_setor.csv`, `bndes_tjlp_uf_2015_2017.csv`, `ibge_pib_pop_uf_ano.csv`, `rais_uf_ano.csv`, `rais_uf_cnae20_ano.csv`, `cnae95_cnae20_pesos.csv`).
- Brutos novos: `data/raw/ibge_pop_contagem2007_uf_2026-11-22.json`, `ibge_pop_censo2010_uf_2026-11-22.json`, `ibge_pop_censo2022_uf_2026-11-22.json` (com hash no manifesto).

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| RAIS 2023 (Legado) × oficial MTE | 54.706.385 vínculos = oficial; 11.427.555 estabelecimentos = oficial (conferência automática em `rais_cobertura.md`, inclusive por UF) |
| Reagregação 2002–2022 × agregado anterior | Idêntica: 63.034 células UF × CNAE × natureza, nenhuma diferença em vínculos ou estabelecimentos. 2022 e 2023 também batem com o oficial **nas 27 UFs**, e os estabelecimentos com vínculo batem com o oficial nos dois anos |
| Estabelecimentos com vínculo | Sobem 15% de 2021 (3,88 mi) para 2022 (4,45 mi), igual ao oficial: é a quebra do eSocial em 2022, já marcada por `quebra_serie_rais` |
| Linhas antes/depois dos merges | BNDES elegível (594) × RAIS (594) × IBGE (594) → 594; PIB × população 594 → 594. Grade 27 UFs × 22 anos completa |
| Chaves sem par | Nenhuma no nível UF-ano. Setor: 20.023 células do BNDES, todas com par na RAIS; 6.619 células da RAIS sem desembolso (normal) |
| Totais | Crédito elegível 2002–2023 = R$ 1.766,0 bi nominais em todas as etapas (mensal, UF-ano, setor); = R$ 3.287,9 bi em R$ de 2024 |
| Conversão CNAE 1.0 → 2.0 | 98–99% dos vínculos convertidos pela classe, o resto pela divisão; 0% sem conversão; soma preservada. Teste em 2006: 0,4% dos empregos na caixa errada (UF × divisão) e 0,2% (UF × subsetor BNDES) |
| Dados faltantes | População sem 2007, 2010, 2022 e 2023 na série de estimativas: preenchidos com Contagem 2007, Censo 2010, Censo 2022; 2023 interpolado |
| Unidades / deflação | Desembolso deflacionado mês a mês pelo IPCA para R$ médios de 2024; PIB pelo IPCA médio do ano; % do PIB = nominal/nominal |

**Especificações rodadas:** nenhuma.

**Principais resultados** (todos **DESCRITIVOS**)
1. As bases se encaixam sem perda: 594 de 594 UF-anos com todas as variáveis.
2. Dependência de TJLP em 2015–2017 varia de 15,6% (AP) a 96,2% (PI); R$ 17,7 bi (11,2%) do contratado no período tem UF `IE` e fica fora.
3. Desembolso por habitante × crescimento do emprego: correlação de postos −0,08 entre médias das UFs e −0,15 entre UF-anos (2003–2021). Não há associação positiva bruta; isso não diz nada sobre efeito, porque o crédito não é distribuído ao acaso.
4. A população cai 4,8% de 2021 para 2022 só porque a fonte muda (estimativa → Censo); de −16,4% (AP) a +3,7% (SC).

**Premissas adotadas**
- População de 2023 = média geométrica Censo 2022 × estimativa 2024 (não existe número oficial para 2023).
- "PIB real" = PIB nominal deflacionado pelo IPCA (D-007). Não é PIB em volume.
- Dependência de TJLP: custo financeiro exatamente "TJLP"; variantes (TJ462 etc.) mudam a medida em 0,16 p.p.; escopo principal = reembolsável, cliente não público; `IE` fora.
- Conversão da CNAE com pesos nacionais de 2006.
- Paleta dos gráficos: 5 primeiros tons da paleta categórica de referência (o validador de cores precisa de Node, que não está instalado; a região também aparece em legenda e rótulo).

**Falhas / o que não funcionou**
- A `.venv` não tinha matplotlib, Seaborn e pytest, apesar do `requirements.txt`; instalados.
- Node.js ausente: o validador automático de paleta não rodou.

**Perguntas para o revisor (Perplexity)**
1. A interpolação da população de 2023 é aceitável, ou é melhor usar a série das Projeções da População do IBGE (revisão 2024), que é coerente com o Censo 2022 e não tem o degrau de 2022?
2. O PIB real deflacionado pelo IPCA é defensável para a H2, ou a banca vai esperar o PIB em volume (índice encadeado das Contas Regionais)?
3. A dependência de TJLP medida em contratos (base de operações) é uma intensidade adequada para o estudo de evento de 2018, dado que o tratamento usa desembolsos?

**Perguntas para o Leonardo**
1. População: manter a interpolação de 2023 + degrau de 2022 (marcado), ou trocar toda a série pela projeção revisada do IBGE (2000–2070)? Recomendo trocar: elimina o degrau e não muda nenhuma decisão aprovada, mas troca a fonte de uma variável, então precisa do seu aval.
2. PIB: ficar com o IPCA (D-007 como está) ou baixar o PIB em volume para a H2? Recomendo baixar o volume, como robustez, antes da T-10.
3. Posso começar a T-10 (modelos)?

---
## 2026-11-15 · Checagem do salto da RAIS 2023 (T-20) e série da DPMFi (T-04)
**Data:** 2026-11-15
**IDs das tarefas:** T-20 (pré-requisito da T-05), T-04 (parte DPMFi, S-008)
**Commit / branch:** main (não commitado; aguarda o Leonardo)
**O que foi feito:** (1) os totais da RAIS de 2021 a 2023 foram conferidos com os números oficiais do MTE, e o salto de 2023 foi quebrado por UF, natureza jurídica, tipo de estabelecimento e RAIS negativa, lendo de novo os arquivos brutos; (2) descobri que o MTE republicou 2023 em mai/2026 com layout novo e guardou a versão anterior em `Legado`; baixei a Legado e comparei as duas; (3) baixei o anexo do Relatório Mensal da Dívida (edição dez/2025), extraí a série do custo médio de emissão da DPMFi e preenchi a coluna da tabela de juros. Nenhum dado existente foi alterado.

**Arquivos produzidos**
- `outputs/tables/rais_2023_checagem.md` + `outputs/tables/perfil/rais_2023/*.csv`, por `src/check_rais_2023.py`.
- `data/processed/dpmfi_custo_medio.csv` (novo, `src/dpmfi.py`) e `data/processed/taxas_mensais.csv` regenerado por `src/rates.py` com as colunas `dpmfi_custo_medio_aa` e `dpmfi_metodologia`.
- Novos brutos em `data/raw/`: `tesouro_rmd_anexo_dez2025_2026-11-15.zip`, `tesouro_rmd_texto_ago2026_2026-11-15.pdf`, `mte_rais_tabelas_2022x2023_2026-11-15.xlsx`, `mte_rais_nota_tecnica_2023_2026-11-15.pdf`, `mte_rais_nota_tecnica_2022_2026-11-15.pdf`, `rais/RAIS_ESTAB_2023_legado_2026-11-15.7z`, `rais/mte_comunicado_microdados_2026-11-15.htm`.
- `DECISIONS.md`: D-013 e D-014 PROPOSTAS. `research/source_register.csv`: S-008 e S-002 atualizadas.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Total de vínculos × oficial MTE | 2021: 48.728.871 = oficial. 2022: 52.790.864 = oficial. 2023 (arquivo no painel, versão mai/2026): 55.316.614 contra 54.706.385 oficial (+611 mil, +1,1%). 2023 Legado: 54.706.385 = oficial. |
| Estabelecimentos × oficial | 2022: 8.453.190 = oficial. 2023 Legado: 11.427.555 = oficial (6.865.999 RAIS negativa + 4.561.556 com vínculo, iguais ao oficial). 2023 novo: 11.768.420 (+341 mil, quase tudo RAIS negativa). |
| Setor público (natureza 1xxx) × oficial | 2022: 9.833.056 = soma oficial federal+estadual+municipal+outros (valida a definição). 2023 Legado: 10.233.587 = oficial. 2023 novo: 11.436.397 (+1,2 mi; 1023 estadual +540 mil, 1015 federal +326 mil, 1244 município +218 mil). |
| Onde está a diferença 2023 novo × oficial, por UF | DF +325 mil, RJ +207 mil, MG +128 mil, PB +74 mil; PR −43 mil, MT −33 mil, RS −22 mil, SC −20 mil, PE −20 mil. |
| Layout 2023 novo | separador `,` (era `;`), extensão `.comt`, nomes com sufixo ` - Código`, coluna `CNAE 2.0 Classe` com 7 dígitos (= subclasse), códigos de tipo/tamanho sem zero à esquerda, código 2 novo em RAIS negativa, 3 códigos de natureza desaparecem (3310, 4049, 9990). A divisão CNAE (2 dígitos) e o grupo de natureza (1º dígito) usados no painel não são afetados. |
| Série da DPMFi | 181 meses, dez/2010 a dez/2025; valores conferidos com o anexo (dez/2010 = 11,52; dez/2025 = 13,805). Metodologia nova desde jan/2021 (nota do próprio anexo). Não cobre 2002 a nov/2010. |
| Unidades | Todas as taxas em % a.a. nominal; a RAIS em contagem de vínculos em 31/12. |

**Especificações rodadas:** nenhuma.

**Principais resultados** (todos **DESCRITIVOS**)
1. O salto de estabelecimentos é de RAIS negativa (empresas sem empregado). Não altera a soma de vínculos; a variável correta para o painel é "estabelecimentos com vínculo" (+2,5% em 2023).
2. O salto do setor público é quebra de série pela entrada dos órgãos públicos no eSocial (Nota Técnica RAIS 2023). A recodificação das prefeituras (1031 → 1244) ocorre dentro do grupo 1 e não afeta o agregado.
3. O arquivo de 2023 em uso não é o da divulgação oficial; o Legado é. Recomendo trocar (D-013).
4. A série da DPMFi existe só desde dez/2010; para 2002 a 2010 proponho reportar só Selic e NTN-B, sem preencher (D-014).

**Premissas adotadas**
- "Setor público" = natureza jurídica começando com 1 (validada pela igualdade com o oficial de 2022).
- O oficial de 2021 vem do Sumário Executivo da RAIS 2021 (sem tabela por UF); a comparação por UF cobre 2022 e 2023.
- A edição dez/2025 do anexo do RMD foi obtida da cópia do Wayback Machine do arquivo oficial do CDN do Tesouro (o site estava fora). Mesmo nome, tamanho e conteúdo do arquivo oficial; registrado no `source_register.csv`.

**Falhas / o que não funcionou**
- Tesouro Transparente: todas as páginas do RMD respondem "Falha na integração THOT/3PRO" ou 503 desde 12/11; o link direto do CDN para o anexo de dez/2025 responde 404. Só a cópia arquivada funcionou. A edição set/2026 não foi baixada.
- Monday: o conector não estava autorizado nesta sessão; as linhas não foram registradas.
- O FTP do MTE não tem dicionário/leiaute para o layout novo de 2023 (só até 2018-2019); o comunicado promete uma tabela "de-para".

**Perguntas para o revisor (Perplexity)**
1. O MTE publicou alguma nota sobre a republicação dos microdados de 2023 em mai/2026 (ferramenta nova, `.comt`)? Existe tabela oficial atualizada que explique os +611 mil vínculos (DF, RJ, MG)?
2. Qual é a tabela de natureza jurídica (CONCLA) vigente para os códigos 1325/1333 que aparecem na RAIS 2023?
3. Há alguma série oficial do custo médio de emissão da DPMFi anterior a dez/2010 (por exemplo, nos RMDs de 2007 a 2010 ou nas "Notas para a Imprensa")?

**Perguntas para o Leonardo**
1. D-013: trocar o arquivo de 2023 pela versão Legado e tratar 2022 e 2023 como quebra de série? (recomendo sim)
2. D-014: aceitar que a manchete de custo fiscal no cenário principal cubra 2011 a 2023, com 2002 a 2010 só em Selic/NTN-B? (recomendo sim; a alternativa é reconstruir a série a partir dos leilões, tarefa grande)

---
## 2026-11-12 · Resposta à revisão de 12/11 + fontes verificadas (T-01, T-04)
**Data:** 2026-11-12
**IDs das tarefas:** T-04 (continuação), T-01 (verificação na fonte do que o Perplexity não conseguiu abrir)
**Commit / branch:** main (ver `git log`)
**O que foi feito:** (1) gravei as três respostas do Perplexity no repositório; (2) produzi a tabela de conciliação que a revisão exigiu; (3) verifiquei na fonte as URLs marcadas como NÃO VERIFICADO; (4) baixei NTN-B e TLP; (5) propus D-011 e D-012.

**Arquivos produzidos**
- `outputs/tables/conciliacao_bndes.md` (+ CSVs em `outputs/tables/perfil/`), gerado por `src/reconcile.py`.
- `research/source_register.csv` reescrito: 13 fontes, 9 verificadas na fonte.
- `research/respostas_perplexity/2026-11-12_*.md`: respostas integrais (T-01, T-02, revisão).
- `data/raw/tesouro_direto_precos_taxas_2026-11-12.csv` (NTN-B, 2004–2026) e `data/raw/bcb_tlp_27572_2026-11-12.json`.
- `STATUS.md` na raiz.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Conciliação desembolsos × contratos | Desembolsado 2002–2023: R$ 2.103 bi; elegível pela D-004: R$ 1.766 bi (84%); contratado nas bases de operações: R$ 1.680 bi = 95% do elegível. Fora: EXIM R$ 218 bi, Mercado de Capitais R$ 114 bi, não reembolsável R$ 6 bi. |
| `uf = IE` | R$ 188 bi, 11,2% do contratado 2002–2023 (concentrado nas não automáticas: 18%). Tratado como "não atribuível", conforme a revisão. |
| Setor público (robustez da D-004) | R$ 229 bi contratados (14%), separável nas bases de operações. |
| Fontes | Tesouro Direto: arquivo aberto e lido (178 mil linhas). SGS 27572: começa em jan/2018, valores compatíveis com a NTN-B de 5 anos; **nome oficial não confirmado**. FTP da RAIS: listagem aberta (1985–2023). DPMFi: não está no CKAN do Tesouro; RMD deu 503. |

**Especificações rodadas:** nenhuma. A revisão proibiu modelar antes da D-011.

**Principais resultados** (todos **DESCRITIVOS**): ver tabela acima.

**Premissas adotadas**
- "Crédito elegível" na base mensal = todos os produtos exceto EXIM, Não Reembolsável e Mercado de Capitais (tabela `PRODUTO_CATEGORIA` em `src/reconcile.py`).
- "Setor público" nas bases de operações = natureza do cliente contém "PÚBLICA" (direta e indireta).

**Falhas / o que não funcionou**
- Perplexity: a API antiga (`/chat/completions`) deu erro 403 uma vez e a nova (`/v1/responses`) não aceita o modelo `sonar-pro`; a segunda tentativa na antiga funcionou. O T-01 veio quase todo como NÃO VERIFICADO; a verificação foi feita pelo Claude na fonte.
- Tesouro: páginas do Relatório Mensal da Dívida com erro 503.
- SIDRA: a página de descrição das tabelas bloqueia acesso automatizado (403); a verificação ficou pelos metadados que vêm no próprio JSON baixado.

**Perguntas para o revisor (Perplexity)**
1. Qual é o nome oficial da série SGS 27572 no BCB? É a parcela real pré-fixada da TLP?
2. O arquivo `RAIS_ESTAB_PUB.7z` traz o estoque de vínculos ativos em 31/12 por estabelecimento em todos os anos de 2002 a 2023, ou o layout muda?
3. Em qual anexo do Relatório Mensal da Dívida está a série mensal do custo médio de emissão da DPMFi?

---
## 2026-11-07 · T-04 (parcial): download e perfil dos dados brutos
**Data:** 2026-11-07
**IDs das tarefas:** T-04 (parcial: BNDES, BCB e IBGE feitos; RAIS, DPMFi e NTN-B pendentes)
**Commit / branch:** ainda não commitado (aguarda o Leonardo)
**O que foi feito:** a T-04 foi puxada antes do handoff da T-01, com aval do Leonardo. As URLs saíram direto da API do portal de dados abertos do BNDES (CKAN), do SGS do Banco Central e do SIDRA do IBGE. **O Perplexity precisa conferir essas fontes** e registrá-las no `source_register.csv` (T-01).

**Em uma frase:** o gate de 11/11 passa. Quase todo o valor contratado tem custo financeiro, juros e prazo, então o subsídio por operação é calculável. Os problemas estão na geografia e na separação da D-004, não na taxa.

**Arquivos produzidos**
- `src/download.py`: baixa as 13 fontes para `data/raw/` com a data no nome. Retoma downloads interrompidos e grava URL, tamanho e SHA-256 (a "impressão digital" do arquivo) em `outputs/tables/download_manifest.csv`.
- `src/profile_data.py`: gera `outputs/tables/data_profile.md` e as tabelas `gate_*.csv`, `d004_*.csv`, `custo_financeiro_*.csv` e `desembolsos_mensais_por_ano.csv`.
- `tests/test_profile_data.py`: 4 testes (conversão de número, validade do código de município, grupos de natureza do cliente, formato brasileiro). Todos passam.

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | Nenhum merge feito ainda (é a T-05). |
| Chaves sem correspondência | **Não automáticas:** 18,2% do valor contratado em 2002–2023 tem UF = "IE" (não é um estado; provavelmente interestadual) e 48,5% não tem código de município válido (0 = "SEM MUNICÍPIO", 9999999 = "DIVERSOS"). **Automáticas:** 0% nos dois casos. **Desembolsos mensais:** todas as 27 UFs, sem "IE"; 10% a 35% do valor sem município válido, conforme o ano. |
| Dados faltantes | Custo financeiro e juros: ~100% preenchidos nas duas bases de operações. Prazo: 98–100% do valor, exceto 2017 (83,3%) e 2021 (84,7%) nas não automáticas. População do IBGE (SIDRA 6579) sem 2007, 2010, 2022 e 2023. |
| Unidades / deflação | Tudo **nominal**; nada deflacionado ainda. `desembolsos_por_uf` está em R$ milhões (confirmado: bate 100% com a soma da base mensal, ano a ano). PIB do SIDRA em R$ mil. Juros em % a.a. |
| Conciliação de totais | Desembolsos mensais × total oficial por UF: diferença de 0,0% em todos os anos de 2002 a 2026. |

**Especificações rodadas:** nenhuma. Só contagens.

**Principais resultados** (todos **DESCRITIVOS**)
1. **Gate de 11/11: passa.** Parte do valor contratado em 2002–2023 com custo financeiro, juros e prazo preenchidos: 98,1% nas não automáticas e 100,0% nas indiretas automáticas.
2. **O indexador muda o cálculo.** Nas automáticas, 55,9% do valor é TAXA FIXA (o campo `juros` já é o custo total). Nas não automáticas, 43,2% é TJLP e 24,7% é TLP. Há ainda US$/cesta de moedas (6,6% das não automáticas), TR, IPCA, CDI e variantes da TJLP (TJ462, TJ453, TJ6). Cada indexador precisa de uma série de juros própria.
3. **Geografia.** Para a UF, a base de **desembolsos mensais** é a mais limpa: todas as UFs, sem "IE", e bate com o total oficial. Mas ela é agregada: não tem natureza do cliente nem modalidade.
4. **D-004.** As bases de operações separam bem reembolsável × não reembolsável e privada × pública. A base de desembolsos só permite separar por `produto`: BNDES-EXIM (10,5% do desembolsado) e BNDES NÃO REEMBOLSÁVEL (0,3%).

**Premissas adotadas**
- "Utilizável" = custo financeiro não vazio + juros numérico + prazo (carência + amortização) > 0. Isso ainda não garante que exista uma série de juros para cada indexador.
- Município válido = 7 dígitos, começando por um código IBGE de UF.
- Os dados de 2026 estão incompletos e ficam fora do escopo (D-003).

**Falhas / o que não funcionou**
- O primeiro download de 1,2 GB caiu aos 1,08 GB. Corrigido: o script agora retoma de onde parou. O arquivo final tem exatamente o tamanho informado pelo portal (1.208.333.910 bytes).
- **Ainda não baixados:** RAIS (precisa de um projeto no Google Cloud para consultar o BigQuery da Base dos Dados, D-008), custo médio de emissão da DPMFi (S-008, sem URL), NTN-B e TLP (o SGS não tem a TLP como série simples).

**Perguntas para o revisor (Perplexity)**
1. O que significa UF = "IE" nas operações não automáticas? Interestadual? Existe documentação do BNDES?
2. Como a base de desembolsos mensais distribui pelas UFs as operações que, na base de operações, aparecem como "IE"?
3. Convenção para o subsídio de operações em TAXA FIXA e em US$/cesta: existe referência no Boletim de Subsídios (S-007)?
4. O que são as variantes TJ462, TJ453 e TJ6?
5. Onde está a série mensal do custo médio de emissão da DPMFi (S-008) e a série histórica da TLP?

**Perguntas para o Leonardo**
1. **BNDES Mercado de Capitais** (compra de ações e debêntures, não crédito) é 6,0% do desembolsado. A D-004 não fala dele. Fica fora, como exportação? Recomendo que sim: não tem taxa de juros, então não tem subsídio pela fórmula da D-001.
2. **Qual base vira a exposição por UF?** (a) Desembolsos mensais: geografia limpa, mas não separa o setor público. (b) Operações: separa o setor público, mas 18% do valor das não automáticas está sem UF. Recomendo (a) no modelo principal e (b) para o subsídio e para o teste com setor público, registrando a escolha numa nova decisão.
3. **RAIS:** você tem (ou pode criar) um projeto no Google Cloud para a Base dos Dados? Sem ele, a alternativa é o FTP do MTE, com arquivos muito maiores.

---
## Modelo
**Data:** 
**IDs das tarefas:** 
**Commit / branch:** 
**O que foi feito:** 

**Arquivos produzidos** (caminhos em `outputs/`, `src/`)

**Checagens de dados**
| Checagem | Resultado |
|---|---|
| Linhas antes/depois dos merges | |
| Chaves sem correspondência | |
| Dados faltantes | |
| Unidades / deflação | |

**Especificações rodadas** (equação, amostra, estimador, erros-padrão)

**Principais resultados** — rotule cada um como DESCRITIVO ou CAUSAL

**Premissas adotadas**

**Falhas / o que não funcionou**

**Perguntas para o revisor**
