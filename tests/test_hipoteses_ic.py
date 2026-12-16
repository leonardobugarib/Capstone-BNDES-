"""R-01 (T-13): intervalo de 95% dos testes da família de Holm."""

import numpy as np
from scipy import stats


def test_ic95_usa_t_com_26_graus():
    from src.hypotheses import ic95
    lo, hi = ic95(0.01, 0.005)
    t = stats.t.ppf(0.975, 26)
    assert np.isclose(lo, 0.01 - t * 0.005) and np.isclose(hi, 0.01 + t * 0.005)
    assert np.isnan(ic95(np.nan, 0.1)[0])


def test_familia_tem_ic_e_leitura_sem_nulo():
    import pandas as pd
    import pytest
    from src.hypotheses import OUT_CSV, OUT_MD
    if not OUT_CSV.exists():
        pytest.skip("T-25 não rodada")
    f = pd.read_csv(OUT_CSV)
    f = f[f["tipo"] == "familia_holm"]
    tem_b = f["b"].notna() & f["se"].notna()
    assert (f.loc[tem_b, "ic_lo"] <= f.loc[tem_b, "b"]).all() and (f.loc[tem_b, "ic_hi"] >= f.loc[tem_b, "b"]).all()
    md = OUT_MD.read_text(encoding="utf-8")
    assert "| nulo |" not in md and "IC 95%" in md and "proxy do PSI" in md
