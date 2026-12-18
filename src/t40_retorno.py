"""T-40: onde cada real de subsídio rende mais? PRESCRITIVO sob incerteza, baseado em ASSOCIAÇÃO (T-39), não causal.

Por que existe: a T-39 estimou quanto o PIB e o emprego andam junto com cada tipo de crédito (direto × indireto
automático) em cada região. A T-38 mostrou quanto subsídio cada tipo custa por R$ 1 emprestado. Juntando os dois,
dá para perguntar: com o mesmo crédito e sem aumentar o subsídio, como dividir o crédito entre tipo e região para
render mais PIB e emprego associados? O problema é que os efeitos são incertos. Por isso o programa é resolvido
três vezes: com a média (determinístico), com a média de 500 cenários (SAA) e com a média dos 10% piores cenários
(CVaR). Analogia: escolher uma carteira de investimentos olhando só o retorno médio, ou olhando também o que
acontece nos piores anos.

Desenho e regra de leitura registrados **antes** de rodar no topo de `outputs/tables/t40_retorno.md` (commit da33403).
Este script mantém aquele bloco sem mudar nada e acrescenta os resultados embaixo.

Uso: python -m src.t40_retorno [--refazer]   (--refazer reestima as covariâncias da T-39; sem ele, usa o cache)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import linprog

from src.build_panel import LAGS
from src.hypotheses import SEED, partial_out
from src.profile_data import ROOT, _br
from src.t39_direto_indireto import DIRETO, INDIRETO, NOME_TIPO, REGIAO, TIPOS, painel

TAB = ROOT / "outputs" / "tables"
OUT_MD = TAB / "t40_retorno.md"
F_COEF = TAB / "t40_coeficientes_vcov.csv"
F_CEL = TAB / "t40_celulas.csv"
F_AVAL = TAB / "t40_avaliacao.csv"
F_RESUMO = ROOT / "outputs" / "apresentacao" / "t40_resumo.json"
F_T39 = TAB / "t39_direto_indireto.csv"
F_T38 = TAB / "t38_subsidio_porte.csv"
MARCA = "## Resultados (gerado depois de rodar)"

ANOS_EST = (2006, 2023)       # mesma janela da T-39
ANOS_CRED = (2011, 2017)      # crédito a redistribuir
YS = {"pib": "dlog_pib_real", "emp": "dlog_emprego"}
REGIOES = list(REGIAO.values())
CELULAS = [(r, t) for r in REGIOES for t in TIPOS]
S, S_NOVA, LOTES, ALFA = 500, 10_000, 20, 0.10
BANDA = (0.5, 1.5)
NOME_SOL = {"atual": "Divisão atual", "det": "(a) Determinística (média)", "saa": "(b) SAA, valor esperado",
            "cvar": "(c) SAA, CVaR 10%"}


# ----------------------------------------------------------------------------- 1. coeficientes e covariâncias (T-39 de novo)
def _vcov(X: np.ndarray, u: np.ndarray, XtXi: np.ndarray, gid: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Covariância agrupada (mesma correção de `robustness._cluster_se`) das combinações R·b."""
    G, (N, K) = gid.max() + 1, X.shape
    Sg = np.zeros((G, K))
    np.add.at(Sg, gid, X * u[:, None])
    V = G / (G - 1) * (N - 1) / (N - K) * XtXi @ (Sg.T @ Sg) @ XtXi
    return R @ V @ R.T


def coeficientes(refazer: bool = False) -> pd.DataFrame:
    """Soma das defasagens de cada tipo e a covariância 2 × 2 (por município e por UF), amostra completa e 5 regiões.

    É a mesma regressão da T-39 (efeitos fixos de município e UF × ano, 2006–2023), rodada de novo só para guardar
    a covariância entre o direto e o indireto. Confere que os coeficientes batem com `t39_direto_indireto.csv`.
    """
    if F_COEF.exists() and not refazer:
        return pd.read_csv(F_COEF)
    q, _ = painel(False)
    q = q[q["ano"].between(*ANOS_EST)]
    xs = [f"{t}_l{k}" for t in TIPOS for k in LAGS]
    R = np.zeros((2, len(xs)))
    R[0, :len(LAGS)] = 1
    R[1, len(LAGS):] = 1
    linhas = []
    for grupo, d in [("Todos os municípios", q)] + [(r, q[q["regiao"] == r]) for r in REGIOES]:
        for ky, y in YS.items():
            print(f"{grupo} · {y}", flush=True)
            dd = d.dropna(subset=[y] + xs).reset_index(drop=True)
            z = partial_out(dd, [y] + xs, ["mun7", "uf_ano"])
            Y, X = z[y].to_numpy(), z[xs].to_numpy()
            XtXi = np.linalg.inv(X.T @ X)
            b = XtXi @ X.T @ Y
            u = Y - X @ b
            vm = _vcov(X, u, XtXi, pd.factorize(dd["mun7"])[0], R)
            vu = _vcov(X, u, XtXi, pd.factorize(dd["uf_cod"])[0], R)
            rb = R @ b
            linhas.append({"grupo": grupo, "y": ky, "n": len(dd), "ufs": int(dd["uf_cod"].nunique()),
                           "b_direto": rb[0], "b_indireto": rb[1],
                           "vm_dd": vm[0, 0], "vm_di": vm[0, 1], "vm_ii": vm[1, 1],
                           "vu_dd": vu[0, 0], "vu_di": vu[0, 1], "vu_ii": vu[1, 1]})
    c = pd.DataFrame(linhas)
    confere_t39(c)
    c.to_csv(F_COEF, index=False, encoding="utf-8")
    return c


def confere_t39(c: pd.DataFrame) -> float:
    """Os coeficientes e os EP por município têm de ser os mesmos da T-39."""
    t = pd.read_csv(F_T39)
    t = t[t["dimensao"].isin(["completa", "regiao"])]
    mapa_y = {v: k for k, v in YS.items()}
    dif = 0.0
    for _, r in t.iterrows():
        a = c[(c["grupo"] == r["grupo"]) & (c["y"] == mapa_y[r["y"]])].iloc[0]
        dif = max(dif, abs(a[f"b_{r['tipo']}"] - r["b"]))
        dif = max(dif, abs(np.sqrt(a["vm_dd" if r["tipo"] == DIRETO else "vm_ii"]) - r["se_mun"]))
    if dif > 1e-9:
        raise ValueError(f"coeficientes da T-40 diferentes dos da T-39 (máx. {dif})")
    return dif


def media_cov(c: pd.DataFrame, y: str, erro: str = "vm") -> tuple[np.ndarray, np.ndarray]:
    """Vetor de 10 coeficientes (região × tipo, na ordem de CELULAS) e covariância em blocos 2 × 2."""
    mu, V = np.zeros(len(CELULAS)), np.zeros((len(CELULAS), len(CELULAS)))
    for i, r in enumerate(REGIOES):
        a = c[(c["grupo"] == r) & (c["y"] == y)].iloc[0]
        mu[2 * i:2 * i + 2] = a["b_direto"], a["b_indireto"]
        V[2 * i:2 * i + 2, 2 * i:2 * i + 2] = [[a[f"{erro}_dd"], a[f"{erro}_di"]], [a[f"{erro}_di"], a[f"{erro}_ii"]]]
    return mu, V


# ----------------------------------------------------------------------------- 2. crédito observado, κ e subsídio
def taxas_subsidio() -> dict:
    """Subsídio por R$ 1 emprestado, 2011–2017, cenário DPMFi (T-38): forma direta e indireta automática."""
    t = pd.read_csv(F_T38)
    t = t[(t["periodo"] == "2011-2017") & (t["nivel"] == "forma")].set_index("forma")
    return {DIRETO: float(t.loc["direta", "subsidio_bi"] / t.loc["direta", "credito_bi"]),
            INDIRETO: float(t.loc["indireta automática", "subsidio_bi"] / t.loc["indireta automática", "credito_bi"]),
            "indireta_nao_automatica": float(t.loc["indireta não automática", "subsidio_bi"] / t.loc["indireta não automática", "credito_bi"])}


def celulas(refazer: bool = False) -> pd.DataFrame:
    """Crédito 2011–2017 por região × tipo (R$ de 2024) e κ = empregos por R$ de PIB, ponderado pelo crédito."""
    if F_CEL.exists() and not refazer:
        return pd.read_csv(F_CEL)
    q, _ = painel(False)
    q = q[q["ano"].between(*ANOS_CRED)].copy()
    q["fator"] = q["pib_real"] / q["pib_nominal"]          # IPCA: R$ do ano → R$ de 2024 (o mesmo do PIB real)
    q["emp_por_pib"] = q["emprego_formal"] / q["pib_nominal"]
    linhas = []
    for grupo, d in [("Todos os municípios", q)] + [(r, q[q["regiao"] == r]) for r in REGIOES]:
        for t in TIPOS:
            ok = d["emp_por_pib"].notna() & d["fator"].notna()
            nom, real = d.loc[ok, t], d.loc[ok, t] * d.loc[ok, "fator"]
            kappa_nom = float((nom * d.loc[ok, "emp_por_pib"]).sum() / nom.sum())
            linhas.append({"grupo": grupo, "tipo": t, "credito_nominal": float(d[t].sum()),
                           "credito_real": float((d[t] * d["fator"]).sum()),
                           "credito_sem_emprego_pct": 100 * float(d.loc[~ok, t].sum() / d[t].sum()),
                           "kappa": kappa_nom * float(nom.sum() / real.sum())})   # empregos por R$ de 2024 de crédito × β × 100
    c = pd.DataFrame(linhas)
    c.to_csv(F_CEL, index=False, encoding="utf-8")
    return c


# ----------------------------------------------------------------------------- 3. retorno por R$ 1 de subsídio (item 1) e equilíbrio (item 6)
def retorno(c: pd.DataFrame, cel: pd.DataFrame, s: dict) -> pd.DataFrame:
    """PIB por R$ 1 de subsídio e empregos por R$ 1 milhão de subsídio, por tipo, amostra completa, com faixa de 95%."""
    linhas = []
    for t in TIPOS:
        k = float(cel[(cel["grupo"] == "Todos os municípios") & (cel["tipo"] == t)]["kappa"].iloc[0])
        for ky, fator in (("pib", 100 / s[t]), ("emp", 100 * k * 1e6 / s[t])):
            a = c[(c["grupo"] == "Todos os municípios") & (c["y"] == ky)].iloc[0]
            b = a[f"b_{t}"]
            for erro in ("vm", "vu"):
                se = np.sqrt(a[f"{erro}_{'dd' if t == DIRETO else 'ii'}"])
                linhas.append({"tipo": t, "y": ky, "erro": "municipio" if erro == "vm" else "uf", "b": b, "se": se,
                               "subsidio_por_real": s[t], "kappa": k, "valor": fator * b,
                               "lo": fator * (b - 1.96 * se), "hi": fator * (b + 1.96 * se)})
    return pd.DataFrame(linhas)


def custo_por_emprego(r: pd.Series) -> dict:
    """Custo por emprego = R$ 1 milhão ÷ empregos por R$ 1 milhão. Se a faixa cruzar zero, o teto é 'sem limite'."""
    ponto = 1e6 / r["valor"] if r["valor"] > 0 else np.inf
    menor = 1e6 / r["hi"] if r["hi"] > 0 else np.inf
    maior = 1e6 / r["lo"] if r["lo"] > 0 else np.inf
    return {"ponto": ponto, "de": menor, "ate": maior}


def equilibrio(c: pd.DataFrame, cel: pd.DataFrame, s: dict) -> dict:
    """Efeito do direto que renderia, por R$ de subsídio, o mesmo que o indireto; onde cai na faixa do direto."""
    out = {}
    k = {t: float(cel[(cel["grupo"] == "Todos os municípios") & (cel["tipo"] == t)]["kappa"].iloc[0]) for t in TIPOS}
    for ky in YS:
        a = c[(c["grupo"] == "Todos os municípios") & (c["y"] == ky)].iloc[0]
        alvo = a["b_indireto"] * s[DIRETO] / s[INDIRETO] * (k[INDIRETO] / k[DIRETO] if ky == "emp" else 1)
        se = np.sqrt(a["vm_dd"])
        z = (alvo - a["b_direto"]) / se
        out[ky] = {"b_direto": float(a["b_direto"]), "b_indireto": float(a["b_indireto"]), "alvo": float(alvo),
                   "lo": float(a["b_direto"] - 1.96 * se), "hi": float(a["b_direto"] + 1.96 * se),
                   "percentil": float(100 * stats.norm.cdf(z)), "p_direto_maior": float(stats.norm.sf(z)),
                   "dentro": bool(a["b_direto"] - 1.96 * se <= alvo <= a["b_direto"] + 1.96 * se)}
    return out


# ----------------------------------------------------------------------------- 4. programas lineares (item 3 e 4)
def restricoes(xo: np.ndarray, s_vec: np.ndarray, ind: np.ndarray, extra: int = 0) -> dict:
    """Restrições comuns: crédito total igual, subsídio ≤ observado, indireto ≥ observado, banda de 50% a 150%."""
    n = len(xo)
    A_eq = np.zeros((1, n + extra))
    A_eq[0, :n] = 1
    A_ub = np.zeros((2, n + extra))
    A_ub[0, :n] = s_vec
    A_ub[1, :n] = -ind
    b_ub = np.array([s_vec @ xo, -(ind @ xo)])
    return {"A_eq": A_eq, "b_eq": [xo.sum()], "A_ub": A_ub, "b_ub": b_ub,
            "bounds": [(BANDA[0] * v, BANDA[1] * v) for v in xo]}


def resolve_media(g: np.ndarray, xo: np.ndarray, s_vec: np.ndarray, ind: np.ndarray) -> tuple[np.ndarray, float]:
    """max g·(x − xᵒ). Serve para (a), com g = 100·β médio (×κ), e para (b), com g = média dos cenários."""
    r = restricoes(xo, s_vec, ind)
    res = linprog(-g, A_ub=r["A_ub"], b_ub=r["b_ub"], A_eq=r["A_eq"], b_eq=r["b_eq"], bounds=r["bounds"], method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    return res.x, float(g @ (res.x - xo))


def resolve_cvar(Gc: np.ndarray, xo: np.ndarray, s_vec: np.ndarray, ind: np.ndarray, alfa: float = ALFA) -> tuple[np.ndarray, float]:
    """(c) Rockafellar–Uryasev: max η − Σuₛ/(αS), com uₛ ≥ η − gₛ·(x − xᵒ), uₛ ≥ 0. Gc: (S, n) ganho por R$ em cada cenário."""
    Sn, n = Gc.shape
    r = restricoes(xo, s_vec, ind, extra=1 + Sn)
    cobj = np.zeros(n + 1 + Sn)
    cobj[n] = -1.0
    cobj[n + 1:] = 1.0 / (alfa * Sn)
    A = np.zeros((Sn, n + 1 + Sn))
    A[:, :n] = -Gc
    A[:, n] = 1.0
    A[:, n + 1:] = -np.eye(Sn)
    A_ub = np.vstack([r["A_ub"], A])
    b_ub = np.concatenate([r["b_ub"], -(Gc @ xo)])
    bounds = r["bounds"] + [(None, None)] + [(0, None)] * Sn
    res = linprog(cobj, A_ub=A_ub, b_ub=b_ub, A_eq=r["A_eq"], b_eq=r["b_eq"], bounds=bounds, method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    return res.x[:n], float(-res.fun)


def cvar(g: np.ndarray, alfa: float = ALFA) -> float:
    """Média dos α piores valores (cauda de baixo)."""
    k = int(np.ceil(alfa * len(g)))
    return float(np.sort(g)[:k].mean())


def sorteia(mu: np.ndarray, V: np.ndarray, n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).multivariate_normal(mu, V, size=n, method="eigh")


# ----------------------------------------------------------------------------- 5. tudo junto
def problema(c: pd.DataFrame, cel: pd.DataFrame, s: dict) -> dict:
    """Vetores do programa: crédito observado (R$ bi de 2024), subsídio por R$, κ (empregos por R$ bi × 100 × β)."""
    cc = cel[cel["grupo"] != "Todos os municípios"].set_index(["grupo", "tipo"]).loc[CELULAS]
    return {"xo": cc["credito_real"].to_numpy() / 1e9, "s": np.array([s[t] for _, t in CELULAS]),
            "ind": np.array([1.0 if t == INDIRETO else 0.0 for _, t in CELULAS]),
            "escala": {"pib": 100 * np.ones(len(CELULAS)), "emp": 100 * cc["kappa"].to_numpy() * 1e9}}


def roda(c: pd.DataFrame, cel: pd.DataFrame, s: dict, erro: str = "vm", gap: bool = True) -> dict:
    """Resolve (a), (b), (c) para o PIB e para o emprego e avalia tudo em 10.000 cenários novos."""
    p = problema(c, cel, s)
    xo, sv, ind = p["xo"], p["s"], p["ind"]
    mus, Vs = {}, {}
    for ky in YS:
        mus[ky], Vs[ky] = media_cov(c, ky, erro)
    # cenários: os de otimização (500) e os de avaliação (10.000), por desfecho; PIB e emprego independentes
    off = {"pib": 0, "emp": 1000}
    otim = {ky: sorteia(mus[ky], Vs[ky], S, SEED + off[ky]) * p["escala"][ky] for ky in YS}
    nova = {ky: sorteia(mus[ky], Vs[ky], S_NOVA, SEED + 100 + off[ky]) * p["escala"][ky] for ky in YS}
    sol, otimo = {}, {}
    for ky in YS:
        sol[(ky, "atual")] = xo.copy()
        sol[(ky, "det")], otimo[(ky, "det")] = resolve_media(mus[ky] * p["escala"][ky], xo, sv, ind)
        sol[(ky, "saa")], otimo[(ky, "saa")] = resolve_media(otim[ky].mean(axis=0), xo, sv, ind)
        sol[(ky, "cvar")], otimo[(ky, "cvar")] = resolve_cvar(otim[ky], xo, sv, ind)
    aval = []
    for (obj, nome), x in sol.items():
        linha = {"erro": erro, "objetivo": obj, "solucao": nome, "otimo_amostra": otimo.get((obj, nome), 0.0),
                 "subsidio_bi": float(sv @ x), "subsidio_atual_bi": float(sv @ xo),
                 "direto_bi": float(x @ (1 - ind)), "indireto_bi": float(x @ ind)}
        for ky in YS:
            g = nova[ky] @ (x - xo)
            linha.update({f"{ky}_media": float(g.mean()), f"{ky}_p_ganho": float((g > 0).mean()), f"{ky}_cvar": cvar(g),
                          f"{ky}_p05": float(np.quantile(g, 0.05)), f"{ky}_p95": float(np.quantile(g, 0.95))})
        linha.update({f"x_{r}_{t}": float(v) for (r, t), v in zip(CELULAS, x)})
        aval.append(linha)
    a = pd.DataFrame(aval)
    out = {"aval": a, "xo": xo, "s": sv}
    out["vss"] = {ky: float(a[(a.objetivo == ky) & (a.solucao == "cvar")][f"{ky}_cvar"].iloc[0]
                            - a[(a.objetivo == ky) & (a.solucao == "det")][f"{ky}_cvar"].iloc[0]) for ky in YS}
    out["folga_subsidio"] = {ky: float(sv @ xo - sv @ sol[(ky, "cvar")]) for ky in YS}
    if gap:
        out["gap"] = gap_saa(mus, Vs, p, a)
    return out


def gap_saa(mus: dict, Vs: dict, p: dict, a: pd.DataFrame) -> dict:
    """(b) e (c) em 20 lotes independentes de 500 cenários: média dos ótimos de lote × valor da solução principal na amostra nova."""
    out = {}
    for ky in YS:
        ot = {"saa": [], "cvar": []}
        for L in range(1, LOTES + 1):
            Gl = sorteia(mus[ky], Vs[ky], S, SEED + L + (0 if ky == "pib" else 1000)) * p["escala"][ky]
            ot["saa"].append(resolve_media(Gl.mean(axis=0), p["xo"], p["s"], p["ind"])[1])
            ot["cvar"].append(resolve_cvar(Gl, p["xo"], p["s"], p["ind"])[1])
        for nome, col in (("saa", f"{ky}_media"), ("cvar", f"{ky}_cvar")):
            fora = float(a[(a.objetivo == ky) & (a.solucao == nome)][col].iloc[0])
            m, dp = float(np.mean(ot[nome])), float(np.std(ot[nome], ddof=1))
            out[f"{ky}_{nome}"] = {"media_lotes": m, "dp_lotes": dp, "fora_amostra": fora, "gap": m - fora,
                                   "gap_pct": 100 * (m - fora) / abs(m) if m else np.nan}
    return out


# ----------------------------------------------------------------------------- 6. leitura (regra registrada antes de rodar)
def passa_regra(a: pd.DataFrame, ky: str) -> bool:
    """Regra: a divisão CVaR ganha da atual em ≥ 90% dos cenários novos e o CVaR 10% do ganho não é negativo."""
    r = a[(a.objetivo == ky) & (a.solucao == "cvar")].iloc[0]
    return bool(r[f"{ky}_p_ganho"] >= 0.90 and r[f"{ky}_cvar"] >= 0)


def preregistro() -> str:
    return OUT_MD.read_text(encoding="utf-8").split(MARCA)[0].rstrip("\n")


def _rs(x: float, casas: int = 2) -> str:
    return ("−" if x < 0 else "") + "R$ " + _br(abs(x), casas)


def _bi(x: float, casas: int = 1) -> str:
    return ("+" if x > 0 else "−" if x < 0 else "") + "R$ " + _br(abs(x), casas) + " bi"


def _mil(x: float) -> str:
    return ("+" if x > 0 else "−" if x < 0 else "") + _br(abs(x) / 1000, 1) + " mil"


def _pc(x: float) -> str:
    if 0.995 <= x < 1:
        return "mais de 99%"
    if 0 < x < 0.005:
        return "menos de 1%"
    return _br(100 * x, 0) + "%"


def _n(x: float, casas: int = 1, sinal: bool = False) -> str:
    """Número brasileiro com o sinal de menos tipográfico (e + opcional)."""
    s = _br(abs(x), casas)
    if round(abs(x), casas) == 0:
        return s
    return ("−" if x < 0 else "+" if sinal else "") + s


def _ef(b: float) -> str:
    """Efeito acumulado em %, três casas."""
    return _n(100 * b, 3, sinal=True) + "%"


def _reais(x: float) -> str:
    """R$ em mil ou milhões, para o custo por emprego."""
    if np.isinf(x):
        return "sem limite"
    return f"R$ {_br(x / 1e6, 1)} milhões" if x >= 1e6 else f"R$ {_br(x / 1e3, 0)} mil"


def _custo(d: dict) -> str:
    return f"de {_reais(d['de'])} a {_reais(d['ate'])}"


def mudancas(a: pd.DataFrame, ky: str, sol: str = "cvar") -> list[tuple[str, str, float, float]]:
    """(região, tipo, atual, solução) das células que mudam mais de R$ 0,05 bi, maiores primeiro."""
    at = a[(a.objetivo == ky) & (a.solucao == "atual")].iloc[0]
    so = a[(a.objetivo == ky) & (a.solucao == sol)].iloc[0]
    m = [(r, t, at[f"x_{r}_{t}"], so[f"x_{r}_{t}"]) for r, t in CELULAS if abs(so[f"x_{r}_{t}"] - at[f"x_{r}_{t}"]) > 0.05]
    return sorted(m, key=lambda z: -abs(z[3] - z[2]))


def titulo(ret: pd.DataFrame, res: dict) -> str:
    """A mensagem da figura, escrita a partir dos números."""
    r = ret[(ret.y == "pib") & (ret.erro == "municipio")].set_index("tipo")
    a = res["aval"]
    c = a[(a.objetivo == "pib") & (a.solucao == "cvar")].iloc[0]
    ind, dirt = r.loc[INDIRETO, "valor"], r.loc[DIRETO, "valor"]
    frase = (f"R$ 1 de subsídio no indireto anda junto com {_rs(ind)} de PIB, contra {_rs(dirt)} no direto"
             if ind > dirt else
             f"R$ 1 de subsídio no direto anda junto com {_rs(dirt)} de PIB, contra {_rs(ind)} no indireto")
    if passa_regra(a, "pib"):
        return frase + f"; a divisão que protege os piores cenários ganha da atual em {_pc(c['pib_p_ganho'])} deles"
    return frase + f", mas a divisão que protege os piores cenários só ganha da atual em {_pc(c['pib_p_ganho'])} deles"


def por_regiao(a: pd.DataFrame, ky: str, sol: str) -> dict:
    """Crédito por região (soma dos dois tipos), R$ bi de 2024."""
    r = a[(a.objetivo == ky) & (a.solucao == sol)].iloc[0]
    return {rg: float(sum(r[f"x_{rg}_{t}"] for t in TIPOS)) for rg in REGIOES}


def relatorio(c: pd.DataFrame, cel: pd.DataFrame, s: dict, ret: pd.DataFrame, eq: dict, res: dict, rob: dict) -> str:
    a = res["aval"]
    hoje = dt.date.today().isoformat()
    L = [preregistro(), "", MARCA, "",
         f"> Gerado por `src/t40_retorno.py` em {hoje}. **PRESCRITIVO sob incerteza, baseado em ASSOCIAÇÃO** (T-39), não causal. "
         f"{S} cenários para otimizar, {_br(S_NOVA, 0)} novos para avaliar (normal multivariada, erro agrupado por município); "
         "programas lineares no scipy (HiGHS).", ""]
    # em uma frase
    ok = {ky: passa_regra(a, ky) for ky in YS}
    L += ["### Em uma frase", "", f"**{titulo(ret, res)}.**"]
    L += [f"Pela regra registrada antes de rodar: no **PIB**, a divisão CVaR **{'vira' if ok['pib'] else 'não vira'}** recomendação; "
          f"no **emprego**, **{'vira' if ok['emp'] else 'não vira'}**.", ""]
    # 0. conferências
    L += ["### 0. Conferências", "",
          f"- Coeficientes e EP por município iguais aos da T-39 (diferença máxima {confere_t39(c):.1e}).",
          f"- Subsídio por R$ 1 emprestado (T-38, DPMFi, 2011–2017): direto (forma direta) {_br(s[DIRETO], 4)}; indireto automático "
          f"{_br(s[INDIRETO], 4)}. O FINEM repassado por banco, que a D-032 põe no direto, tem {_br(s['indireta_nao_automatica'], 4)}: "
          "usar a taxa da forma direta para todo o direto superestima um pouco o subsídio do direto.",
          f"- Crédito com município, 2011–2017 (R$ de 2024): direto R$ {_br(cel[(cel.grupo == 'Todos os municípios') & (cel.tipo == DIRETO)]['credito_real'].iloc[0] / 1e9, 1)} bi, "
          f"indireto R$ {_br(cel[(cel.grupo == 'Todos os municípios') & (cel.tipo == INDIRETO)]['credito_real'].iloc[0] / 1e9, 1)} bi. "
          f"Soma das regiões = total: diferença {abs(cel[cel.grupo != 'Todos os municípios']['credito_real'].sum() - cel[cel.grupo == 'Todos os municípios']['credito_real'].sum()):.0f} R$.",
          f"- Restrição do subsídio: folga de R$ {_br(res['folga_subsidio']['pib'], 1)} bi (PIB) e R$ {_br(res['folga_subsidio']['emp'], 1)} bi (emprego) na solução CVaR; "
          "como previsto, ela vem implícita nas outras (o direto não pode crescer no total).", ""]
    # 1. retorno
    L += ["### 1. Retorno por R$ 1 de subsídio (amostra completa)", "",
          "| Tipo | Subsídio por R$ 1 emprestado | PIB por R$ 1 de subsídio | Faixa 95% (EP município) | Faixa 95% (EP UF) | Empregos por R$ 1 milhão de subsídio | Faixa 95% (EP município) | Custo por emprego (faixa) |",
          "|---|---|---|---|---|---|---|---|"]
    for t in TIPOS:
        pm = ret[(ret.tipo == t) & (ret.y == "pib") & (ret.erro == "municipio")].iloc[0]
        pu = ret[(ret.tipo == t) & (ret.y == "pib") & (ret.erro == "uf")].iloc[0]
        em = ret[(ret.tipo == t) & (ret.y == "emp") & (ret.erro == "municipio")].iloc[0]
        L.append(f"| {NOME_TIPO[t]} | {_rs(s[t], 3)} | {_rs(pm['valor'])} | {_rs(pm['lo'])} a {_rs(pm['hi'])} | {_rs(pu['lo'])} a {_rs(pu['hi'])} | "
                 f"{_n(em['valor'])} | {_n(em['lo'])} a {_n(em['hi'])} | {_custo(custo_por_emprego(em))} |")
    L += ["", "PIB associado = aumento do PIB anual depois de 5 anos. Empregos = vínculos formais a mais no estoque. Custo por emprego "
          "= R$ de subsídio por emprego associado; quando a faixa dos empregos cruza zero, o custo não tem teto (\"sem limite\").", ""]
    # 6. equilíbrio
    L += ["### 2. Ponto de equilíbrio do direto", ""]
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        e = eq[ky]
        L.append(f"- **{nome}:** para render por R$ de subsídio o mesmo que o indireto ({_ef(e['b_indireto'])} por desembolso de 1% do PIB), "
                 f"o efeito do direto teria de ser {_ef(e['alvo'])}. O estimado é {_ef(e['b_direto'])} (faixa de 95% "
                 f"{_ef(e['lo'])} a {_ef(e['hi'])}). O ponto de equilíbrio fica **{'dentro' if e['dentro'] else 'fora'}** da faixa: "
                 f"a chance de o direto render tanto quanto o indireto, pela distribuição estimada, é de {_pc(e['p_direto_maior'])}.")
    L += [""]
    # coeficientes regionais
    L += ["### 3. Coeficientes por região (insumo dos cenários)", "",
          "| Região | UFs | PIB: direto | PIB: indireto | correlação | Emprego: direto | Emprego: indireto | correlação |", "|---|---|---|---|---|---|---|---|"]
    for r in REGIOES:
        cel_r = []
        for ky in ("pib", "emp"):
            x = c[(c.grupo == r) & (c.y == ky)].iloc[0]
            cor = x["vm_di"] / np.sqrt(x["vm_dd"] * x["vm_ii"])
            cel_r += [f"{_ef(x['b_direto'])} (EP {_br(100 * np.sqrt(x['vm_dd']), 3)}; UF {_br(100 * np.sqrt(x['vu_dd']), 3)})",
                      f"{_ef(x['b_indireto'])} (EP {_br(100 * np.sqrt(x['vm_ii']), 3)}; UF {_br(100 * np.sqrt(x['vu_ii']), 3)})",
                      _n(cor, 2)]
        L.append(f"| {r} | {int(c[(c.grupo == r)].ufs.iloc[0])} | " + " | ".join(cel_r) + " |")
    L += ["", "Efeito acumulado por desembolso de 1% do PIB do município. EP = erro agrupado por município; UF = agrupado por estado "
          "(robustez). Correlação entre o direto e o indireto da mesma região (erro por município).", ""]
    # crédito e solução
    for ky, nome in (("pib", "PIB"), ("emp", "emprego")):
        L += [f"### {4 if ky == 'pib' else 5}. Divisão do crédito, objetivo = {nome} (R$ bi de 2024, 2011–2017)", "",
              "| Região | Tipo | Atual | (a) Determinística | (b) SAA | (c) CVaR 10% | Empregos por R$ 1 mi de crédito (κ×100×β médio) |",
              "|---|---|---|---|---|---|---|"]
        for r, t in CELULAS:
            v = [a[(a.objetivo == ky) & (a.solucao == sol)].iloc[0][f"x_{r}_{t}"] for sol in ("atual", "det", "saa", "cvar")]
            k = cel[(cel.grupo == r) & (cel.tipo == t)]["kappa"].iloc[0]
            bb = c[(c.grupo == r) & (c.y == "emp")].iloc[0][f"b_{t}"]
            L.append(f"| {r} | {NOME_TIPO[t]} | " + " | ".join(_br(z, 1) for z in v) + f" | {_n(100 * k * bb * 1e6, 2)} |")
        at, cv = por_regiao(a, ky, "atual"), por_regiao(a, ky, "cvar")
        L += ["", "Por região, na solução CVaR (soma dos dois tipos): " + "; ".join(
            f"{rg} {_br(at[rg], 1)} → {_br(cv[rg], 1)} bi ({_n(100 * (cv[rg] / at[rg] - 1), 0, sinal=True)}%)" for rg in REGIOES) + ".", ""]
    # avaliação
    L += ["### 6. Avaliação fora da amostra (10.000 cenários novos, erro por município)", "",
          "| Objetivo | Solução | Ganho esperado de PIB | P(ganho de PIB > 0) | CVaR 10% do PIB | Ganho esperado de empregos | P(ganho de emprego > 0) | CVaR 10% do emprego |",
          "|---|---|---|---|---|---|---|---|"]
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        for sol in ("atual", "det", "saa", "cvar"):
            r = a[(a.objetivo == ky) & (a.solucao == sol)].iloc[0]
            L.append(f"| {nome} | {NOME_SOL[sol]} | {_bi(r['pib_media'], 2)} | {_pc(r['pib_p_ganho'])} | {_bi(r['pib_cvar'], 2)} | "
                     f"{_mil(r['emp_media'])} | {_pc(r['emp_p_ganho'])} | {_mil(r['emp_cvar'])} |")
    L += ["", "Ganho = frente à divisão atual (que vale zero em todo cenário). PIB em R$ bi de 2024 por ano, depois de 5 anos; empregos "
          "formais no estoque. As linhas do emprego avaliadas no PIB (e vice-versa) só descrevem: cada solução foi otimizada para o seu objetivo. "
          "(a) e (b) dão a mesma divisão por construção: com objetivo linear, a média dos 500 cenários é quase a média dos coeficientes, "
          "e o programa linear escolhe o mesmo vértice.", "",
          f"**VSS** (CVaR de (c) − CVaR de (a), na amostra nova): PIB {_bi(res['vss']['pib'], 2)}; emprego {_mil(res['vss']['emp'])}.", ""]
    if "gap" in res:
        L += ["### 7. Gap da SAA (20 lotes de 500 cenários)", "", "| Objetivo | Critério | Média dos ótimos de lote (DP) | Valor da solução principal na amostra nova | Gap |", "|---|---|---|---|---|"]
        for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
            f = (lambda v: _bi(v, 2)) if ky == "pib" else _mil
            for sol, crit in (("saa", "valor esperado"), ("cvar", "CVaR 10%")):
                g = res["gap"][f"{ky}_{sol}"]
                L.append(f"| {nome} | {crit} | {f(g['media_lotes'])} ({f(g['dp_lotes']).lstrip('+')}) | {f(g['fora_amostra'])} | {f(g['gap'])} |")
        L += ["", "A média dos ótimos de lote é otimista (o programa escolhe olhando os mesmos cenários em que é medido); o valor na amostra nova "
              "é honesto. Gap pequeno = 500 cenários bastam.", ""]
    # robustez
    ar = rob["aval"]
    L += ["### 8. Robustez: cenários com o erro agrupado por UF (só descreve)", "",
          "| Objetivo | Solução | Ganho esperado | P(ganho > 0) | CVaR 10% |", "|---|---|---|---|---|"]
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        f = (lambda v: _bi(v, 2)) if ky == "pib" else _mil
        for sol in ("det", "saa", "cvar"):
            r = ar[(ar.objetivo == ky) & (ar.solucao == sol)].iloc[0]
            L.append(f"| {nome} | {NOME_SOL[sol]} | {f(r[f'{ky}_media'])} | {_pc(r[f'{ky}_p_ganho'])} | {f(r[f'{ky}_cvar'])} |")
    L += ["", f"VSS com erro por UF: PIB {_bi(rob['vss']['pib'], 2)}; emprego {_mil(rob['vss']['emp'])}.", ""]
    # leitura
    L += ["### 9. Leitura pela regra registrada", ""]
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        r = a[(a.objetivo == ky) & (a.solucao == "cvar")].iloc[0]
        L.append(f"- **{nome}:** a divisão CVaR ganha da atual em {_pc(r[f'{ky}_p_ganho'])} dos cenários novos (régua: 90%) e o CVaR 10% "
                 f"do ganho é {(_bi(r[f'{ky}_cvar'], 2) if ky == 'pib' else _mil(r[f'{ky}_cvar']))} (régua: não negativo). "
                 f"**{'Passa: vira recomendação' if ok[ky] else 'Não passa: não vira recomendação'}.**")
        m = mudancas(a, ky)
        if m:
            L.append("  Células que mais mudam: " + "; ".join(f"{rg} · {NOME_TIPO[t].lower()} {_br(x0, 1)} → {_br(x1, 1)} bi" for rg, t, x0, x1 in m[:6]) + ".")
    L += ["", "**Cuidado ao ler o \"mais de 99%\".** A probabilidade é calculada supondo que os coeficientes estimados (associação) "
          "descrevem o efeito do crédito, com a incerteza do erro-padrão. Ela não inclui a dúvida maior: se a associação é causa. "
          "Também não inclui o fato de os coeficientes regionais não passarem na correção de Holm da T-39 (só 1 dos 32 testes passa). "
          "Por isso a recomendação vale como direção e é rotulada como prescritivo sobre associação, e não como ganho garantido.",
          "", "### 10. Limites", "",
          "- **Associação, não causa.** Os coeficientes são da T-39 (associação). O modelo diz como dividir *se* eles fossem o efeito do crédito.",
          "- **45% do crédito direto não tem município** e fica fora da T-39 e daqui; o efeito do direto pode estar subestimado.",
          "- **Taxas de subsídio fixas** (média de 2011–2017 por forma); a mistura de contratos mudaria com a realocação.",
          "- **Regiões com poucas UFs** (Sul 3; Sudeste e Centro-Oeste 4) têm coeficientes muito incertos, sobretudo com o erro por UF; é isso que o CVaR penaliza.",
          "- **Período 2011–2017**, já passado: é um \"e se\", não uma previsão.",
          "- PIB e emprego sorteados de forma independente; regiões independentes entre si; normal multivariada.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------- 7. figura e números do site
def figura(ret: pd.DataFrame, res: dict):
    """16:9. Esquerda: PIB por R$ 1 de subsídio, direto × indireto, com faixa. Direita: variação do crédito por região na divisão CVaR."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.estilo import COR, aplica, br, registra_texto, salva
    from src.slides_figuras import OUT
    aplica()
    cor = {DIRETO: COR["destaque"], INDIRETO: COR["acento"]}
    fig = plt.figure(figsize=(10.5, 4.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.05], left=0.11, right=0.98, top=0.9, bottom=0.3, wspace=0.42)
    ax = fig.add_subplot(gs[0])
    r = ret[(ret.y == "pib") & (ret.erro == "municipio")].set_index("tipo")
    for i, t in enumerate(TIPOS):
        yy = 1 - i
        ax.hlines(yy, r.loc[t, "lo"], r.loc[t, "hi"], color=cor[t], lw=2.2)
        ax.scatter(r.loc[t, "valor"], yy, s=70, color=cor[t], zorder=3)
        ax.annotate(f"R$ {br(r.loc[t, 'valor'], 2)}", (r.loc[t, "valor"], yy), xytext=(0, 9), textcoords="offset points",
                    ha="center", va="bottom", fontsize=11, color=cor[t], fontweight="semibold")
    ax.axvline(0, color=COR["base"], lw=1)
    ax.set_yticks([1, 0], ["Direto", "Indireto\nautomático"])
    ax.set_ylim(-0.6, 1.6)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: "R\\$ " + br(v, 1)))
    ax.set_title("PIB associado por R$ 1 de subsídio", loc="left")
    ax.set_xlabel("faixa de 95%, todos os municípios", color=COR["texto2"])
    # direita: variação do crédito de cada região na divisão CVaR (barra divergente a partir do zero)
    ax2 = fig.add_subplot(gs[1])
    a = res["aval"]
    at = a[(a.objetivo == "pib") & (a.solucao == "atual")].iloc[0]
    cv = a[(a.objetivo == "pib") & (a.solucao == "cvar")].iloc[0]
    hoje, nova = por_regiao(a, "pib", "atual"), por_regiao(a, "pib", "cvar")
    var = pd.Series({rg: 100 * (nova[rg] / hoje[rg] - 1) for rg in REGIOES}).sort_values()
    yy = np.arange(len(var))
    cores = [COR["destaque"] if v < 0 else COR["acento"] for v in var]
    ax2.barh(yy, var.values, height=0.56, color=cores, zorder=2)
    for y, (rg, v) in zip(yy, var.items()):
        ax2.text(v + (2 if v >= 0 else -2), y, f"{'+' if v >= 0 else '−'}{br(abs(v), 0)}%", va="center",
                 ha="left" if v >= 0 else "right", fontsize=12, fontweight="semibold", color=COR["tinta"])
    ax2.axvline(0, color=COR["tinta"], lw=1)
    ax2.set_yticks(yy, var.index, fontsize=12)
    ax2.tick_params(axis="y", length=0, labelcolor=COR["tinta"])
    lim = max(abs(var.min()), abs(var.max())) * 1.45
    ax2.set_xlim(-lim, lim)
    ax2.xaxis.set_visible(False)
    for sp in ("left", "bottom"):
        ax2.spines[sp].set_visible(False)
    ax2.set_title("Variação do crédito por região (divisão CVaR)", loc="left")
    dir_mov = at["direto_bi"] - cv["direto_bi"]
    txt = (f"Mesmo crédito total: R\\$ {br(dir_mov, 1)} bi saem do direto e vão para o indireto.\n"
           f"Ganha da divisão atual em {_pc(cv['pib_p_ganho'])} dos cenários (R\\$ {br(cv['pib_media'], 1)} bi de PIB por ano).")
    fig.text(0.55, 0.02, txt, ha="center", va="bottom", fontsize=10.5, color=COR["tinta"],
             bbox=dict(boxstyle="round,pad=0.45", fc=COR["plano"], ec="none"))
    registra_texto("retorno", titulo(ret, res),
                   "Esquerda: PIB anual associado (depois de 5 anos) por R$ 1 de subsídio, por tipo de crédito, com a faixa de 95% "
                   "(erro agrupado por município). Direita: variação do crédito de 2011–2017 com município, por região, na divisão que "
                   "maximiza a média dos 10% piores cenários (CVaR), com o mesmo crédito total e sem aumentar o subsídio; probabilidade "
                   f"de ganho em {_br(S_NOVA, 0)} cenários novos. " +
                   "Prescritivo sobre coeficientes de associação, não causa.",
                   "BNDES (desembolsos por produto e município; subsídio calculado contrato a contrato), RAIS, IBGE (PIB dos Municípios), IPCA. Cálculo do projeto.")
    return salva(fig, OUT / "slide_retorno.png")


def resumo(c, cel, s, ret, eq, res, rob) -> dict:
    """Números para o bloco `retorno` do site (lidos por `src/site_numeros.py`)."""
    a = res["aval"]
    out = {"titulo": titulo(ret, res), "cenarios": str(S), "cenarios_novos": _br(S_NOVA, 0), "lotes": str(LOTES)}
    for t in TIPOS:
        pm = ret[(ret.tipo == t) & (ret.y == "pib") & (ret.erro == "municipio")].iloc[0]
        em = ret[(ret.tipo == t) & (ret.y == "emp") & (ret.erro == "municipio")].iloc[0]
        out[t] = {"subsidio": _rs(s[t], 3), "pib": _rs(pm["valor"]), "pib_faixa": f"{_rs(pm['lo'])} a {_rs(pm['hi'])}",
                  "emp": _n(em["valor"]), "emp_faixa": f"{_n(em['lo'])} a {_n(em['hi'])}",
                  "custo_emprego": _custo(custo_por_emprego(em))}
    for ky in YS:
        cv = a[(a.objetivo == ky) & (a.solucao == "cvar")].iloc[0]
        de = a[(a.objetivo == ky) & (a.solucao == "det")].iloc[0]
        f0 = (lambda v: _bi(v, 1)) if ky == "pib" else _mil
        f = lambda v, f0=f0: f0(v).lstrip("+")   # no texto corrido, sem o sinal de mais
        mov = float(cv["indireto_bi"] - a[(a.objetivo == ky) & (a.solucao == "atual")].iloc[0]["indireto_bi"])
        out[ky] = {"passa": "sim" if passa_regra(a, ky) else "não", "p_ganho": _pc(cv[f"{ky}_p_ganho"]),
                   "ganho": f(cv[f"{ky}_media"]), "cvar": f(cv[f"{ky}_cvar"]),
                   "det_p_ganho": _pc(de[f"{ky}_p_ganho"]), "det_ganho": f(de[f"{ky}_media"]), "det_cvar": f(de[f"{ky}_cvar"]),
                   "vss": f(res["vss"][ky]), "mov_indireto": _bi(mov, 1).lstrip("+"),
                   "rob_p_ganho": _pc(rob["aval"][(rob["aval"].objetivo == ky) & (rob["aval"].solucao == "cvar")].iloc[0][f"{ky}_p_ganho"])}
        if "gap" in res:
            out[ky]["gap_cvar"] = f(res["gap"][f"{ky}_cvar"]["gap"])
        at, nv = por_regiao(a, ky, "atual"), por_regiao(a, ky, "cvar")
        for rg in REGIOES:
            chave = rg.lower().replace("-", "_")
            out[ky][chave] = _n(100 * (nv[rg] / at[rg] - 1), 0, sinal=True) + "%"
        e = eq[ky]
        out[ky]["eq_alvo"] = _br(100 * e["alvo"], 3) + "%"
        out[ky]["eq_direto"] = ("+" if e["b_direto"] >= 0 else "−") + _br(abs(100 * e["b_direto"]), 3) + "%"
        out[ky]["eq_chance"] = _pc(e["p_direto_maior"])
        out[ky]["eq_dentro"] = "dentro" if e["dentro"] else "fora"
    return out


def tabela_site(res: dict) -> str:
    """Tabela curta do relatório: as quatro divisões avaliadas em cenários novos, objetivo PIB e objetivo emprego."""
    a = res["aval"]
    L = ["| Objetivo | Divisão | Ganho esperado | Chance de ganhar da atual | Média dos 10% piores cenários |", "|---|---|---|---|---|"]
    nomes = {"det": "Pela média dos efeitos", "saa": "Pela média de 500 cenários (SAA)", "cvar": "Protegendo os 10% piores (CVaR)"}
    for ky, nome in (("pib", "PIB"), ("emp", "Emprego")):
        f = (lambda v: _bi(v, 1) + " por ano") if ky == "pib" else (lambda v: _mil(v) + " empregos")
        for sol in ("det", "saa", "cvar"):
            r = a[(a.objetivo == ky) & (a.solucao == sol)].iloc[0]
            L.append(f"| {nome} | {nomes[sol]} | {f(r[f'{ky}_media'])} | {_pc(r[f'{ky}_p_ganho'])} | {f(r[f'{ky}_cvar'])} |")
    return ("\n".join(L) + f"\n\n: Cada divisão do crédito de 2011–2017 comparada com a divisão atual em {_br(S_NOVA, 0)} cenários novos dos efeitos. "
            + "Mesmo crédito total, subsídio igual ou menor, cada célula entre 50% e 150% do que foi, indireto no mínimo o atual. "
            "Prescritivo sobre coeficientes de associação, não causa. {.striped}\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refazer", action="store_true", help="reestima as covariâncias e o crédito por célula")
    ap.add_argument("--sem-gap", action="store_true", help="pula os 20 lotes do gap da SAA")
    a = ap.parse_args(argv)
    c, cel, s = coeficientes(a.refazer), celulas(a.refazer), taxas_subsidio()
    ret, eq = retorno(c, cel, s), equilibrio(c, cel, s)
    res = roda(c, cel, s, "vm", gap=not a.sem_gap)
    rob = roda(c, cel, s, "vu", gap=False)
    av = pd.concat([res["aval"], rob["aval"]])
    av.to_csv(F_AVAL, index=False, encoding="utf-8")
    ret.to_csv(TAB / "t40_retorno_subsidio.csv", index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(c, cel, s, ret, eq, res, rob), encoding="utf-8")
    F_RESUMO.write_text(json.dumps(resumo(c, cel, s, ret, eq, res, rob), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {F_AVAL.relative_to(ROOT)}")
    print("figura:", figura(ret, res))
    print("título:", titulo(ret, res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
