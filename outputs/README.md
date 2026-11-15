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
| Gráficos | `figures/` | ainda nenhum |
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
```
