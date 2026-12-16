"""T-09: três gráficos descritivos do painel UF x ano, em Seaborn (D-010).

Por que existe: antes de qualquer modelo, olhar os dados. Os gráficos mostram como o
crédito do BNDES e o emprego formal se distribuem entre os estados e no tempo.
**Tudo aqui é DESCRITIVO**: um gráfico de pontos que "sobe" mostra associação, não
efeito. A pergunta causal só é tratada na T-10, com os desenhos da D-005.

Insumo: `data/processed/painel_uf_ano.csv` (`src/build_panel.py`).
Saídas em `outputs/figures/`:
- `t09_desembolso_pc_uf.png`: desembolso real por habitante, por UF, 2002-2023;
- `t09_emprego_uf.png`: emprego formal por UF (índice 2002 = 100);
- `t09_desembolso_x_emprego.png`: desembolso por habitante x crescimento do emprego.

Uso: python -m src.descriptive_figures
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src.build_panel import ANOS_QUEBRA, OUT_PANEL  # noqa: E402
from src.profile_data import ROOT, _br  # noqa: E402

FIG = ROOT / "outputs" / "figures"
# Paleta categórica de referência (ordem fixa; uma cor por região, sempre a mesma)
REGIOES = ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
COR = dict(zip(REGIOES, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]))
TINTA, TINTA2, GRADE, FUNDO = "#18222F", "#4B5664", "#E3E7EB", "#FFFFFF"  # paleta de src/estilo.py
QUEBRA = "#F3F5F7"
ROTULO = "DESCRITIVO: associação, não efeito causal"
FONTE = ("Fonte: BNDES (desembolsos mensais, crédito elegível), RAIS/MTE, IBGE. R$ de 2024 pelo IPCA. "
         "População: Projeções do IBGE, revisão 2024. Faixa cinza = 2022–2023, quebra de série da RAIS.")


def estilo() -> None:
    from src.estilo import FAMILIA, registra_fonte
    registra_fonte()
    sns.set_theme(style="whitegrid", context="notebook", rc={"font.family": FAMILIA,
        "axes.facecolor": FUNDO, "figure.facecolor": FUNDO, "grid.color": GRADE, "grid.linewidth": 0.6,
        "axes.edgecolor": GRADE, "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
        "text.color": TINTA, "axes.titlesize": 9, "axes.titlecolor": TINTA, "font.size": 9})


def ordem_ufs(p: pd.DataFrame) -> list[str]:
    """UFs agrupadas por região (na ordem da paleta) e, dentro dela, em ordem alfabética."""
    r = p.drop_duplicates("uf").set_index("uf")["regiao"]
    return sorted(r.index, key=lambda u: (REGIOES.index(r[u]), u))


def marca_quebra(ax) -> None:
    ax.axvspan(ANOS_QUEBRA[0] - 0.5, ANOS_QUEBRA[-1] + 0.5, color=QUEBRA, zorder=0, lw=0)


def cabecalho(fig, titulo: str, sub: str) -> None:
    fig.suptitle(titulo, x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.995)
    fig.text(0.01, 0.955, f"{ROTULO}. {sub}", ha="left", fontsize=9, color=TINTA2)
    fig.text(0.01, 0.005, FONTE, ha="left", fontsize=7.5, color=TINTA2)


def pequenos_multiplos(p: pd.DataFrame, col: str, titulo: str, sub: str, rotulo_y: str,
                       titulo_uf, arquivo: str, sharey: bool = True) -> None:
    """Um painel por UF (27), agrupados por região, linha na cor da região."""
    ufs = ordem_ufs(p)
    g = sns.FacetGrid(p, col="uf", col_order=ufs, col_wrap=6, height=1.55, aspect=1.45, sharey=sharey, despine=True)
    g.set_titles(col_template="")  # tira o título automático "uf = AC"; o nosso vai à esquerda
    for ax, uf in zip(g.axes.flat, ufs):
        d = p[p["uf"] == uf]
        marca_quebra(ax)
        ax.plot(d["ano"], d[col], color=COR[d["regiao"].iloc[0]], lw=2, solid_capstyle="round")
        ax.set_title(titulo_uf(uf, d), loc="left", fontsize=8.5, pad=3)
        ax.set_xticks([2002, 2012, 2022])
        ax.tick_params(labelsize=7.5)
    g.set_axis_labels("", rotulo_y)
    for ax in g.axes.flat:
        ax.yaxis.label.set_size(8)
    handles = [plt.Line2D([], [], color=COR[r], lw=2.5) for r in REGIOES]
    g.figure.legend(handles, REGIOES, loc="upper right", ncol=5, frameon=False, fontsize=8.5, bbox_to_anchor=(0.995, 0.975))
    g.figure.subplots_adjust(top=0.90, bottom=0.07, left=0.05, right=0.99, hspace=0.55, wspace=0.18)
    cabecalho(g.figure, titulo, sub)
    g.figure.savefig(FIG / arquivo, dpi=200)
    plt.close(g.figure)


def fig_desembolso(p: pd.DataFrame) -> None:
    pequenos_multiplos(
        p, "desemb_real_pc", "Desembolso do BNDES por habitante, por UF (2002–2023)",
        "Crédito elegível, R$ de 2024 por pessoa. Mesma escala em todos os painéis.", "R$ por hab.",
        lambda uf, d: f"{uf}  ·  média {_br(d['desemb_real_pc'].mean())}", "t09_desembolso_pc_uf.png")


def fig_emprego(p: pd.DataFrame) -> None:
    base = p[p["ano"] == 2002].set_index("uf")["emprego_formal"]
    p = p.assign(emprego_idx=100 * p["emprego_formal"] / p["uf"].map(base))
    pequenos_multiplos(
        p, "emprego_idx", "Emprego formal por UF (índice 2002 = 100)",
        "Vínculos ativos em 31/12 (RAIS). O título de cada painel traz o estoque de 2023.", "2002 = 100",
        lambda uf, d: f"{uf}  ·  {_br(d['emprego_formal'].iloc[-1] / 1e6, 2)} mi", "t09_emprego_uf.png")


def fig_dispersao(p: pd.DataFrame) -> None:
    """(a) médias por UF 2003-2021; (b) cada UF-ano, desembolso do ano anterior x crescimento do emprego."""
    q = p[(p["ano"] >= 2003) & (p["ano"] <= 2021)]  # sem a quebra de 2022-2023
    m = q.groupby(["uf", "regiao"]).agg(x=("desemb_real_pc", "mean"), y=("dlog_emprego", "mean")).reset_index()
    m["y"] = 100 * (np.exp(m["y"]) - 1)  # crescimento médio anual, em %
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.6))
    for r in REGIOES:
        d = m[m["regiao"] == r]
        a.scatter(d["x"], d["y"], s=60, color=COR[r], edgecolor=FUNDO, linewidth=2, label=r, zorder=3)
    desloca = {"CE": (5, -11), "MS": (-20, 5), "SC": (6, 3)}  # evita rótulos sobrepostos
    for _, r in m.iterrows():
        a.annotate(r["uf"], (r["x"], r["y"]), xytext=desloca.get(r["uf"], (5, 3)), textcoords="offset points",
                   fontsize=8, color=TINTA2)
    a.set_title("(a) Média por UF, 2003–2021", loc="left", fontsize=10)
    a.set_xlabel("Desembolso médio por habitante (R$ de 2024)")
    a.set_ylabel("Crescimento médio anual do emprego formal (%)")
    rho_a = m[["x", "y"]].corr(method="spearman").iloc[0, 1]
    a.text(0.98, 0.97, f"Correlação de postos (Spearman) = {_br(rho_a, 2)}\n27 UFs", transform=a.transAxes,
           ha="right", va="top", fontsize=8, color=TINTA2)

    q = q.dropna(subset=["desemb_pc_l1", "dlog_emprego"])
    for r in REGIOES:
        d = q[q["regiao"] == r]
        b.scatter(d["desemb_pc_l1"], 100 * d["dlog_emprego"], s=16, color=COR[r], alpha=0.75, edgecolor="none", label=r)
    b.axhline(0, color=TINTA2, lw=0.8)
    b.set_xscale("log")
    b.set_title("(b) Cada UF em cada ano, 2003–2021", loc="left", fontsize=10)
    b.set_xlabel("Desembolso por habitante no ano anterior (R$ de 2024, escala log)")
    b.set_ylabel("Variação do emprego formal no ano (log × 100 ≈ %)")
    rho_b = q[["desemb_pc_l1", "dlog_emprego"]].corr(method="spearman").iloc[0, 1]
    b.text(0.98, 0.03, f"Spearman = {_br(rho_b, 2)}\n{len(q)} UF-anos", transform=b.transAxes, ha="right", va="bottom",
           fontsize=8, color=TINTA2)
    for ax in (a, b):
        sns.despine(ax=ax)
    handles = [plt.Line2D([], [], marker="o", ls="", color=COR[r], markersize=7) for r in REGIOES]
    b.legend(handles, REGIOES, loc="upper right", frameon=False, fontsize=8.5, title="Região (a e b)", title_fontsize=8.5)
    fig.subplots_adjust(top=0.84, bottom=0.14, wspace=0.22, left=0.06, right=0.99)
    fig.suptitle("Desembolso do BNDES por habitante × crescimento do emprego formal", x=0.01, ha="left",
                 fontsize=13, fontweight="bold", y=0.985)
    fig.text(0.01, 0.925, f"{ROTULO}. Não controla por tamanho, setor, ciclo econômico nem pelo que atrai o crédito para cada UF. "
             "2022–2023 fora (quebra de série).", ha="left", fontsize=9, color=TINTA2)
    fig.text(0.01, 0.01, FONTE.split(" Faixa")[0], ha="left", fontsize=7.5, color=TINTA2)
    fig.savefig(FIG / "t09_desembolso_x_emprego.png", dpi=200)
    plt.close(fig)
    print(f"Spearman (a) médias por UF = {rho_a:.3f}; (b) UF-ano = {rho_b:.3f} (n = {len(q)})")


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    estilo()
    p = pd.read_csv(OUT_PANEL)
    fig_desembolso(p)
    fig_emprego(p)
    fig_dispersao(p)
    print(f"figuras salvas em {FIG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
