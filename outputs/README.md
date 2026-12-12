# Resultados — onde encontrar cada coisa

Tudo aqui é gerado por código em `src/`. Nada é digitado à mão. Todo texto em português.

| O que você procura | Arquivo | Gerado por |
|---|---|---|
| **Raio-X dos dados brutos** (o que cada base tem, o que falta, teste do gate de 11/11) | [`tables/data_profile.md`](tables/data_profile.md) | `src/profile_data.py` |
| **Conciliação do BNDES** (o que entra e o que fica fora da D-004, ano a ano; resposta à revisão de 12/11) | [`tables/conciliacao_bndes.md`](tables/conciliacao_bndes.md) | `src/reconcile.py` |
| **Cobertura da RAIS** (empregos formais por ano; colunas usadas; armadilhas) | [`tables/rais_cobertura.md`](tables/rais_cobertura.md) | `src/download_rais.py` |
| **Checagem do salto da RAIS em 2023** (totais × oficial do MTE, por UF e natureza jurídica, layout novo, versão Legado) | [`tables/rais_2023_checagem.md`](tables/rais_2023_checagem.md) | `src/check_rais_2023.py` |
| Tabulações dos arquivos brutos da RAIS 2021–2023 usadas na checagem (por UF, natureza, tipo, RAIS negativa) | [`tables/perfil/rais_2023/`](tables/perfil/rais_2023/) | `src/check_rais_2023.py` |
| Lista do que foi baixado, com data, tamanho e "impressão digital" (SHA-256) | [`tables/download_manifest.csv`](tables/download_manifest.csv) | `src/download.py` |
| Tabelas intermediárias do raio-X (gate por ano, D-004, custo financeiro, desembolsos por ano) | [`tables/perfil/`](tables/perfil/) | `src/profile_data.py` |
| **Cruzamento BNDES × RAIS × IBGE** (T-05: linhas antes/depois, chaves sem par, conversão CNAE 1.0 → 2.0, fontes da população) | [`tables/t05_merges.md`](tables/t05_merges.md) | `src/merge_bases.py` |
| **Dicionário do painel UF × ano** (T-08: cada coluna, unidade, fonte, vazios, premissas, dependência de TJLP por UF) | [`tables/dicionario_painel.md`](tables/dicionario_painel.md) | `src/build_panel.py` |
| **Modelos** (T-10: painel com efeitos fixos = associação; estudo de evento TJLP→TLP; diagnósticos) | [`tables/t10_modelos.md`](tables/t10_modelos.md), [`tables/t10_coeficientes.csv`](tables/t10_coeficientes.csv), [`figures/t10_estudo_evento.png`](figures/t10_estudo_evento.png) | `src/analysis.py` |
| **Gráficos descritivos** (T-09: desembolso por habitante por UF; emprego por UF; desembolso × crescimento do emprego) | [`figures/t09_*.png`](figures/) | `src/descriptive_figures.py` |
| **Hipóteses alternativas** (T-25 e T-26: H4 setor, H5 produtividade, H6 focalização, H7 porte, H8 crise = associação; estudo de evento do PSI, D-017; H5 salário pelo CEMPRE, T-29; p de Holm sobre 18 testes) | [`tables/t25_hipoteses.md`](tables/t25_hipoteses.md), [`tables/t25_coeficientes.csv`](tables/t25_coeficientes.csv), [`figures/t25_coeficientes.png`](figures/t25_coeficientes.png), [`figures/t25_evento_psi.png`](figures/t25_evento_psi.png) | `src/hypotheses.py`, `src/hypotheses_fase2.py`, `src/t25_figures.py` |
| **Desembolso por era** (D-019: Brasil e regiões com as eras da linha do tempo ao fundo; descritivo) | [`figures/t25_desembolso_eras.png`](figures/t25_desembolso_eras.png) | `src/t25_figures.py` (eras: `src/timeline.py`) |
| **Custo fiscal** (T-12/T-12b: subsídio implícito por contrato, 3 cenários, com TJ462 e indexador + juros somados; o que mudou desde 03/12; calibração ao lado do Boletim do Tesouro; por ano, indexador e UF; robustez; descritivo) | [`tables/t12_custo_fiscal.md`](tables/t12_custo_fiscal.md), [`tables/t12_custo_fiscal.csv`](tables/t12_custo_fiscal.csv), [`figures/t12_subsidio_ano.png`](figures/t12_subsidio_ano.png) | `src/fiscal_cost.py`, `src/t12_figures.py` |
| **Robustez do modelo principal** (T-11: município como unidade, setor público, Mercado de Capitais, sem SP/RJ/DF, até 2021; tabela única com "muda?"; associação) | [`tables/t11_robustez.md`](tables/t11_robustez.md), [`tables/t11_robustez.csv`](tables/t11_robustez.csv) | `src/robustness.py` (RAIS por município: `src/rais_municipio.py`) |
| **Mapa por UF** (T-31: crédito e subsídio por habitante, 2011–2023, e tabela por região; descritivo) | [`figures/t31_mapa_uf.png`](figures/t31_mapa_uf.png), [`tables/t31_regioes.csv`](tables/t31_regioes.csv) | `src/mapa_uf.py` |
| **Desempenho preditivo** (T-32: o BNDES melhora a previsão do crescimento por UF? 4 modelos, treino 2006–2016, teste 2017–2023, bootstrap por UF, SHAP; preditivo) | [`tables/t32_desempenho.md`](tables/t32_desempenho.md), [`figures/t32_erro_modelos.png`](figures/t32_erro_modelos.png), [`figures/t32_shap.png`](figures/t32_shap.png) | `src/t32_predicao.py` |
| **Painel interativo** (T-33: mapa, ranking, simulador de custo e "e se o crédito seguisse a população?"; um arquivo, sem servidor nem internet) | [`../site/painel.html`](../site/painel.html), [`tables/t33_painel_dados.csv`](tables/t33_painel_dados.csv) | `src/t33_painel.py` |
| **Figuras de slide** (D-028: 16:9, uma mensagem cada) | [`../site/figuras/slide_*.png`](../site/figuras/) | `src/slides_figuras.py` |
| **Números finais da apresentação** (cada número com rótulo e arquivo de origem) | [`apresentacao/numeros_finais.md`](apresentacao/numeros_finais.md) | `src/numeros_finais.py` |
| **Site, relatório e slides** (T-14/T-15, rascunho; Quarto) | [`../site/`](../site/): `index.qmd`, `relatorio.qmd`, `apresentacao.qmd`, `reprodutibilidade.qmd` | `src/site_numeros.py` + `quarto render site` |
| Memorando de viabilidade (T-07) | `feasibility_memo.md` | ainda não escrito |

Para regenerar tudo, a partir da raiz do repositório: rode o notebook [`../notebooks/00_reproduzir_tudo.ipynb`](../notebooks/00_reproduzir_tudo.ipynb) (Colab) ou os comandos de [`../src/README.md`](../src/README.md), na mesma ordem.
