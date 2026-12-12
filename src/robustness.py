"""T-11: testes de robustez do modelo principal (H1 emprego e H2 PIB). Tudo é ASSOCIAÇÃO.

Por que existe: o modelo da T-10 (D-005) não acha associação entre o crédito do BNDES e o
emprego do estado (H1) nem o PIB pelo IPCA (H2); só um sinal fraco no PIB em volume. Aqui
mudamos uma escolha de cada vez e vemos se essa conclusão se mantém. É como conferir uma
conta refazendo-a por outro caminho: se o resultado só aparece num caminho, ele é frágil.

Testes (pedidos na T-11, com as decisões aprovadas):
    (a) município como unidade (D-002): painel município × ano, efeitos fixos de município e de ano;
    (b) com setor público (D-004): a base mensal (tratamento principal) não separa o setor público,
        então a comparação é feita na base de operações: só empresas × com estados e municípios;
    (c) Mercado de Capitais (D-011): o principal já é SEM Mercado de Capitais; a robustez o inclui;
    (d) sem SP, RJ e DF (sedes de grandes empresas e do governo: onde o "desembolso observado por
        UF" mais pode diferir de onde o projeto acontece);
    (e) até 2021 (sem a quebra da RAIS em 2022 e 2023, D-013).

Regra de leitura, fixada antes de rodar: o resultado **muda** se (1) a conclusão a 5% pelo
p-valor de bootstrap se inverte em relação ao principal (deixa de ser zero ou passa a ser), ou
(2) o sinal se inverte com p de bootstrap < 0,10. Caso contrário, **não muda**.

Uso: python -m src.robustness [--reps 9999] [--refazer]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json

import numpy as np
import pandas as pd
from scipy import stats

from src.analysis import ROTULO_Y, carrega, soma, twfe, wild_bootstrap_soma
from src.build_panel import LAGS, ipca_fatores
from src.hypotheses import partial_out, wild_bootstrap
from src.merge_bases import F_BNDES_MES
from src.profile_data import ROOT, UFS, _br, latest, to_number
from src.reconcile import ELEGIVEL, PRODUTO_CATEGORIA

PROC = ROOT / "data" / "processed"
F_OPS_PUB = PROC / "bndes_operacoes_uf_ano_publico.csv"
F_MUN_BNDES = PROC / "bndes_desembolso_mun_ano.csv"
F_MUN_PAINEL = PROC / "painel_mun_ano.csv"
F_RAIS_MUN = PROC / "rais_mun_ano.csv"
OUT_MD = ROOT / "outputs" / "tables" / "t11_robustez.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t11_robustez.csv"
MC = "mercado de capitais (fora do principal)"
ANOS = range(2002, 2024)
YS_UF = ("dlog_emprego", "dlog_pib_real", "dlog_pib_volume")
YS_MUN = ("dlog_emprego", "dlog_pib_real")
SEM_UFS = ("SP", "RJ", "DF")


# ----------------------------------------------------------------------------- tratamentos alternativos (UF)
def com_lags(p: pd.DataFrame, valor: pd.Series, pref: str) -> pd.DataFrame:
    """Acrescenta `{pref}_l0..l4` = valor em % do PIB da UF, defasado dentro da UF."""
    q = p.sort_values(["uf", "ano"]).copy()
    x = 100 * valor.reindex(q.index) / q["pib_nominal"]
    for k in LAGS:
        q[f"{pref}_l{k}"] = x.groupby(q["uf"]).shift(k)
    return q


def desembolso_com_mc(p: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """(c) Crédito elegível + Mercado de Capitais, da mesma base mensal do principal."""
    m = pd.read_csv(F_BNDES_MES)
    m = m[m["ano"].isin(ANOS) & m["uf"].isin(UFS)]
    a = m.pivot_table(index=["uf", "ano"], columns="categoria", values="valor", aggfunc="sum", fill_value=0)
    idx = pd.MultiIndex.from_frame(p[["uf", "ano"]])
    a = a.reindex(idx, fill_value=0)
    dif = float(np.abs(a[ELEGIVEL].to_numpy() - p["desembolso_nominal"].to_numpy()).max())
    if dif > 1:
        raise ValueError(f"crédito elegível da base mensal difere do painel (máx. R$ {dif})")
    valor = pd.Series((a[ELEGIVEL] + a[MC]).to_numpy(), index=p.index)
    info = {"mc_total": float(a[MC].sum()), "eleg_total": float(a[ELEGIVEL].sum()), "dif_painel": dif}
    return com_lags(p, valor, "mc"), info


def operacoes_publico(refazer: bool = False) -> pd.DataFrame:
    """(b) Base de operações: valor desembolsado por ano do contrato × UF × setor público, reembolsável, sem `IE`."""
    if F_OPS_PUB.exists() and not refazer:
        return pd.read_csv(F_OPS_PUB)
    partes = []
    for prefix in ("bndes_operacoes_nao_automaticas", "bndes_operacoes_indiretas_automaticas"):
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000, keep_default_na=False,
                              usecols=["uf", "data_da_contratacao", "valor_desembolsado_reais", "modalidade_de_apoio", "natureza_do_cliente"]):
            ano = pd.to_numeric(ch["data_da_contratacao"].str[:4], errors="coerce")
            uf = ch["uf"].str.strip().str.upper()
            m = ano.isin(ANOS) & ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL") & uf.isin(UFS)
            pub = ch["natureza_do_cliente"].str.upper().str.contains("PÚBLICA|PUBLICA", na=False)
            partes.append(pd.DataFrame({"ano": ano[m].astype(int), "uf": uf[m], "publico": pub[m],
                                        "valor": to_number(ch.loc[m, "valor_desembolsado_reais"]).fillna(0)})
                          .groupby(["ano", "uf", "publico"])["valor"].sum())
    out = pd.concat(partes).groupby(level=[0, 1, 2]).sum().reset_index()
    out.to_csv(F_OPS_PUB, index=False, encoding="utf-8")
    return out


def com_operacoes(p: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    ops = operacoes_publico()
    w = ops.pivot_table(index=["uf", "ano"], columns="publico", values="valor", aggfunc="sum", fill_value=0)
    w = w.reindex(pd.MultiIndex.from_frame(p[["uf", "ano"]]), fill_value=0)
    emp, pub = pd.Series(w[False].to_numpy(), index=p.index), pd.Series(w[True].to_numpy(), index=p.index)
    q = com_lags(p, emp, "opsemp")
    q = com_lags(q, emp + pub, "opspub")
    info = {"empresas": float(emp.sum()), "publico": float(pub.sum()), "pct_publico": float(100 * pub.sum() / (emp.sum() + pub.sum()))}
    return q, info


# ----------------------------------------------------------------------------- painel município × ano (a)
def bndes_municipio(refazer: bool = False) -> pd.DataFrame:
    """Crédito elegível da base mensal por ano × código IBGE do município (7 dígitos). Mesmo filtro do principal."""
    if F_MUN_BNDES.exists() and not refazer:
        return pd.read_csv(F_MUN_BNDES)
    partes = []
    for ch in pd.read_csv(latest("bndes_desembolsos_mensais", "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=1_000_000,
                          keep_default_na=False, usecols=["ano", "produto", "municipio_codigo", "desembolsos_reais"]):
        ano = pd.to_numeric(ch["ano"], errors="coerce")
        m = ch["produto"].str.strip().map(PRODUTO_CATEGORIA).eq(ELEGIVEL) & ano.isin(ANOS)
        partes.append(pd.DataFrame({"ano": ano[m].astype(int), "mun7": pd.to_numeric(ch.loc[m, "municipio_codigo"], errors="coerce"),
                                    "valor": to_number(ch.loc[m, "desembolsos_reais"]).fillna(0)})
                      .groupby(["ano", "mun7"], dropna=False)["valor"].sum())
    out = pd.concat(partes).groupby(level=[0, 1], dropna=False).sum().reset_index()
    out.to_csv(F_MUN_BNDES, index=False, encoding="utf-8")
    return out


def pib_municipio() -> pd.DataFrame:
    """PIB a preços correntes por município (SIDRA 5938, R$ mil -> R$)."""
    reg = json.loads(latest("ibge_pib_municipios", "json").read_text(encoding="utf-8"))
    d = pd.DataFrame([r for r in reg if r.get("NC") == "6"])
    out = pd.DataFrame({"mun7": d["D1C"].astype(int), "municipio": d["D1N"], "ano": d["D3C"].astype(int),
                        "pib_nominal": 1000 * pd.to_numeric(d["V"], errors="coerce")})
    return out


def painel_municipio(refazer: bool = False) -> tuple[pd.DataFrame, dict]:
    """Junta PIB municipal (base) + RAIS por município + desembolso por município, com conferências."""
    pib = pib_municipio()
    info = {"pib_linhas": len(pib), "pib_sem_valor": int(pib["pib_nominal"].isna().sum()), "municipios": int(pib["mun7"].nunique())}
    pib["mun6"] = pib["mun7"] // 10
    pib["uf_cod"] = pib["mun7"] // 100_000

    rais = pd.read_csv(F_RAIS_MUN)
    rais = rais[rais["mun6"].notna()].astype({"mun6": int})
    q = pib.merge(rais, on=["mun6", "ano"], how="left", validate="one_to_one")
    chaves_rais = rais.set_index(["mun6", "ano"]).index
    sem_par = rais[~chaves_rais.isin(pib.set_index(["mun6", "ano"]).index)]
    info["rais_total"] = float(rais["emprego_formal"].sum())
    info["rais_sem_municipio_pib"] = float(sem_par["emprego_formal"].sum())
    info["rais_sem_municipio_pib_pct"] = 100 * info["rais_sem_municipio_pib"] / info["rais_total"]
    info["mun_ano_sem_rais"] = int(q["emprego_formal"].isna().sum())

    b = bndes_municipio(refazer)
    ok = b["mun7"].isin(pib["mun7"].unique())
    info["bndes_total"] = float(b["valor"].sum())
    info["bndes_sem_municipio"] = float(b.loc[~ok, "valor"].sum())
    info["bndes_sem_municipio_pct"] = 100 * info["bndes_sem_municipio"] / info["bndes_total"]
    info["bndes_sem_municipio_codigos"] = b.loc[~ok].groupby("mun7", dropna=False)["valor"].sum().sort_values(ascending=False).head(5).to_dict()
    antes = len(q)
    q = q.merge(b[ok], on=["mun7", "ano"], how="left", validate="one_to_one")
    assert len(q) == antes
    q["desembolso_nominal"] = q["valor"].fillna(0)
    q = q.drop(columns="valor")

    fat = ipca_fatores()
    fat_ano = fat.groupby("ano")["indice"].mean()
    q["pib_real"] = q["pib_nominal"] * q["ano"].map(fat_ano[2024] / fat_ano)
    q = q.sort_values(["mun7", "ano"]).reset_index(drop=True)
    g = q.groupby("mun7")
    consec = g["ano"].diff().eq(1)
    for col, nome in (("emprego_formal", "dlog_emprego"), ("pib_real", "dlog_pib_real")):
        v = q[col].where(q[col] > 0)
        q[nome] = (np.log(v) - np.log(g[col].shift(1).where(lambda s: s > 0))).where(consec)
    q["desemb_pct_pib"] = 100 * q["desembolso_nominal"] / q["pib_nominal"]
    for k in LAGS:
        lag = g["desemb_pct_pib"].shift(k)
        ok_k = g["ano"].shift(k).eq(q["ano"] - k)
        q[f"desemb_pib_l{k}"] = lag.where(ok_k)
    q.to_csv(F_MUN_PAINEL, index=False, encoding="utf-8")
    return q, info


# ----------------------------------------------------------------------------- estimação
def estima_uf(d: pd.DataFrame, y: str, pref: str, reps: int) -> dict:
    """Mesmo estimador da T-10 (PanelOLS, EP agrupado por UF, wild bootstrap por UF)."""
    xs = [f"{pref}_l{k}" for k in LAGS]
    res = twfe(d, y, xs)
    s = soma(res, xs, d["uf"].nunique())
    return {"n": int(res.nobs), "grupos": int(d["uf"].nunique()), "b": s["b"], "se": s["se"], "p": s["p"],
            "p_boot": wild_bootstrap_soma(d, y, xs, reps)}


def _cluster_se(X: np.ndarray, u: np.ndarray, XtXi: np.ndarray, gid: np.ndarray, R: np.ndarray) -> float:
    G, (N, K) = gid.max() + 1, X.shape
    S = np.zeros((G, K))
    np.add.at(S, gid, X * u[:, None])
    V = G / (G - 1) * (N - 1) / (N - K) * XtXi @ (S.T @ S) @ XtXi
    return float(np.sqrt(R @ V @ R))


def estima_mun(d: pd.DataFrame, y: str, xs: list[str], reps: int) -> dict:
    """Efeitos fixos de município e de ano (projeções alternadas); EP agrupado por UF e por município; bootstrap por UF."""
    d = d.dropna(subset=[y] + xs).reset_index(drop=True)
    z = partial_out(d, [y] + xs, ["mun7", "ano"])
    Y, X = z[y].to_numpy(), z[xs].to_numpy()
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ Y
    u = Y - X @ b
    R = np.ones(len(xs))
    g_uf, g_mun = pd.factorize(d["uf_cod"])[0], pd.factorize(d["mun7"])[0]
    se_uf, se_mun = _cluster_se(X, u, XtXi, g_uf, R), _cluster_se(X, u, XtXi, g_mun, R)
    est = float(R @ b)
    G = g_uf.max() + 1
    return {"n": len(d), "grupos": int(G), "municipios": int(g_mun.max() + 1), "b": est, "se": se_uf,
            "p": 2 * stats.t.sf(abs(est / se_uf), df=G - 1), "se_mun": se_mun,
            "p_mun": 2 * stats.norm.sf(abs(est / se_mun)), "p_boot": wild_bootstrap(Y, X, g_uf, R, reps)}


# ----------------------------------------------------------------------------- roda tudo
def prepara(refazer: bool) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Monta os tratamentos alternativos por UF e o painel por município (com as conferências)."""
    p = carrega()
    p = p[p["ano"].isin(ANOS)].reset_index(drop=True)
    p, info_mc = desembolso_com_mc(p)
    p, info_ops = com_operacoes(p)
    m, info_mun = painel_municipio(refazer)
    dm = m[m["ano"].between(2006, 2023)]
    info_mun |= {"p99": float(dm["desemb_pct_pib"].quantile(0.99)), "max": float(dm["desemb_pct_pib"].max()),
                 "pct_zero": float(100 * (dm["desemb_pct_pib"] == 0).mean())}
    return p, m, {"mc": info_mc, "ops": info_ops, "mun": info_mun}


def roda(reps: int, refazer: bool) -> tuple[pd.DataFrame, dict]:
    p, m, info = prepara(refazer)
    specs = [  # (id, rótulo, filtro, prefixo do tratamento)
        ("principal", "Principal (T-10): UF, base mensal, crédito elegível, 2006–2023", lambda d: d, "desemb_pib"),
        ("b1", "(b) Base de operações, só empresas (referência da mesma base)", lambda d: d, "opsemp"),
        ("b2", "(b) Base de operações, com setor público (estados e municípios)", lambda d: d, "opspub"),
        ("c", "(c) Com Mercado de Capitais", lambda d: d, "mc"),
        ("d", "(d) Sem SP, RJ e DF", lambda d: d[~d["uf"].isin(SEM_UFS)], "desemb_pib"),
        ("e", "(e) Até 2021 (sem a quebra da RAIS)", lambda d: d[d["ano"] <= 2021], "desemb_pib"),
    ]
    linhas = []
    for sid, rot, filtro, pref in specs:
        d = filtro(p[p["ano"] >= 2006])
        for y in YS_UF:
            print(f"{sid} {y}", flush=True)
            linhas.append({"id": sid, "teste": rot, "y": y, **estima_uf(d, y, pref, reps)})

    xs = [f"desemb_pib_l{k}" for k in LAGS]
    dm = m[m["ano"].between(2006, 2023)]
    cap = info["mun"]["p99"]
    dw = dm.copy()
    for x in xs:
        dw[x] = dw[x].clip(upper=cap)
    for sid, rot, d in (("a1", "(a) Município como unidade", dm),
                        ("a2", "(a) Município, tratamento limitado ao percentil 99 (sensibilidade extra)", dw)):
        for y in YS_MUN:
            print(f"{sid} {y}", flush=True)
            linhas.append({"id": sid, "teste": rot, "y": y, **estima_mun(d, y, xs, reps)})
    return pd.DataFrame(linhas), info


def veredito(r: pd.Series, ref: pd.Series) -> str:
    """Aplica a regra fixada no topo do módulo."""
    sig, sig0 = r["p_boot"] < 0.05, ref["p_boot"] < 0.05
    if sig != sig0:
        return "**muda**: " + ("passa a ser diferente de zero" if sig else "deixa de ser diferente de zero")
    if np.sign(r["b"]) != np.sign(ref["b"]) and r["p_boot"] < 0.10:
        return "**muda**: o sinal se inverte"
    return "não muda"


# ----------------------------------------------------------------------------- relatório
def _p(x: float) -> str:
    return "—" if pd.isna(x) else ("< 0,001" if x < 0.001 else _br(x, 3))


def _pct(b: float) -> str:
    return ("+" if b >= 0 else "−") + _br(abs(100 * b), 2) + "%"


def relatorio(t: pd.DataFrame, info: dict, reps: int) -> str:
    ref = t[t["id"] == "principal"].set_index("y")
    ordem = {k: i for i, k in enumerate(["principal", "a1", "a2", "b1", "b2", "c", "d", "e"])}
    t = t.assign(_o=t["id"].map(ordem), _y=t["y"].map({y: i for i, y in enumerate(YS_UF)})).sort_values(["_o", "_y"]).drop(columns=["_o", "_y"])
    t["muda"] = [veredito(r, ref.loc[r["y"]]) if r["id"] != "principal" else "—" for _, r in t.iterrows()]
    mun, ops, mc = info["mun"], info["ops"], info["mc"]
    rob = t[t["id"] != "principal"]
    muda = rob[rob["muda"].str.startswith("**muda")]
    muda_princ = muda[muda["y"].isin(["dlog_emprego", "dlog_pib_real"])]
    muda_vol = muda[muda["y"] == "dlog_pib_volume"]
    n_vol = int((rob["y"] == "dlog_pib_volume").sum())
    L = ["# T-11: robustez do modelo principal (H1 emprego e H2 PIB)", "",
         f"> Gerado por `src/robustness.py` em {dt.date.today().isoformat()}. **Tudo é ASSOCIAÇÃO** (não causal). "
         f"Mesmo modelo da T-10 (D-005): efeitos fixos da unidade e do ano, defasagens de 0 a 4 do desembolso em % do PIB, "
         f"soma das 5 defasagens = efeito acumulado. p principal = wild cluster bootstrap por UF ({_br(reps)} repetições).", "",
         "## Em uma frase", ""]
    if muda_princ.empty:
        L.append(f"**H1 (emprego) e H2 (PIB pelo IPCA, a medida principal) não mudam em nenhum dos "
                 f"{int(rob['y'].isin(['dlog_emprego', 'dlog_pib_real']).sum())} testes:** o crédito do BNDES continua sem associação "
                 "com o emprego nem com o PIB, seja por município, com ou sem setor público, com Mercado de Capitais, sem SP, RJ e DF ou até 2021.")
    else:
        L.append("**H1 ou H2 mudam em:** " + "; ".join(f"{r['teste']} ({ROTULO_Y[r['y']]})" for _, r in muda_princ.iterrows()) + ".")
    if not muda_vol.empty:
        L += [""]
        L.append(f"O sinal fraco do **PIB em volume** (robustez da H2, D-017) se mantém em {n_vol - len(muda_vol)} de {n_vol} testes, mas "
                 "deixa de passar a 5% em: " + "; ".join(
                     f"{r['teste']} (p bootstrap {_p(r['p_boot'])}, efeito {_pct(r['b'])})" for _, r in muda_vol.iterrows())
                 + ". Ou seja, o tamanho fica parecido, mas a evidência é frágil: depende da base usada para medir o crédito.")
    L += ["", "**Regra de leitura (fixada antes de rodar).** O resultado **muda** se a conclusão a 5% pelo bootstrap se inverte em relação ao "
          "principal (deixa de ser zero ou passa a ser), ou se o sinal se inverte com p de bootstrap abaixo de 0,10. Analogia: refazer a conta "
          "por outro caminho; se o número só aparece num caminho, ele é frágil.", "",
          "## Tabela única", "",
          "Efeito acumulado = quanto o emprego (ou o PIB) muda, em %, 4 anos depois de um desembolso de 1% do PIB num ano. "
          "\"Muda?\" compara cada linha com a linha principal do mesmo resultado.", "",
          "| Teste | Resultado | N | Efeito acumulado | EP | p (EP agrupado por UF) | p (bootstrap) | Muda? |", "|---|---|---|---|---|---|---|---|"]
    for _, r in t.iterrows():
        L.append(f"| {r['teste']} | {ROTULO_Y[r['y']]} | {_br(r['n'])} | {_pct(r['b'])} | {_br(100 * r['se'], 2)} | {_p(r['p'])} | "
                 f"{_p(r['p_boot'])} | {r['muda']} |")
    L += ["", "PIB em volume não existe por município; por isso a linha (a) tem só emprego e PIB pelo IPCA. "
          "EP em pontos percentuais.", "",
          "## O que cada teste faz e o que encontrou", "",
          "**(a) Município como unidade (D-002).** Em vez de 27 estados, cerca de 5.570 municípios. Ganha variação e reduz o problema de "
          "atribuir o crédito ao estado inteiro; perde porque o município registrado no BNDES costuma ser o da sede do cliente, e porque "
          "PIB e emprego municipais são mais ruidosos. Efeitos fixos de município e de ano; erro agrupado por UF (mais conservador, "
          "porque municípios vizinhos se parecem) e bootstrap por UF.", "",
          f"- Insumos: PIB dos Municípios (SIDRA 5938, {mun['municipios']} municípios, 2002–2023), RAIS por município "
          f"(`src/rais_municipio.py`, mesmos arquivos brutos da T-18) e a base mensal do BNDES por código do município.",
          f"- Conferência dos merges: {_br(mun['bndes_sem_municipio_pct'], 1)}% do crédito elegível (R$ {_br(mun['bndes_sem_municipio'] / 1e9, 1)} bi "
          f"nominais) não tem município válido (código 9999998 = \"DIVERSOS\" e afins) e fica fora; "
          f"{_br(mun['rais_sem_municipio_pib_pct'], 2)}% dos vínculos da RAIS estão em códigos sem PIB municipal; "
          f"{mun['mun_ano_sem_rais']} município-ano sem RAIS (ficam sem variação do emprego).",
          f"- Tratamento: {_br(mun['pct_zero'], 0)}% dos município-ano não recebem nada; o percentil 99 é {_br(mun['p99'], 1)}% do PIB e o máximo, "
          f"{_br(mun['max'], 0)}% (uma obra grande num município pequeno). Por isso há a linha (a) com o tratamento limitado ao percentil 99, "
          "uma sensibilidade que **não** estava prevista na D-002 e vai marcada como tal.", ""]
    for _, r in t[t["id"].str.startswith("a")].iterrows():
        L.append(f"- {r['teste']}, {ROTULO_Y[r['y']]}: {_pct(r['b'])} (p agrupado por UF {_p(r['p'])}; agrupado por município {_p(r['p_mun'])}; "
                 f"bootstrap {_p(r['p_boot'])}; {_br(r['municipios'])} municípios).")
    L += ["", f"**(b) Setor público (D-004).** A base mensal, que é o tratamento principal, **não** tem a natureza do cliente: os empréstimos "
          "a estados e municípios já estão dentro do crédito elegível e não dá para tirá-los (limite registrado na D-004 e na T-05). "
          "Por isso o teste é feito na base de operações, que separa o setor público: comparamos \"só empresas\" com \"com setor público\", "
          "as duas com o valor desembolsado posto no ano do contrato, reembolsável, sem `IE`. "
          f"O setor público é {_br(ops['pct_publico'], 1)}% desse valor (R$ {_br(ops['publico'] / 1e9, 0)} bi nominais, 2002–2023). "
          "A pergunta certa é: a linha b2 difere da b1? A comparação com o principal também aparece, mas mistura a troca de base.", ""]
    b = t[t["id"].isin(["b1", "b2"])].pivot(index="y", columns="id", values=["b", "p_boot"])
    L += ["- " + "; ".join(f"{ROTULO_Y[y]}: só empresas {_pct(b.loc[y, ('b', 'b1')])} (p {_p(b.loc[y, ('p_boot', 'b1')])}) × com setor público "
                           f"{_pct(b.loc[y, ('b', 'b2')])} (p {_p(b.loc[y, ('p_boot', 'b2')])})" for y in YS_UF)
          + ".", ""]
    igual = all(abs(b.loc[y, ("b", "b1")] - b.loc[y, ("b", "b2")]) < 0.0005
                and (b.loc[y, ("p_boot", "b1")] < 0.05) == (b.loc[y, ("p_boot", "b2")] < 0.05) for y in YS_UF)
    L += [("- **Leitura:** incluir o setor público quase não mexe no número (diferença menor que 0,05 p.p. em todos os resultados, "
           "mesma conclusão). Onde a linha b muda em relação ao principal, a causa é a troca da base mensal pela base de operações "
           "(valor posto no ano do contrato), não o setor público." if igual else
           "- **Leitura:** incluir o setor público muda o número ou a conclusão em pelo menos um resultado; ver a tabela."), "",
          f"**(c) Mercado de Capitais (D-011).** O principal já é **sem** Mercado de Capitais (participações e debêntures da BNDESPAR não são "
          f"crédito). O teste soma o Mercado de Capitais ao crédito elegível: R$ {_br(mc['mc_total'] / 1e9, 0)} bi nominais em 2002–2023, "
          f"{_br(100 * mc['mc_total'] / (mc['mc_total'] + mc['eleg_total']), 1)}% do total.", "",
          "**(d) Sem SP, RJ e DF.** São as UFs onde ficam as sedes das grandes empresas e do governo federal, ou seja, onde o "
          "\"desembolso observado por UF\" (D-011) mais pode diferir de onde o projeto acontece. Sobram 24 UFs.", "",
          "**(e) Até 2021.** Tira 2022 e 2023, anos de quebra de série da RAIS (D-013). Reproduz a T-10.", "",
          "## Premissas, falhas e limites", "",
          "1. Tudo é ASSOCIAÇÃO. Nenhum teste aqui resolve o problema de o BNDES emprestar mais onde já há projetos.",
          "2. (a) O município do BNDES é o registrado no desembolso (provavelmente o do cliente); a regra geográfica não está documentada pelo BNDES "
          "(revisão de 12/11). Desembolsos em \"DIVERSOS\" ficam fora.",
          "3. (a) O p por município (agrupado por município) é bem menor que o por UF; usamos o por UF e o bootstrap por UF, que são os conservadores.",
          "4. (b) A base de operações põe todo o valor desembolsado no ano do contrato, e não no ano em que o dinheiro saiu; por isso b1 e o "
          "principal não são iguais.",
          "5. As linhas não entram na família de Holm da D-025: são robustezes do mesmo teste, não perguntas novas.", ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=9999)
    ap.add_argument("--refazer", action="store_true", help="refaz os caches do BNDES por município")
    ap.add_argument("--so-relatorio", action="store_true", help="não reestima; reescreve o relatório a partir de t11_robustez.csv")
    a = ap.parse_args(argv)
    if a.so_relatorio:
        t, info = pd.read_csv(OUT_CSV), prepara(False)[2]
        OUT_MD.write_text(relatorio(t, info, a.reps), encoding="utf-8")
        print(f"ok: {OUT_MD.relative_to(ROOT)}")
        return 0
    t, info = roda(a.reps, a.refazer)
    t.to_csv(OUT_CSV, index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(t, info, a.reps), encoding="utf-8")
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
