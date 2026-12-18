# Onde estamos (atualizado em 2026-12-16)

> Uma página só. Leia isto antes de qualquer coisa. Detalhes: `TASKS.md` (tarefas), `DECISIONS.md` (decisões), `outputs/README.md` (onde está cada resultado). Apresentação: **sexta, 18/12**.

**17/12 (6) (Claude no VS Code):** **T-41, previsão do emprego por setor e estado (preditivo, exploratório).** Registro prévio commitado antes de rodar. No linear, o crédito ao setor não muda o erro (+0,01 p.p.). O LightGBM com o crédito erra menos que o linear sem ele (−0,31 p.p.) e passa pela regra, mas sem o crédito ele erra o mesmo (+0,03 p.p.): o ganho é do modelo. A média do setor no estado prevê melhor que todos. Parágrafo no relatório e slide no apêndice; site republicado.

**17/12 (5) (Claude no VS Code):** o Leonardo aprovou registrar a T-40 como **D-033**; `main` enviada ao GitHub.

**17/12 (4) (Claude no VS Code):** **T-40, onde cada real de subsídio rende mais (prescritivo sob incerteza, sobre associação).** Registro prévio commitado antes de rodar. Cada R$ 1 de subsídio no indireto automático anda junto com R$ 1,40 de PIB por ano, contra R$ 0,25 no direto. Com o mesmo crédito e sem mais subsídio, a divisão que protege os 10% piores cenários (CVaR) move R$ 56,8 bi do direto para o indireto, ganha da divisão atual em mais de 99% dos cenários (+R$ 28,2 bi de PIB por ano) e passa na regra no PIB e no emprego. Ela tira crédito do Norte (−50%) e do Nordeste (−17%): render mais e chegar a quem tem menos puxam para lados opostos. O "mais de 99%" supõe que a associação é efeito. Relatório (nova primeira camada do prescritivo), deck, diretriz 1 e glossário atualizados; site republicado.

**17/12 (3) (Claude no VS Code):** o Leonardo aprovou registrar a T-39 como **D-032** (de-para por produto, desenho e regra fixados antes de rodar; resultado: sem direção). A página "Como chegamos aqui" foi refeita com a decisão nova; site republicado e `main` enviada ao GitHub. Nenhum número mudou.

**17/12 (2) (Claude no VS Code):** **T-39, qual crédito anda junto com emprego (associação, exploratório).** Separamos o crédito de cada município em **direto** (FINEM e demais diretas) e **indireto automático** (FINAME, BNDES Automático, Cartão e afins) e pusemos os dois na mesma regressão (efeitos fixos de município e de UF × ano), com porte do município e região, Holm entre 32 testes. A regra ("há direção se o indireto passar em Holm e o direto não") foi commitada antes de rodar. **No emprego, nenhum tipo passa em nenhum grupo.** No PIB, só o indireto nos municípios **grandes** passa (+0,30% por 1% do PIB, Holm 0,045). Pela regra, **não há direção**, e a diretriz 1 ficou como estava. Contra Ehrl, Pereira e Zanchi (2022): mesma direção dos números no PIB, mas não sobrevive à correção e aparece nos grandes, não nos pequenos. Cuidado: 45% do crédito direto não tem município na base. Subseção no relatório, slide depois dos coeficientes, 78 testes, site republicado.

**17/12 (Claude no VS Code):** a figura "Por que agora" ganhou a **Selic do ano** (2002–2026, BCB; 2026 de janeiro a outubro) na faixa de economia. Ela mostra 9,9% em 2009 e 14,2% em 2026: o que se repete de 2009 é economia fraca com BNDES em expansão, e os juros hoje estão mais altos (o título pode precisar de ajuste; pergunta no handoff). Os rótulos em caixa alta (DESCRITIVO, PREDITIVO, PRESCRITIVO, ASSOCIAÇÃO) viraram "Análise descritiva" etc. no site, no deck, no painel e nas figuras; selos, etiquetas e cabeçalhos de tabela saíram da caixa alta. Nenhum número mudou; 73 testes; site republicado.

**16/12 (8) (Claude no VS Code):** dois slides novos e um capítulo de contexto. **"Por que agora"** (bloco 1, depois da pergunta): linha do tempo 2002–2026 em três faixas, com as sete eras e 2024–2026 marcado "fora dos dados" (NIB com R$ 300 bi atingidos em dez/2025 e +R$ 70 bi; recorde de R$ 169,7 bi desembolsados em 2025; Plano Brasil Soberano com R$ 22,6 bi abaixo do mercado; Selic de 13,75% em dez/2026). Figura de `src/slide_contexto.py`; datas, valores e fontes em `research/contexto_2002_2023.csv` e `research/contexto_2024_2026.csv`. **"Como o BNDES decide hoje × critério proposto"** (bloco 6): três filtros, frase do TCU e os 44% do subsídio para grandes em operação direta, ao lado das três faixas (mercado; subsídio com quatro condições; crise com gatilho e data para acabar). Relatório com o capítulo "Contexto: 2002 a 2026", a seção "Como o crédito é alocado hoje e um critério proposto" e a **sexta diretriz** (separar crédito de subsídio), que também entrou no deck. Oito termos novos no glossário. Nenhum número antigo mudou; 71 testes passam; site republicado. Perguntas no handoff: o critério vira decisão registrada? Selic anual na figura?

**16/12 (7) (Claude no VS Code):** site sem o menu lateral, que repetia os links da barra do topo. A barra ficou com o título curto "Capstone BNDES" à esquerda (o título longo segue na aba do navegador e na busca) e, à direita, Início, Apresentação, Relatório, Painel interativo e um menu "Bastidores" (Como chegamos aqui, Dados e código, Glossário). Os nomes não quebram mais de linha e o título aparece inteiro em telas largas.

**16/12 (6) (Claude no VS Code):** o Leonardo manteve "misto" para grandes em indireta automática e a T-38 virou a **D-031** (aprovada; regra de porte, forma de apoio e leitura da literatura). Removido o rodapé "Capstone PADS · Insper · 2026" do deck: ele se sobrepunha ao conteúdo, sobretudo no slide do painel. A capa já identifica o trabalho. Nenhum número mudou.

**16/12 (5) (Claude no VS Code):** **T-38 subsídio por porte e forma de apoio (DESCRITIVO):** em 2011–2017, **44% do subsídio (R$ 49 bi) foi para grandes empresas em operações diretas**, o grupo em que a literatura acha efeito nulo; elas tinham 38% do crédito, e cada R$ 1 mil emprestado a elas custou R$ 127 (R$ 93 nas MPME via bancos). Onde a literatura acha efeito (MPME via bancos), 25% do subsídio; onde acha nulo, 51%; grandes, todas as formas, 74%. Desde 2018 todos os grupos pagam acima do custo do Tesouro. A soma bate com a T-12b ao centavo. **Site sem códigos internos:** D-0xx, T-xx, R-xx e H1…H8 saíram de tudo o que é público (só a página "Como chegamos aqui" mantém a tabela de decisões, com uma frase que explica o registro e link para o `DECISIONS.md`); um teste impede que voltem. **Deck:** três slides novos ("O que este trabalho traz de novo", "Os modelos, em uma tela", figura da T-38) e a conclusão virou cinco diretrizes ao BNDES; todos conferidos a 1280 × 720. **Relatório:** seções "O que este trabalho traz de novo", "Para quem foi o subsídio" e "Diretrizes para o BNDES". Site e deck autônomo refeitos e republicados.

**16/12 (4) (Claude no VS Code):** D-030 aprovada pelo Leonardo. Os 8 itens M que faltavam da T-13 foram corrigidos (R-01, R-02, R-03, R-07, R-11, R-12, R-14, R-16); nenhum número de resultado mudou. A T-25 ganhou intervalos de 95% e a leitura "não se distingue de zero" no lugar de "nulo" (no emprego, de −0,36% a +0,37%); a H5 passou a se chamar PIB estadual por trabalhador formal; o estudo do PSI passou a se chamar exposição à taxa fixa (proxy). A T-12 mostra a fórmula, a taxa de desconto e um contrato de exemplo mês a mês. A T-32 documenta o SHAP e o bootstrap e mostra o erro por ano: sorteando os anos do teste, o ganho no PIB real passa a cruzar o zero. A T-35 traz a banda e o piso de cada política e a alocação das 27 UFs. Site, deck e deck autônomo refeitos e republicados. A T-13 está fechada.

**16/12 (3) (Claude no VS Code):** correções R-05, R-06, R-10 e R-13 da revisão T-13 aplicadas no código e no site (nenhum número mudou). Reforma visual completa (proposta D-030): paleta nova conferida para daltonismo, fonte Public Sans em figuras, site, deck e painel, figuras sem título dentro da imagem (o título sai dos números e vai para o HTML) e letra contida. Deck reescrito em 7 blocos (pergunta e literatura, descritivo, associação, consequências, preditivo, prescritivo com o painel, conclusão) e também num HTML autônomo em `outputs/apresentacao/` (abre sem internet). Escrita revisada em todas as páginas; literatura regional (Ehrl, Pereira e Zanchi 2022; Ehrl e Portugal 2021; Wegelin 2014; Barboza, Furtado e Gabrielli 2019) no relatório e no deck. Falta: aprovar a D-030 e decidir os 8 itens M restantes da T-13.

**16/12 (2) (Claude no VS Code):** D-029 registrada e T-35 fechada. **T-36 fronteira de eficiência (DESCRITIVO):** PE, DF, ES e RS foram "caros e cresceram pouco" no emprego e no PIB (PE, ES e RS resistem às conferências); custo e crescimento não andam juntos (correlação 0,13 e 0,10). **T-37 função de reação (DESCRITIVO):** entre estados, o desembolso não reage à economia local (PIB t−1 +0,13, p 0,81; emprego −0,50, p 0,50); no país, o BNDES foi seguro em 2009 (+58%) e não em 2015–16 (−33% e −48%); na média, mais acompanha o ciclo do que amortece. Seção "Quando o BNDES empresta?" no relatório e dois slides novos no deck. **T-13 (revisão da Perplexity):** 16 problemas, 3 de gravidade A, todos corrigidos sem mudar nenhum número (frase da TLP no cenário NTN-B; ponte R$ 70 bi × R$ 65 bi = contratos com UF `IE`; emprego na T-32 depende da métrica: MAE não, RMSE sim). 12 de gravidade M ficaram abertos (lista em `research/methodology_review.md`). Site republicado no `gh-pages`.

**16/12 (Claude no chat):** modelo prescritivo (T-35) rodado a partir de `t33_painel_dados.csv`; site reorganizado (sumário, "Como chegamos aqui", glossário, menu lateral, tema próprio); relatório com seções PREDITIVO e PRESCRITIVO; deck com slide do prescritivo. Apresentação confirmada para sexta, 18/12. Pendentes: D-029 no DECISIONS.md, Opção B (fronteira de eficiência) e função de reação anticíclica (precisam do painel em data/processed), revisão T-13, GitHub Pages (Settings → Pages → gh-pages).

## Em uma frase
**12/12 (5):** **Previsão (T-32, PREDITIVO):** saber quanto o BNDES emprestou quase não melhora a previsão do crescimento dos estados (no emprego, nada; no PIB, no máximo 5% menos erro, e a média histórica do estado prevê melhor que todos os modelos). **Painel (T-33):** `site/painel.html`, um arquivo de 2 MB que abre sem servidor, sem internet e no celular (mapa, ranking, simulador de custo nos 3 cenários e "e se o crédito seguisse a população?"). Também prontos: 6 figuras de slide em `site/figuras/slide_*.png`, todos os números de slide com origem em `outputs/apresentacao/numeros_finais.md` e o notebook `notebooks/00_reproduzir_tudo.ipynb` (Colab).

**12/12 (4):** decisões da T-34 registradas (D-027, D-028). **H5 salário (T-29): nulo** (+0,01%, p 0,93); Holm agora com 18 testes: a região continua passando (0,041) e o primeiro estágio "ao contrário" do PSI deixa de passar (0,053). **Custo fiscal (T-12b):** com a TJ462 e a soma do BNDES, 2011–2023 vai de R$ 61 bi para **R$ 70 bi** (cobertura 94%), ao lado do implícito oficial do Tesouro (R$ 220 bi, outra medida).

**12/12 (3):** rascunho do site, do relatório e dos slides (T-14/T-15) em `site/` (Quarto). Nenhum número é digitado à mão: `src/site_numeros.py` tira tudo de `outputs/`. Falta renderizar (o Quarto não está instalado nesta máquina) e a sua leitura.

**12/12 (2):** a Perplexity fez a T-28 (CEMPRE) e a T-30 (subsídio oficial), e eu conferi os pontos-chave na fonte. Três achados pedem decisão sua (T-34): a TJ462 é TJLP + 1% a.a. e pode voltar ao custo fiscal; o BNDES define o custo total como **soma** do indexador com os juros (nós compomos); e o salário do CEMPRE só existe com certeza de 2006 em diante.

**12/12 (1):** robustez da H1 e da H2 (T-11) feita. O nulo do emprego e do PIB pelo IPCA se mantém em todos os 14 testes, inclusive com os 5.570 municípios como unidade. O sinal fraco do PIB em volume é frágil: some quando o crédito é medido pela base de operações. A T-26 (H7 e H8) foi reproduzida do zero e commitada.

**03/12 (noite):** H7 porte e H8 crise (T-26) rodadas com o desenho da D-025: as duas são nulas. A região (H6) segue como o único resultado que passa em Holm, agora com 17 testes.

**12/12 (manhã, sessão na nuvem):** o Leonardo liberou os opcionais (D-026, registrada lá como D-025): robustez completa, LightGBM + SHAP e painel interativo com simulador de custo fiscal. O deck de 09–10/12 foi só teste; a versão oficial sai das tabelas finais. Plano dia a dia em `TASKS.md` (AGORA). Mapas por UF feitos em 09/12 (T-31).

**03/12 (tarde):** custo fiscal (T-12) calculado nos três cenários. O subsídio se concentra em 2011–2017 (PSI e TJLP); a partir de 2018, com a TLP, os contratos passam a cobrar mais que o custo do Tesouro. Falta a calibração contra o número oficial (T-30, Perplexity).

**03/12 (manhã):** conferi e refiz do zero a T-24 e a T-25: os números são idênticos aos de 30/11 (o código reproduz tudo em cerca de 1 minuto). Corrigi três pontos de texto e um gráfico (lista no handoff de 03/12). Tudo foi commitado em 03/12, com as decisões D-020 a D-022.

**30/11:** rodamos as hipóteses alternativas (T-25) e a linha do tempo (T-24). Nenhuma delas mostra o crédito do BNDES associado a emprego ou produção. O resultado mais claro é sobre **para onde o dinheiro vai**: o que separa os estados é a região (o Sul recebe muito mais por habitante), não a renda. 

## Semáforo

| Frente | Situação | Quem |
|---|---|---|
| Dados e painel UF × ano | 🟢 completos e conferidos | Claude |
| H1 emprego / H2 PIB (T-10) | 🟢 rodados: H1 nula; H2 só um sinal fraco no PIB em volume, que não passa em Holm | Claude |
| H4 a H8 (T-25, T-26, T-29) | 🟢 rodados; H5 salário (CEMPRE, D-027) nulo em 12/12; Holm com 18 testes | Claude |
| Estudo de evento (TLP e PSI, D-017) | 🔴 nenhum dos dois choques gera primeiro estágio: reportar como nulo | — |
| Linha do tempo (T-24) | 🟢 pesquisa feita com fontes primárias; eras e lista da H8 aprovadas (D-022) | Perplexity; Leonardo |
| Custo fiscal (T-12, T-12b) | 🟢 refeito com a D-027 (TJ462, soma) e calibrado lado a lado com o Boletim do Tesouro | Claude |
| Robustez da H1/H2 (T-11) | 🟢 feita em 12/12: nada muda na H1 nem na H2 (IPCA); PIB em volume frágil | Claude |
| Previsão (T-32) | 🟢 feita em 12/12: o BNDES quase não melhora a previsão; LightGBM sobreajusta | Claude |
| Painel interativo (T-33) | 🟢 `site/painel.html` (Bokeh + CustomJS; Panel testado e descartado: 14,9 MB e CDN) | Claude |
| Figuras de slide, números finais, notebook | 🟢 prontos; o deck (D-028) será refeito à parte | Claude |
| Fronteira (T-36) e função de reação (T-37) | 🟢 feitas em 16/12: DESCRITIVO; integradas ao relatório e ao deck | Claude |
| Subsídio por porte e forma de apoio (T-38) | 🟢 feito em 16/12: DESCRITIVO; 44% do subsídio de 2011–2017 foi para grandes em operações diretas | Claude |
| Direto × indireto por município (T-39) | 🟢 feito em 17/12: ASSOCIAÇÃO, exploratório; sem direção pela regra registrada; no emprego nada passa; no PIB só o indireto nos municípios grandes | Claude |
| Retorno por real de subsídio (T-40) | 🟢 feito em 17/12: PRESCRITIVO sobre ASSOCIAÇÃO; a divisão CVaR passa na regra (PIB e emprego), tirando crédito do Norte e do Nordeste | Claude |
| Previsão por setor (T-41) | 🟢 feito em 17/12: PREDITIVO, exploratório; passa pela regra só pelo LightGBM, e o ganho é do modelo, não do crédito | Claude |
| Site sem códigos internos | 🟢 feito em 16/12: só a página do percurso mostra os números das decisões; teste automático | Claude |
| Revisão independente (T-13) | 🟡 rodada 1 feita em 16/12: 3 A e 4 M corrigidos (R-05, R-06, R-10, R-13); 8 M abertos (`research/methodology_review.md`) | Perplexity → Claude |
| Identidade visual e deck (D-030) | ✅ D-030 aprovada em 16/12 | Claude |

## O que os testes mostram (detalhe em `outputs/tables/t25_hipoteses.md`)
Todos são **ASSOCIAÇÃO**. Fizemos 18 testes principais (D-025 e D-027: uma família só para H1 a H8, o salário da H5 e o PSI), por isso usamos a correção de Holm (sobe a régua para não confundir sorte com efeito).

- **H4 setor:** o emprego do setor que recebeu o dinheiro também não acompanha o crédito (+0,58% por 1 p.p. do PIB; p 0,58).
- **H5 produtividade:** o PIB por trabalhador também não (+0,09% pelo IPCA; +0,19% em volume; nenhum passa). O **salário médio mensal real** (CEMPRE/IBGE, 2007–2023, T-29) também não: +0,01% (p 0,93).
- **H6 focalização:** o dinheiro **não** segue a renda do estado. Segue a **região** (único teste na direção prevista que passa em Holm; o Sul recebe +79% por habitante que o Sudeste, com tudo o mais igual). Há um sinal, que não passa em Holm, de que o crédito vai para onde o PIB já vinha crescendo.
- **Estudo de evento do PSI (D-017):** os estados que mais dependiam da taxa fixa **não** perderam mais crédito quando o PSI acabou (31/12/2015). Ganharam até mais, sobretudo em 2020–2023. Esse primeiro estágio "ao contrário" tem p 0,003 sozinho, mas não passa em Holm com 18 testes (0,053); de todo jeito, derruba o desenho em vez de apoiá-lo. Sem primeiro estágio, não há leitura causal, como na TLP.
- **H7 porte (T-26):** nem o crédito a MPME (−1,12%, p 0,28) nem o crédito a grandes (+0,05%, p 0,69) acompanham o emprego. O nulo da H1 não vem de uma parte que puxa para cima e outra para baixo. O pequeno sinal do PIB em volume (H2) vem do crédito a grandes (robustez, fora de Holm).
- **H8 crise (T-26):** no ano de queda do PIB, o crédito dos 5 anos anteriores não segura o emprego (−0,46%, p 0,16; o sinal é até o oposto de um amortecedor).
- **Holm com 18 testes:** a região continua passando (0,041), e é o único resultado que passa.
- **Como contar na banca:** "Procuramos o efeito em seis lugares, com regras registradas antes de rodar: emprego total, setor financiado, produtividade, porte da empresa, anos de crise e o fim do PSI. Não está em nenhum deles. O que os dados mostram com clareza é a geografia do crédito."

## Robustez (T-11, detalhe em `outputs/tables/t11_robustez.md`)
ASSOCIAÇÃO. Mudamos uma escolha de cada vez e vimos se a conclusão se mantém (regra fixada antes de rodar).
- **(a) Município como unidade:** 5.570 municípios em vez de 27 UFs. Emprego −0,01% (p 0,648), PIB +0,03% (p 0,086). Nulo. Ficam fora 22% do crédito, marcado como "DIVERSOS" (projetos em vários municípios).
- **(b) Setor público:** a base mensal não separa o setor público, então comparamos na base de operações. Com e sem estados e municípios, o número quase não muda.
- **(c) Com Mercado de Capitais, (d) sem SP, RJ e DF, (e) até 2021:** nada muda.
- **PIB em volume:** o sinal fraco (+0,19%, p 0,029) se mantém em (c), (d) e (e), mas cai para p 0,065–0,076 na base de operações. Tamanho parecido, evidência frágil.

## Custo fiscal (T-12, detalhe em `outputs/tables/t12_custo_fiscal.md`)
DESCRITIVO. Subsídio = quanto o Tesouro deixa de ganhar ao emprestar mais barato que o próprio custo de captação, contrato a contrato, trazido para a data da contratação (D-001, D-023).
- **Regra de apresentação (D-024):** principal com spread (D-001), sempre ao lado da versão sem spread e separado em 2011–2017 e 2018–2023.
- **T-12b (D-027):** custo do contrato = indexador **somado** aos juros (definição do BNDES) e TJ462 = TJLP + 1% (conferido: o 1% não está em `juros`). O número de 03/12 (R$ 61 bi) passa a R$ 70 bi: +R$ 6 bi da soma, +R$ 3 bi da TJ462.
- **2011–2023, empresas, cenário DPMFi:** R$ 70 bi líquidos (R$ de 2024), 5,1% do valor emprestado. Selic: R$ 9 bi; NTN-B: R$ 70 bi.
- **O líquido esconde dois períodos opostos:** +R$ 113 bi em 2011–2017 (PSI e TJLP abaixo do custo do Tesouro) e −R$ 43 bi em 2018–2023 (com a TLP, o contrato mais o spread passa a cobrar **acima** do custo do Tesouro).
- **Sem o spread** (só o indexador contra o custo do Tesouro, robustez): R$ 165 bi em 2011–2023. No cenário NTN-B, a TLP dá subsídio quase zero (−R$ 1 bi), como a D-001a previa: a checagem confirma que a conta está certa.
- **Por UF:** SP lidera em valor (R$ 11,6 bi); por habitante, PA (R$ 1.160), MS (R$ 835) e PR (R$ 646).
- **Calibração (D-027):** o implícito oficial de 2011–2023 (Boletim do Tesouro, Tabela I, em R$ de 2024) soma R$ 220 bi (R$ 200 bi até 2017; R$ 20 bi depois), mais a equalização do PSI à parte. Ordem de grandeza: o Tesouro mede o empréstimo da União ao BNDES; nós medimos a taxa cobrada da empresa. Até 2014 as duas séries andam juntas (R$ 20–37 bi por ano); em 2015–2017 a nossa cai (poucos contratos novos, mais caros) e a oficial não (juros sobre o estoque antigo).
- **Cobertura:** 94% do valor. Ficam fora moeda estrangeira (5%) e outros (CDI, TR).

## Linha do tempo (T-24, D-019)
Sete eras, de "Antes da crise global" (2002–2007) a "Nova estratégia" (2023), cada uma com fonte primária. Elas aparecem como faixas de fundo em `outputs/figures/t25_desembolso_eras.png`. Resumo em `research/contexto_macro.md`. Achado útil: a lista de recessão da H8 (2009, 2015, 2016, 2020) é a de **queda do PIB anual**; o CODACE também conta 2003, 2008 e 2014.

## Decisões de 03/12 (T-27, feita)
Você aprovou as três recomendações: **D-020** (salário da H5 pelo CEMPRE do IBGE), **D-021** (ano-base do PSI 2015, com 2014 como robustez) e **D-022** (as 7 eras nos gráficos; H8 com 2009, 2015, 2016 e 2020, rotulados como "anos de queda do PIB anual").

## O que só você pode fazer
1. Pendência antiga: T-03 (reunião de 19/11 no PROJECT_BRIEF).
2. ~~T-34~~ feita em 12/12: D-027 (H5 salário pelo salário médio mensal do IBGE; TJ462 = TJLP + 1%; indexador + juros somados; calibração lado a lado) e D-028 (deck executivo em Quarto).
3. Pedir ao Perplexity a T-13 (revisão), com os handoffs de 03/12 e de 12/12 (T-11).
4. **Monday** (o conector não está autorizado para o Claude):
   - `T-24 | Linha do tempo 2002-2023 (Perplexity) | Feito 30/11 | Perplexity | research/contexto_macro.md`
   - `T-25 | Hipóteses H4-H6 + estudo de evento PSI | Feito 30/11, conferido 03/12 | Claude | outputs/tables/t25_hipoteses.md`
   - `T-27 | Decidir salário H5, ano-base PSI, eras/H8 | Feito 03/12 (D-020 a D-022) | Leonardo | DECISIONS.md`
   - `T-28 | Verificar o CEMPRE para o salário da H5 | Feito 12/12 | Perplexity | research/respostas_perplexity/2026-12-12_T28_cempre.md`
   - `T-29 | H5 salário médio real (CEMPRE) | Feito 12/12 (nulo) | Claude | outputs/tables/t25_hipoteses.md`
   - `T-12 | Custo fiscal nos 3 cenários | Feito 03/12 | Claude | outputs/tables/t12_custo_fiscal.md`
   - `T-30 | Série oficial do subsídio, TJ462, juros na taxa fixa | Feito 12/12 | Perplexity | research/respostas_perplexity/2026-12-12_T30_subsidio_oficial.md`
   - `T-34 | Decidir H5 salário, TJ462, soma x composição, calibração | Feito 12/12 (D-027, D-028) | Leonardo | DECISIONS.md`
   - `T-26 | H7 porte e H8 crise | Feito 03/12, commitado 12/12 | Claude | outputs/tables/t25_hipoteses.md`
   - `T-11 | Robustez H1/H2 (município, setor público, MC, sem SP/RJ/DF, até 2021) | Feito 12/12 | Claude | outputs/tables/t11_robustez.md`
   - `T-12b | Custo fiscal com TJ462, soma e calibração | Feito 12/12 | Claude | outputs/tables/t12_custo_fiscal.md`
   - `T-32 | Desempenho preditivo (o BNDES melhora a previsão?) | Feito 12/12 | Claude | outputs/tables/t32_desempenho.md`
   - `T-33 | Painel interativo em um arquivo | Feito 12/12 | Claude | site/painel.html`

## Próximos passos do Claude
Ver `TASKS.md` (AGORA). Itens de 12/12 feitos (T-29, T-12b, T-32, T-33, figuras de slide, números finais, notebook). Falta: correções da revisão (T-13), o deck oficial (D-028, refeito à parte) e renderizar o site com o Quarto.

## Onde encontrar
| O que | Onde |
|---|---|
| Hipóteses H4 a H6 e PSI | `outputs/tables/t25_hipoteses.md`, `outputs/figures/t25_coeficientes.png`, `t25_evento_psi.png` |
| Desembolso por era | `outputs/figures/t25_desembolso_eras.png` |
| Custo fiscal | `outputs/tables/t12_custo_fiscal.md`, `outputs/figures/t12_subsidio_ano.png` |
| Subsídio por porte e forma de apoio | `outputs/tables/t38_subsidio_porte.md`, `site/figuras/slide_subsidio_porte.png` |
| Linha do tempo | `research/contexto_macro.md` (resumo), `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md` (integral; JSON bruto ao lado), `data/processed/linha_do_tempo.csv` |
| Robustez H1/H2 | `outputs/tables/t11_robustez.md` |
| Modelos H1/H2 e TLP | `outputs/tables/t10_modelos.md`, `outputs/figures/t10_estudo_evento.png` |
| Painel analítico e dicionário | `data/processed/painel_uf_ano.csv`, `outputs/tables/dicionario_painel.md` |
| Código | `src/README.md` (ordem de execução) |
| O que cada agente passou para o outro | `handoffs/` (revisão T-13: entradas de 03/12 e 30/11 em `analysis_to_review.md`) |
