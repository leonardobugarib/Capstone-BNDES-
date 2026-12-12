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
| **Hipóteses alternativas** (T-25 e T-26: H4 setor, H5 produtividade, H6 focalização, H7 porte, H8 crise = associação; estudo de evento do PSI, D-017; p de Holm sobre 17 testes) | [`tables/t25_hipoteses.md`](tables/t25_hipoteses.md), [`tables/t25_coeficientes.csv`](tables/t25_coeficientes.csv), [`figures/t25_coeficientes.png`](figures/t25_coeficientes.png), [`figures/t25_evento_psi.png`](figures/t25_evento_psi.png) | `src/hypotheses.py`, `src/hypotheses_fase2.py`, `src/t25_figures.py` |
| **Desembolso por era** (D-019: Brasil e regiões com as eras da linha do tempo ao fundo; descritivo) | [`figures/t25_desembolso_eras.png`](figures/t25_desembolso_eras.png) | `src/t25_figures.py` (eras: `src/timeline.py`) |
| **Custo fiscal** (T-12: subsídio implícito por contrato, 3 cenários, por ano, indexador e UF; cobertura; robustez com teto, sem spread e setor público; descritivo) | [`tables/t12_custo_fiscal.md`](tables/t12_custo_fiscal.md), [`tables/t12_custo_fiscal.csv`](tables/t12_custo_fiscal.csv), [`figures/t12_subsidio_ano.png`](figures/t12_subsidio_ano.png) | `src/fiscal_cost.py`, `src/t12_figures.py` |
| **Robustez do modelo principal** (T-11: município como unidade, setor público, Mercado de Capitais, sem SP/RJ/DF, até 2021; tabela única com "muda?"; associação) | [`tables/t11_robustez.md`](tables/t11_robustez.md), [`tables/t11_robustez.csv`](tables/t11_robustez.csv) | `src/robustness.py` (RAIS por município: `src/rais_municipio.py`) |
| **Site, relatório e slides** (T-14/T-15, rascunho; Quarto) | [`../site/`](../site/): `index.qmd`, `relatorio.qmd`, `apresentacao.qmd`, `reprodutibilidade.qmd` | `src/site_numeros.py` + `quarto render site` |
| Memorando de viabilidade (T-07) | `feasibility_memo.md` | ainda não escrito |

Para regenerar tudo, a partir da raiz do repositório:
```
python -m src.download
python -m src.profile_data
python -m src.reconcile
python -m src.dpmfi           # série da DPMFi a partir do anexo do RMD em data/raw/
python -m src.rates
python -m src.download_rais   # demora 1 a 2 horas; baixa 1,6 GB
python -m src.check_rais_2023 # demora ~25 min; relê os brutos de 2021-2023
python -m src.merge_bases     # T-05; a 1ª vez lê o CSV mensal do BNDES (~3 min)
python -m src.build_panel     # T-08; a 1ª vez lê as bases de operações (~5 min)
python -m src.descriptive_figures  # T-09
python -m src.analysis        # T-10; ~3 min
python -m src.timeline        # T-24: eras da linha do tempo
python -m src.hypotheses      # T-25 e T-26; ~3 min (bootstrap)
python -m src.t25_figures
python -m src.fiscal_cost --refazer  # T-12; ~1 min
python -m src.t12_figures
python -m src.rais_municipio # T-11 (a); ~25 min; relê os brutos da RAIS
python -m src.robustness      # T-11; ~20 min (bootstrap por município)
```
