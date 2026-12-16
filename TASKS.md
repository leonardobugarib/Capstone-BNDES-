# Tarefas
> Regra: no máximo **3 itens em AGORA**. Termine antes de puxar mais.
> Responsável: L = Leonardo, P = Perplexity, C = Claude.
> Visão de uma página: `STATUS.md`.

## AGORA: reta final até 15/12 (plano de 12/12, D-026)
| ID | Tarefa | Resp. | Pronta quando | Prazo | Status |
|---|---|---|---|---|---|
| T-13 | Revisão independente de TODOS os resultados (P, via API) e correções (C) | P → C | Registro em `research/methodology_review.md` | 14/12 | Rodada 1 em 16/12: 3 A, 1 B e 4 M corrigidos (R-04, R-08, R-09, R-15; R-05, R-06, R-10, R-13). Abertos: R-01, R-02, R-03, R-07, R-11, R-12, R-14, R-16 (redação e tabelas a mais; nenhum muda número). Falta o Leonardo decidir se entram antes de 18/12 |
| T-14/T-15 | Relatório curto + apresentação oficial a partir de `outputs/` (7 blocos, D-026) + site Quarto | C rascunha, L aprova | Deck executivo em Quarto (D-028) em `site/apresentacao.qmd`, tema em `site/tema/` | 14/12 | Relatório e site atualizados com T-29 e T-12b em 12/12. Insumos do deck prontos: `site/figuras/slide_*.png`, `outputs/apresentacao/numeros_finais.md`, `site/painel.html`. O deck será refeito à parte (D-028). Quarto 1.11.9 instalado e site renderizado sem avisos em 15/12; publicado no ramo `gh-pages` (`quarto publish gh-pages site`). Para o link https://leonardobugarib.github.io/Capstone-BNDES-/ funcionar, o Leonardo precisa tornar o repositório público e ativar Settings → Pages → `gh-pages` |
| T-03 | Registrar o resultado da reunião de 19/11 no PROJECT_BRIEF | L | Nenhum A DEFINIR | já | A FAZER |

> T-34, T-29, T-12b, T-32 e T-33 foram feitas em 12/12 (ver FEITAS). A T-31 do plano é a dos mapas (09/12).

## PRÓXIMAS
| ID | Tarefa | Resp. | Pronta quando |
|---|---|---|---|
| T-16 | Validar escopo e entrega (site HTML + simulador) com o Prof. Michel | L | Retorno do orientador registrado no DECISIONS |
| T-07 | Escrever o memorando de viabilidade | C rascunha, P revisa, L aprova | `outputs/feasibility_memo.md` |
| T-13a | Revisão do Perplexity sobre os handoffs de 22/11 (população projetada, PIB, dependência de TJLP, modelos da T-10) | P | Resposta em `handoffs/research_to_analysis.md` |

## DEPOIS
- T-12 Custo fiscal por emprego / por PIB real
- T-13 Rodada de revisão independente (P)
- T-14 Redação do relatório
- T-15 Apresentação

## FEITAS
| ID | Tarefa | Data |
|---|---|---|
| D-030 (proposta) | Reforma visual e do deck: `src/estilo.py` (paleta e fonte únicas, títulos das figuras fora da imagem), tema do site e do deck, painel refeito, deck em 7 blocos na ordem pedida (com o bloco de associação antes das consequências), escrita revisada no site inteiro, literatura regional no relatório e no deck, deck autônomo em `outputs/apresentacao/apresentacao.html` (`src/apresentacao_offline.py`). Aguarda aprovação da D-030 | 2026-12-16 |
| T-37 | Função de reação anticíclica (DESCRITIVO): Δln desembolso real da UF contra Δln PIB real e emprego em t−1 (e t−2), efeitos fixos de UF e ano, wild bootstrap por UF e IC por bootstrap de pares; robustez PIB em volume, até 2021 e sem efeito de ano. Entre estados, sem reação (PIB +0,13, p 0,81; emprego −0,50, p 0,50); sem efeito de ano, +2,01 (p 0,002): na média acompanha o ciclo. Nacional: 2009 +58%, 2015 −33%, 2016 −48%, 2020 +8%. `outputs/tables/t37_anticiclico.md`, `site/figuras/slide_anticiclico.png` (`src/t37_anticiclico.py`) | 2026-12-16 |
| T-36 | Fronteira de eficiência por UF (DESCRITIVO, Opção B): subsídio por R$ 1 mil (T-12b, DPMFi) × crescimento médio anual do emprego e do PIB real, 2011–2023, quadrantes pela mediana. "Caro e cresce pouco" nos dois: PE, DF, ES, RS (PE, ES e RS resistem a emprego até 2021 e PIB em volume). `outputs/tables/t36_fronteira.md`, `site/figuras/slide_fronteira.png` (`src/t36_fronteira.py`) | 2026-12-16 |
| T-35 | Modelo PRESCRITIVO de alocação (programação linear, D-029): mesmo volume de 2011–2023, menor subsídio (DPMFi) com piso de 70% da média por habitante e absorção de ±50%; variante com piso por região (viável só com ±100%). `src/prescritivo.py`, `outputs/tables/t35_prescritivo.md`, `site/figuras/slide_prescritivo.png`, seção no relatório e slide. Feita pelo Claude no chat; D-029 registrada em 16/12 | 2026-12-16 |
| — | Insumos do deck (D-028): 6 figuras de slide 16:9 (`src/slides_figuras.py`), números finais com origem (`outputs/apresentacao/numeros_finais.md`, `src/numeros_finais.py`) e notebook de reprodução para o Colab (`notebooks/00_reproduzir_tudo.ipynb`); `src/README.md` reordenado pelas dependências | 2026-12-12 |
| T-33 | Painel interativo (DESCRITIVO) em um arquivo só: `site/painel.html` (2,0 MB; abre sem servidor, sem internet e no celular): mapa, ranking por região, simulador de custo nos 3 cenários e "e se o crédito seguisse a população?". Panel + embed testado e descartado (14,9 MB num protótipo mínimo, CDN, não responsivo): Bokeh + CustomJS. JavaScript conferido contra o Python no Edge offline. Dados em `outputs/tables/t33_painel_dados.csv` (`src/t33_painel.py`) | 2026-12-12 |
| T-32 | Desempenho preditivo (PREDITIVO, não causal): treino 2006–2016, teste 2017–2023, 4 modelos. Emprego: o BNDES não muda o erro (c − b −0,10 p.p., IC cruza zero); PIB: reduz um pouco (−0,23 p.p., 5%), mas a média do estado erra menos que todos; LightGBM sobreajusta. SHAP só descritivo. `outputs/tables/t32_desempenho.md`, `figures/t32_erro_modelos.png`, `t32_shap.png` (`src/t32_predicao.py`) | 2026-12-12 |
| T-12b | Custo fiscal com a D-027 (DESCRITIVO): indexador + juros somados, TJ462 = TJLP + 1% (o 1% não está em `juros`: diferença mediana de 0,12 p.p. contra TJLP no mesmo canal), cobertura 88% → 94%. 2011–2023, DPMFi: R$ 61 bi → **R$ 70 bi** (+R$ 113 bi até 2017; −R$ 43 bi depois; sem spread R$ 165 bi). Calibração ao lado do implícito oficial (Boletim do Tesouro, R$ 220 bi), como ordem de grandeza. `outputs/tables/t12_custo_fiscal.md`, figura, mapa da T-31 refeito com a malha do IBGE (`src/fiscal_cost.py`, `src/t12_figures.py`, `src/mapa_uf.py`) | 2026-12-12 |
| T-29 | H5 salário (ASSOCIAÇÃO): salário médio mensal real do CEMPRE (D-027), 2007–2023: +0,01% por 1 p.p. do PIB (p 0,932; até 2021 +0,03%, p 0,696). Nulo. Holm com 18 testes: região passa (0,041); o 1º estágio "ao contrário" do PSI deixa de passar (0,053). `outputs/tables/t25_hipoteses.md` seção 2b (`src/hypotheses.py`) | 2026-12-12 |
| T-34 | Decisões da T-28 e da T-30 aprovadas pelo Leonardo no chat com o Claude: D-027 (H5 salário = salário médio mensal do IBGE, 2006–2023; TJ462 = TJLP + 1%; indexador + juros somados; calibração lado a lado com o Boletim) e D-028 (formato do deck oficial) | 2026-12-12 |
| T-31 | Mapas de crédito e subsídio por habitante por UF e tabela por região (DESCRITIVO; sessão na nuvem). `outputs/figures/t31_mapa_uf.png`, `outputs/tables/t31_uf_por_habitante.csv`, `t31_regioes.csv` (`src/mapa_uf.py`) | 2026-12-09 |
| T-30 | Série anual oficial do subsídio ao BNDES (Boletim do Tesouro, 5º bim. 2026, Tabelas I e II, pp. 4 e 6; OSU), explícito × implícito, competência × caixa; TJ462 = TJLP + 1% a.a. (Circular BNDES 52/2009); `juros` na TAXA FIXA = custo total (dicionários do BNDES, p. 1). Pelo `perplexity_research` via MCP, conferido pelo Claude na fonte. `research/respostas_perplexity/2026-12-12_T30_subsidio_oficial.md`; handoff em `handoffs/research_to_analysis.md` | 2026-12-12 |
| T-28 | CEMPRE para a H5: tabelas 1685 (2006–2021) e 9509 (2022–2024), variáveis 708, 662, 5944 e 10143; quebra em 2022; 2002–2005 só nas tabelas antigas (total = `..`, faixas com valor); a razão da D-020 não é o salário médio mensal do IBGE. Pelo `perplexity_research` via MCP, conferido pelo Claude na API. `research/respostas_perplexity/2026-12-12_T28_cempre.md`; S-014 | 2026-12-12 |
| T-11 | Robustez da H1 e da H2 (ASSOCIAÇÃO, bootstrap por UF; regra de "muda?" fixada antes): (a) município como unidade (5.570 municípios; RAIS reagregada por município; PIB dos Municípios), (b) setor público (na base de operações, porque a mensal não separa), (c) com Mercado de Capitais, (d) sem SP, RJ e DF, (e) até 2021. H1 e H2 (IPCA) não mudam em nenhum dos 14 testes; o sinal fraco do PIB em volume cai para p 0,065–0,076 na base de operações. `outputs/tables/t11_robustez.md` (`src/robustness.py`, `src/rais_municipio.py`) | 2026-12-12 |
| T-26 | Fase 2 da D-016 com o desenho da D-025 (ASSOCIAÇÃO, bootstrap por UF, Holm sobre 17 testes): H7 porte nulo (MPME −1,12%, p 0,28; grandes +0,05%, p 0,69); H8 crise nulo (−0,46%, p 0,16). Região (H6) segue passando em Holm (0,039). `outputs/tables/t25_hipoteses.md` seções 5 e 6 (`src/hypotheses_fase2.py`) | 2026-12-03 |
| T-12 | Custo fiscal (DESCRITIVO) nos 3 cenários, contrato a contrato (D-001, D-001a, D-014, D-023): 2011–2023, empresas, DPMFi = R$ 61 bi líquidos (4,7% do valor); +R$ 107 bi em 2011–2017 e −R$ 46 bi em 2018–2023 (o spread passa o contrato acima do custo do Tesouro); sem spread, R$ 156 bi. Cobertura 88%. Calibração pendente (T-30). `outputs/tables/t12_custo_fiscal.md`, `figures/t12_subsidio_ano.png` (`src/fiscal_cost.py`, `src/t12_figures.py`) | 2026-12-03 |
| T-27 | Aprovadas D-020 (salário da H5 pelo CEMPRE), D-021 (ano-base do PSI 2015 + 2014) e D-022 (7 eras da T-24; H8 com os 4 anos de queda do PIB anual) | 2026-12-03 |
| T-25 | Fase 1 da D-016 + robustez da D-017 (ASSOCIAÇÃO, bootstrap por UF, Holm sobre 14 testes): H4 setor nulo; H5 PIB por trabalhador nulo (salário não rodado: falta a variável); H6 região é o único resultado na direção prevista que passa em Holm; PSI sem primeiro estágio na direção esperada (o 1º estágio passa em Holm, mas com sinal contrário). Conferido e reproduzido em 03/12 (texto corrigido, região no gráfico, JSON bruto da T-24 guardado). `outputs/tables/t25_hipoteses.md`, figuras `t25_*.png` (`src/hypotheses.py`, `src/t25_figures.py`) | 2026-11-30 |
| T-24 | Linha do tempo 2002–2023 (D-019) pelo `perplexity_research`: resposta integral em `research/respostas_perplexity/2026-11-30_T24_linha_do_tempo.md`, resumo em `research/contexto_macro.md`, 7 eras em `data/processed/linha_do_tempo.csv` (`src/timeline.py`). **Aguarda conferência do Leonardo** (T-27) | 2026-11-30 |
| T-23 | Decidido o destino do estudo de evento: reportar o nulo + robustez com exposição ao PSI; H2 com as duas medidas de PIB (D-017). Aprovadas também D-016, D-018 e D-019 | 2026-11-30 |
| T-10 | Modelos da D-005: painel com efeitos fixos e defasagens 0 a 4 (ASSOCIAÇÃO, 8 especificações, bootstrap por UF) e estudo de evento TJLP→TLP; sem associação robusta com emprego; sem primeiro estágio no estudo de evento. `outputs/tables/t10_modelos.md` (`src/analysis.py`) | 2026-11-22 |
| T-22 | D-015 aprovada e aplicada: população das Projeções do IBGE (revisão 2024) e PIB em volume como robustez; painel refeito (594 × 35) | 2026-11-22 |
| T-09 | 3 gráficos DESCRITIVOS em Seaborn (desembolso por habitante por UF, emprego por UF, desembolso × crescimento do emprego) em `outputs/figures/t09_*.png` (`src/descriptive_figures.py`) | 2026-11-22 |
| T-08 | Painel UF × ano 2002–2023 (594 linhas, 33 colunas) em `data/processed/painel_uf_ano.csv` + dicionário em `outputs/tables/dicionario_painel.md` (`src/build_panel.py`) | 2026-11-22 |
| T-05 | Merges BNDES × RAIS × IBGE por UF-ano sem chave perdida (594/594) + nível setorial + conversão CNAE 1.0 -> 2.0, em `outputs/tables/t05_merges.md` (`src/merge_bases.py`) | 2026-11-22 |
| T-18b | RAIS 2023 refeita com o arquivo Legado (= oficial MTE: 54.706.385 vínculos) e 2002–2022 reagregados com estabelecimentos com vínculo (`src/download_rais.py`) | 2026-11-22 |
| T-06 | Aprovadas D-005 (painel com efeitos fixos UF + ano e defasagens 0 a 4, rotulado como associação; event study TJLP→TLP 2018) e D-006 (estoque da RAIS em 31/12) | 2026-11-22 |
| T-21 | Aprovadas D-013 (RAIS 2023: versão Legado, 2022 e 2023 como quebra de série) e D-014 (DPMFi desde dez/2010; 2002 a 2010 só com Selic e NTN-B) | 2026-11-22 |
| T-20 | Checagem do salto da RAIS 2023: totais 2021 a 2023 conferidos com o MTE (2021 e 2022 batem; 2023 tem +611 mil por ser uma republicação de mai/2026; a versão Legado bate), quebra por UF e natureza jurídica, layout novo documentado. `outputs/tables/rais_2023_checagem.md` (`src/check_rais_2023.py`). Nenhum dado alterado. Proposta D-013 | 2026-11-15 |
| T-04 (DPMFi) | Série do custo médio das emissões da DPMFi (S-008) baixada do anexo do RMD dez/2025 (`data/raw/tesouro_rmd_anexo_dez2025_2026-11-15.zip`), extraída por `src/dpmfi.py` e preenchida em `taxas_mensais.csv` (dez/2010 a dez/2025, metodologia nova marcada desde jan/2021). Buraco 2002 a nov/2010: proposta D-014 | 2026-11-15 |
| T-00 | Criar repositório e estrutura | 2026-11-06 |
| — | Aprovadas D-001a, D-002, D-003, D-007, D-008, D-009 | 2026-11-06 |
| — | Aprovada D-004 (opção C) | 2026-11-07 |
| — | Aprovadas D-001 e D-010 (gráficos: Seaborn + HoloViz) | 2026-11-07 |
| T-01 | Mapear fontes de dados (Perplexity via API + verificação do Claude na fonte). `source_register.csv` com 13 fontes, 9 verificadas. **Aguarda conferência do Leonardo** | 2026-11-12 |
| T-02 | Convenções de custo fiscal: Seção 1 do `methodology_review.md` com 4 métodos e fontes (Perplexity via API). **Aguarda conferência do Leonardo** | 2026-11-12 |
| T-18 | RAIS 2002 a 2023 baixada do FTP do MTE e agregada por UF, CNAE e natureza: `data/processed/rais_uf_cnae_ano.csv` (65.860 linhas) + `outputs/tables/rais_cobertura.md` | 2026-11-13 |
| T-19 | Tabela mensal de juros `data/processed/taxas_mensais.csv` (Selic, TJLP, TLP, IPCA, NTN-B 5 anos; DPMFi vazia) | 2026-11-12 |
| T-04 | Dados brutos baixados e perfilados (BNDES, BCB, IBGE, NTN-B, TLP) em `outputs/tables/data_profile.md`. RAIS virou T-18; custo médio da DPMFi segue em Bloqueios | 2026-11-12 |
| T-17 | Aprovadas D-011 (exposição por desembolso; IE não atribuível; Mercado de Capitais fora do principal) e D-012 (RAIS via FTP do MTE) | 2026-11-12 |
| — | Revisão do Perplexity sobre o handoff de 07/11 (6 problemas: 3 A, 3 M) e resposta do Claude (conciliação, D-011, D-012) | 2026-11-12 |

## Bloqueios
- D-001a: a série da DPMFi só começa em dez/2010; pela D-014 (aprovada), contratos de 2002 a 2010 ficam só nos cenários Selic e NTN-B. O site do Tesouro Transparente está fora desde 12/11 ("Falha na integração THOT/3PRO" e 503); a edição set/2026 do anexo não foi baixada, usamos a de dez/2025 (cópia arquivada do arquivo oficial). Quando o site voltar, trocar pela edição mais recente.
- Monday: o conector não está autorizado para o Claude; as linhas de 15/11 e de 22/11 precisam ser registradas à mão (texto em `STATUS.md`).
- `data/processed/` está no .gitignore: a tabela de juros e a RAIS agregada (4 MB) não vão para o GitHub. Leonardo decide se passam a ser versionadas.
