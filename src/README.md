# src
Scripts do pipeline, rodados nesta ordem:
1. `download.py` – baixa os dados brutos (`python -m src.download`)
   - `profile_data.py` – raio-X dos dados brutos → `outputs/tables/data_profile.md` (`python -m src.profile_data`)
   - `reconcile.py` – conciliação do BNDES (D-004) -> `outputs/tables/conciliacao_bndes.md` (`python -m src.reconcile`)
2. `clean.py` – limpa cada fonte
3. `build_panel.py` – junta tudo no painel analítico
4. `analysis.py` – modelos
5. `fiscal_cost.py` – cálculos de custo fiscal
