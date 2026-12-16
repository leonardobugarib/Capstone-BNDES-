"""T-26: fase 2 das hipóteses alternativas (D-016), com o desenho da D-025. Tudo é ASSOCIAÇÃO.

- **H7 porte.** O crédito para micro, pequenas e médias empresas (MPME) se associa ao emprego de
  um jeito diferente do crédito para grandes? Desembolso de crédito elegível da base mensal (a
  mesma da H1) separado por porte, cada parte em % do PIB da UF, defasagens 0 a 4, efeitos fixos
  de UF e de ano. MPME + grandes = o tratamento da H1, então a H7 mostra se a falta de associação esconde partes opostas.
- **H8 crise.** No ano de queda do PIB anual (2009, 2015, 2016, 2020; D-022), o crédito dos 5
  anos anteriores está associado a uma queda menor do emprego? Modelo da D-005 mais a interação
  de cada defasagem com o ano de crise; o teste é a soma das 5 interações.

As funções devolvem linhas no mesmo formato da T-25 (`src/hypotheses.py`), que junta tudo no
relatório e na família de Holm (17 testes, D-025).

Caches: `data/processed/bndes_desembolso_uf_ano_porte.csv` (base mensal) e
`data/processed/bndes_operacoes_uf_ano_porte.csv` (base de operações, sem setor público).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src.analysis import soma, twfe
from src.build_panel import LAGS
from src.merge_bases import norm, uf_nome_para_sigla
from src.profile_data import ROOT, UFS, latest, to_number
from src.reconcile import ELEGIVEL, PRODUTO_CATEGORIA
from src.timeline import QUEDA_PIB_IBGE

PROC = ROOT / "data" / "processed"
F_PORTE_MES = PROC / "bndes_desembolso_uf_ano_porte.csv"
F_PORTE_OPS = PROC / "bndes_operacoes_uf_ano_porte.csv"
GRUPO_PORTE = {"MICRO": "mpme", "PEQUENA": "mpme", "MÉDIA": "mpme", "MEDIA": "mpme", "GRANDE": "grande"}
ANOS = range(2002, 2024)


# ----------------------------------------------------------------------------- dados
def porte_mensal(refazer: bool = False) -> pd.DataFrame:
    """Crédito elegível da base mensal por ano × UF × grupo de porte (R$ nominais). Mesmo filtro da T-05."""
    if F_PORTE_MES.exists() and not refazer:
        return pd.read_csv(F_PORTE_MES)
    mapa_uf = uf_nome_para_sigla()
    partes = []
    for ch in pd.read_csv(latest("bndes_desembolsos_mensais", "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=1_000_000,
                          keep_default_na=False, usecols=["ano", "produto", "porte_de_empresa", "uf", "desembolsos_reais"]):
        ano = ch["ano"].astype(int)
        m = ch["produto"].str.strip().map(PRODUTO_CATEGORIA).eq(ELEGIVEL) & ano.isin(ANOS)
        ch, ano = ch[m], ano[m]
        porte = ch["porte_de_empresa"].str.strip().str.upper()
        partes.append(pd.DataFrame({
            "ano": ano, "uf": ch["uf"].map(norm).map(mapa_uf).fillna("SEM UF"),
            "porte": porte.map(GRUPO_PORTE).fillna("sem porte: " + porte),
            "valor": to_number(ch["desembolsos_reais"]).fillna(0)}).groupby(["ano", "uf", "porte"])["valor"].sum())
    out = pd.concat(partes).groupby(level=[0, 1, 2]).sum().reset_index()
    out.to_csv(F_PORTE_MES, index=False, encoding="utf-8")
    return out


def porte_operacoes(refazer: bool = False) -> pd.DataFrame:
    """Robustez da H7: valor desembolsado por ano do contrato × UF × porte, reembolsável, sem setor público, sem `IE`."""
    if F_PORTE_OPS.exists() and not refazer:
        return pd.read_csv(F_PORTE_OPS)
    partes = []
    for prefix in ("bndes_operacoes_nao_automaticas", "bndes_operacoes_indiretas_automaticas"):
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000, keep_default_na=False,
                              usecols=["uf", "data_da_contratacao", "valor_desembolsado_reais", "modalidade_de_apoio",
                                       "porte_do_cliente", "natureza_do_cliente"]):
            ano = pd.to_numeric(ch["data_da_contratacao"].str[:4], errors="coerce")
            uf = ch["uf"].str.strip().str.upper()
            m = (ano.isin(ANOS) & ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL") & uf.isin(UFS)
                 & ~ch["natureza_do_cliente"].str.upper().str.contains("PÚBLICA|PUBLICA", na=False))
            porte = ch.loc[m, "porte_do_cliente"].str.strip().str.upper()
            partes.append(pd.DataFrame({
                "ano": ano[m].astype(int), "uf": uf[m], "porte": porte.map(GRUPO_PORTE).fillna("sem porte: " + porte),
                "valor": to_number(ch.loc[m, "valor_desembolsado_reais"]).fillna(0)}).groupby(["ano", "uf", "porte"])["valor"].sum())
    out = pd.concat(partes).groupby(level=[0, 1, 2]).sum().reset_index()
    out.to_csv(F_PORTE_OPS, index=False, encoding="utf-8")
    return out


def com_porte(p: pd.DataFrame, porte: pd.DataFrame, pref: str) -> tuple[pd.DataFrame, dict]:
    """Junta o desembolso por porte ao painel, em % do PIB da UF, com defasagens 0 a 4 (`{pref}_{grupo}_l{k}`)."""
    w = porte[porte["porte"].isin(["mpme", "grande"])].pivot_table(index=["uf", "ano"], columns="porte", values="valor",
                                                                    aggfunc="sum", fill_value=0).reset_index()
    antes = len(p)
    q = p.merge(w, on=["uf", "ano"], how="left", validate="one_to_one")
    assert len(q) == antes
    q[["mpme", "grande"]] = q[["mpme", "grande"]].fillna(0)
    q = q.sort_values(["uf", "ano"])
    for g in ("mpme", "grande"):
        x = 100 * q[g] / q["pib_nominal"]
        for k in LAGS:
            q[f"{pref}_{g}_l{k}"] = x.groupby(q["uf"]).shift(k)
    sem = porte[~porte["porte"].isin(["mpme", "grande"])]["valor"].sum()
    info = {"total": float(porte["valor"].sum()), "sem_porte": float(sem),
            "mpme_pct": float(100 * w["mpme"].sum() / (w["mpme"].sum() + w["grande"].sum())),
            "sem_uf": float(porte.loc[~porte["uf"].isin(UFS), "valor"].sum())}
    return q.drop(columns=["mpme", "grande"]), info


# ----------------------------------------------------------------------------- H7
def h7_porte(p: pd.DataFrame, reps: int, boot_p) -> tuple[pd.DataFrame, dict]:
    """Dois tratamentos no mesmo modelo: soma das defasagens de MPME e de grandes."""
    mes = porte_mensal()
    q, info = com_porte(p, mes, "pm")
    # conferência: MPME + grandes (+ sem porte) = desembolso do painel
    tot_porte = mes[mes["uf"].isin(UFS)].groupby(["uf", "ano"])["valor"].sum()
    tot_painel = p.set_index(["uf", "ano"])["desembolso_nominal"]
    info["dif_max_painel"] = float((tot_porte.reindex(tot_painel.index).fillna(0) - tot_painel).abs().max())
    ops = porte_operacoes()
    q, info_ops = com_porte(q, ops, "po")
    info["ops"] = info_ops
    linhas = []
    specs = [  # (id, y, prefixo, ano_fim, rótulo, principal)
        ("H7", "dlog_emprego", "pm", 2023, "Emprego formal, 2006–2023 (base mensal)", True),
        ("H7-pib", "dlog_pib_real", "pm", 2023, "PIB real (IPCA), 2006–2023", False),
        ("H7-vol", "dlog_pib_volume", "pm", 2023, "PIB em volume, 2006–2023", False),
        ("H7-2021", "dlog_emprego", "pm", 2021, "Emprego formal, até 2021 (sem a quebra da RAIS)", False),
        ("H7-ops", "dlog_emprego", "po", 2023, "Emprego formal, base de operações sem setor público", False),
    ]
    for sid, y, pref, fim, rot, princ in specs:
        xm, xg = [f"{pref}_mpme_l{k}" for k in LAGS], [f"{pref}_grande_l{k}" for k in LAGS]
        xs = xm + xg
        d = q[q["ano"].between(2006, fim)]
        res = twfe(d, y, xs)
        g = d["uf"].nunique()
        for parte, nomes, R in [("mpme", xm, np.r_[np.ones(5), np.zeros(5)]), ("grande", xg, np.r_[np.zeros(5), np.ones(5)]),
                                ("dif", None, np.r_[np.ones(5), -np.ones(5)])]:
            if parte == "dif":
                b = float(res.params[xm].sum() - res.params[xg].sum())
                V = res.cov.loc[xs, xs].to_numpy()
                se = float(np.sqrt(R @ V @ R))
                s = {"b": b, "se": se, "p": 2 * stats.t.sf(abs(b / se), df=g - 1)}
            else:
                s = soma(res, nomes, g)
            pb = boot_p(d, y, xs, ["uf", "ano"], R, reps)
            nome = {"mpme": "MPME", "grande": "grandes", "dif": "diferença MPME − grandes"}[parte]
            linhas.append({"id": f"{sid}-{parte}", "hipotese": "H7", "especificacao": rot, "resultado": y, "variavel": nome,
                           "unidade": "1 p.p. do PIB desembolsado, soma de 5 anos", "n": int(res.nobs),
                           "b": s["b"], "se": s["se"], "p": s["p"], "p_boot": pb, "principal": princ and parte != "dif"})
    return pd.DataFrame(linhas), info


# ----------------------------------------------------------------------------- H8
def h8_crise(p: pd.DataFrame, reps: int, boot_p) -> pd.DataFrame:
    """Desembolso (defasagens 0 a 4) + interação de cada defasagem com o ano de queda do PIB anual."""
    q = p.copy()
    q["crise"] = q["ano"].isin(QUEDA_PIB_IBGE).astype(float)
    xb = [f"desemb_pib_l{k}" for k in LAGS]
    xi = [f"int_l{k}" for k in LAGS]
    for k in LAGS:
        q[f"int_l{k}"] = q[f"desemb_pib_l{k}"] * q["crise"]
    linhas = []
    specs = [  # (id, y, filtro, rótulo, principal)
        ("H8", "dlog_emprego", lambda d: d, "Emprego formal, 2006–2023", True),
        ("H8-pib", "dlog_pib_real", lambda d: d, "PIB real (IPCA), 2006–2023", False),
        ("H8-vol", "dlog_pib_volume", lambda d: d, "PIB em volume, 2006–2023", False),
        ("H8-sem2020", "dlog_emprego", lambda d: d[d["ano"] != 2020], "Emprego formal, sem 2020 (pandemia)", False),
        ("H8-2021", "dlog_emprego", lambda d: d[d["ano"] <= 2021], "Emprego formal, até 2021", False),
    ]
    for sid, y, filtro, rot, princ in specs:
        d = filtro(q[q["ano"].between(2006, 2023)])
        xs = xb + xi
        res = twfe(d, y, xs)
        g = d["uf"].nunique()
        for parte, nomes, R in [("int", xi, np.r_[np.zeros(5), np.ones(5)]), ("base", xb, np.r_[np.ones(5), np.zeros(5)])]:
            s = soma(res, nomes, g)
            pb = boot_p(d, y, xs, ["uf", "ano"], R, reps)
            nome = "a mais no ano de crise (interação)" if parte == "int" else "anos normais"
            linhas.append({"id": sid if parte == "int" else f"{sid}-base", "hipotese": "H8", "especificacao": rot, "resultado": y,
                           "variavel": nome, "unidade": "1 p.p. do PIB desembolsado, soma de 5 anos", "n": int(res.nobs),
                           "b": s["b"], "se": s["se"], "p": s["p"], "p_boot": pb, "principal": princ and parte == "int",
                           "anos_crise": int(d.loc[d["crise"] == 1, "ano"].nunique())})
    return pd.DataFrame(linhas)
