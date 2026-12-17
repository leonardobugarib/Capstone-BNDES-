"""Figuras do deck e do relatório (D-028), na identidade visual de `src/estilo.py`.

Cada figura diz uma coisa só. O título (a mensagem) não fica dentro da imagem: ele é escrito
a partir dos números e gravado por `estilo.registra_texto`, para o site e o deck usarem em HTML.
Assim nenhum título fica velho quando uma análise muda, e a letra do slide é a do site.

Figuras (em `site/figuras/`):
- `slide_mapa.png`: crédito por habitante por UF, 2011–2023 (DESCRITIVO);
- `slide_eras.png`: desembolso do BNDES por ano, com as eras da T-24 (DESCRITIVO);
- `slide_coeficientes.png`: as hipóteses sobre emprego, PIB e salário num eixo só (ASSOCIAÇÃO);
- `slide_custo_fases.png`: subsídio em 2011–2017 × 2018–2023, com e sem spread (DESCRITIVO);
- `slide_desempenho.png`: erro de previsão com e sem o BNDES (T-32, PREDITIVO);
- `slide_regioes.png`: fatia da população × fatia do crédito por região (DESCRITIVO).

Insumos: `data/processed/painel_uf_ano.csv`, `outputs/tables/t25_coeficientes.csv`, `t12_custo_fiscal.csv`,
`t32_desempenho.csv`, malha do IBGE. Uso: python -m src.slides_figuras
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402

from src.build_panel import OUT_PANEL  # noqa: E402
from src.estilo import COR, RAMPA, TAM, aplica, br, registra_texto, rs  # noqa: E402
from src.estilo import salva as _salva  # noqa: E402
from src.mapa_uf import REGIOES, malha_uf  # noqa: E402
from src.profile_data import ROOT  # noqa: E402
from src.timeline import carrega as carrega_eras  # noqa: E402

TAB = ROOT / "outputs" / "tables"
OUT = ROOT / "site" / "figuras"
PERIODO = (2011, 2023)
FONTE_PAINEL = "BNDES (desembolsos por UF, base mensal), RAIS/MTE, IBGE. R$ de 2024 (IPCA)."


def salva(fig, nome: str) -> None:
    _salva(fig, OUT / nome)


def bi(x: float) -> str:
    return rs(x, 0, "bi")


def painel() -> pd.DataFrame:
    return pd.read_csv(OUT_PANEL)


def eixo_limpo(ax, grade: str = "y") -> None:
    """Grade só no eixo de valor, sem a linha do eixo de categorias."""
    if grade:
        ax.grid(axis=grade, color=COR["linha"])
        ax.set_axisbelow(True)
    ax.tick_params(length=0)


# ----------------------------------------------------------------------------- 1. mapa
def credito_por_habitante(p: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """Crédito (desembolso real) por habitante em 2011–2023, por UF e por região (total ÷ população média)."""
    x = p[p["ano"].between(*PERIODO)]
    uf = x.groupby("uf")["desembolso_real"].sum() / x.groupby("uf")["populacao"].mean()
    r = x.groupby("regiao").agg(cred=("desembolso_real", "sum"))
    r["pop"] = x.groupby(["regiao", "ano"])["populacao"].sum().groupby("regiao").mean()
    r["pc"] = r["cred"] / r["pop"]
    r["fatia_cred"] = 100 * r["cred"] / r["cred"].sum()
    r["fatia_pop"] = 100 * r["pop"] / r["pop"].sum()
    return uf, r


def fig_mapa(p: pd.DataFrame) -> None:
    uf, r = credito_por_habitante(p)
    r = r.sort_values("pc", ascending=False)
    top2, ult = r.index[:2].tolist(), r.index[-1]
    vezes = r["pc"].iloc[1] / r["pc"].iloc[-1]
    g = malha_uf().merge(uf.rename("pc").rename_axis("sigla").reset_index(), on="sigla", validate="one_to_one")
    fig = plt.figure(figsize=TAM)
    ax = fig.add_axes([0.0, 0.02, 0.5, 0.96])
    limites = [0, 5000, 8000, 11000, 15000, 1e9]
    pal = RAMPA[1:]
    g.plot(ax=ax, column="pc", cmap=ListedColormap(pal), norm=BoundaryNorm(limites, len(pal)), edgecolor="white", linewidth=0.7)
    g.dissolve("reg").boundary.plot(ax=ax, color=COR["tinta"], linewidth=0.9)
    ax.axis("off")
    for _, row in g.iterrows():
        if row["sigla"] in ("SE", "AL", "PB", "RN", "DF", "ES", "RJ", "SC"):
            continue  # estados pequenos: sem rótulo
        pt = row.geometry.representative_point()
        ax.annotate(row["sigla"], (pt.x, pt.y), ha="center", va="center", fontsize=8.5, fontweight="semibold",
                    color="white" if row["pc"] >= 11000 else COR["tinta"])
    # legenda das faixas
    rot = ["até 5 mil", "5 a 8 mil", "8 a 11 mil", "11 a 15 mil", "mais de 15 mil"]
    fig.text(0.53, 0.9, "R$ por habitante", fontsize=10.5, color=COR["texto2"])
    for i, (c, t) in enumerate(zip(pal, rot)):
        y = 0.82 - 0.065 * i
        fig.patches.append(plt.Rectangle((0.53, y - 0.018), 0.016, 0.036, color=c, transform=fig.transFigure, figure=fig))
        fig.text(0.553, y, t, fontsize=10.5, va="center", color=COR["texto2"])
    # regiões à direita
    fig.text(0.72, 0.9, "Por região", fontsize=10.5, color=COR["texto2"])
    for i, (nome, x) in enumerate(r.iterrows()):
        y = 0.8 - 0.105 * i
        fig.text(0.72, y, nome, fontsize=13, va="center", color=COR["tinta"])
        fig.text(0.985, y, rs(x["pc"]), fontsize=13, fontweight="semibold", va="center", ha="right", color=COR["tinta"])
        fig.add_artist(plt.Line2D([0.72, 0.985], [y - 0.05, y - 0.05], color=COR["linha"], lw=0.8, transform=fig.transFigure))
    registra_texto("mapa", f"{top2[0]} e {top2[1]} recebem cerca de {vezes:.0f} vezes mais crédito por habitante que o {ult}",
                   f"Desembolso do BNDES por habitante, {PERIODO[0]}–{PERIODO[1]}, R$ de 2024. Análise descritiva.",
                   "BNDES (desembolsos por UF, base mensal); IBGE (Projeções da População 2024; malha estadual).")
    salva(fig, "slide_mapa.png")


# ----------------------------------------------------------------------------- 2. eras
def fig_eras(p: pd.DataFrame) -> None:
    import textwrap
    a = p.groupby("ano")["desembolso_real"].sum() / 1e9
    pico = int(a.idxmax())
    base = a.loc[2002:2006].mean()
    depois = a.loc[2017:2023].mean()
    eras = carrega_eras()
    fig, ax = plt.subplots(figsize=TAM)
    fig.subplots_adjust(left=0.08, right=0.965, top=0.8, bottom=0.1)
    for i, e in eras.reset_index(drop=True).iterrows():
        if i % 2 == 0:
            ax.axvspan(e["inicio"] - 0.5, e["fim"] + 0.5, color=COR["plano"], zorder=0, lw=0)
        larg = max(10, int(5.5 * (e["fim"] - e["inicio"] + 1)))
        ax.text((e["inicio"] + e["fim"]) / 2, a.max() * 1.15, "\n".join(textwrap.wrap(e["era"], larg, break_long_words=False)),
                ha="center", va="bottom", fontsize=9, color=COR["texto2"], linespacing=1.15, clip_on=False)
    ax.bar(a.index, a.values, color=[COR["acento"] if y == pico else COR["acento_claro"] for y in a.index], width=0.72, zorder=2)
    ax.annotate(f"{bi(a.max())}", (pico, a.max()), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10.5,
                fontweight="semibold", color=COR["tinta"])
    ax.set_xlim(2001.4, 2023.6)
    ax.set_ylim(0, a.max() * 1.1)
    ax.set_xticks(range(2002, 2024, 3))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v)))
    ax.set_ylabel("R\\$ bi de 2024")
    eixo_limpo(ax)
    registra_texto("eras", f"O crédito do BNDES multiplicou por {br(a.max() / base, 1)} até {pico} e voltou ao nível do início dos anos 2000",
                   f"Desembolso de crédito elegível por ano, Brasil, R$ bi de 2024. Média 2002–2006: {bi(base)}; pico ({pico}): {bi(a.max())}; "
                   f"média 2017–2023: {bi(depois)}. Faixas: eras de política, da linha do tempo do projeto. Análise descritiva.".replace("R\\$", "R$"),
                   "BNDES (desembolsos mensais), IPCA. Eras: linha do tempo do projeto, com fontes primárias.")
    salva(fig, "slide_eras.png")


# ----------------------------------------------------------------------------- 3. coeficientes
ROT_COEF = [("H1-pib", "Emprego formal"), ("H2-pib", "PIB real, IPCA"), ("H2-vol", "PIB em volume"),
            ("H4", "Emprego do setor financiado"), ("H5-ipca", "PIB por trabalhador formal"), ("H5-sal", "Salário médio real"),
            ("H7-mpme", "Emprego: crédito a MPME"), ("H7-grande", "Emprego: crédito a grandes"),
            ("H8", "Emprego no ano de crise")]


def fig_coeficientes() -> None:
    c = pd.read_csv(TAB / "t25_coeficientes.csv")
    f = c[c["tipo"] == "familia_holm"].set_index("id")
    d = pd.DataFrame([{"rot": r, "b": 100 * f.loc[i, "b"], "ci": 100 * (f.loc[i, "ic_hi"] - f.loc[i, "b"]), "holm": f.loc[i, "p_holm"]} for i, r in ROT_COEF])
    n_passa = int((d["holm"] < 0.05).sum())
    sinal = d.loc[(d["b"] - d["ci"] > 0) | (d["b"] + d["ci"] < 0), "rot"].tolist()
    fig, ax = plt.subplots(figsize=TAM)
    fig.subplots_adjust(left=0.27, right=0.97, top=0.95, bottom=0.13)
    y = np.arange(len(d))[::-1]
    ax.axvline(0, color=COR["tinta"], lw=1)
    for yy, (_, r) in zip(y, d.iterrows()):
        ax.plot([r["b"] - r["ci"], r["b"] + r["ci"]], [yy, yy], color=COR["acento_claro"], lw=3.5, solid_capstyle="round")
        ax.plot(r["b"], yy, "o", color=COR["acento"], markersize=7.5, markeredgecolor="white", markeredgewidth=1.2, zorder=3)
    ax.set_yticks(y, d["rot"])
    ax.set_xlabel("Efeito acumulado em 5 anos de desembolsar 1% do PIB do estado (%), com intervalo de 95%")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v)))
    ax.spines["left"].set_visible(False)
    eixo_limpo(ax, "x")
    titulo = ("Nenhuma das 9 medidas passa na régua: o crédito não aparece associado a emprego, PIB ou salário" if n_passa == 0
              else f"{n_passa} de 9 medidas passam na régua de Holm")
    registra_texto("coeficientes", titulo,
                   f"Efeito acumulado com intervalo de 95% (erro agrupado por UF, valor crítico t). Um intervalo que cruza o zero não prova efeito zero: mostra até onde o efeito ainda caberia. Régua: correção de Holm para {len(f)} testes"
                   + (f"; {', '.join(sinal)} tem sinal fraco que não passa nela" if sinal else "") + ". Associação, não causa.",
                   "Painel UF × ano 2002–2023 (BNDES, RAIS, IBGE, CEMPRE); efeitos fixos de UF e ano; hipóteses registradas antes de rodar.")
    salva(fig, "slide_coeficientes.png")


# ----------------------------------------------------------------------------- 4. custo por fase
def fig_custo_fases() -> None:
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    per = t[t["tabela"] == "manchete_periodos"].set_index("grupo")
    fases = ["2011-2017", "2018-2023"]
    com = [per.loc[f, "subs_dpmfi_bi"] for f in fases]
    sem = [per.loc[f, "semspread_dpmfi_bi"] for f in fases]
    fig, ax = plt.subplots(figsize=TAM)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.9, bottom=0.14)
    x = np.arange(2)
    cor = lambda v: COR["destaque"] if v >= 0 else COR["acento"]  # noqa: E731
    b1 = ax.bar(x - 0.14, com, 0.26, color=[cor(v) for v in com], label="Com o spread do contrato (principal)")
    b2 = ax.bar(x + 0.14, sem, 0.26, color="white", edgecolor=[cor(v) for v in sem], hatch="///", linewidth=1.4,
                label="Sem o spread (só o indexador)")
    for bars, vals in ((b1, com), (b2, sem)):
        for bb, v in zip(bars, vals):
            ax.text(bb.get_x() + bb.get_width() / 2, v + (3 if v >= 0 else -3), bi(v), ha="center", va="bottom" if v >= 0 else "top",
                    fontsize=12, fontweight="semibold", color=COR["tinta"])
    ax.axhline(0, color=COR["tinta"], lw=1)
    ax.set_xticks(x, ["2011–2017 · PSI e TJLP", "2018–2023 · TLP"], fontsize=12)
    lo, hi = min(com + sem), max(com + sem)
    ax.set_ylim(lo * 1.45 if lo < 0 else 0, hi * 1.2)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(v)))
    ax.set_ylabel("R\\$ bi de 2024")
    eixo_limpo(ax)
    ax.legend(loc="upper right")
    registra_texto("custo_fases", f"Subsídio estimado de {bi(com[0])} em 2011–2017; com a TLP, os contratos passaram a cobrar mais que o custo do Tesouro",
                   "Estimativa do subsídio implícito dos contratos com empresas, R$ bi de 2024, cenário DPMFi (custo de emissão da dívida). "
                   "Spread = margem pelo risco e pelo trabalho do banco. Análise descritiva.",
                   "BNDES (operações contratadas), Tesouro (DPMFi), BCB (TJLP, TLP, Focus); cálculo contrato a contrato.")
    salva(fig, "slide_custo_fases.png")


# ----------------------------------------------------------------------------- 5. desempenho (T-32)
def fig_desempenho() -> None:
    t = pd.read_csv(TAB / "t32_desempenho.csv")
    e = t[(t["tabela"] == "erro") & (t["versao"] == "principal")].pivot(index="alvo", columns="modelo", values="mae")
    alvos = [("dlog_emprego", "Emprego formal"), ("dlog_pib_real", "PIB real (IPCA)"), ("dlog_pib_volume", "PIB em volume")]
    ganho = max(100 * (e.loc[a, "b"] - e.loc[a, "c"]) / e.loc[a, "b"] for a, _ in alvos)
    fig, ax = plt.subplots(figsize=TAM)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.86, bottom=0.11)
    modelos = [("a", "Média histórica do estado", COR["neutro"]), ("b", "Linear sem BNDES", COR["acento_claro"]),
               ("c", "Linear com BNDES", COR["acento"]), ("d", "LightGBM com BNDES", COR["destaque"])]
    x = np.arange(len(alvos))
    for j, (k, nome, cor) in enumerate(modelos):
        v = [e.loc[a, k] for a, _ in alvos]
        bars = ax.bar(x + (j - 1.5) * 0.19, v, 0.17, color=cor, label=nome)
        for bb, vv in zip(bars, v):
            ax.text(bb.get_x() + bb.get_width() / 2, vv + 0.06, br(vv, 1), ha="center", va="bottom", fontsize=10, color=COR["texto2"])
    ax.set_xticks(x, [n for _, n in alvos], fontsize=12)
    ax.set_ylabel("Erro médio absoluto (p.p.)")
    ax.set_ylim(0, e.to_numpy().max() * 1.18)
    eixo_limpo(ax)
    ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.02))
    registra_texto("desempenho", f"Saber quanto o BNDES emprestou quase não melhora a previsão do crescimento (no máximo {br(max(ganho, 0))}% menos erro)",
                   "Erro médio da estimativa do crescimento anual por estado, em pontos percentuais. Treino 2006–2016, teste 2017–2023. "
                   "Análise preditiva, não causal.",
                   "Painel UF × ano (BNDES, RAIS, IBGE). Modelos: média do estado; linear sem e com BNDES; LightGBM com BNDES.")
    salva(fig, "slide_desempenho.png")


# ----------------------------------------------------------------------------- 6. regiões
def fig_regioes(p: pd.DataFrame) -> None:
    _, r = credito_por_habitante(p)
    r = r.reindex(list(REGIOES))
    mais = (r["fatia_cred"] - r["fatia_pop"]).idxmax()
    menos = (r["fatia_cred"] - r["fatia_pop"]).idxmin()
    fig, ax = plt.subplots(figsize=TAM)
    fig.subplots_adjust(left=0.13, right=0.97, top=0.88, bottom=0.05)
    y = np.arange(len(r))[::-1]
    ax.barh(y + 0.18, r["fatia_pop"], 0.32, color=COR["neutro"], label="Fatia da população")
    ax.barh(y - 0.18, r["fatia_cred"], 0.32, color=COR["acento"], label="Fatia do crédito")
    for yy, (n, x) in zip(y, r.iterrows()):
        ax.text(x["fatia_pop"] + 0.4, yy + 0.18, f"{br(x['fatia_pop'])}%", va="center", fontsize=10.5, color=COR["texto2"])
        ax.text(x["fatia_cred"] + 0.4, yy - 0.18, f"{br(x['fatia_cred'])}%", va="center", fontsize=11.5, fontweight="semibold",
                color=COR["tinta"])
    ax.set_yticks(y, r.index, fontsize=12.5)
    ax.tick_params(axis="y", labelcolor=COR["tinta"])
    ax.set_xlim(0, max(r["fatia_pop"].max(), r["fatia_cred"].max()) * 1.12)
    ax.xaxis.set_visible(False)
    for s in ("bottom", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0))
    registra_texto("regioes", f"O {mais} tem {br(r.loc[mais, 'fatia_pop'])}% da população e recebe {br(r.loc[mais, 'fatia_cred'])}% do crédito; "
                   f"o {menos}, {br(r.loc[menos, 'fatia_pop'])}% e {br(r.loc[menos, 'fatia_cred'])}%",
                   f"Fatia de cada região na população e no crédito do BNDES, {PERIODO[0]}–{PERIODO[1]}. A região é a única variável que passa "
                   "na correção de Holm no teste de para onde vai o dinheiro. Análise descritiva.",
                   "BNDES (desembolsos por UF, base mensal); IBGE (Projeções da População 2024).")
    salva(fig, "slide_regioes.png")


def main() -> int:
    aplica()
    OUT.mkdir(parents=True, exist_ok=True)
    p = painel()
    fig_mapa(p)
    fig_eras(p)
    fig_coeficientes()
    fig_custo_fases()
    fig_desempenho()
    fig_regioes(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
