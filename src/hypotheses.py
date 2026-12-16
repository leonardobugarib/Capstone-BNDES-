"""T-25 e T-26: hipóteses alternativas H4 a H8 (D-016, D-025) e robustez do estudo de evento (D-017).

Por que existe: a H1 (emprego total do estado) não se distinguiu de zero na T-10. Aqui testamos onde um
efeito poderia estar escondido e para onde o dinheiro vai. **Tudo é ASSOCIAÇÃO**, exceto o
estudo de evento, que só seria causal se passasse nos testes (e mesmo assim com ressalvas).

- **H4 setor.** Painel UF × seção da CNAE × ano. O desembolso do BNDES num setor de um estado
  acompanha o emprego desse mesmo setor nesse estado? Efeitos fixos de UF × setor (compara o
  setor com ele mesmo) e de setor × ano (tira o ciclo nacional de cada setor). Defasagens 0 a 4.
- **H5 PIB estadual por trabalhador formal.** Mesmo modelo da D-005, com PIB real por trabalhador formal como
  resultado (IPCA e volume, D-017) e, desde a T-29 (D-027), o **salário médio mensal real**
  do CEMPRE/IBGE (variável 10143; tabelas 1685 e 9509), 2006–2023, com a versão até 2021
  ao lado por causa da quebra de 2022.
- **H6 focalização.** O que explica o desembolso por habitante: PIB por habitante do ano
  anterior, crescimento passado do emprego e do PIB e região.
- **H7 porte e H8 crise (T-26, D-025).** Em `src/hypotheses_fase2.py`; entram aqui no relatório
  e na família de Holm (18 testes, com a H5 salário da T-29).
- **D-017.** Estudo de evento com a participação de TAXA FIXA no valor contratado em
  2012-2014 como exposição (proxy do PSI, não o programa em si) e o fim do PSI como choque.

Erros-padrão agrupados por UF; p-valor principal = wild cluster bootstrap restrito por UF
(pesos de Webb), como na T-10. Com muitos testes, o p-valor de Holm corrige o "efeito
loteria": quanto mais bilhetes você compra, mais fácil sair um prêmio por acaso.

Insumos: `data/processed/painel_uf_ano.csv`, `rais_uf_cnae20_ano.csv`, CEMPRE do IBGE em `data/raw/`,
`bndes_desembolso_uf_ano_setor.csv`, `outputs/tables/t10_coeficientes.csv`, de-para CNAE e
bases de operações do BNDES em `data/raw/`.
Saídas: `outputs/tables/t25_hipoteses.md`, `outputs/tables/t25_coeficientes.csv`,
`data/processed/bndes_taxa_fixa_uf_2012_2014.csv`.

Uso: python -m src.hypotheses [--reps 9999] [--refazer-psi]
"""

from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from scipy import stats

from src.analysis import TRAT, carrega, soma, twfe
from src.hypotheses_fase2 import h7_porte, h8_crise
from src.build_panel import LAGS, ipca_fatores
from src.download_rais import UF_IBGE
from src.profile_data import UFS, latest, to_number
from src.merge_bases import _expand_codes, norm
from src.profile_data import ROOT, _br
from src.timeline import QUEDA_PIB_IBGE

PROC = ROOT / "data" / "processed"
OUT_MD = ROOT / "outputs" / "tables" / "t25_hipoteses.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t25_coeficientes.csv"
F_PSI = PROC / "bndes_taxa_fixa_uf_2012_2014.csv"
F_T10 = ROOT / "outputs" / "tables" / "t10_coeficientes.csv"
SEED = 20261130
ANOS_PSI = (2012, 2013, 2014)
PSI_BASE = 2015  # fim do prazo geral de contratação do PSI: 31/12/2015 (Lei 12.096 compilada, T-24); 2016 = 1º ano sem PSI
PSI_BASE_ALT = 2014  # robustez: último ano da janela de exposição (o PSI já encolheu em 2015)
PSI_INI, PSI_FIM = 2010, 2023

# Estrutura oficial da CNAE 2.0 (IBGE/CONCLA): divisão (2 dígitos) -> seção (letra)
SECOES = {"A": (1, 3), "B": (5, 9), "C": (10, 33), "D": (35, 35), "E": (36, 39), "F": (41, 43), "G": (45, 47),
          "H": (49, 53), "I": (55, 56), "J": (58, 63), "K": (64, 66), "L": (68, 68), "M": (69, 75), "N": (77, 82),
          "O": (84, 84), "P": (85, 85), "Q": (86, 88), "R": (90, 93), "S": (94, 96), "T": (97, 97), "U": (99, 99)}
NOME_SECAO = {"A": "Agropecuária", "B": "Extrativa", "C": "Transformação", "D": "Eletricidade e gás", "E": "Água e esgoto",
              "F": "Construção", "G": "Comércio", "H": "Transporte", "I": "Alojamento e alimentação", "J": "Informação e comunicação",
              "K": "Finanças", "L": "Imobiliário", "M": "Profissionais", "N": "Administrativas", "O": "Administração pública",
              "P": "Educação", "Q": "Saúde", "R": "Artes", "S": "Outros serviços", "T": "Serviços domésticos", "U": "Organismos internacionais"}


def secao_da_divisao(div: str) -> str | None:
    if not str(div).isdigit():  # RAIS sem CNAE informada ("??"): fica sem setor e é contada no relatório
        return None
    d = int(div)
    for s, (a, b) in SECOES.items():
        if a <= d <= b:
            return s
    return None


# ----------------------------------------------------------------------------- estatística
def partial_out(df: pd.DataFrame, cols: list[str], fes: list[str], tol: float = 1e-10, max_iter: int = 5000) -> pd.DataFrame:
    """Tira os efeitos fixos `fes` das colunas `cols` por projeções alternadas (funciona em painel desbalanceado).

    Em português simples: subtrai repetidamente a média de cada grupo (UF × setor, setor × ano...)
    até nada mais mudar. Pelo teorema de Frisch-Waugh-Lovell, regredir os resíduos dá o mesmo
    coeficiente que a regressão com todas as dummies.
    """
    d = df[cols].astype(float).copy()
    if not fes:
        return d - d.mean()
    keys = [df[f].to_numpy() for f in fes]
    for _ in range(max_iter):
        old = d.to_numpy().copy()
        for k in keys:
            d = d - d.groupby(k).transform("mean")
        if np.abs(d.to_numpy() - old).max() < tol:
            return d
    raise RuntimeError("projeções alternadas não convergiram")


def wild_bootstrap(Y: np.ndarray, X: np.ndarray, gid: np.ndarray, R: np.ndarray, reps: int, seed: int = SEED) -> float:
    """p-valor do wild cluster bootstrap restrito (WCR, pesos de Webb) para H0: R·b = 0.

    Generaliza `analysis.wild_bootstrap_soma`: R pode ser uma linha (soma de defasagens, um
    coeficiente, média pós-choque) ou várias (teste conjunto, estatística de Wald).
    Y e X já devem estar sem os efeitos fixos (`partial_out`).
    """
    R = np.atleast_2d(R)
    G, (N, K) = gid.max() + 1, X.shape
    XtXi = np.linalg.inv(X.T @ X)
    c = G / (G - 1) * (N - 1) / (N - K)

    def wald(Yv: np.ndarray) -> float:
        b = XtXi @ X.T @ Yv
        u = Yv - X @ b
        S = np.zeros((G, K))
        np.add.at(S, gid, X * u[:, None])
        V = c * XtXi @ (S.T @ S) @ XtXi
        rb = R @ b
        return float(rb @ np.linalg.solve(R @ V @ R.T, rb))

    w0 = wald(Y)
    b = XtXi @ X.T @ Y
    A = XtXi @ R.T @ np.linalg.inv(R @ XtXi @ R.T)
    b_r = b - A @ (R @ b)
    u_r = Y - X @ b_r
    rng = np.random.default_rng(seed)
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
    ws = np.empty(reps)
    for r in range(reps):
        ws[r] = wald(X @ b_r + u_r * rng.choice(webb, size=G)[gid])
    return float((ws >= w0).mean())


def boot_p(df: pd.DataFrame, y: str, xs: list[str], fes: list[str], R: np.ndarray, reps: int) -> float:
    d = df.dropna(subset=[y] + xs).reset_index(drop=True)
    z = partial_out(d, [y] + xs, fes)
    gid = pd.factorize(d["uf"])[0]
    return wild_bootstrap(z[y].to_numpy(), z[xs].to_numpy(), gid, R, reps)


def holm(p: pd.Series) -> pd.Series:
    """p-valores ajustados de Holm-Bonferroni (ordem crescente, multiplicador m, m-1, ...; monotônico)."""
    p = p.astype(float)
    ordem = p.sort_values().index
    m = len(p)
    adj, acc = pd.Series(index=p.index, dtype=float), 0.0
    for i, k in enumerate(ordem):
        acc = max(acc, min(1.0, (m - i) * p[k]))
        adj[k] = acc
    return adj


# ----------------------------------------------------------------------------- H4 setor
def mapa_subsetor_secao() -> tuple[dict[str, str], dict[str, str], list[str]]:
    """Liga os subsetores do BNDES e as seções da CNAE num mesmo "setor do modelo".

    Cada subsetor do de-para oficial do BNDES aponta para códigos CNAE com letra de seção. Quando
    um subsetor cobre mais de uma seção (ex.: atividades imobiliárias, profissionais e
    administrativas = L, M e N), essas seções são fundidas num grupo só, dos dois lados (união).
    Devolve: subsetor -> setor, seção -> setor e a lista das fusões feitas.
    """
    m = pd.read_csv(latest("bndes_mapeamento_cnae", "csv"), sep=";", encoding="latin-1", dtype=str)
    m = m[~m["produto_bndes"].str.contains("Somente BNDES Exim", na=False)]
    sub_sec: dict[str, set[str]] = {}
    for _, r in m.iterrows():
        g = norm(r["subsetor_cnae_agrupado_classificacao_bndes"])
        if g == "OUTROS":
            continue
        secs = {secao_da_divisao(d) for d in _expand_codes(str(r["codigo_cnae_ibge"]))} - {None}
        sub_sec.setdefault(g, set()).update(secs)
    pai = {s: s for s in SECOES}

    def raiz(s: str) -> str:
        while pai[s] != s:
            s = pai[s]
        return s

    for secs in sub_sec.values():
        secs = sorted(secs)
        for s in secs[1:]:
            pai[raiz(s)] = raiz(secs[0])
    grupos: dict[str, list[str]] = {}
    for s in SECOES:
        grupos.setdefault(raiz(s), []).append(s)
    sec_setor = {s: "+".join(sorted(grupos[raiz(s)])) for s in SECOES}
    sub_setor = {g: sec_setor[sorted(s)[0]] for g, s in sub_sec.items() if s}
    fusoes = [f"{'+'.join(v)} (por: {', '.join(sorted(g for g, s in sub_sec.items() if set(s) & set(v)))})"
              for v in grupos.values() if len(v) > 1]
    return sub_setor, sec_setor, fusoes


def painel_setor(p: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Painel UF × setor × ano: desembolso do setor (p.p. do PIB da UF, defasagens 0-4) e emprego do setor."""
    sub_setor, sec_setor, fusoes = mapa_subsetor_secao()
    b = pd.read_csv(PROC / "bndes_desembolso_uf_ano_setor.csv")
    b["grupo"] = b["subsetor"].map(norm)
    sem_mapa = sorted(set(b["grupo"]) - set(sub_setor))
    b["setor"] = b["grupo"].map(sub_setor)
    b = b[b["ano"].between(2002, 2023)]
    tot_b = b["valor"].sum()
    b_nm = b.loc[b["setor"].isna(), "valor"].sum()
    b = b.dropna(subset=["setor"]).groupby(["uf", "setor", "ano"])["valor"].sum().rename("desemb_nominal").reset_index()

    r = pd.read_csv(PROC / "rais_uf_cnae20_ano.csv", dtype={"cnae20_divisao": str})
    r["setor"] = r["cnae20_divisao"].map(secao_da_divisao).map(sec_setor)
    r_nm = r.loc[r["setor"].isna(), "vinculos_ativos"].sum()
    r = r.dropna(subset=["setor"]).groupby(["uf", "setor", "ano"])["vinculos_ativos"].sum().rename("emprego").reset_index()

    # grade completa: setor sem desembolso num ano = 0 de desembolso (não é dado faltante)
    setores = sorted(set(r["setor"]) | set(b["setor"]))
    grade = pd.MultiIndex.from_product([sorted(UFS), setores, range(2002, 2024)], names=["uf", "setor", "ano"]).to_frame(index=False)
    n0 = len(grade)
    d = grade.merge(b, on=["uf", "setor", "ano"], how="left", validate="one_to_one")
    d = d.merge(r, on=["uf", "setor", "ano"], how="left", validate="one_to_one")
    d = d.merge(p[["uf", "ano", "pib_nominal"]], on=["uf", "ano"], how="left", validate="many_to_one")
    assert len(d) == n0 and d["pib_nominal"].notna().all()
    check_b = abs(d["desemb_nominal"].sum() - (tot_b - b_nm)) < 1
    d["desemb_nominal"] = d["desemb_nominal"].fillna(0)
    d["emprego"] = d["emprego"].fillna(0)
    d = d.sort_values(["uf", "setor", "ano"]).reset_index(drop=True)
    d["desemb_setor_pib"] = 100 * d["desemb_nominal"] / d["pib_nominal"]
    g = d.groupby(["uf", "setor"])
    for k in LAGS:
        d[f"ds_l{k}"] = g["desemb_setor_pib"].shift(k)
    ln = np.log(d["emprego"].where(d["emprego"] > 0))
    d["dlog_emprego_setor"] = ln - ln.groupby([d["uf"], d["setor"]]).shift(1)
    emp05 = d[d["ano"] == 2005].set_index(["uf", "setor"])["emprego"]
    d["emprego_2005"] = d.set_index(["uf", "setor"]).index.map(emp05).to_numpy()
    d["uf_setor"] = d["uf"] + "|" + d["setor"]
    d["setor_ano"] = d["setor"] + "|" + d["ano"].astype(str)
    d["uf_ano"] = d["uf"] + "|" + d["ano"].astype(str)
    info = {"fusoes": fusoes, "sem_mapa_bndes": sem_mapa, "bndes_sem_mapa_valor": b_nm, "bndes_total": tot_b,
            "rais_sem_setor": r_nm, "setores": setores, "check_soma_bndes": check_b, "grade": n0,
            "celulas_emprego_zero": int((d["emprego"] == 0).sum()),
            "soma_setor_vs_painel": float(d.groupby(["uf", "ano"])["desemb_nominal"].sum().sum()),
            "painel_desemb": float(p["desembolso_nominal"].sum())}
    return d, info


def fit_fe(d: pd.DataFrame, y: str, xs: list[str], entity: str, other: list[str]):
    """PanelOLS com efeito de entidade + até um efeito extra (other_effects), EP agrupado por UF."""
    z = d.dropna(subset=[y] + xs).copy()
    z = z.set_index([entity, "ano"])
    oe = z[other].astype("category").apply(lambda s: s.cat.codes) if other else None
    mod = PanelOLS(z[y], z[xs], entity_effects=True, other_effects=oe, drop_absorbed=True, check_rank=False)
    clus = pd.Series(pd.factorize(z["uf"])[0], index=z.index, name="uf")
    return mod.fit(cov_type="clustered", clusters=clus, debiased=True), z.reset_index()


def h4_setor(p: pd.DataFrame, reps: int) -> tuple[pd.DataFrame, dict]:
    d, info = painel_setor(p)
    xs = [f"ds_l{k}" for k in LAGS]
    base = d[d["ano"].between(2006, 2023)]
    specs = [
        ("H4", "Principal: UF×setor e setor×ano, 2006–2023", base, ["setor_ano"], None),
        ("H4-2021", "Até 2021 (sem a quebra da RAIS)", base[base["ano"] <= 2021], ["setor_ano"], None),
        ("H4-semO", "Sem administração pública (seção O)", base[~base["setor"].str.contains("O")], ["setor_ano"], None),
        ("H4-grandes", "Só células com ≥ 1.000 empregos em 2005", base[base["emprego_2005"] >= 1000], ["setor_ano"], None),
        ("H4-ufano", "Com efeito fixo extra de UF×ano (tira choques do estado)", base, ["setor_ano", "uf_ano"], None),
    ]
    linhas = []
    for sid, rot, dd, oth, _ in specs:
        y = "dlog_emprego_setor"
        if len(oth) == 1:
            res, z = fit_fe(dd, y, xs, "uf_setor", oth)
            s = soma(res, xs, z["uf"].nunique())
            n = int(res.nobs)
        else:  # dois efeitos extras: estima por FWL (PanelOLS aceita só um other_effects aqui)
            z = dd.dropna(subset=[y] + xs).reset_index(drop=True)
            w = partial_out(z, [y] + xs, ["uf_setor"] + oth)
            X, Y = w[xs].to_numpy(), w[y].to_numpy()
            gid = pd.factorize(z["uf"])[0]
            XtXi = np.linalg.inv(X.T @ X)
            bb = XtXi @ X.T @ Y
            u = Y - X @ bb
            S = np.zeros((gid.max() + 1, len(xs)))
            np.add.at(S, gid, X * u[:, None])
            G, N = gid.max() + 1, len(Y)
            V = G / (G - 1) * (N - 1) / (N - len(xs)) * XtXi @ (S.T @ S) @ XtXi
            se = float(np.sqrt(np.ones(len(xs)) @ V @ np.ones(len(xs))))
            s = {"b": float(bb.sum()), "se": se, "p": 2 * stats.t.sf(abs(bb.sum() / se), df=G - 1)}
            n = N
        pb = boot_p(dd, y, xs, ["uf_setor"] + oth, np.ones(len(xs)), reps)
        linhas.append({"id": sid, "hipotese": "H4", "especificacao": rot, "resultado": "Emprego formal do setor (Δlog)",
                       "unidade": "1 p.p. do PIB da UF desembolsado no setor, soma de 5 anos", "n": n,
                       "b": s["b"], "se": s["se"], "p": s["p"], "p_boot": pb, "principal": sid == "H4"})
    # conferência: o FWL reproduz o PanelOLS na especificação principal
    res, _ = fit_fe(base, "dlog_emprego_setor", xs, "uf_setor", ["setor_ano"])
    z = base.dropna(subset=["dlog_emprego_setor"] + xs).reset_index(drop=True)
    w = partial_out(z, ["dlog_emprego_setor"] + xs, ["uf_setor", "setor_ano"])
    b_fwl = np.linalg.lstsq(w[xs].to_numpy(), w["dlog_emprego_setor"].to_numpy(), rcond=None)[0]
    info["fwl_max_dif"] = float(np.abs(b_fwl - res.params[xs].to_numpy()).max())
    info["n_principal"] = int(res.nobs)
    info["entidades"] = int(z["uf_setor"].nunique())
    info["coef_principal"] = res.params[xs]
    return pd.DataFrame(linhas), info


# ----------------------------------------------------------------------------- H5 produtividade
def h5_produtividade(p: pd.DataFrame, reps: int) -> pd.DataFrame:
    p = p.copy()
    for c, n in [("pib_real", "dlog_prod_ipca"), ("pib_volume", "dlog_prod_volume")]:
        lp = np.log(p[c] / p["emprego_formal"])
        p[n] = lp - lp.groupby(p["uf"]).shift(1)
    xs = [f"{TRAT['pib'][0]}_l{k}" for k in LAGS]
    linhas = []
    for sid, y, fim, rot, princ in [
        ("H5-ipca", "dlog_prod_ipca", 2023, "PIB real (IPCA) por trabalhador formal, 2006–2023", True),
        ("H5-vol", "dlog_prod_volume", 2023, "PIB em volume por trabalhador formal, 2006–2023", True),
        ("H5-ipca-2021", "dlog_prod_ipca", 2021, "PIB real (IPCA) por trabalhador, até 2021", False),
        ("H5-vol-2021", "dlog_prod_volume", 2021, "PIB em volume por trabalhador, até 2021", False),
    ]:
        d = p[p["ano"].between(2006, fim)]
        res = twfe(d, y, xs)
        s = soma(res, xs, d["uf"].nunique())
        pb = boot_p(d, y, xs, ["uf", "ano"], np.ones(len(xs)), reps)
        linhas.append({"id": sid, "hipotese": "H5", "especificacao": rot, "resultado": "PIB por trabalhador formal (Δlog)",
                       "unidade": "1 p.p. do PIB desembolsado, soma de 5 anos", "n": int(res.nobs),
                       "b": s["b"], "se": s["se"], "p": s["p"], "p_boot": pb, "principal": princ})
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------- H5 salário (T-29, D-027)
ANO_QUEBRA_CEMPRE = 2022  # o CEMPRE muda de metodologia em 2022 (tabela 1685 -> 9509); 2022-2023 = quebra


def cempre_uf() -> pd.DataFrame:
    """Salário médio mensal do CEMPRE por UF e ano, 2006–2023 (D-027).

    Junta a tabela 1685 (2006–2021) e a 9509 (2022 em diante), lidas como vieram do SIDRA.
    `salario_medio_mensal` (variável 10143, R$ correntes) é levado a R$ médios de 2024 pelo
    IPCA médio do ano (D-007), a mesma régua do PIB real do painel. Também guarda a razão
    anual da D-020 (salários / assalariados em 31/12 / 12), só para conferência.
    """
    import json
    partes = []
    for tab in ("1685", "9509"):
        f = latest(f"ibge_cempre_{tab}_uf", "json")
        if f is None:
            raise FileNotFoundError(f"CEMPRE {tab} não baixado: rode python -m src.download --only ibge_cempre")
        d = pd.DataFrame(json.loads(f.read_text(encoding="utf-8"))[1:])
        d = d.assign(tabela=tab, uf=d["D1C"].astype(int).map(UF_IBGE), ano=d["D3C"].astype(int),
                     var=d["D2C"], v=pd.to_numeric(d["V"], errors="coerce"))
        if d["v"].isna().any():
            raise ValueError(f"CEMPRE {tab}: célula sem número ({d.loc[d['v'].isna(), 'V'].unique()})")
        partes.append(d)
    d = pd.concat(partes)
    d = d.pivot_table(index=["uf", "ano", "tabela"], columns="var", values="v", aggfunc="first").reset_index()
    d = d.rename(columns={"708": "assalariados_31dez", "5944": "assalariado_medio", "662": "salarios_mil", "10143": "salario_medio_mensal"})
    d = d[d["ano"].between(2006, 2023)]
    if d.duplicated(["uf", "ano"]).any():
        raise ValueError("CEMPRE: o mesmo ano aparece nas duas tabelas")
    if len(d) != 27 * 18 or set(d["uf"]) != UFS:
        raise ValueError(f"CEMPRE: esperado 27 UFs × 18 anos, veio {len(d)} linhas")
    fat = ipca_fatores()
    idx = fat.groupby("ano")["indice"].mean()
    d["salario_real"] = d["salario_medio_mensal"] * d["ano"].map(idx[2024] / idx)
    d["razao_d020_mensal"] = 1000 * d["salarios_mil"] / d["assalariados_31dez"] / 12
    d["conferencia_ibge"] = 1000 * d["salarios_mil"] / d["assalariado_medio"] / 13  # fórmula do IBGE para a 10143
    d["quebra_serie_cempre"] = (d["ano"] >= ANO_QUEBRA_CEMPRE).astype(int)
    d = d.sort_values(["uf", "ano"]).reset_index(drop=True)
    d["dlog_salario"] = np.log(d["salario_real"]).groupby(d["uf"]).diff()
    return d


def h5_salario(p: pd.DataFrame, reps: int) -> tuple[pd.DataFrame, dict]:
    """H5 salário (D-027): o crédito do BNDES acompanha o salário médio mensal real do estado?

    Mesmo modelo da D-005 (efeitos fixos de UF e de ano, defasagens 0 a 4, desembolso em % do PIB).
    Principal: 2007–2023 (a variação em log precisa do ano anterior, e o CEMPRE começa em 2006).
    A quebra de 2022 atinge todas as UFs no mesmo ano; o efeito fixo de ano absorve o degrau
    nacional, e a versão até 2021 mostra se a quebra pesa.
    """
    c = cempre_uf()
    n_antes = len(p)
    p = p.merge(c[["uf", "ano", "salario_real", "dlog_salario", "quebra_serie_cempre"]], on=["uf", "ano"], how="left", validate="one_to_one")
    assert len(p) == n_antes
    info = {"n_cempre": len(c), "sem_par": int(p.loc[p["ano"].between(2006, 2023), "salario_real"].isna().sum()),
            "dif_ibge_max": float((c["conferencia_ibge"] / c["salario_medio_mensal"] - 1).abs().max()),
            "corr_dlog_d020": float(np.corrcoef(*c.assign(dl=np.log(c["razao_d020_mensal"]).groupby(c["uf"]).diff())
                                                 .dropna(subset=["dl", "dlog_salario"])[["dl", "dlog_salario"]].to_numpy().T)[0, 1]),
            "ro_2023": c.query("uf == 'RO' and ano == 2023").iloc[0][["salario_medio_mensal", "razao_d020_mensal"]].to_dict(),
            "br_sal_2006": float(c[c["ano"] == 2006]["salario_real"].median()),
            "br_sal_2023": float(c[c["ano"] == 2023]["salario_real"].median())}
    xs = [f"{TRAT['pib'][0]}_l{k}" for k in LAGS]
    linhas = []
    for sid, fim, rot, princ in [("H5-sal", 2023, "Salário médio mensal real (CEMPRE), 2007–2023", True),
                                 ("H5-sal-2021", 2021, "Salário médio mensal real, até 2021 (sem a quebra do CEMPRE)", False)]:
        d = p[p["ano"].between(2007, fim)]
        res = twfe(d, "dlog_salario", xs)
        s = soma(res, xs, d["uf"].nunique())
        pb = boot_p(d, "dlog_salario", xs, ["uf", "ano"], np.ones(len(xs)), reps)
        linhas.append({"id": sid, "hipotese": "H5", "especificacao": rot, "resultado": "Salário médio mensal real (Δlog)",
                       "unidade": "1 p.p. do PIB desembolsado, soma de 5 anos", "n": int(res.nobs),
                       "b": s["b"], "se": s["se"], "p": s["p"], "p_boot": pb, "principal": princ})
    return pd.DataFrame(linhas), info


# ----------------------------------------------------------------------------- H6 focalização
def painel_h6(p: pd.DataFrame) -> pd.DataFrame:
    p = p.sort_values(["uf", "ano"]).copy()
    g = p.groupby("uf")
    p["ln_desemb_pc"] = np.log(p["desemb_real_pc"])
    p["ln_pib_pc_l1"] = g["pib_real"].shift(1).pipe(np.log) - g["populacao"].shift(1).pipe(np.log)
    # crescimento médio dos 3 anos anteriores (t-1, t-2, t-3), em % ao ano
    for c, n in [("dlog_emprego", "cresc_emp_3a"), ("dlog_pib_real", "cresc_pib_3a")]:
        p[n] = 100 * (g[c].shift(1) + g[c].shift(2) + g[c].shift(3)) / 3
    for r in ["Norte", "Nordeste", "Sul", "Centro-Oeste"]:
        p[f"reg_{r.replace('-', '_')}"] = (p["regiao"] == r).astype(float)
    return p


def h6_focalizacao(p: pd.DataFrame, reps: int) -> tuple[pd.DataFrame, dict]:
    p = painel_h6(p)
    d = p[p["ano"].between(2006, 2023)].copy()
    regs = ["reg_Norte", "reg_Nordeste", "reg_Sul", "reg_Centro_Oeste"]
    cont = ["ln_pib_pc_l1", "cresc_emp_3a", "cresc_pib_3a"]
    linhas, extra = [], {}
    for sid, y, xs, fes, rot, princ in [
        ("H6", "ln_desemb_pc", cont + regs, ["ano"], "ln desembolso por habitante; efeito de ano + região", True),
        ("H6-pib", "desemb_pct_pib", cont + regs, ["ano"], "Desembolso em % do PIB; efeito de ano + região", False),
        ("H6-uf", "ln_desemb_pc", cont, ["uf", "ano"], "Dentro do estado: efeitos de UF e de ano (sem região)", False),
    ]:
        z = d.dropna(subset=[y] + xs).set_index(["uf", "ano"])
        mod = PanelOLS(z[y], z[xs], entity_effects="uf" in fes, time_effects=True, check_rank=False)
        res = mod.fit(cov_type="clustered", cluster_entity=True, debiased=True)
        G = z.index.get_level_values(0).nunique()
        for j, x in enumerate(xs):
            R = np.zeros(len(xs))
            R[j] = 1
            pb = boot_p(z.reset_index(), y, xs, fes, R, reps)
            t = res.params[x] / res.std_errors[x]
            linhas.append({"id": f"{sid}:{x}", "hipotese": "H6", "especificacao": rot, "resultado": y, "variavel": x,
                           "unidade": UNID_H6[x], "n": int(res.nobs), "b": res.params[x], "se": res.std_errors[x],
                           "p": 2 * stats.t.sf(abs(t), df=G - 1), "p_boot": pb,
                           "principal": princ and not x.startswith("reg_")})
        if princ:
            Rr = np.zeros((len(regs), len(xs)))
            for i, rg in enumerate(regs):
                Rr[i, xs.index(rg)] = 1
            pr = boot_p(z.reset_index(), y, xs, fes, Rr, reps)
            w = res.wald_test(formula=", ".join(f"{rg} = 0" for rg in regs))
            linhas.append({"id": f"{sid}:regiao", "hipotese": "H6", "especificacao": rot, "resultado": y,
                           "variavel": "região (conjunto)", "unidade": "teste conjunto das 4 regiões vs Sudeste",
                           "n": int(res.nobs), "b": np.nan, "se": np.nan, "p": float(w.pval), "p_boot": pr, "principal": True})
            extra["r2"] = float(res.rsquared)
    extra["media_pc"] = float(d["desemb_real_pc"].mean())
    return pd.DataFrame(linhas), extra


UNID_H6 = {"ln_pib_pc_l1": "elasticidade: +1% de PIB por habitante no ano anterior",
           "cresc_emp_3a": "+1 p.p. de crescimento médio do emprego nos 3 anos anteriores",
           "cresc_pib_3a": "+1 p.p. de crescimento médio do PIB real nos 3 anos anteriores",
           "reg_Norte": "Norte vs Sudeste", "reg_Nordeste": "Nordeste vs Sudeste",
           "reg_Sul": "Sul vs Sudeste", "reg_Centro_Oeste": "Centro-Oeste vs Sudeste"}


# ----------------------------------------------------------------------------- D-017 PSI
def exposicao_psi(refazer: bool = False) -> pd.DataFrame:
    """Valor contratado em 2012-2014 por UF: total e com custo financeiro TAXA FIXA (o canal do PSI).

    Mesmo escopo da dependência de TJLP (T-08): reembolsável; UF fora das 27 = `IE`; marca se o
    cliente é do setor público. Também guarda a parte TAXA FIXA com recursos do Tesouro, para checagem.
    """
    if F_PSI.exists() and not refazer:
        return pd.read_csv(F_PSI)
    parts = []
    for prefix, vcol in [("bndes_operacoes_nao_automaticas", "valor_contratado_reais"),
                         ("bndes_operacoes_indiretas_automaticas", "valor_da_operacao_em_reais")]:
        for ch in pd.read_csv(latest(prefix, "csv"), sep=";", encoding="latin-1", dtype=str, chunksize=500_000,
                              keep_default_na=False, usecols=["uf", "data_da_contratacao", vcol, "custo_financeiro",
                                                              "fonte_de_recurso_desembolsos", "modalidade_de_apoio",
                                                              "natureza_do_cliente"]):
            ano = pd.to_numeric(ch["data_da_contratacao"].str[:4], errors="coerce")
            reemb = ch["modalidade_de_apoio"].str.strip().str.upper().eq("REEMBOLSÁVEL")
            ch = ch[ano.isin(ANOS_PSI) & reemb]
            if ch.empty:
                continue
            cf = ch["custo_financeiro"].str.strip().str.upper()
            uf = ch["uf"].str.strip().str.upper()
            v = to_number(ch[vcol]).fillna(0)
            fixa = cf.eq("TAXA FIXA")
            parts.append(pd.DataFrame({
                "uf": uf.where(uf.isin(UFS), "IE (não atribuível)"), "base": prefix.replace("bndes_operacoes_", ""),
                "publico": ch["natureza_do_cliente"].str.strip().str.upper().str.contains("PÚBLICA|PUBLICA", na=False),
                "valor": v, "valor_taxa_fixa": v.where(fixa, 0),
                "valor_taxa_fixa_tesouro": v.where(fixa & ch["fonte_de_recurso_desembolsos"].str.upper().str.contains("TESOURO"), 0),
            }).groupby(["uf", "base", "publico"]).sum())
    out = pd.concat(parts).groupby(level=[0, 1, 2]).sum().reset_index()
    out.to_csv(F_PSI, index=False, encoding="utf-8")
    return out


def psi_por_uf(ex: pd.DataFrame) -> pd.Series:
    emp = ex[~ex["publico"] & ex["uf"].isin(UFS)].groupby("uf")[["valor", "valor_taxa_fixa"]].sum()
    return (100 * emp["valor_taxa_fixa"] / emp["valor"]).rename("exp_psi_1214")


def estudo_evento_psi(p: pd.DataFrame, reps: int, base: int = PSI_BASE, fim: int = PSI_FIM) -> pd.DataFrame:
    """Coeficientes ano a ano de (exposição ao PSI / 10) × ano, relativos ao ano-base, com bootstrap da média pós-choque."""
    d = p[p["ano"].between(PSI_INI, fim)].copy()
    d["psi10"] = d["exp_psi_1214"] / 10
    anos = [a for a in sorted(d["ano"].unique()) if a != base]
    xs = []
    for a in anos:
        d[f"psi_x_{a}"] = d["psi10"] * (d["ano"] == a)
        xs.append(f"psi_x_{a}")
    pos = [x for x in xs if int(x[-4:]) > base]
    pre = [x for x in xs if int(x[-4:]) < base]
    out = []
    for y in ("ln_desembolso_real", "ln_emprego", "ln_pib_real", "ln_pib_volume"):
        r = twfe(d, y, xs)
        g = d["uf"].nunique()
        w = np.ones(len(pos)) / len(pos)
        m = float(r.params[pos] @ w)
        se_m = float(np.sqrt(w @ r.cov.loc[pos, pos].values @ w))
        R = np.array([w[pos.index(x)] if x in pos else 0.0 for x in xs])
        pb = boot_p(d, y, xs, ["uf", "ano"], R, reps)
        Rpre = np.zeros((len(pre), len(xs)))
        for i, x in enumerate(pre):
            Rpre[i, xs.index(x)] = 1
        pb_pre = boot_p(d, y, xs, ["uf", "ano"], Rpre, reps)
        wald_pre = r.wald_test(formula=", ".join(f"{x} = 0" for x in pre))
        comum = {"y": y, "media_pos": m, "media_pos_se": se_m, "media_pos_p": 2 * stats.t.sf(abs(m / se_m), df=g - 1),
                 "media_pos_p_boot": pb, "p_pre": float(wald_pre.pval), "p_pre_boot": pb_pre, "fim": fim, "base": base}
        for x in xs:
            out.append({**comum, "ano": int(x[-4:]), "b": r.params[x], "se": r.std_errors[x], "p": r.pvalues[x]})
        out.append({**comum, "ano": base, "b": 0.0, "se": 0.0, "p": np.nan})
    return pd.DataFrame(out).sort_values(["y", "ano"])


# ----------------------------------------------------------------------------- relatório
def _p(x: float) -> str:
    return "—" if pd.isna(x) else ("< 0,001" if x < 0.001 else _br(x, 3))


def _pct(b: float, casas: int = 2) -> str:
    return f"{'+' if b >= 0 else '−'}{_br(abs(100 * b), casas)}%"


G_UF = 27  # grupos do erro-padrão agrupado


def ic95(b: float, se: float, g: int = G_UF) -> tuple[float, float]:
    """Intervalo de 95% com o erro-padrão agrupado por UF e o valor crítico t com g − 1 graus de liberdade.

    R-01 (T-13): "não se distingue de zero" não é "efeito zero". O intervalo mostra que tamanhos de efeito
    ainda são compatíveis com os dados. É aproximado (o p de referência continua sendo o do bootstrap).
    """
    if pd.isna(b) or pd.isna(se):
        return (np.nan, np.nan)
    t = stats.t.ppf(0.975, g - 1)
    return (b - t * se, b + t * se)


def _ic_txt(b: float, se: float, pct: bool = True) -> str:
    lo, hi = ic95(b, se)
    if pd.isna(lo):
        return "—"
    f = (lambda x: _pct(x)) if pct else (lambda x: _br(x, 3))
    return f"[{f(lo)}; {f(hi)}]"


def veredito(p_boot: float, p_holm: float, contrario: bool = False) -> str:
    if contrario and p_holm < 0.05:
        return "passa em Holm, mas com sinal **contrário** ao que o desenho precisa (ver seção 4)"
    if contrario and p_boot < 0.05:
        return "sinal **contrário** ao que o desenho precisa (ver seção 4)"
    if p_holm < 0.05:
        return "**associação** (sobrevive a Holm)"
    if p_boot < 0.05:
        return "sinal fraco (só sem correção)"
    return "não se distingue de zero"


def relatorio(t: pd.DataFrame, fam: pd.DataFrame, info4: dict, ex6: dict, es: pd.DataFrame, psi: pd.Series,
              ex_psi: pd.DataFrame, reps: int, info7: dict, info5: dict) -> str:
    hoje = dt.date.today().isoformat()
    f = fam.set_index("id")

    def lin(i: str) -> str:
        r = f.loc[i]
        ic = _ic_txt(r["b"], r["se"], pct=not str(i).startswith("H6"))
        return f"| {r['rotulo']} | {r['efeito']} | {ic} | {_p(r['p_boot'])} | {_p(r['p_holm'])} | {veredito(r['p_boot'], r['p_holm'], bool(r['contrario']))} |"

    h4 = t[t["hipotese"] == "H4"].set_index("id")
    h5 = t[t["hipotese"] == "H5"].set_index("id")
    h6 = t[t["hipotese"] == "H6"].set_index("id")
    es_m = es[es["base"] == PSI_BASE].drop_duplicates("y").set_index("y")
    emp_ex = ex_psi[~ex_psi["publico"]]
    tot, ie = emp_ex["valor"].sum(), emp_ex.loc[~emp_ex["uf"].isin(UFS), "valor"].sum()
    fixa_tes = emp_ex["valor_taxa_fixa_tesouro"].sum() / emp_ex["valor_taxa_fixa"].sum()
    psi_s = psi.sort_values()

    L = [f"# T-25 e T-26: hipóteses alternativas H4 a H8 (D-016, D-025) e estudo de evento do PSI (D-017)", "",
         f"> Gerado por `src/hypotheses.py` em {hoje}. **Tudo é ASSOCIAÇÃO**, menos o estudo de evento, que só "
         "poderia ser lido como causal se passasse nos testes, e **não passa** (seção 4). "
         f"Erros agrupados por UF; p-valor principal = wild cluster bootstrap por UF ({_br(reps)} repetições), como na T-10.", "",
         "## Resumo em uma tela", "",
         "Cada linha é o teste principal de uma hipótese. Duas colunas de p-valor:", "",
         "- **p (bootstrap):** chance de ver um número tão grande quanto o nosso se o efeito verdadeiro fosse zero. Abaixo de 0,05 costuma-se dizer \"estatisticamente diferente de zero\".",
         f"- **p (Holm):** o mesmo p-valor corrigido porque fizemos **{len(fam)} testes** ao mesmo tempo (as hipóteses deste relatório mais H1 e H2 da T-10). "
         "Analogia: quem compra muitos bilhetes de rifa tem muito mais chance de ganhar algum por puro acaso. Holm sobe a régua de cada teste para compensar. "
         "Só chamamos de associação o que passa nesta régua.",
         "- **IC 95%:** o intervalo de valores compatíveis com os dados (erro-padrão agrupado por UF, valor crítico t com 26 graus de liberdade). "
         "\"Não se distingue de zero\" quer dizer que o intervalo inclui o zero, e não que o efeito seja zero: o intervalo mostra até onde um efeito "
         "positivo ou negativo ainda caberia nos dados. Quando o p do bootstrap e o intervalo discordam perto de 0,05, vale o bootstrap.", "",
         "| Hipótese (resultado) | O que o número diz | IC 95% | p (bootstrap) | p (Holm) | Leitura |", "|---|---|---|---|---|---|"]
    L += [lin(i) for i in fam["id"]]
    h1 = f.loc["H1-pib"]
    lo1, hi1 = ic95(h1["b"], h1["se"])
    L += ["", "**Em uma frase:** " + frase_resumo(fam), "",
          f"**O que o resultado sem associação permite dizer.** Na H1, o intervalo do emprego vai de {_pct(lo1)} a {_pct(hi1)} por 1 p.p. do PIB desembolsado. "
          f"Os dados são compatíveis com um efeito pequeno nos dois sentidos, mas tornam pouco plausível um efeito acima de {_pct(hi1)} no emprego do estado. "
          "É isso que \"não aparece\" quer dizer neste relatório: não um zero provado, e sim um efeito que, se existe, cabe dentro desse intervalo.", "",
          "**Como contar na banca:** \"Testamos, com regras registradas antes de rodar, vários lugares onde o efeito do BNDES poderia estar escondido "
          "(setor, PIB por trabalhador, salário, porte da empresa, anos de crise e o fim do PSI medido pela exposição à taxa fixa). "
          "O que encontramos de mais claro não é sobre emprego, e sim sobre **para onde o dinheiro vai**.\" Ver a seção 3.", ""]

    # ---------- H4
    p4 = h4.loc["H4"]
    L += ["## 1. H4: setor (o emprego do setor financiado cresce?)", "",
          "**Pergunta.** Talvez o BNDES não mexa no emprego total do estado, mas mexa no emprego **do setor que recebeu o dinheiro**. "
          "Analogia: avaliar uma campanha de marketing pelas vendas do produto anunciado, e não pelo faturamento da empresa inteira.", "",
          "**Como.** Painel UF × setor × ano. Desembolso do setor no estado (em % do PIB do estado, defasagens 0 a 4) contra o crescimento do emprego formal do mesmo setor. "
          "Efeito fixo de UF × setor (cada setor de cada estado comparado com ele mesmo) e de setor × ano (tira o ciclo nacional de cada setor, por exemplo o boom da construção).", "",
          "**Setores.** As seções da CNAE (a classificação oficial de atividades do IBGE, com letras de A a U). O BNDES usa 44 subsetores próprios; o de-para oficial do BNDES "
          "liga cada um a códigos CNAE. Quando um subsetor do BNDES cobre mais de uma seção, as seções foram fundidas nos dois lados, para que o dinheiro e o emprego falem do mesmo setor. "
          f"Fusões: {'; '.join(info4['fusoes']) or 'nenhuma'}. Resultado: {len(info4['setores'])} setores: "
          + ", ".join(f"{s} ({'/'.join(NOME_SECAO[c] for c in s.split('+'))})" for s in info4["setores"]) + ".", "",
          f"**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB do estado desembolsado num setor está associado a um emprego **{_pct(p4['b'])}** "
          f"nesse setor (p bootstrap = {_p(p4['p_boot'])}). " + leitura_simples(p4["p_boot"]), "",
          "| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |", "|---|---|---|---|---|---|"]
    for i, r in h4.iterrows():
        L.append(f"| {r['especificacao']} | {_br(r['n'])} | {_pct(r['b'])} | {_br(100 * r['se'], 2)} | {_p(r['p'])} | {_p(r['p_boot'])} |")
    cp = info4["coef_principal"]
    L += ["", "Coeficientes por defasagem (principal): " + "; ".join(f"t−{k}: {_pct(v)}" for k, v in enumerate(cp)) + ".", "",
          "**Checagens.**",
          f"- Grade completa: {_br(info4['grade'])} células (27 UFs × {len(info4['setores'])} setores × 22 anos); {_br(info4['entidades'])} pares UF × setor na amostra principal; N = {_br(info4['n_principal'])}.",
          f"- Desembolso por setor somado = desembolso do painel UF × ano? {'sim' if abs(info4['soma_setor_vs_painel'] + info4['bndes_sem_mapa_valor'] - info4['painel_desemb']) < 1e3 else 'NÃO'} "
          f"(R$ {_br(info4['soma_setor_vs_painel'] / 1e9, 1)} bi nos setores; R$ {_br(info4['bndes_sem_mapa_valor'] / 1e9, 1)} bi sem setor no de-para: {info4['sem_mapa_bndes'] or 'nenhum'}).",
          f"- Empregos da RAIS sem setor (divisão sem seção): {_br(info4['rais_sem_setor'])} vínculos-ano.",
          f"- Células com emprego zero (sem crescimento calculável, ficam fora): {_br(info4['celulas_emprego_zero'])}.",
          f"- O estimador por projeções alternadas (usado no bootstrap) reproduz o PanelOLS: diferença máxima de {info4['fwl_max_dif']:.1e} nos coeficientes.", "",
          "**Limites.** (1) O desembolso é registrado pelo setor do cliente; uma fábrica pode comprar caminhões, e o emprego gerado pode estar em outro setor. "
          "(2) Setores pequenos em estados pequenos oscilam muito de um ano para outro; a linha \"≥ 1.000 empregos\" mostra se isso pesa. "
          "(3) A RAIS de 2002 a 2005 usa a CNAE antiga, convertida com pesos de 2006 (T-05); a amostra começa em 2006.", ""]

    # ---------- H5
    L += ["## 2. H5: PIB estadual por trabalhador formal (a produção do estado cresce mais que o emprego?)", "",
          "**Pergunta.** O crédito pode financiar máquinas que aumentam a produção **sem** contratar mais gente. Se for isso, o emprego não muda, mas o PIB do estado por trabalhador formal sobe.", "",
          "**O que o indicador mede, e o que não mede.** É o PIB do estado inteiro dividido pelo emprego formal do estado inteiro. Não é a produtividade das empresas "
          "financiadas pelo BNDES: o numerador inclui toda a produção (também a informal e a de empresas sem crédito do banco), e o denominador só o emprego com carteira. "
          "Serve como indicador agregado e aproximado. Um resultado aqui diria que o estado produz mais por trabalhador formal, e não que os clientes do BNDES ficaram mais produtivos.", "",
          "**Como.** Mesmo modelo da D-005 (efeitos fixos de UF e de ano, defasagens 0 a 4, desembolso em % do PIB), trocando o resultado por **PIB por trabalhador formal**. "
          "Pela D-017, sempre com as duas medidas de PIB lado a lado: deflacionado pelo IPCA (principal) e em volume (produção física).", "",
          "| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |", "|---|---|---|---|---|---|"]
    for i, r in h5[~h5.index.str.startswith("H5-sal")].iterrows():
        L.append(f"| {r['especificacao']} | {_br(r['n'])} | {_pct(r['b'])} | {_br(100 * r['se'], 2)} | {_p(r['p'])} | {_p(r['p_boot'])} |")
    hs = h5.loc["H5-sal"]
    L += ["", f"**Resultado (ASSOCIAÇÃO).** IPCA: {_pct(h5.loc['H5-ipca', 'b'])} (p bootstrap {_p(h5.loc['H5-ipca', 'p_boot'])}). "
          f"Volume: {_pct(h5.loc['H5-vol', 'b'])} (p bootstrap {_p(h5.loc['H5-vol', 'p_boot'])}). "
          "Como o emprego (H1) não se distingue de zero, o PIB por trabalhador praticamente repete o PIB (H2): o pequeno sinal no PIB em volume reaparece aqui, e nada no IPCA. "
          "Nenhuma das duas medidas se distingue de zero.", "",
          "### 2b. H5 salário (T-29, D-027)", "",
          "**Pergunta.** Se o crédito deixa as empresas mais produtivas, parte disso pode aparecer no **salário**, mesmo sem mais vagas. Também é uma média do estado, e não dos clientes do BNDES.", "",
          "**Medida.** O **salário médio mensal** publicado pelo IBGE no CEMPRE (Cadastro Central de Empresas; variável 10143; tabela 1685 para 2006–2021 e 9509 para 2022–2023), "
          "levado a R$ de 2024 pelo IPCA médio do ano (D-007). O IBGE calcula essa média dividindo a massa salarial do ano pelo número médio de assalariados e por 13 (inclui o 13º). "
          "A D-027 trocou a razão anual da D-020 por esta medida porque é a que qualquer leitor confere no SIDRA. Mesmo modelo da D-005. "
          "O CEMPRE inclui administração pública e entidades sem fins lucrativos, como a RAIS.", "",
          "| Especificação | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |", "|---|---|---|---|---|---|"]
    for i, r in h5[h5.index.str.startswith("H5-sal")].iterrows():
        L.append(f"| {r['especificacao']} | {_br(r['n'])} | {_pct(r['b'])} | {_br(100 * r['se'], 2)} | {_p(r['p'])} | {_p(r['p_boot'])} |")
    ro = info5["ro_2023"]
    L += ["", f"**Resultado (ASSOCIAÇÃO).** Somando os 5 anos, 1 p.p. do PIB desembolsado está associado a um salário médio real **{_pct(hs['b'])}** "
          f"(p bootstrap {_p(hs['p_boot'])}). "
          + ("É diferente de zero no bootstrap; veja no resumo se sobrevive a Holm. " if hs["p_boot"] < 0.05 else
             "Não dá para distinguir de zero: o crédito também não aparece no salário. ")
          + f"Até 2021, sem a quebra: {_pct(h5.loc['H5-sal-2021', 'b'])} (p bootstrap {_p(h5.loc['H5-sal-2021', 'p_boot'])}).", "",
          "**Checagens.**",
          f"- 27 UFs × 18 anos (2006–2023) do CEMPRE, sem célula em sigilo; {info5['sem_par']} UF-ano do painel sem salário em 2006–2023.",
          f"- A fórmula do IBGE (salários ÷ assalariado médio ÷ 13) reproduz a variável 10143: diferença máxima de {_br(100 * info5['dif_ibge_max'], 4)}% (só arredondamento).",
          f"- Exemplo: RO, 2023: salário médio mensal do IBGE R$ {_br(ro['salario_medio_mensal'], 2)}; a razão antiga da D-020 dividida por 12 daria R$ {_br(ro['razao_d020_mensal'], 2)}. "
          f"As variações anuais das duas medidas têm correlação de {_br(info5['corr_dlog_d020'], 2)}.",
          f"- Mediana entre as UFs do salário real: R$ {_br(info5['br_sal_2006'], 0)} em 2006 e R$ {_br(info5['br_sal_2023'], 0)} em 2023 (R$ de 2024).", "",
          "**Quebra de 2022.** O CEMPRE mudou de metodologia em 2022 (nova tabela, 9509) e, em 2023, o setor público passou a declarar pelo eSocial. "
          "O degrau atinge todos os estados no mesmo ano, e o efeito fixo de ano o absorve; o que sobra (o degrau ser diferente entre estados) é o que a versão até 2021 testa. "
          "2002–2005 não foram reconstruídos (D-027).", ""]

    # ---------- H6
    L += ["## 3. H6: focalização (para onde vai o dinheiro?)", "",
          "**Pergunta.** O BNDES empresta mais para estados mais pobres (papel de desenvolvimento regional) ou para os que já são ricos e crescem (onde há mais projetos)? "
          "Isso importa para ler a H1: se o crédito segue o crescimento, a associação com emprego fica contaminada; se não segue, não encontrar associação é mais informativo.", "",
          "**Como.** Uma regressão do desembolso real por habitante (em log) de cada estado em cada ano contra: PIB por habitante do ano anterior (em log), "
          "crescimento médio do emprego e do PIB nos 3 anos anteriores, e a região (Sudeste como referência). Efeito fixo de ano (tira o \"tamanho do BNDES\" em cada ano). "
          "Uma segunda versão compara cada estado com ele mesmo (efeito fixo de UF; aí a região sai, porque não muda no tempo).", "",
          "| Versão | Variável | Unidade | Coeficiente | EP | p (EP agrupado) | p (bootstrap) |", "|---|---|---|---|---|---|---|"]
    for i, r in h6.iterrows():
        b = "—" if pd.isna(r["b"]) else _br(r["b"], 3)
        se = "—" if pd.isna(r["se"]) else _br(r["se"], 3)
        L.append(f"| {r['especificacao']} | {r['variavel']} | {r['unidade']} | {b} | {se} | {_p(r['p'])} | {_p(r['p_boot'])} |")
    L += ["", "**Como ler.** Na versão principal o resultado está em log: um coeficiente de 0,5 na região significa cerca de "
          "e^0,5 − 1 ≈ 65% a mais de desembolso por habitante do que o Sudeste, com o mesmo PIB por habitante e o mesmo crescimento passado. "
          "No PIB por habitante, o coeficiente é uma elasticidade: 1,0 = um estado 10% mais rico recebe 10% a mais por habitante.", "",
          f"R² da versão principal: {_br(ex6['r2'], 2)}. Desembolso médio: R$ {_br(ex6['media_pc'], 0)} por habitante por ano (R$ de 2024).", "",
          leitura_h6(h6), ""]

    # ---------- D-017
    L += ["## 4. D-017: estudo de evento pela exposição prévia à taxa fixa (proxy do PSI)", "",
          "**Em uma frase.** Este exercício mede a exposição de cada estado a contratos de taxa fixa em 2012–2014, e não a participação no PSI. "
          "A taxa fixa é o melhor indicador aproximado do programa nas bases públicas, mas também inclui contratos fora dele. "
          "Por isso, nenhuma diferença encontrada aqui pode ser atribuída ao PSI como mecanismo.", "",
          "**Pergunta.** O desenho causal da D-005 (troca TJLP→TLP em 2018) não teve primeiro estágio: o crédito não caiu mais onde a TJLP pesava mais (T-10). "
          "A D-017 manda testar outro choque: o **fim do PSI** (Programa de Sustentação do Investimento), que emprestava a **taxa fixa** subsidiada e encolheu a partir de 2015. "
          "Se a taxa fixa medir bem o PSI, os estados que dependiam mais dela em 2012–2014 deveriam ter perdido mais crédito depois.", "",
          f"**Exposição.** % do valor contratado em 2012–2014 com custo financeiro TAXA FIXA (reembolsável, clientes não públicos, como na dependência de TJLP). "
          f"Varia de {_br(psi_s.iloc[0], 1)}% ({psi_s.index[0]}) a {_br(psi_s.iloc[-1], 1)}% ({psi_s.index[-1]}); mediana {_br(psi_s.median(), 1)}%. "
          f"Valor contratado no período: R$ {_br(tot / 1e9, 1)} bi, dos quais R$ {_br(ie / 1e9, 1)} bi com UF `IE` (fora, D-011). "
          f"Checagem do rótulo \"PSI\": {_br(100 * fixa_tes, 1)}% do valor em taxa fixa veio de recursos do Tesouro, que é como o PSI era financiado. "
          "A taxa fixa **não é sinônimo** de PSI: cerca de um quarto dela veio de outras fontes e pode estar fora do programa. É a melhor marca disponível nas bases públicas (D-017).", "",
          f"**Como.** ln(resultado) = Σ θ_ano · (exposição/10) · 1[ano] + efeitos fixos de UF e de ano; base = {PSI_BASE} (último ano em que o PSI podia contratar: o prazo geral acabou em 31/12/2015, pela Lei 12.096; ver T-24); janela {PSI_INI}–{PSI_FIM}. "
          "Cada θ diz quanto um estado com +10 p.p. de exposição se afastou, naquele ano, do que era no ano-base, em relação aos menos expostos. "
          f"**Primeiro estágio** = o crédito cair mais nos estados mais expostos depois de {PSI_BASE}. Sem isso, não há canal para levar o choque ao emprego.", "",
          "| Ano-base | Resultado | Média dos θ depois do ano-base (+10 p.p. de exposição à taxa fixa) | IC 95% | p (EP agrupado) | p (bootstrap) | Tendência antes do ano-base: p (Wald) | p (bootstrap) |",
          "|---|---|---|---|---|---|---|---|"]
    for base in (PSI_BASE, PSI_BASE_ALT):
        eb = es[es["base"] == base].drop_duplicates("y").set_index("y")
        for y in ("ln_desembolso_real", "ln_emprego", "ln_pib_real", "ln_pib_volume"):
            r = eb.loc[y]
            rot = f"{base}" + (" (principal)" if base == PSI_BASE else " (robustez)")
            L.append(f"| {rot} | {ROT_ES[y]} | {_pct(r['media_pos'])} | {_ic_txt(r['media_pos'], r['media_pos_se'])} | {_p(r['media_pos_p'])} | {_p(r['media_pos_p_boot'])} | {_p(r['p_pre'])} | {_p(r['p_pre_boot'])} |")
    L += ["", leitura_psi(es_m, es), "", "Gráfico: `outputs/figures/t25_evento_psi.png` (com as eras da linha do tempo ao fundo).", ""]

    L += secao_h7(t, info7) + secao_h8(t)

    # ---------- Holm
    L += ["## 7. A família de testes e a correção de Holm", "",
          f"Família = o teste principal de cada pergunta: H1 e H2 (T-10, p do bootstrap de lá), H4, H5 (PIB por trabalhador nas duas medidas e salário, T-29), H6 (três variáveis contínuas e a região em conjunto), "
          f"H7 (MPME e grandes), H8 (interação com a crise; fase 2, D-025) e D-017 (primeiro estágio, emprego e as duas medidas de PIB). Total: {len(fam)} testes. As especificações de robustez **não** entram na família: "
          "elas servem para ver se o teste principal é frágil, não para dar mais chances de achar algo.", "",
          f"Holm, em uma frase: ordena os p-valores do menor para o maior e multiplica o 1º pelo número de testes ({len(fam)}), o 2º por {len(fam) - 1}, e assim por diante, sem deixar a ordem inverter.", ""]

    # ---------- premissas etc.
    L += ["## 8. Premissas, falhas e limites", "",
          "1. **ASSOCIAÇÃO em tudo.** O BNDES escolhe onde emprestar; nenhum desses coeficientes diz \"o crédito causou\".",
          "2. **H4:** o setor do crédito é o do cliente, não o do emprego gerado; fusões de seções para casar as duas classificações (listadas acima).",
          "3. **H5:** o salário (T-29) é o salário médio mensal do CEMPRE, que mede outra população que a RAIS (unidades locais do cadastro do IBGE) e começa em 2006; 2022–2023 são quebra. O PIB por trabalhador usa o emprego **formal** no denominador; mudanças na formalização mexem no indicador. "
          "As versões até 2021 evitam a quebra da RAIS (D-013).",
          "4. **H6:** crescimento passado medido como média de 3 anos (t−1 a t−3) para não depender de um ano atípico. Escolha nossa; o PIB por habitante usa a população projetada (D-015).",
          f"5. **D-017:** taxa fixa como indicador aproximado do PSI (mede exposição à taxa fixa, não ao programa); ano-base {PSI_BASE} (robustez: {PSI_BASE_ALT}). O fim do PSI coincide com a recessão de 2015–2016 e com a TLP em 2018, então o pós-choque mistura eventos. "
          "A linha do tempo (T-24) mostra esses marcos.",
          "6. **H7:** na base mensal, o setor público entra como \"grande\" (na base de operações, cerca de 18% do porte grande é setor público); "
          "a robustez com a base de operações sem setor público mostra o tamanho disso. O porte é o informado pelo BNDES na liberação.",
          "7. **H8:** só 4 anos de crise (2009, 2015, 2016, 2020; D-022) e 27 UFs: pouca informação para separar o efeito da crise. "
          "A pandemia (2020) é uma crise de outra natureza; a versão sem 2020 mostra se ela domina o resultado.",
          "8. **Bootstrap:** 27 grupos; o teste conjunto (Wald) com poucos grupos tende a rejeitar demais, por isso o bootstrap é o p de referência.",
          "9. **Não rejeitar não é provar zero (R-01).** Os intervalos de 95% do resumo usam o erro-padrão agrupado com valor crítico t; são aproximados e servem para mostrar o tamanho dos efeitos que os dados ainda admitem.", "",
          "## 9. Decisões já tomadas e pendências", "",
          f"- **Ano-base do PSI (D-021):** {PSI_BASE} como principal e {PSI_BASE_ALT} como robustez.",
          "- **Salário da H5 (D-020, D-027):** salário médio mensal do CEMPRE (variável 10143), 2006–2023, com versão até 2021; rodado na T-29.",
          "- **Desenho da fase 2 (D-025):** H7 pela base mensal, H8 como interação com o ano de crise, uma família de Holm só.", ""]
    return "\n".join(L)


ROT_Y = {"dlog_emprego": "emprego formal", "dlog_pib_real": "PIB real (IPCA)", "dlog_pib_volume": "PIB em volume"}


def _tab_rob(d: pd.DataFrame) -> list[str]:
    L = ["| Especificação | Parte | N | Efeito acumulado | EP | p (EP agrupado) | p (bootstrap) |", "|---|---|---|---|---|---|---|"]
    for _, r in d.iterrows():
        L.append(f"| {r['especificacao']} | {r['variavel']} | {_br(r['n'])} | {_pct(r['b'])} | {_br(100 * r['se'], 2)} | {_p(r['p'])} | {_p(r['p_boot'])} |")
    return L


def secao_h7(t: pd.DataFrame, info7: dict) -> list[str]:
    """Seção do relatório para a H7 (porte), com leitura gerada a partir dos números."""
    h = t[t["hipotese"] == "H7"].set_index("id")
    m, g, dif = h.loc["H7-mpme"], h.loc["H7-grande"], h.loc["H7-dif"]
    def frase(r, quem):
        sig = r["p_boot"] < 0.05
        return (f"{quem}: {_pct(r['b'])} de emprego por 1 p.p. do PIB, somando 5 anos (p bootstrap {_p(r['p_boot'])}; "
                + ("diferente de zero no bootstrap" if sig else "não dá para distinguir de zero") + ")")
    ops = h[h["especificacao"].str.contains("operações")]
    L = ["## 5. H7: porte (o crédito a micro, pequenas e médias empresas pesa diferente?)", "",
         "**Pergunta.** Talvez o crédito a empresas menores, que dependem mais de financiamento, apareça no emprego, e o crédito a grandes, não. "
         "Analogia: R$ 1 milhão para uma padaria que quer abrir outra loja tende a virar contratação; para uma siderúrgica, pode virar só uma máquina nova.", "",
         "**Como (D-025).** O mesmo modelo da H1 (efeitos fixos de UF e de ano, defasagens de 0 a 4), mas com o desembolso separado em dois: MPME "
         "(micro, pequena e média) e grandes, cada um em % do PIB do estado, no mesmo modelo. Base mensal (a mesma da H1): "
         + ("MPME + grandes = exatamente o desembolso da H1 (diferença de menos de R$ 0,01 por UF-ano). " if info7["dif_max_painel"] < 0.01
            else f"ATENÇÃO: MPME + grandes difere do desembolso da H1 em até R$ {_br(info7['dif_max_painel'], 0)} por UF-ano. ")
         + f"As MPMEs ficam com {_br(info7['mpme_pct'], 1)}% do valor de 2002 a 2023.", "",
         f"**Resultado (ASSOCIAÇÃO).** Crédito a {frase(m, 'MPME')}; crédito a {frase(g, 'grandes')}. "
         f"Diferença entre os dois: {_pct(dif['b'])} (p bootstrap {_p(dif['p_boot'])}).", ""]
    L += _tab_rob(h.reset_index())
    if len(ops):
        L += ["", f"Na base de operações sem o setor público (robustez), as MPMEs ficam com {_br(info7['ops']['mpme_pct'], 1)}% do valor; "
              "o valor fica no ano do contrato, não no da liberação."]
    nulos = m["p_boot"] >= 0.05 and g["p_boot"] >= 0.05
    vol = h.loc["H7-vol-grande"] if "H7-vol-grande" in h.index else None
    if nulos:
        txt = ("**Leitura.** Nenhum dos dois tipos de crédito acompanha o emprego do estado, e a diferença entre eles também não se distingue de zero. "
               "Ou seja, a falta de associação na H1 não vem de uma parte que puxa para cima e outra que puxa para baixo. O resultado vale também até 2021 e na base de operações "
               "sem o setor público.")
    else:
        txt = ("**Leitura.** Um dos dois tipos de crédito se distingue de zero no bootstrap: é ali que o efeito estaria escondido (associação; veja no resumo "
               "se sobrevive a Holm).")
    if vol is not None and vol["p_boot"] < 0.05:
        txt += (f" Nas robustezes, o pequeno sinal do PIB em volume que já aparecia na H2 vem do crédito a grandes ({_pct(vol['b'])}, p bootstrap "
                f"{_p(vol['p_boot'])}); é robustez, fora da família de Holm.")
    L += ["", txt, ""]
    return L


def secao_h8(t: pd.DataFrame) -> list[str]:
    """Seção do relatório para a H8 (crise)."""
    h = t[t["hipotese"] == "H8"].set_index("id")
    r, base = h.loc["H8"], h.loc["H8-base"]
    sig = r["p_boot"] < 0.05
    L = ["## 6. H8: amortecedor de crise (o crédito segura o emprego nos anos ruins?)", "",
         "**Pergunta.** Talvez o crédito do BNDES não mude o emprego em anos normais, mas ajude a segurar empregos quando a economia cai. "
         "Analogia: um seguro que não faz diferença no dia a dia, só no acidente.", "",
         f"**Como (D-025).** O modelo da H1 mais a interação de cada defasagem do desembolso com o ano de queda do PIB anual ({', '.join(map(str, QUEDA_PIB_IBGE))}; D-022). "
         "O efeito fixo de ano já tira a queda geral daquele ano; a interação pergunta se, **dentro** do ano de crise, os estados que tinham recebido mais crédito "
         "perderam menos emprego. O teste é a soma das 5 interações.", "",
         f"**Resultado (ASSOCIAÇÃO).** No ano de crise, a associação entre o crédito dos 5 anos anteriores e o emprego muda em {_pct(r['b'])} "
         f"por 1 p.p. do PIB, em relação a anos normais (p bootstrap {_p(r['p_boot'])}). "
         + ("O sinal é negativo, o oposto de um amortecedor (um amortecedor daria um número positivo: mais crédito, menos emprego perdido). " if r["b"] < 0 else "")
         + ("É diferente de zero no bootstrap; veja no resumo se sobrevive a Holm. " if sig else "Não dá para distinguir de zero: não há sinal de amortecedor. ")
         + f"Em anos normais, a associação é {_pct(base['b'])} (p bootstrap {_p(base['p_boot'])}).", ""]
    L += _tab_rob(h.reset_index())
    L += ["", "A linha \"anos normais\" é o efeito acumulado fora da crise no mesmo modelo; a linha \"interação\" é o que muda no ano de crise.", ""]
    return L


ROT_ES = {"ln_desembolso_real": "Desembolso real (primeiro estágio)", "ln_emprego": "Emprego formal",
          "ln_pib_real": "PIB real (IPCA)", "ln_pib_volume": "PIB em volume"}


def leitura_simples(p: float) -> str:
    if p < 0.05:
        return "É diferente de zero no teste confiável (bootstrap); veja se sobrevive a Holm no resumo."
    return "Não dá para distinguir de zero: mesmo olhando o setor que recebeu o dinheiro, o emprego não acompanha o crédito."


def leitura_h6(h6: pd.DataFrame) -> str:
    """Texto da H6 a partir dos números (sem afirmar causalidade)."""
    def sig(r) -> bool:
        return r["p_boot"] < 0.05
    r, e, g = h6.loc["H6:ln_pib_pc_l1"], h6.loc["H6:cresc_emp_3a"], h6.loc["H6:cresc_pib_3a"]
    L = ["**Leitura (ASSOCIAÇÃO).**"]
    L.append(f"(1) **Renda:** entre estados, o desembolso por habitante não acompanha o PIB por habitante (elasticidade {_br(r['b'], 2)}, p {_p(r['p_boot'])})"
             + (f": não há evidência de que o BNDES empreste mais, por pessoa, aos estados mais ricos ou aos mais pobres (IC 95% da elasticidade: {_ic_txt(r['b'], r['se'], pct=False)}). "
                "O intervalo é largo, então isso não prova que a renda não pese." if not sig(r) else "."))
    regs = [k for k in h6.index if k.startswith("H6:reg_")]
    partes = []
    for k in regs:
        x = h6.loc[k]
        partes.append(f"{x['unidade'].split(' vs')[0]} {_pct(np.exp(x['b']) - 1, 0)} (p {_p(x['p_boot'])})")
    L.append(f"(2) **Região:** o que separa os estados é a região (teste conjunto: p {_p(h6.loc['H6:regiao', 'p_boot'])}). "
             f"Diferença de desembolso por habitante em relação ao Sudeste, com renda e crescimento iguais: {'; '.join(partes)}. "
             "O Sul é o caso mais nítido.")
    L.append(f"(3) **Crescimento passado:** estados cujo PIB cresceu mais nos 3 anos anteriores recebem mais "
             f"({_pct(g['b'], 1)} de desembolso por habitante para cada 1 p.p. de crescimento médio, p {_p(g['p_boot'])}); o emprego passado não pesa (p {_p(e['p_boot'])}). "
             "Esse sinal não passa na correção de Holm, mas aponta na direção que preocupa: o crédito tende a ir para onde a economia já estava acelerando.")
    if "H6-uf:ln_pib_pc_l1" in h6.index:
        u = h6.loc["H6:ln_pib_pc_l1".replace("H6:", "H6-uf:")]
        L.append(f"(4) **Dentro do mesmo estado:** em anos em que o estado está mais rico do que o normal para ele, recebe mais crédito por habitante "
                 f"(elasticidade {_br(u['b'], 2)}, p {_p(u['p_boot'])}). É coerente com o item 3: o crédito acompanha o ciclo do estado (associação; a direção não é testada). "
                 "Isso **não** entra na família de Holm (é robustez).")
    L.append("**Por que importa para a H1:** se o crédito vai para onde a economia já ia bem, uma associação positiva com emprego seria suspeita; "
             "não encontrar associação mesmo assim é coerente com o resultado da H1, embora não prove que o efeito seja zero.")
    return "\n\n".join(L)


def leitura_psi(es_m: pd.DataFrame, es: pd.DataFrame) -> str:
    """Texto do estudo de evento do PSI. O primeiro estágio esperado é NEGATIVO (mais exposto -> perde mais crédito)."""
    fs = es_m.loc["ln_desembolso_real"]
    base = int(fs["base"])
    if fs["media_pos"] < 0 and fs["media_pos_p_boot"] < 0.05:
        t = f"**Há primeiro estágio:** depois de {base}, estados com +10 p.p. de exposição tiveram desembolso {_pct(fs['media_pos'], 1)} em média. "
        if fs["p_pre_boot"] < 0.05:
            t += f"Mas as tendências antes de {base} **não** são paralelas, então nem esse primeiro estágio é limpo. "
        return t + "Para emprego e PIB, veja a tabela: só seria causal com tendências paralelas também nesses resultados."
    co = es[(es["y"] == "ln_desembolso_real") & (es["base"] == base)].set_index("ano")["b"]
    tarde = co.loc[[a for a in co.index if a >= 2020]].mean()
    meio = co.loc[[a for a in co.index if base < a < 2020]].mean()
    t = (f"**Não há primeiro estágio na direção esperada.** O desenho precisa que os estados mais expostos à taxa fixa percam **mais** crédito quando o PSI acaba. "
         f"Aconteceu o contrário ou nada: a média depois de {base} é {_pct(fs['media_pos'], 1)} (p bootstrap {_p(fs['media_pos_p_boot'])}). "
         f"Ano a ano, a diferença entre os grupos é pequena e imprecisa de {base + 1} a 2019 (média {_pct(meio, 1)}), e os mais expostos só se descolam **para cima** em 2020–2023 "
         f"(média {_pct(tarde, 1)}), na era da pandemia, que não tem a ver com o PSI. ")
    if base == 2015:
        t += ("Com ano-base 2015 o número fica maior porque 2015 já foi um ano de queda para os mais expostos (o PSI encolheu antes de acabar): "
              "comparar com um ano ruim faz todo o resto parecer melhor. Por isso mostramos também o ano-base 2014. ")
    t += ("Conclusão: como na TJLP→TLP, a queda do crédito do BNDES depois de 2015 foi geral e fica no efeito de ano. "
          "Como a exposição é à taxa fixa, e não ao PSI, a leitura vale para a taxa fixa como indicador aproximado do programa. "
          "**Nenhum resultado desta seção pode ser lido como causal**, nem atribuído ao PSI como mecanismo (D-017).")
    return t


def frase_resumo(fam: pd.DataFrame) -> str:
    ok = fam[(fam["p_holm"] < 0.05) & ~fam["contrario"]]
    if ok.empty:
        return "nenhum teste sobrevive à correção de Holm: depois de olhar setor, PIB por trabalhador e a exposição à taxa fixa, continuamos sem associação robusta do crédito do BNDES com emprego ou produção."
    t = "na direção que a hipótese previa, sobrevive à correção de Holm só: " + "; ".join(ok["rotulo"]) + ". Nenhum teste sobre emprego e produção passa na correção (não passar não é o mesmo que provar efeito zero; ver os intervalos)"
    contra = fam[fam["contrario"]]
    if not contra.empty:
        passa = (contra["p_holm"] < 0.05).any()
        t += (", e o primeiro estágio da exposição à taxa fixa (proxy do PSI) tem o sinal contrário ao que o desenho precisa"
              + (" (ele também passa em Holm, mas por isso mesmo derruba o desenho, em vez de apoiá-lo)" if passa else ""))
    return t + "."


# ----------------------------------------------------------------------------- família
def familia(t: pd.DataFrame, es: pd.DataFrame) -> pd.DataFrame:
    t10 = pd.read_csv(F_T10).set_index("id")
    linhas = []
    for i, rot in [("H1-pib", "H1 emprego formal (T-10)"), ("H2-pib", "H2 PIB real, IPCA (T-10)"), ("H2-vol", "H2 PIB em volume (T-10)")]:
        r = t10.loc[i]
        linhas.append({"id": i, "rotulo": rot, "efeito": f"{_pct(r['soma'])} por 1 p.p. do PIB, 5 anos", "p_boot": r["soma_p_boot"], "b": r["soma"], "se": r["soma_se"]})
    tt = t.set_index("id")
    for i, rot in [("H4", "H4 emprego do setor financiado"), ("H5-ipca", "H5 PIB estadual (IPCA) por trabalhador formal"), ("H5-vol", "H5 PIB estadual em volume por trabalhador formal"),
                   ("H5-sal", "H5 salário médio mensal real (CEMPRE)")]:
        r = tt.loc[i]
        linhas.append({"id": i, "rotulo": rot, "efeito": f"{_pct(r['b'])} por 1 p.p. do PIB, 5 anos", "p_boot": r["p_boot"], "b": r["b"], "se": r["se"]})
    for i, rot in [("H6:ln_pib_pc_l1", "H6 PIB por habitante (ano anterior)"), ("H6:cresc_emp_3a", "H6 crescimento passado do emprego"),
                   ("H6:cresc_pib_3a", "H6 crescimento passado do PIB"), ("H6:regiao", "H6 região (4 regiões vs Sudeste)")]:
        r = tt.loc[i]
        ef = "teste conjunto" if pd.isna(r["b"]) else f"{_br(r['b'], 3)} ({r['unidade']})"
        linhas.append({"id": i, "rotulo": rot, "efeito": ef, "p_boot": r["p_boot"], "b": r["b"], "se": r["se"]})
    for i, rot, ef in [("H7-mpme", "H7 emprego: crédito a MPME", "por 1 p.p. do PIB, 5 anos"),
                       ("H7-grande", "H7 emprego: crédito a grandes", "por 1 p.p. do PIB, 5 anos"),
                       ("H8", "H8 emprego: diferença no ano de crise", "no ano de crise vs anos normais, por 1 p.p. do PIB, 5 anos")]:
        r = tt.loc[i]
        linhas.append({"id": i, "rotulo": rot, "efeito": f"{_pct(r['b'])} {ef}", "p_boot": r["p_boot"], "b": r["b"], "se": r["se"]})
    em = es[es["base"] == PSI_BASE].drop_duplicates("y").set_index("y")
    for y, rot in [("ln_desembolso_real", "D-017 taxa fixa (proxy do PSI): desembolso (1º estágio)"), ("ln_emprego", "D-017 taxa fixa (proxy do PSI): emprego"),
                   ("ln_pib_real", "D-017 taxa fixa (proxy do PSI): PIB (IPCA)"), ("ln_pib_volume", "D-017 taxa fixa (proxy do PSI): PIB em volume")]:
        r = em.loc[y]
        linhas.append({"id": f"PSI:{y}", "rotulo": rot, "efeito": f"{_pct(r['media_pos'])} após {int(r['base'])} por +10 p.p. de exposição à taxa fixa",
                       "p_boot": r["media_pos_p_boot"], "b": r["media_pos"], "se": r["media_pos_se"]})
    f = pd.DataFrame(linhas)
    f["p_holm"] = holm(f.set_index("id")["p_boot"]).to_numpy()
    ics = [ic95(b, se) for b, se in zip(f["b"], f["se"])]
    f["ic_lo"], f["ic_hi"] = [x[0] for x in ics], [x[1] for x in ics]
    # o primeiro estágio do PSI precisa ser NEGATIVO; positivo é o contrário do desenho
    f["contrario"] = (f["id"] == "PSI:ln_desembolso_real") & (f["b"] > 0)
    return f


# ----------------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reps", type=int, default=9999)
    ap.add_argument("--refazer-psi", action="store_true")
    a = ap.parse_args(argv)

    p = carrega()
    ex_psi = exposicao_psi(a.refazer_psi)
    psi = psi_por_uf(ex_psi)
    assert set(psi.index) == set(UFS)
    p = p.merge(psi.rename_axis("uf").reset_index(), on="uf", how="left", validate="many_to_one")

    print("H4 setor...", flush=True)
    t4, info4 = h4_setor(p, a.reps)
    print("H5 PIB por trabalhador...", flush=True)
    t5 = h5_produtividade(p, a.reps)
    print("H5 salário (T-29)...", flush=True)
    t5s, info5 = h5_salario(p, a.reps)
    print("H6 focalização...", flush=True)
    t6, ex6 = h6_focalizacao(p, a.reps)
    print("H7 porte e H8 crise (T-26)...", flush=True)
    t7, info7 = h7_porte(p, a.reps, boot_p)
    t8 = h8_crise(p, a.reps, boot_p)
    print("D-017 PSI...", flush=True)
    es = pd.concat([estudo_evento_psi(p, a.reps, PSI_BASE), estudo_evento_psi(p, a.reps, PSI_BASE_ALT)], ignore_index=True)
    t = pd.concat([t4, t5, t5s, t6, t7, t8], ignore_index=True)
    fam = familia(t, es)

    out = pd.concat([t.assign(tipo="hipotese"),
                     fam.assign(tipo="familia_holm", hipotese=fam["id"].str.split(r"[-:]").str[0]),
                     es.assign(tipo="evento_psi", hipotese="D-017")], ignore_index=True)
    out.to_csv(OUT_CSV, index=False, encoding="utf-8")
    OUT_MD.write_text(relatorio(t, fam, info4, ex6, es, psi, ex_psi, a.reps, info7, info5), encoding="utf-8")
    # o console do Windows (cp1252) não imprime "−"; troca o caractere só na tela
    print(fam[["rotulo", "efeito", "p_boot", "p_holm"]].to_string().encode("ascii", "replace").decode())
    print(f"ok: {OUT_MD.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
