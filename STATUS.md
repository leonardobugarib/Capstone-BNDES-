# Andamento do projeto

Tarefas concluídas, em ordem de data. O detalhe de cada resultado está nos arquivos de `outputs/` e no relatório do site.

| Data | Tarefa | Resultado |
|---|---|---|
| 06/11/2026 | Repositório e estrutura de pastas | Estrutura criada; primeiras decisões de método registradas |
| 07/11/2026 | Escolha da definição de custo fiscal e das ferramentas de gráfico | Decisões registradas em `DECISIONS.md` |
| 12/11/2026 | Mapa de fontes de dados | 13 fontes em `research/source_register.csv`, 9 conferidas na origem |
| 12/11/2026 | Convenções de custo fiscal | Quatro métodos comparados em `research/methodology_review.md` |
| 12/11/2026 | Dados brutos baixados e perfilados (BNDES, BCB, IBGE, NTN-B, TLP) | `outputs/tables/data_profile.md` |
| 12/11/2026 | Tabela mensal de juros | Selic, TJLP, TLP, IPCA e NTN-B, mês a mês |
| 13/11/2026 | RAIS 2002–2023 agregada por estado, setor e natureza | 65.860 linhas; cobertura em `outputs/tables/rais_cobertura.md` |
| 15/11/2026 | Custo médio de emissão da dívida (DPMFi) | Série de dez/2010 a dez/2025 na tabela de juros |
| 15/11/2026 | Checagem do salto da RAIS em 2023 | Versão Legado adotada; 2022–2023 tratados como quebra de série |
| 22/11/2026 | Cruzamento BNDES × RAIS × IBGE por estado e ano | 594 de 594 chaves casadas; CNAE 1.0 convertida para 2.0 |
| 22/11/2026 | Painel estado × ano 2002–2023 e dicionário de dados | 594 linhas; população pelas Projeções do IBGE |
| 22/11/2026 | Três gráficos descritivos | `outputs/figures/t09_*.png` |
| 22/11/2026 | Painel com efeitos fixos e estudo de evento TJLP → TLP | Sem associação robusta com emprego; sem primeiro estágio |
| 30/11/2026 | Linha do tempo 2002–2023 | Sete eras de política, com fonte primária |
| 30/11/2026 | Hipóteses alternativas (setor, produtividade, região, fim do PSI) | Só a região passa na correção de Holm |
| 03/12/2026 | Custo fiscal contrato a contrato, em três cenários | Subsídio concentrado em 2011–2017; com a TLP, os contratos passam a cobrar acima do custo do Tesouro |
| 03/12/2026 | Hipóteses de porte e de crise | Nulas |
| 09/12/2026 | Mapas de crédito e subsídio por habitante | `outputs/figures/t31_mapa_uf.png` |
| 12/12/2026 | Robustez do resultado principal (14 testes, inclusive 5.570 municípios) | Nenhum teste muda a conclusão |
| 12/12/2026 | Salário médio real (CEMPRE/IBGE) | Nulo (+0,01%) |
| 12/12/2026 | Custo fiscal revisado e calibrado com o Tesouro | R$ 70 bi em 2011–2023 (R$ 113 bi até 2017), cobertura de 94% |
| 12/12/2026 | Desempenho preditivo (treino até 2016, teste 2017–2023) | O crédito quase não melhora a previsão; LightGBM erra mais |
| 12/12/2026 | Painel interativo em um arquivo | `site/painel.html`, abre sem internet |
| 12/12/2026 | Figuras dos slides, números finais e notebook de reprodução | `site/figuras/`, `outputs/apresentacao/`, `notebooks/00_reproduzir_tudo.ipynb` |
| 15/12/2026 | Site em Quarto renderizado e publicado | https://leonardobugarib.github.io/capstone-bndes-/ |
| 16/12/2026 | Modelo prescritivo de menor custo com piso por habitante | R$ 6 bi a menos de subsídio; Nordeste de 15% para 19% do crédito |
| 16/12/2026 | Fronteira de eficiência por estado | PE, DF, ES e RS: caros e com pouco crescimento |
| 16/12/2026 | Reação do crédito ao ciclo | Anticíclico em 2009, não em 2015–2016; sem reação entre estados |
| 16/12/2026 | Revisão independente de métodos e resultados | 16 pontos corrigidos; nenhum número mudou |
| 16/12/2026 | Subsídio por porte e forma de apoio | 44% do subsídio de 2011–2017 foi para grandes em operação direta |
| 16/12/2026 | Identidade visual, deck em sete blocos e relatório revisado | Site, deck e painel com o mesmo tema |
| 16/12/2026 | Contexto 2002–2026 e critério de alocação proposto | Slides "Por que agora" e "Como o BNDES decide hoje"; sexta diretriz |
| 17/12/2026 | Crédito direto × indireto nos 5.570 municípios | No emprego, nada passa; no PIB, só o indireto nos municípios grandes |
| 17/12/2026 | Retorno por real de subsídio, sob incerteza (SAA e CVaR) | Indireto R$ 1,40 de PIB por R$ 1; a divisão CVaR ganha da atual em mais de 99% dos cenários |
| 17/12/2026 | Previsão do emprego por setor e estado | O ganho é do modelo, não do crédito |
| 17/12/2026 | Revisão final do site, do deck e do repositório | Textos e figuras conferidos; site republicado |
| 17/12/2026 | Mensagens principais na abertura e gráficos redesenhados | Ponte no custo; halteres em regiões, porte e prescritivo; diferenças com intervalo na previsão; barra divergente no retorno; direto × indireto só com porte (regiões no apêndice) |
