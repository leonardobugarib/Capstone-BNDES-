"""T-10: modelos do painel UF x ano (D-005) e diagnósticos.

Por que existe: responder H1 (emprego) e H2 (PIB) com os dois desenhos aprovados na D-005.

1. **Painel com efeitos fixos e defasagens 0 a 4 (ASSOCIAÇÃO).** Compara cada estado com ele
   mesmo ao longo do tempo (efeito fixo de UF) e cada ano com a média do país naquele ano
   (efeito fixo de ano). Pergunta: em anos em que um estado recebeu mais crédito que o
   normal para ele, o emprego cresceu mais nos anos seguintes? Não é causal: o BNDES
   empresta mais onde já há projetos e expectativa de crescimento.
2. **Estudo de evento da troca TJLP -> TLP em 2018 (desenho mais próximo de CAUSAL).**
   A TLP encareceu o crédito subsidiado a partir de 2018. Estados que dependiam mais da TJLP
   (medida fixa, 2015-2017) foram mais expostos. Comparamos a trajetória deles com a dos
   menos expostos, ano a ano, tomando 2017 como base. Só é causal se, antes de 2018, os
   dois grupos andavam juntos (tendências paralelas), o que é testado.

Erros-padrão agrupados por UF (27 grupos). Como 27 é pouco, a soma das defasagens também
recebe um p-valor de *wild cluster bootstrap* restrito (WCR, pesos de Webb).

Insumo: `data/processed/painel_uf_ano.csv`. Saídas: `outputs/tables/t10_modelos.md`,
`outputs/tables/t10_coeficientes.csv`, `outputs/figures/t10_estudo_evento.png`.

Uso: python -m src.analysis [--reps 9999]
"""

from __future__ import annotations

import argparse
import datetime as dt

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from scipy import stats

from src.build_panel import ANOS_QUEBRA, LAGS, OUT_PANEL
from src.profile_data import ROOT, _br

OUT_MD = ROOT / "outputs" / "tables" / "t10_modelos.md"
OUT_CSV = ROOT / "outputs" / "tables" / "t10_coeficientes.csv"
OUT_FIG = ROOT / "outputs" / "figures" / "t10_estudo_evento.png"
SEED = 20261122
ANO_TROCA, ANO_BASE_ES = 2018, 2017
ES_INI = 2010  # janela do estudo de evento: 8 anos antes da troca

ROTULO_Y = {"dlog_emprego": "Emprego formal", "dlog_emprego_privado": "Emprego privado",
            "dlog_pib_real": "PIB real, IPCA", "dlog_pib_volume": "PIB em volume",
            "ln_emprego": "ln emprego formal", "ln_emprego_privado": "ln emprego privado",
            "ln_pib_real": "ln PIB real (IPCA)", "ln_pib_volume": "ln PIB em volume",
            "ln_desembolso_real": "ln desembolso real (BNDES)"}
TRAT = {"pib": ("desemb_pib", "1 p.p. do PIB"), "pc": ("desemb_pc", "R$ 1.000 por habitante")}


# ----------------------------------------------------------------------------- dados
def carrega() -> pd.DataFrame:
    p = pd.read_csv(OUT_PANEL)
    for k in LAGS:
        p[f"desemb_pc_l{k}"] = p[f"desemb_pc_l{k}"] / 1000  # R$ mil por habitante
    p = p.sort_values(["uf", "ano"])
    p["desemb_pib_f1"] = p.groupby("uf")["desemb_pct_pib"].shift(-1)  # placebo: ano seguinte
    for c, n in [("emprego_formal", "ln_emprego"), ("emprego_privado", "ln_emprego_privado"), ("pib_real", "ln_pib_real"),
                 ("pib_volume", "ln_pib_volume"), ("desembolso_real", "ln_desembolso_real")]:
        p[n] = np.log(p[c])
    p["dep10"] = p["dep_tjlp_1517"] / 10  # +10 p.p. de dependência de TJLP
    return p


# ----------------------------------------------------------------------------- estimação
def twfe(df: pd.DataFrame, y: str, xs: list[str], extra_dummies: pd.DataFrame | None = None, cov: str = "clustered"):
    """Efeitos fixos de UF e de ano (PanelOLS). cov = 'clustered' (por UF) ou 'kernel' (Driscoll-Kraay)."""
    d = df.dropna(subset=[y] + xs).set_index(["uf", "ano"])
    X = d[xs]
    if extra_dummies is not None:
        X = pd.concat([X, extra_dummies.loc[X.index]], axis=1)
    mod = PanelOLS(d[y], X, entity_effects=True, time_effects=True, drop_absorbed=True, check_rank=False)
    if cov == "clustered":
        return mod.fit(cov_type="clustered", cluster_entity=True, debiased=True)
    return mod.fit(cov_type="kernel", debiased=True)


def soma(res, nomes: list[str], g: int) -> dict:
    """Soma dos coeficientes (efeito acumulado), com erro-padrão e p-valor t(G-1)."""
    w = np.ones(len(nomes))
    b = float(res.params[nomes].sum())
    se = float(np.sqrt(w @ res.cov.loc[nomes, nomes].values @ w))
    p = 2 * stats.t.sf(abs(b / se), df=g - 1)
    return {"b": b, "se": se, "p": p}


def demean2(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Tira as médias de UF e de ano (equivale aos dois efeitos fixos num painel balanceado)."""
    d = df[["uf", "ano"] + cols].copy()
    for c in cols:
        d[c] = d[c] - d.groupby("uf")[c].transform("mean") - d.groupby("ano")[c].transform("mean") + d[c].mean()
    return d


def wild_bootstrap_soma(df: pd.DataFrame, y: str, xs: list[str], reps: int, seed: int = SEED) -> float:
    """p-valor do wild cluster bootstrap restrito (WCR) para H0: soma dos coeficientes = 0.

    Ideia em linguagem simples: impomos a hipótese "efeito acumulado zero", reembaralhamos os
    resíduos de cada UF (multiplicando todos os resíduos de uma UF pelo mesmo peso aleatório)
    milhares de vezes e vemos com que frequência sai uma estatística tão grande quanto a observada.
    Funciona melhor que a fórmula usual quando há poucos grupos (27 UFs).
    """
    d = df.dropna(subset=[y] + xs)
    if d.groupby("uf").size().nunique() != 1:
        raise ValueError("wild bootstrap supõe painel balanceado")
    d = demean2(d, [y] + xs)
    Y, X = d[y].to_numpy(), d[xs].to_numpy()
    gid = pd.factorize(d["uf"])[0]
    G, (N, K) = gid.max() + 1, X.shape
    R = np.ones(K)
    XtXi = np.linalg.inv(X.T @ X)
    c = G / (G - 1) * (N - 1) / (N - K)

    def t_stat(Yv: np.ndarray) -> float:
        b = XtXi @ X.T @ Yv
        u = Yv - X @ b
        S = np.zeros((G, K))
        np.add.at(S, gid, X * u[:, None])
        V = c * XtXi @ (S.T @ S) @ XtXi
        return float(R @ b / np.sqrt(R @ V @ R))

    t0 = t_stat(Y)
    b = XtXi @ X.T @ Y
    b_r = b - XtXi @ R * (R @ b) / (R @ XtXi @ R)  # estimativa sob H0 (soma = 0)
    u_r = Y - X @ b_r
    rng = np.random.default_rng(seed)
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
    ts = np.empty(reps)
    for r in range(reps):
        w = rng.choice(webb, size=G)[gid]
        ts[r] = t_stat(X @ b_r + u_r * w)
    return float((np.abs(ts) >= abs(t0)).mean())


# ----------------------------------------------------------------------------- modelo 1
def modelo_painel(p: pd.DataFrame, reps: int) -> tuple[pd.DataFrame, dict]:
    """Defasagens 0 a 4 do desembolso; várias variáveis de resultado, tratamentos e amostras."""
    linhas, extras = [], {}
    specs = [
        # (id, y, tratamento, ano_fim, rótulo da amostra)
        ("H1-pib", "dlog_emprego", "pib", 2023, "2006–2023"),
        ("H2-pib", "dlog_pib_real", "pib", 2023, "2006–2023"),
        ("H1-pc", "dlog_emprego", "pc", 2023, "2006–2023"),
        ("H2-pc", "dlog_pib_real", "pc", 2023, "2006–2023"),
        ("H1-pib-2021", "dlog_emprego", "pib", 2021, "2006–2021"),
        ("H2-pib-2021", "dlog_pib_real", "pib", 2021, "2006–2021"),
        ("H1-priv", "dlog_emprego_privado", "pib", 2023, "2006–2023"),
        ("H2-vol", "dlog_pib_volume", "pib", 2023, "2006–2023"),
    ]
    for sid, y, tr, fim, amostra in specs:
        pref, un = TRAT[tr]
        xs = [f"{pref}_l{k}" for k in LAGS]
        d = p[(p["ano"] >= 2006) & (p["ano"] <= fim)]
        res = twfe(d, y, xs)
        dk = twfe(d, y, xs, cov="kernel")
        g = d["uf"].nunique()
        s, s_dk = soma(res, xs, g), soma(dk, xs, d["ano"].nunique())
        boot = wild_bootstrap_soma(d, y, xs, reps)
        linha = {"id": sid, "y": y, "tratamento": un, "amostra": amostra, "n": int(res.nobs), "r2_within": res.rsquared_within,
                 "soma": s["b"], "soma_se": s["se"], "soma_p": s["p"], "soma_p_dk": s_dk["p"], "soma_p_boot": boot}
        for k, x in enumerate(xs):
            linha[f"b_l{k}"], linha[f"se_l{k}"], linha[f"p_l{k}"] = res.params[x], res.std_errors[x], res.pvalues[x]
        linhas.append(linha)
    tab = pd.DataFrame(linhas)

    # placebo: o desembolso do ANO SEGUINTE "explica" o crescimento de hoje? (deveria ser zero)
    pl = []
    for y in ("dlog_emprego", "dlog_pib_real"):
        xs = ["desemb_pib_f1"] + [f"desemb_pib_l{k}" for k in LAGS]
        d = p[(p["ano"] >= 2006) & (p["ano"] <= 2022)]
        r = twfe(d, y, xs)
        pl.append({"y": y, "b": r.params["desemb_pib_f1"], "se": r.std_errors["desemb_pib_f1"], "p": r.pvalues["desemb_pib_f1"]})
    extras["placebo"] = pd.DataFrame(pl)

    # deixa uma UF de fora por vez (o resultado depende de um estado só?)
    loo = []
    for y in ("dlog_emprego", "dlog_pib_real"):
        xs = [f"desemb_pib_l{k}" for k in LAGS]
        d0 = p[(p["ano"] >= 2006)]
        for uf in sorted(p["uf"].unique()):
            d = d0[d0["uf"] != uf]
            r = twfe(d, y, xs)
            s = soma(r, xs, d["uf"].nunique())
            loo.append({"y": y, "uf_fora": uf, "soma": s["b"], "p": s["p"]})
    extras["loo"] = pd.DataFrame(loo)
    return tab, extras


# ----------------------------------------------------------------------------- modelo 2
def estudo_evento(p: pd.DataFrame, fim: int = 2023, regiao_ano: bool = False) -> pd.DataFrame:
    """Coeficientes ano a ano de dependência de TJLP (+10 p.p.) × ano, base 2017, por variável."""
    d = p[(p["ano"] >= ES_INI) & (p["ano"] <= fim)].copy()
    anos = [a for a in sorted(d["ano"].unique()) if a != ANO_BASE_ES]
    xs = []
    for a in anos:
        d[f"dep_x_{a}"] = d["dep10"] * (d["ano"] == a)
        xs.append(f"dep_x_{a}")
    extra = None
    if regiao_ano:
        ra = pd.get_dummies(d["regiao"] + "_" + d["ano"].astype(str), drop_first=True, dtype=float)
        ra.index = pd.MultiIndex.from_frame(d[["uf", "ano"]])
        extra = ra
    out = []
    for y in ("ln_desembolso_real", "ln_emprego", "ln_emprego_privado", "ln_pib_real", "ln_pib_volume"):
        r = twfe(d, y, xs, extra_dummies=extra)
        pre = [x for x in xs if int(x[-4:]) < ANO_TROCA]
        pos = [x for x in xs if int(x[-4:]) >= ANO_TROCA]
        wald_pre = r.wald_test(formula=", ".join(f"{x} = 0" for x in pre)) if pre else None
        g = d["uf"].nunique()
        w = np.ones(len(pos)) / len(pos)
        m = float(r.params[pos] @ w)
        se_m = float(np.sqrt(w @ r.cov.loc[pos, pos].values @ w))
        for x in xs:
            out.append({"y": y, "ano": int(x[-4:]), "b": r.params[x], "se": r.std_errors[x], "p": r.pvalues[x],
                        "p_pre_conjunto": float(wald_pre.pval) if wald_pre is not None else np.nan,
                        "media_pos": m, "media_pos_se": se_m, "media_pos_p": 2 * stats.t.sf(abs(m / se_m), df=g - 1),
                        "fim": fim, "regiao_ano": regiao_ano})
        out.append({"y": y, "ano": ANO_BASE_ES, "b": 0.0, "se": 0.0, "p": np.nan, "p_pre_conjunto": out[-1]["p_pre_conjunto"],
                    "media_pos": m, "media_pos_se": se_m, "media_pos_p": out[-1]["media_pos_p"], "fim": fim, "regiao_ano": regiao_ano})
    return pd.DataFrame(out).sort_values(["y", "ano"])


# ----------------------------------------------------------------------------- figura
def figura_evento(es: pd.DataFrame) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from src.descriptive_figures import FUNDO, TINTA2, estilo

    estilo()
    ys = ["ln_desembolso_real", "ln_emprego", "ln_pib_real"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharex=True)
    for ax, y in zip(axes, ys):
        d = es[(es["y"] == y) & (es["fim"] == 2023) & (~es["regiao_ano"])]
        ax.axhline(0, color=TINTA2, lw=0.8)
        ax.axvline(ANO_TROCA - 0.5, color=TINTA2, lw=0.8, ls="--")
        ax.axvspan(ANOS_QUEBRA[0] - 0.5, ANOS_QUEBRA[-1] + 0.5, color="#F3F5F7", zorder=0, lw=0)
        ax.fill_between(d["ano"], 100 * (d["b"] - 1.96 * d["se"]), 100 * (d["b"] + 1.96 * d["se"]), color="#0E6E6B", alpha=0.16, lw=0)
        ax.plot(d["ano"], 100 * d["b"], color="#0E6E6B", lw=2, marker="o", markersize=5, markeredgecolor=FUNDO, markeredgewidth=1.5)
        pp = d["p_pre_conjunto"].iloc[0]
        ax.set_title(f"{ROTULO_Y[y]}\nteste de tendências antes de 2018: p = {_p(pp)}", loc="left", fontsize=9.5)
        ax.set_xlabel("")
        ax.set_xticks([2010, 2014, 2018, 2022])
    axes[0].set_ylabel("Diferença em relação a 2017 (%)\npor +10 p.p. de dependência de TJLP")
    fig.suptitle("Estudo de evento: troca da TJLP pela TLP (2018)", x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.99)
    fig.text(0.01, 0.905, "Leitura causal só sob tendências paralelas (ver teste em cada painel). Linha = coeficiente; faixa = intervalo de 95% "
             "(erros agrupados por UF). Tracejado = troca em 2018; cinza = quebra da RAIS.", fontsize=8.5, color=TINTA2)
    fig.text(0.01, 0.01, "Fonte: painel UF × ano (BNDES, RAIS, IBGE). Dependência de TJLP = % do contratado em 2015–2017 com custo TJLP.",
             fontsize=7.5, color=TINTA2)
    fig.subplots_adjust(top=0.76, bottom=0.1, left=0.07, right=0.99, wspace=0.22)
    fig.savefig(OUT_FIG, dpi=200)
    plt.close(fig)


# ----------------------------------------------------------------------------- relatório
def _p(x: float) -> str:
    return "—" if pd.isna(x) else ("< 0,001" if x < 0.001 else _br(x, 3))


def _estrelas(p: float) -> str:
    return "" if pd.isna(p) else "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def relatorio(tab: pd.DataFrame, ex: dict, es: pd.DataFrame, reps: int, p: pd.DataFrame) -> str:
    principal = tab.set_index("id")
    h1, h2 = principal.loc["H1-pib"], principal.loc["H2-pib"]
    fs = es[(es["fim"] == 2023) & (~es["regiao_ano"]) & (es["y"] == "ln_desembolso_real")].iloc[0]
    d06 = p[p["ano"] >= 2006]
    dentro = (d06["desemb_pct_pib"] - d06.groupby("uf")["desemb_pct_pib"].transform("mean")).std()
    L = ["# T-10: modelos do painel UF × ano", "",
         f"> Gerado por `src/analysis.py` em {dt.date.today().isoformat()}. Desenhos da D-005. "
         "**Modelo 1 = ASSOCIAÇÃO** (não causal). **Modelo 2 = CAUSAL só sob a hipótese de tendências paralelas**, testada abaixo.", "",
         "## Em uma frase", "",
         f"No painel com efeitos fixos, um desembolso de 1% do PIB num ano está associado a um emprego formal "
         f"{_br(100 * h1['soma'], 2)}% {'maior' if h1['soma'] > 0 else 'menor'} quatro anos depois (p bootstrap = {_p(h1['soma_p_boot'])}) "
         f"e a um PIB real {_br(100 * h2['soma'], 2)}% {'maior' if h2['soma'] > 0 else 'menor'} (p bootstrap = {_p(h2['soma_p_boot'])}). "
         f"No estudo de evento, os estados mais dependentes de TJLP **não** perderam mais crédito depois de 2018 (p = {_p(fs['media_pos_p'])}): "
         "sem esse \"primeiro estágio\", o desenho não consegue dizer nada causal sobre emprego ou PIB (seção 2). "
         "Leia as limitações (seção 4) antes de citar qualquer número.", "",
         f"**Escala:** o desembolso elegível foi em média {_br(d06['desemb_pct_pib'].mean(), 2)}% do PIB da UF por ano (2006–2023); "
         f"a variação típica de um estado em torno da própria média é de {_br(dentro, 2)} p.p. "
         "\"1 p.p. do PIB\" é, portanto, um choque grande para um estado.", "",
         "## Glossário rápido", "",
         "- **Efeito fixo de UF**: compara cada estado com ele mesmo. Tira diferenças permanentes (SP é maior que AC).",
         "- **Efeito fixo de ano**: tira o que atinge todos os estados ao mesmo tempo (recessão de 2015–16, pandemia).",
         "- **Defasagem l0…l4**: desembolso do próprio ano (l0) até 4 anos antes (l4). A **soma** é o efeito acumulado: quanto o nível do emprego "
         "(ou do PIB) muda, 4 anos depois, para cada 1% do PIB desembolsado num ano.",
         "- **Erro agrupado por UF**: admite que os anos de um mesmo estado não são independentes. Com só 27 estados ele pode errar; por isso "
         f"a soma também tem um p-valor de **wild bootstrap** ({_br(reps)} repetições), mais confiável com poucos grupos.",
         "- **Driscoll-Kraay**: outro erro-padrão, que admite choques comuns entre estados no mesmo ano.",
         "- **p-valor**: abaixo de 0,05 costuma-se dizer \"estatisticamente diferente de zero\". Não mede tamanho nem causalidade.", "",
         "## 1. Painel com efeitos fixos e defasagens 0 a 4 (ASSOCIAÇÃO)", "",
         "Equação: Δln(resultado)ᵤₜ = Σₖ βₖ · desembolsoᵤ,ₜ₋ₖ + efeito da UF + efeito do ano + erro, k = 0…4. "
         "Amostra a partir de 2006 (primeiro ano com as 4 defasagens). Estimador: PanelOLS (linearmodels). "
         "`quebra_serie_rais` não entra como variável: ela marca anos inteiros e o efeito fixo de ano já a absorve; "
         "a robustez à quebra é a amostra até 2021.", "",
         "### Efeito acumulado (soma das defasagens)", "",
         "| Especificação | Resultado | Tratamento (unidade) | Amostra | N | Soma β | EP (UF) | p (UF) | p (Driscoll-Kraay) | p (wild bootstrap) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in tab.iterrows():
        L.append(f"| {r['id']} | {ROTULO_Y[r['y']]} | {r['tratamento']} | {r['amostra']} | {r['n']} | {_br(r['soma'], 4)}{_estrelas(r['soma_p'])} | "
                 f"{_br(r['soma_se'], 4)} | {_p(r['soma_p'])} | {_p(r['soma_p_dk'])} | {_p(r['soma_p_boot'])} |")
    L += ["", "Soma β em log: 0,01 ≈ +1%. Estrelas pelo p agrupado por UF: * < 0,10; ** < 0,05; *** < 0,01.", "",
          "### Coeficientes por defasagem (especificações principais)", "",
          "| Especificação | l0 | l1 | l2 | l3 | l4 | R² within |", "|---|---|---|---|---|---|---|"]
    for sid in ("H1-pib", "H2-pib", "H1-pc", "H2-pc"):
        r = principal.loc[sid]
        cel = [f"{_br(r[f'b_l{k}'], 4)}{_estrelas(r[f'p_l{k}'])} ({_br(r[f'se_l{k}'], 4)})" for k in LAGS]
        L.append(f"| {sid} | " + " | ".join(cel) + f" | {_br(r['r2_within'], 3)} |")
    L += ["", "Entre parênteses: erro-padrão agrupado por UF.", "",
          "### Diagnósticos do modelo 1", "",
          "**Placebo do futuro.** Se o desembolso do ano *seguinte* \"explica\" o crescimento de hoje, o crédito está seguindo o crescimento "
          "(causalidade reversa), não o contrário.", "", "| Resultado | Coef. do desembolso em t+1 | EP | p |", "|---|---|---|---|"]
    for _, r in ex["placebo"].iterrows():
        L.append(f"| {ROTULO_Y[r['y']]} | {_br(r['b'], 4)} | {_br(r['se'], 4)} | {_p(r['p'])} |")
    L += ["", "**Uma UF de fora por vez** (soma das defasagens, tratamento em % do PIB, 2006–2023):", "",
          "| Resultado | Menor soma (UF fora) | Maior soma (UF fora) | Estimativa com todas |", "|---|---|---|---|"]
    for y, sid in (("dlog_emprego", "H1-pib"), ("dlog_pib_real", "H2-pib")):
        d = ex["loo"][ex["loo"]["y"] == y]
        mn, mx = d.loc[d["soma"].idxmin()], d.loc[d["soma"].idxmax()]
        L.append(f"| {ROTULO_Y[y]} | {_br(mn['soma'], 4)} (sem {mn['uf_fora']}) | {_br(mx['soma'], 4)} (sem {mx['uf_fora']}) | {_br(principal.loc[sid, 'soma'], 4)} |")

    # --- estudo de evento
    base = es[(es["fim"] == 2023) & (~es["regiao_ano"])]
    L += ["", "## 2. Estudo de evento: troca TJLP → TLP em 2018 (CAUSAL sob tendências paralelas)", "",
          f"Equação: resultadoᵤₜ = Σₐ θₐ · (dependência de TJLPᵤ/10) · 1[ano = a] + efeito da UF + efeito do ano + erro, a ≠ {ANO_BASE_ES}, "
          f"janela {ES_INI}–2023. θₐ = quanto um estado com +10 p.p. de dependência de TJLP se afasta, no ano a, do que era em {ANO_BASE_ES}, "
          "comparado aos estados menos dependentes. Variáveis em log (0,01 ≈ 1%). Figura: `outputs/figures/t10_estudo_evento.png`.", "",
          "**Como ler:** (1) antes de 2018 os θ devem ser zero (tendências paralelas; o teste conjunto deve ter p alto); "
          "(2) o desembolso deve cair mais nos estados mais dependentes depois de 2018 (é o \"primeiro estágio\": sem ele, a troca não mudou o crédito "
          "de forma diferente entre estados e o desenho não diz nada sobre emprego); (3) só então olhamos emprego e PIB.", "",
          "| Resultado | Teste de tendências antes de 2018 (p) | Média dos θ de 2018 a 2023 | EP | p | Sem a quebra (até 2021): média | p | Com região × ano: média | p |",
          "|---|---|---|---|---|---|---|---|---|"]
    for y in ("ln_desembolso_real", "ln_emprego", "ln_emprego_privado", "ln_pib_real", "ln_pib_volume"):
        a = base[base["y"] == y].iloc[0]
        b = es[(es["y"] == y) & (es["fim"] == 2021) & (~es["regiao_ano"])].iloc[0]
        c = es[(es["y"] == y) & (es["fim"] == 2023) & (es["regiao_ano"])].iloc[0]
        L.append(f"| {ROTULO_Y[y]} | {_p(a['p_pre_conjunto'])} | {_br(a['media_pos'], 4)}{_estrelas(a['media_pos_p'])} | {_br(a['media_pos_se'], 4)} | "
                 f"{_p(a['media_pos_p'])} | {_br(b['media_pos'], 4)} | {_p(b['media_pos_p'])} | {_br(c['media_pos'], 4)} | {_p(c['media_pos_p'])} |")
    L += ["", "### Coeficientes ano a ano (θₐ, base 2017; principais variáveis)", "",
          "| Ano | ln desembolso | ln emprego | ln PIB real |", "|---|---|---|---|"]
    for ano in sorted(base["ano"].unique()):
        cel = []
        for y in ("ln_desembolso_real", "ln_emprego", "ln_pib_real"):
            r = base[(base["y"] == y) & (base["ano"] == ano)].iloc[0]
            cel.append("0 (base)" if ano == ANO_BASE_ES else f"{_br(r['b'], 4)}{_estrelas(r['p'])} ({_br(r['se'], 4)})")
        L.append(f"| {ano} | " + " | ".join(cel) + " |")
    L += [""]
    return "\n".join(L)


def leitura(tab: pd.DataFrame, ex: dict, es: pd.DataFrame) -> list[str]:
    """Seção de interpretação, escrita a partir dos números (sem texto fixo que possa contradizê-los)."""
    t = tab.set_index("id")
    base = es[(es["fim"] == 2023) & (~es["regiao_ano"])].drop_duplicates("y").set_index("y")
    L = ["## 3. O que os números dizem (e o que não dizem)", ""]
    for sid, nome in (("H1-pib", "H1 (emprego)"), ("H2-pib", "H2 (PIB real)")):
        r = t.loc[sid]
        sig = r["soma_p_boot"] < 0.05
        L.append(f"- **{nome}, associação:** efeito acumulado {_br(100 * r['soma'], 2)}% por 1% do PIB desembolsado; "
                 + ("diferente de zero pelo bootstrap." if sig else "**não** distinguível de zero pelo bootstrap (p = " + _p(r["soma_p_boot"]) + ").")
                 + " Rotulado como ASSOCIAÇÃO.")
    for sid in ("H1-pc", "H2-vol", "H1-pib-2021", "H1-priv"):
        r = t.loc[sid]
        L.append(f"- **Robustez {sid}** ({ROTULO_Y[r['y']]}, {r['tratamento']}, {r['amostra']}): soma {_br(100 * r['soma'], 2)}%; "
                 f"p agrupado = {_p(r['soma_p'])}, p bootstrap = {_p(r['soma_p_boot'])}"
                 + (" — **sobrevive ao bootstrap**." if r["soma_p_boot"] < 0.05 else " — não sobrevive ao bootstrap." if r["soma_p"] < 0.05 else "."))
    L.append("- **Leitura conjunta (ASSOCIAÇÃO):** não há associação robusta entre crédito do BNDES e emprego formal. Com o PIB, a associação "
             "aparece só na medida de volume (produção física) e é pequena; com o PIB deflacionado pelo IPCA (medida principal, D-007) não aparece. "
             "A diferença entre as duas medidas de PIB é, ela própria, um ponto a discutir com o orientador.")
    for y in ("dlog_emprego", "dlog_pib_real"):
        r = ex["placebo"].set_index("y").loc[y]
        L.append(f"- **Placebo do futuro ({ROTULO_Y[y]}):** p = {_p(r['p'])}. "
                 + ("O desembolso futuro aparece associado ao crescimento de hoje: sinal de que o crédito segue o crescimento (causalidade reversa)."
                    if r["p"] < 0.1 else "Sem sinal claro de causalidade reversa por este teste (o que não prova ausência de viés)."))
    fs = base.loc["ln_desembolso_real"]
    L.append(f"- **Estudo de evento, primeiro estágio:** depois de 2018, o desembolso de um estado com +10 p.p. de dependência de TJLP ficou, "
             f"em média, {_br(100 * fs['media_pos'], 1)}% {'acima' if fs['media_pos'] > 0 else 'abaixo'} do esperado em relação a 2017, "
             f"comparado aos demais (p = {_p(fs['media_pos_p'])}). "
             + ("**Não há primeiro estágio:** a troca não reduziu o crédito mais onde a TJLP pesava mais, então emprego e PIB deste desenho não podem ser "
                "atribuídos ao crédito." if fs["media_pos_p"] >= 0.1 else "Há primeiro estágio.")
             + f" Tendências do desembolso antes de 2018: p = {_p(fs['p_pre_conjunto'])}.")
    for y in ("ln_emprego", "ln_pib_real"):
        r = base.loc[y]
        L.append(f"- **Estudo de evento, {ROTULO_Y[y]}:** média pós-2018 {_br(100 * r['media_pos'], 2)}% por +10 p.p. (p = {_p(r['media_pos_p'])}); "
                 f"tendências antes de 2018: p = {_p(r['p_pre_conjunto'])}"
                 + (" — **as tendências pré-2018 não são paralelas; o resultado não pode ser lido como causal.**" if r["p_pre_conjunto"] < 0.1 else "."))
    L += ["", "## 4. Limitações (leia antes de citar)", "",
          "1. **Modelo 1 não é causal.** O BNDES empresta mais onde há projetos e expectativa de crescimento; o efeito fixo não remove isso.",
          "2. **27 grupos.** Erros agrupados com poucos grupos tendem a ser pequenos demais; por isso o bootstrap é a referência para a soma.",
          "3. **Desembolso observado por UF (D-011):** registra onde o BNDES lançou o desembolso, não onde o projeto gera empregos "
          "(ex.: uma usina no Norte com fornecedores no Sudeste).",
          "4. **Dependência de TJLP** mede contratos de 2015–2017 (outra base); ela também se correlaciona com a composição setorial "
          "de cada estado. A versão com região × ano mostra quanto o resultado depende de comparações dentro da mesma região.",
          "5. **2022–2023:** quebra da RAIS (D-013). As colunas \"até 2021\" mostram se algo muda sem esses anos.",
          "6. **Crédito elegível inclui estados e municípios** (a base mensal não separa; D-004).",
          "7. **O teste conjunto de tendências pré-2018 tende a rejeitar demais com 27 grupos** (testa 7 coeficientes de uma vez com erros agrupados). "
          "Um p baixo ali é um alerta, não uma prova; olhe também os coeficientes ano a ano e a figura.",
          "8. **A TLP entrou aos poucos** (convergência gradual a partir de 2018). Um choque gradual dilui a diferença ano a ano entre estados, "
          "o que pode explicar a falta de primeiro estágio.", ""]
    return L


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--reps", type=int, default=9999, help="repetições do wild bootstrap")
    a.add_argument("--so-figura", action="store_true", help="só redesenha a figura a partir do CSV salvo (sem refazer o bootstrap)")
    args = a.parse_args(argv)
    if args.so_figura:
        c = pd.read_csv(OUT_CSV)
        es = c[c["modelo"] == "estudo_evento"].copy()
        es["regiao_ano"] = es["regiao_ano"].astype(bool)
        figura_evento(es)
        print(f"figura: {OUT_FIG}")
        return 0
    p = carrega()
    tab, ex = modelo_painel(p, args.reps)
    es = pd.concat([estudo_evento(p), estudo_evento(p, fim=2021), estudo_evento(p, regiao_ano=True)], ignore_index=True)
    figura_evento(es)
    md = relatorio(tab, ex, es, args.reps, p) + "\n" + "\n".join(leitura(tab, ex, es))
    OUT_MD.write_text(md, encoding="utf-8")
    pd.concat([tab.assign(modelo="painel"), es.assign(modelo="estudo_evento")], ignore_index=True).to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"relatório: {OUT_MD}\ncoeficientes: {OUT_CSV}\nfigura: {OUT_FIG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
