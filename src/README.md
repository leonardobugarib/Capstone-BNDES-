# src
Scripts do pipeline, rodados nesta ordem (cada passo só usa o que os anteriores produziram). O notebook `notebooks/00_reproduzir_tudo.ipynb` roda exatamente esta lista.

1. **Dados brutos e tabelas de apoio**
   - `download.py` – baixa os dados brutos (`python -m src.download`)
   - `profile_data.py` – raio-X dos dados brutos → `outputs/tables/data_profile.md` (`python -m src.profile_data`)
   - `reconcile.py` – conciliação do BNDES (D-004) -> `outputs/tables/conciliacao_bndes.md` (`python -m src.reconcile`)
   - `download_rais.py` – RAIS do FTP do MTE, agregada por UF x CNAE x natureza -> `data/processed/rais_uf_cnae_ano.csv` (2023 = arquivo Legado, D-013; `--refazer` reagrega; ~45 min para 2002-2023)
   - `dpmfi.py` – custo médio de emissão da DPMFi (anexo do RMD) -> `data/processed/dpmfi_custo_medio.csv`
   - `rates.py` – tabela mensal de juros (usa `dpmfi.py`; inclui o IPCA esperado do Focus, D-023) -> `data/processed/taxas_mensais.csv`
   - `check_rais_2023.py` – checagem do salto da RAIS 2023 contra o oficial do MTE -> `outputs/tables/rais_2023_checagem.md` (não altera dados)
2. `merge_bases.py` – T-05: cruza BNDES x RAIS x IBGE por UF e ano, converte a CNAE 1.0 -> 2.0 -> `outputs/tables/t05_merges.md` (`python -m src.merge_bases`)
3. `build_panel.py` – T-08: painel UF x ano -> `data/processed/painel_uf_ano.csv` + `outputs/tables/dicionario_painel.md` (`python -m src.build_panel`)
   - `descriptive_figures.py` – T-09: 3 gráficos descritivos em Seaborn -> `outputs/figures/t09_*.png` (`python -m src.descriptive_figures`)
4. **Modelos (ASSOCIAÇÃO)**
   - `analysis.py` – T-10: painel com efeitos fixos e defasagens 0 a 4 + estudo de evento TJLP→TLP (D-005) -> `outputs/tables/t10_modelos.md`, `t10_coeficientes.csv`, `outputs/figures/t10_estudo_evento.png` (`python -m src.analysis`; ~3 min com 9.999 repetições do bootstrap)
   - `timeline.py` – T-24/D-019: eras do BNDES 2002-2023 (transcritas da pesquisa do Perplexity) -> `data/processed/linha_do_tempo.csv` (`python -m src.timeline`)
   - `hypotheses.py` – T-25/T-29: H4 setor, H5 produtividade e salário (CEMPRE, D-027), H6 focalização (D-016) e estudo de evento do PSI (D-017), com Holm -> `outputs/tables/t25_hipoteses.md`, `t25_coeficientes.csv` (`python -m src.hypotheses`; ~3 min com 9.999 repetições, inclui H7 e H8; roda depois de `analysis.py`, pois lê `t10_coeficientes.csv`)
   - `hypotheses_fase2.py` – T-26: H7 porte (base mensal por porte; robustez com a base de operações sem setor público) e H8 crise (D-025); chamado por `hypotheses.py`, que junta tudo na família de Holm (18 testes, com a H5 salário)
   - `t25_figures.py` – gráficos em Seaborn com as eras ao fundo -> `outputs/figures/t25_*.png` (`python -m src.t25_figures`)
   - `rais_municipio.py` – T-11 (a): RAIS por município × ano (vínculos em 31/12, público/privado), dos mesmos brutos da T-18 -> `data/processed/rais_mun_ano.csv` (`python -m src.rais_municipio`; ~25 min)
   - `robustness.py` – T-11: robustez da H1 e da H2 (município, D-002; setor público, D-004; com Mercado de Capitais, D-011; sem SP/RJ/DF; até 2021) -> `outputs/tables/t11_robustez.md`, `t11_robustez.csv` (`python -m src.robustness`; ~20 min; `--so-relatorio` só reescreve o texto). Usa o PIB dos Municípios (`download.py`, fonte `ibge_pib_municipios`)
   - `t39_direto_indireto.py` – T-39 (ASSOCIAÇÃO, exploratório): crédito direto × indireto automático por município, os dois na mesma regressão (efeitos fixos de município e de UF × ano, defasagens 0–4, EP por município, bootstrap por UF), heterogeneidade por porte do município e região, Holm entre 32 testes; regra de leitura registrada antes de rodar no topo do `.md` -> `outputs/tables/t39_direto_indireto.md`, `t39_direto_indireto.csv`, `t39_depara_produto.csv`, `outputs/apresentacao/t39_resumo.json`, `site/figuras/slide_direto_indireto.png` (`python -m src.t39_direto_indireto --refazer`; ~2 min; usa `robustness.painel_municipio` e a população de 2006 do `download.py`)
5. **Custo fiscal (DESCRITIVO)**
   - `fiscal_cost.py` – T-12/T-12b: subsídio implícito de cada contrato nos 3 cenários (D-001, D-001a, D-014, D-023, D-027: TJ462 = TJLP + 1%, indexador + juros somados, calibração contra o Boletim do Tesouro) -> `data/processed/t12_subsidio_agregado.csv`, `t12b_tj462_juros.csv`, `t12b_boletim_oficial.csv`, `outputs/tables/t12_custo_fiscal.md`, `t12_custo_fiscal.csv` (`python -m src.fiscal_cost --refazer`; ~2 min; precisa de `rates.py` com o Focus e de `timeline.py` para a figura)
   - `t12_figures.py` – gráfico do subsídio por ano, com as eras ao fundo e o implícito oficial do Tesouro (calibração, D-027) -> `outputs/figures/t12_subsidio_ano.png` (`python -m src.t12_figures`)
   - `mapa_uf.py` – T-31: mapas de crédito e subsídio por habitante por UF e tabela por região (malha do IBGE) -> `outputs/figures/t31_mapa_uf.png`, `outputs/tables/t31_*.csv` (`python -m src.mapa_uf`)
6. **Previsão (PREDITIVO)**
   - `t32_predicao.py` – T-32: desempenho preditivo fora do tempo (treino 2006–2016, teste 2017–2023), 4 modelos, bootstrap por UF e SHAP -> `outputs/tables/t32_desempenho.md`, `t32_desempenho.csv`, `outputs/figures/t32_*.png` (`python -m src.t32_predicao`; ~1 min)
7. **Painel, site e apresentação** (por último: leem as saídas de tudo acima)
   - `t33_painel.py` – T-33: painel interativo em um arquivo só (Bokeh + CustomJS, sem servidor nem internet) -> `outputs/tables/t33_painel_dados.csv`, `site/painel.html` (`python -m src.t33_painel`)
   - `prescritivo.py` – T-35 (D-029, PRESCRITIVO): programação linear (scipy/HiGHS) que realoca o crédito de 2011–2023 ao menor subsídio com piso por habitante e por região -> `outputs/tables/t35_prescritivo.md`, `t35_*.csv`, `site/figuras/slide_prescritivo.png` (`python -m src.prescritivo`; lê `t33_painel_dados.csv`)
   - `t36_fronteira.py` – T-36 (DESCRITIVO): fronteira de eficiência por UF, subsídio por R$ 1 mil (T-12b) × crescimento do emprego e do PIB, quadrantes pela mediana -> `outputs/tables/t36_fronteira.md`, `t36_fronteira.csv`, `site/figuras/slide_fronteira.png` (`python -m src.t36_fronteira`)
   - `t37_anticiclico.py` – T-37 (DESCRITIVO): função de reação, desembolso da UF contra PIB e emprego em t−1 e t−2 (efeitos fixos de UF e ano, bootstrap por UF) e série nacional com as recessões -> `outputs/tables/t37_anticiclico.md`, `t37_*.csv`, `site/figuras/slide_anticiclico.png` (`python -m src.t37_anticiclico`; ~1 min)
   - `t38_subsidio_porte.py` – T-38 (DESCRITIVO): subsídio por porte (MPME × grande) e forma de apoio (direta, indireta automática, indireta não automática), cenário DPMFi, 2011–2017 e 2018–2023, com o que a literatura acha de cada grupo -> `outputs/tables/t38_subsidio_porte.md`, `t38_subsidio_porte.csv`, `site/figuras/slide_subsidio_porte.png` (`python -m src.t38_subsidio_porte --refazer`; ~40 s; usa o cálculo de `fiscal_cost.py`)
   - `t40_retorno.py` – T-40 (PRESCRITIVO sob incerteza, sobre coeficientes de ASSOCIAÇÃO da T-39): retorno por R$ 1 de subsídio de cada tipo de crédito e divisão do crédito de 2011–2017 entre tipo e região por três programas lineares (média; SAA com 500 cenários; CVaR 10%), avaliados em 10.000 cenários novos, com VSS e gap da SAA; regra de leitura registrada antes de rodar no topo do `.md` -> `outputs/tables/t40_retorno.md`, `t40_*.csv`, `outputs/apresentacao/t40_resumo.json`, `site/figuras/slide_retorno.png` (`python -m src.t40_retorno [--refazer]`; ~30 s; `--refazer` reestima as covariâncias com o painel municipal da T-39; lê `t38_subsidio_porte.csv`)
   - `slide_contexto.py` – linha do tempo 2002–2026 em três faixas (economia; política e programas; o BNDES), com as sete eras de `timeline.py` e 2024–2026 marcado como fora dos dados (DESCRITIVO). Datas, valores e fontes vêm de `research/contexto_2002_2023.csv` e `research/contexto_2024_2026.csv` -> `site/figuras/slide_contexto.png` (`python -m src.slide_contexto`)
   - `slides_figuras.py` – D-028: figuras de slide 16:9, uma mensagem cada, títulos escritos a partir dos números -> `site/figuras/slide_*.png` (`python -m src.slides_figuras`)
   - `site_numeros.py` – T-14/T-15: lê `outputs/tables/` e escreve os números do site (`site/_variables.yml`), as tabelas curtas (`site/_gerado/`) e copia as figuras (`site/figuras/`). Depois: `quarto render site`
   - `site_percurso.py` – tabelas da página "Como chegamos aqui" (fontes e decisões, lidas de `research/source_register.csv` e `DECISIONS.md`) -> `site/_gerado/tabela_fontes.md`, `tabela_decisoes.md` (`python -m src.site_percurso`)
   - `numeros_finais.py` – todos os números de slide, com rótulo e arquivo de origem -> `outputs/apresentacao/numeros_finais.md` (`python -m src.numeros_finais`)

**Identidade visual e apresentação fora do site**
- `estilo.py` – paleta, fonte (Public Sans, `site/tema/fontes/`), tamanho das figuras e registro dos títulos de cada figura em `outputs/apresentacao/figuras_textos.json` (o título vai para o HTML, não para a imagem). Importado pelos scripts de figura; não roda sozinho
- `apresentacao_offline.py` – o deck num arquivo HTML só, com figuras e fontes embutidas, mais o painel ao lado -> `outputs/apresentacao/apresentacao.html`, `painel.html` (`python -m src.apresentacao_offline`; precisa do Quarto, roda depois de `site_numeros.py`)

**Ferramentas fora do pipeline** (pesquisa; não geram resultados):
- `perplexity_mcp.py` – cliente do servidor MCP da Perplexity (`.mcp.json`), para chamadas reprodutíveis de pesquisa (`python -m src.perplexity_mcp list`)
- `perplexity_md.py` – grava o JSON bruto da Perplexity em Markdown, sem editar a resposta (pergunta no fim) -> `research/respostas_perplexity/` (perguntas em `research/perguntas_perplexity/`)

**Testes:** `python -m pytest tests` (o teste do painel abre o Edge sem internet; no Colab ele é pulado).
