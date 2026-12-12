"""Figuras para os slides (D-028): 16:9, fonte grande, uma mensagem por figura.

Por que existe: os gráficos de `outputs/figures/` foram feitos para o relatório (muita
informação, letra pequena). Num slide, a banca tem segundos para entender; cada figura aqui
diz uma coisa só, e o título é a própria mensagem. Os títulos são escritos a partir dos números
(nada digitado à mão), para não ficarem velhos se uma análise mudar.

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
from src.mapa_uf import REGIOES, malha_uf  # noqa: E402
from src.profile_data import ROOT, _br  # noqa: E402
from src.timeline import carrega as carrega_eras  # noqa: E402

TAB = ROOT / "outputs" / "tables"
OUT = ROOT / "site" / "figuras"
TAM = (13.333, 7.5)  # 16:9
DPI = 150
TINTA, QUIETO, FUNDO, GRADE = "#14213D", "#5A6478", "#FFFFFF", "#E6E6E6"
AZUL, LARANJA, CINZA, VERDE, VERMELHO = "#2a78d6", "#eb6834", "#9a9893", "#1baf7a", "#d64545"
COR_REGIAO = {"Norte": "#1baf7a", "Nordeste": "#eb6834", "Centro-Oeste": "#c79a1e", "Sudeste": "#2a78d6", "Sul": "#7a4fc9"}
PERIODO = (2011, 2023)


def estilo() -> None:
    plt.rcParams.update({"font.size": 18, "axes.titlesize": 20, "axes.labelsize": 17, "xtick.labelsize": 16, "ytick.labelsize": 16,
                         "axes.edgecolor": GRADE, "axes.labelcolor": QUIETO, "xtick.color": QUIETO, "ytick.color": TINTA,
                         "text.color": TINTA, "figure.facecolor": FUNDO, "axes.facecolor": FUNDO, "axes.spines.top": False,
                         "axes.spines.right": False, "font.family": "sans-serif"})


def rs(x: float) -> str:
    return "R\\$ " + _br(x, 0)  # barra antes do $: o matplotlib lê "$...$" como fórmula


def bi(x: float) -> str:
    return ("−" if x < 0 else "") + "R\\$ " + _br(abs(x), 0) + " bi"


def moldura(fig, titulo: str, subtitulo: str, fonte: str) -> float:
    """Título = a mensagem; subtítulo = o que é a figura e o rótulo; fonte no rodapé.

    Quebra as linhas à mão (o matplotlib não quebra texto sozinho) e devolve a altura, em fração
    da figura, onde o conteúdo pode começar, para nada se sobrepor.
    """
    import textwrap
    t = textwrap.wrap(titulo, 56)
    st = textwrap.wrap(subtitulo, 112)
    y = 0.955
    fig.text(0.035, y, "\n".join(t), fontsize=25, fontweight="bold", color=TINTA, va="top", linespacing=1.15)
    y -= 0.066 * len(t) + 0.012
    fig.text(0.035, y, "\n".join(st), fontsize=14.5, color=QUIETO, va="top", linespacing=1.3)
    y -= 0.04 * len(st) + 0.035
    fig.text(0.035, 0.022, "\n".join(textwrap.wrap(fonte, 150)), fontsize=11, color=QUIETO, va="bottom")
    return y


def eixo(fig, topo: float, esq: float = 0.08, base: float = 0.12, dir_: float = 0.97):
    """Eixo entre o rodapé e o topo livre devolvido por `moldura`."""
    return fig.add_axes([esq, base, dir_ - esq, topo - base])


def menos(v: float, _=None) -> str:
    """Número no eixo com o sinal de menos tipográfico (−) e vírgula decimal."""
    return ("−" if v < 0 else "") + _br(abs(v), 0)


def salva(fig, nome: str) -> None:
    fig.savefig(OUT / nome, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)
    print("ok:", (OUT / nome).relative_to(ROOT))


def painel() -> pd.DataFrame:
    return pd.read_csv(OUT_PANEL)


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
    topo = moldura(fig, f"{top2[0]} e {top2[1]} recebem cerca de {vezes:.0f} vezes mais crédito por habitante que o {ult}",
            f"Desembolso do BNDES por habitante, {PERIODO[0]}–{PERIODO[1]} (R\\$ de 2024). DESCRITIVO.",
            "Fonte: BNDES (desembolsos por UF, base mensal), IBGE (Projeções da População 2024, malha). Cálculo do projeto.")
    ax = fig.add_axes([0.02, 0.06, 0.56, topo - 0.06])
    limites = [0, 5000, 8000, 11000, 15000, 1e9]
    pal = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
    g.plot(ax=ax, column="pc", cmap=ListedColormap(pal), norm=BoundaryNorm(limites, len(pal)), edgecolor="white", linewidth=0.8)
    g.dissolve("reg").boundary.plot(ax=ax, color=TINTA, linewidth=1.6)
    ax.axis("off")
    for _, row in g.iterrows():
        pt = row.geometry.representative_point()
        if row["sigla"] in ("SE", "AL", "PB", "RN", "DF", "ES", "RJ", "SC"):
            continue  # estados pequenos: sem rótulo para não poluir
        ax.annotate(row["sigla"], (pt.x, pt.y), ha="center", va="center", fontsize=11, fontweight="bold",
                    color="white" if row["pc"] >= 11000 else TINTA)
    # legenda das faixas
    rot = ["até 5 mil", "5 a 8 mil", "8 a 11 mil", "11 a 15 mil", "mais de 15 mil"]
    for i, (c, t) in enumerate(zip(pal, rot)):
        fig.patches.append(plt.Rectangle((0.04, 0.12 + 0.045 * i), 0.018, 0.03, color=c, transform=fig.transFigure, figure=fig))
        fig.text(0.064, 0.135 + 0.045 * i, t, fontsize=13, va="center", color=QUIETO)
    fig.text(0.04, 0.12 + 0.045 * 5 + 0.01, "R\\$ por habitante", fontsize=13, color=QUIETO)
    # regiões à direita
    fig.text(0.6, topo - 0.04, "Por região", fontsize=19, fontweight="bold")
    for i, (nome, x) in enumerate(r.iterrows()):
        y = topo - 0.13 - 0.1 * i
        fig.text(0.6, y, "■", color=COR_REGIAO[nome], fontsize=24, va="center")
        fig.text(0.635, y, nome, fontsize=20, va="center")
        fig.text(0.95, y, rs(x["pc"]), fontsize=22, fontweight="bold", va="center", ha="right")
    salva(fig, "slide_mapa.png")


# ----------------------------------------------------------------------------- 2. eras
def fig_eras(p: pd.DataFrame) -> None:
    a = p.groupby("ano")["desembolso_real"].sum() / 1e9
    pico = int(a.idxmax())
    base = a.loc[2002:2006].mean()
    depois = a.loc[2017:2023].mean()
    eras = carrega_eras()
    fig = plt.figure(figsize=TAM)
    topo = moldura(fig, f"O crédito do BNDES multiplicou por {a.max() / base:.1f} até {pico} e voltou ao nível do início dos anos 2000".replace(".", ","),
            f"Desembolso de crédito elegível, Brasil, R\\$ bi de 2024 por ano. Média 2002–2006: {bi(base)}; pico ({pico}): {bi(a.max())}; "
            f"média 2017–2023: {bi(depois)}. DESCRITIVO.",
            "Fonte: BNDES (desembolsos por UF, base mensal), deflacionado pelo IPCA (D-007). Eras: linha do tempo da T-24 (D-019, D-022).")
    ax = eixo(fig, topo, esq=0.08, base=0.1)
    import textwrap
    for i, e in eras.reset_index(drop=True).iterrows():
        ax.axvspan(e["inicio"] - 0.5, e["fim"] + 0.5, color="#f1efe9" if i % 2 == 0 else FUNDO, zorder=0)
        larg = max(9, int(6 * (e["fim"] - e["inicio"] + 1)))
        ax.text((e["inicio"] + e["fim"]) / 2, a.max() * 1.32,
                "\n".join(textwrap.wrap(f"{i + 1}. {e['era']}", larg, break_long_words=False)),
                ha="center", va="top", fontsize=11, color=QUIETO, linespacing=1.1)
    ax.bar(a.index, a.values, color=[AZUL if y == pico else "#84b9f3" for y in a.index], width=0.75, zorder=2)
    ax.set_xlim(2001.4, 2023.6)
    ax.set_ylim(0, a.max() * 1.35)
    ax.set_xticks(range(2002, 2024, 3))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _br(v, 0)))
    ax.set_ylabel("R\\$ bi de 2024")
    ax.grid(axis="y", color=GRADE)
    salva(fig, "slide_eras.png")


# ----------------------------------------------------------------------------- 3. coeficientes
ROT_COEF = [("H1-pib", "Emprego formal (H1)"), ("H2-pib", "PIB real, IPCA (H2)"), ("H2-vol", "PIB em volume (H2)"),
            ("H4", "Emprego do setor financiado (H4)"), ("H5-ipca", "PIB por trabalhador (H5)"), ("H5-sal", "Salário médio real (H5)"),
            ("H7-mpme", "Emprego: crédito a MPME (H7)"), ("H7-grande", "Emprego: crédito a grandes (H7)"),
            ("H8", "Emprego no ano de crise (H8)")]


def fig_coeficientes() -> None:
    c = pd.read_csv(TAB / "t25_coeficientes.csv")
    f = c[c["tipo"] == "familia_holm"].set_index("id")
    d = pd.DataFrame([{"rot": r, "b": 100 * f.loc[i, "b"], "ci": 100 * 1.96 * f.loc[i, "se"], "holm": f.loc[i, "p_holm"]} for i, r in ROT_COEF])
    n_passa = int((d["holm"] < 0.05).sum())
    fig = plt.figure(figsize=TAM)
    titulo = ("Nenhuma das 9 medidas passa na régua: o crédito não aparece associado a emprego, PIB ou salário" if n_passa == 0
              else f"{n_passa} de 9 medidas passam na régua de Holm")
    sinal = d.loc[(d["b"] - d["ci"] > 0) | (d["b"] + d["ci"] < 0), "rot"].tolist()
    topo = moldura(fig, titulo, f"Efeito acumulado em 5 anos de desembolsar 1% do PIB do estado (%), com intervalo de 95% (erro agrupado por UF). "
                         f"A régua é a correção de Holm para {int(len(f))} testes (quanto mais testes, maior a chance de um acerto por sorte)"
                         + (f"; {', '.join(sinal)}: sinal fraco que não passa nela" if sinal else "") + ". ASSOCIAÇÃO, não causalidade.",
            "Fonte: painel UF × ano 2002–2023 (BNDES, RAIS, IBGE, CEMPRE); efeitos fixos de UF e ano, erro agrupado por UF (D-005, D-016, D-025, D-027).")
    ax = eixo(fig, topo, esq=0.36, base=0.16)
    y = np.arange(len(d))[::-1]
    ax.axvline(0, color=TINTA, lw=1.2)
    ax.errorbar(d["b"], y, xerr=d["ci"], fmt="o", color=AZUL, ecolor="#84b9f3", elinewidth=5, markersize=11, capsize=0)
    ax.set_yticks(y, d["rot"])
    ax.set_xlabel("Efeito acumulado (%)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(menos))
    ax.grid(axis="x", color=GRADE)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    salva(fig, "slide_coeficientes.png")


# ----------------------------------------------------------------------------- 4. custo por fase
def fig_custo_fases() -> None:
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    per = t[t["tabela"] == "manchete_periodos"].set_index("grupo")
    fases = ["2011-2017", "2018-2023"]
    com = [per.loc[f, "subs_dpmfi_bi"] for f in fases]
    sem = [per.loc[f, "semspread_dpmfi_bi"] for f in fases]
    fig = plt.figure(figsize=TAM)
    topo = moldura(fig, f"Subsídio de {bi(com[0])} em 2011–2017; com a TLP, os contratos passaram a cobrar mais que o custo do Tesouro",
            "Subsídio implícito dos contratos com empresas, R\\$ bi de 2024, cenário DPMFi (custo de emissão da dívida). DESCRITIVO (D-024).",
            "Fonte: BNDES (operações contratadas), Tesouro (DPMFi), BCB (TJLP, TLP, Focus); cálculo contrato a contrato (D-001, D-023, D-027). "
            "Spread = margem cobrada pelo risco e pelo trabalho do banco.")
    ax = eixo(fig, topo, base=0.19)
    x = np.arange(2)
    b1 = ax.bar(x - 0.2, com, 0.38, color=[LARANJA if v >= 0 else AZUL for v in com], label="Com o spread do contrato (principal)")
    b2 = ax.bar(x + 0.2, sem, 0.38, color="none", edgecolor=[LARANJA if v >= 0 else AZUL for v in sem], hatch="//", linewidth=2,
                label="Sem o spread (só o indexador)")
    for bars, vals in ((b1, com), (b2, sem)):
        for bb, v in zip(bars, vals):
            ax.text(bb.get_x() + bb.get_width() / 2, v + (4 if v >= 0 else -4), bi(v), ha="center", va="bottom" if v >= 0 else "top",
                    fontsize=20, fontweight="bold")
    ax.axhline(0, color=TINTA, lw=1.2)
    ax.set_xticks(x, ["2011–2017\nPSI e TJLP", "2018–2023\nTLP"], fontsize=19)
    lo, hi = min(com + sem), max(com + sem)
    ax.set_ylim(lo * 1.6 if lo < 0 else 0, hi * 1.25)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(menos))
    ax.set_ylabel("R\\$ bi de 2024")
    ax.grid(axis="y", color=GRADE)
    ax.legend(frameon=False, fontsize=15, loc="upper right")
    salva(fig, "slide_custo_fases.png")


# ----------------------------------------------------------------------------- 5. desempenho (T-32)
def fig_desempenho() -> None:
    t = pd.read_csv(TAB / "t32_desempenho.csv")
    e = t[(t["tabela"] == "erro") & (t["versao"] == "principal")].pivot(index="alvo", columns="modelo", values="mae")
    alvos = [("dlog_emprego", "Emprego formal"), ("dlog_pib_real", "PIB real (IPCA)"), ("dlog_pib_volume", "PIB em volume")]
    ganho = max(100 * (e.loc[a, "b"] - e.loc[a, "c"]) / e.loc[a, "b"] for a, _ in alvos)
    fig = plt.figure(figsize=TAM)
    topo = moldura(fig, f"Saber quanto o BNDES emprestou quase não melhora a previsão do crescimento (no máximo {_br(max(ganho, 0), 0)}% menos erro)",
            "Erro médio da previsão do crescimento anual por estado, em pontos percentuais. Treino 2006–2016, teste 2017–2023. "
            "PREDITIVO, não causal (T-32).",
            "Fonte: painel UF × ano (BNDES, RAIS, IBGE). Modelos: (a) média do estado; (b) linear sem BNDES; (c) linear com BNDES; (d) LightGBM com BNDES.")
    ax = eixo(fig, topo - 0.07, base=0.12)
    modelos = [("a", "Média do estado", CINZA), ("b", "Linear sem BNDES", "#84b9f3"), ("c", "Linear com BNDES", AZUL), ("d", "LightGBM com BNDES", LARANJA)]
    x = np.arange(len(alvos))
    for j, (k, nome, cor) in enumerate(modelos):
        v = [e.loc[a, k] for a, _ in alvos]
        bars = ax.bar(x + (j - 1.5) * 0.2, v, 0.19, color=cor, label=nome)
        for bb, vv in zip(bars, v):
            ax.text(bb.get_x() + bb.get_width() / 2, vv + 0.05, _br(vv, 1), ha="center", va="bottom", fontsize=14)
    ax.set_xticks(x, [n for _, n in alvos], fontsize=19)
    ax.set_ylabel("Erro médio (p.p.)")
    ax.set_ylim(0, e.to_numpy().max() * 1.2)
    ax.grid(axis="y", color=GRADE)
    ax.legend(frameon=False, fontsize=15, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    salva(fig, "slide_desempenho.png")


# ----------------------------------------------------------------------------- 6. regiões
def fig_regioes(p: pd.DataFrame) -> None:
    _, r = credito_por_habitante(p)
    r = r.reindex(REGIOES)
    mais = (r["fatia_cred"] - r["fatia_pop"]).idxmax()
    menos = (r["fatia_cred"] - r["fatia_pop"]).idxmin()
    fig = plt.figure(figsize=TAM)
    topo = moldura(fig, f"O {mais} tem {_br(r.loc[mais, 'fatia_pop'], 0)}% da população e recebe {_br(r.loc[mais, 'fatia_cred'], 0)}% do crédito; "
                 f"o {menos}, {_br(r.loc[menos, 'fatia_pop'], 0)}% e {_br(r.loc[menos, 'fatia_cred'], 0)}%",
            f"Fatia de cada região na população e no crédito do BNDES, {PERIODO[0]}–{PERIODO[1]}. DESCRITIVO. "
            "A região é a única variável que passa em Holm na H6 (para onde vai o dinheiro).",
            "Fonte: BNDES (desembolsos por UF, base mensal), IBGE (Projeções da População 2024).")
    ax = eixo(fig, topo, esq=0.2, base=0.1)
    y = np.arange(len(r))[::-1]
    ax.barh(y + 0.19, r["fatia_pop"], 0.36, color="#c9c7c1", label="Fatia da população")
    ax.barh(y - 0.19, r["fatia_cred"], 0.36, color=[COR_REGIAO[n] for n in r.index], label="Fatia do crédito")
    for yy, (n, x) in zip(y, r.iterrows()):
        ax.text(x["fatia_pop"] + 0.5, yy + 0.19, f"{_br(x['fatia_pop'], 0)}%", va="center", fontsize=15, color=QUIETO)
        ax.text(x["fatia_cred"] + 0.5, yy - 0.19, f"{_br(x['fatia_cred'], 0)}%", va="center", fontsize=17, fontweight="bold")
    ax.set_yticks(y, r.index, fontsize=20)
    ax.set_xlim(0, max(r["fatia_pop"].max(), r["fatia_cred"].max()) * 1.15)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#c9c7c1", label="Fatia da população"), Patch(color=TINTA, label="Fatia do crédito (cor da região)")],
              frameon=False, fontsize=15, loc="lower right")
    salva(fig, "slide_regioes.png")


def main() -> int:
    estilo()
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
