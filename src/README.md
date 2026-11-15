# src
Scripts do pipeline, rodados nesta ordem:
1. `download.py` – baixa os dados brutos (`python -m src.download`)
   - `profile_data.py` – raio-X dos dados brutos → `outputs/tables/data_profile.md` (`python -m src.profile_data`)
   - `reconcile.py` – conciliação do BNDES (D-004) -> `outputs/tables/conciliacao_bndes.md` (`python -m src.reconcile`)
   - `download_rais.py` – RAIS do FTP do MTE, agregada por UF x CNAE x natureza -> `data/processed/rais_uf_cnae_ano.csv`
   - `dpmfi.py` – custo médio de emissão da DPMFi (anexo do RMD) -> `data/processed/dpmfi_custo_medio.csv`
   - `rates.py` – tabela mensal de juros (usa `dpmfi.py`) -> `data/processed/taxas_mensais.csv`
   - `check_rais_2023.py` – checagem do salto da RAIS 2023 contra o oficial do MTE -> `outputs/tables/rais_2023_checagem.md` (não altera dados)
2. `clean.py` – limpa cada fonte
3. `build_panel.py` – junta tudo no painel analítico
4. `analysis.py` – modelos
5. `fiscal_cost.py` – cálculos de custo fiscal
