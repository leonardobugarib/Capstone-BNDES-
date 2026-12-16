"""T-25 / D-019: gráficos em Seaborn com as eras da linha do tempo ao fundo.

Por que existe: ligar os números ao contexto. As faixas de fundo são as eras da T-24
(`data/processed/linha_do_tempo.csv`), sem juízo de valor; os anos de queda do PIB anual
(IBGE) aparecem marcados no eixo, separados das eras (são critérios diferentes, T-24 seção C).

Saídas em `outputs/figures/`:
- `t25_desembolso_eras.png`: desembolso real do BNDES (crédito elegível), Brasil e regiões, 2002-2023. DESCRITIVO.
- `t25_coeficientes.png`: o coeficiente principal de cada hipótese com intervalo de 95%. ASSOCIAÇÃO.
- `t25_evento_psi.png`: estudo de evento do PSI (D-017), ano a ano, com as eras ao fundo.

Insumos: `data/processed/painel_uf_ano.csv`, `linha_do_tempo.csv`, `outputs/tables/t25_coeficientes.csv`.
Uso: python -m src.t25_figures
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src.build_panel import OUT_PANEL  # noqa: E402
from src.descriptive_figures import COR, FUNDO, REGIOES, TINTA, TINTA2, estilo  # noqa: E402
from src.hypotheses import OUT_CSV, PSI_BASE, PSI_BASE_ALT  # noqa: E402
from src.profile_data import ROOT  # noqa: E402
from src.timeline import QUEDA_PIB_IBGE, carrega as carrega_eras  # noqa: E402

FIG = ROOT / "outputs" / "figures"
TONS = ("#FFFFFF", "#F3F5F7")  # faixas das eras, paleta de src/estilo.py
from src.estilo import COR as PAL  # noqa: E402
from src.hypotheses import ic95  # noqa: E402

AZUL = PAL["acento"]


def faixas_eras(ax, eras: pd.DataFrame, rotulos: bool = True, y_txt: float = 0.98, xlim: tuple[float, float] = (2001.5, 2023.5)) -> None:
    """Pinta cada era como uma faixa vertical de fundo e escreve o número dela no topo da parte visível."""
    for i, r in eras.reset_index(drop=True).iterrows():
        ax.axvspan(r["inicio"] - 0.5, r["fim"] + 0.5, color=TONS[i % 2], zorder=0, lw=0)
        a, b = max(r["inicio"] - 0.5, xlim[0]), min(r["fim"] + 0.5, xlim[1])
        if rotulos and b - a >= 0.9:  # só rotula a era que aparece no gráfico
            ax.text((a + b) / 2, y_txt, str(i + 1), transform=ax.get_xaxis_transform(), ha="center", va="top",
                    fontsize=8, fontweight="bold", color=TINTA2)


def legenda_eras(eras: pd.DataFrame) -> str:
    itens = [f"{i + 1} {r['era']} ({r['inicio']}" + (f"–{r['fim']})" if r["fim"] > r["inicio"] else ")")
             for i, r in eras.reset_index(drop=True).iterrows()]
    meio = (len(itens) + 1) // 2
    return "Eras: " + " · ".join(itens[:meio]) + " ·\n" + " · ".join(itens[meio:])


def marca_quedas(ax) -> None:
    """Triângulo no pé do eixo nos anos de queda do PIB anual (IBGE)."""
    ax.scatter(QUEDA_PIB_IBGE, [0.012] * len(QUEDA_PIB_IBGE), transform=ax.get_xaxis_transform(), marker="^", s=22,
               color=TINTA2, zorder=5, clip_on=False)


def fig_desembolso(p: pd.DataFrame, eras: pd.DataFrame) -> None:
    br = p.groupby("ano")["desembolso_real"].sum() / 1e9
    reg = p.groupby(["ano", "regiao"])["desembolso_real"].sum().div(1e9).rename("valor").reset_index()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1, 1.25]})
    for ax in axes:
        faixas_eras(ax, eras)
        marca_quedas(ax)
    ax = axes[0]
    sns.lineplot(x=br.index, y=br.values, ax=ax, color=TINTA, lw=2.2, marker="o", markersize=4, markeredgecolor=FUNDO)
    pico = br.idxmax()
    ax.annotate(f"{pico}: R$ {br.max():,.0f} bi".replace(",", "."), (pico, br.max()), xytext=(8, -4), textcoords="offset points",
                fontsize=8, color=TINTA)
    ax.set_title("Brasil", loc="left", fontsize=10, fontweight="bold")
    ax.set_ylabel("R$ bilhões de 2024 por ano")
    ax.set_ylim(0, br.max() * 1.18)
    ax = axes[1]
    sns.lineplot(data=reg, x="ano", y="valor", hue="regiao", hue_order=REGIOES, palette=COR, ax=ax, lw=1.8, marker="o", markersize=3.5,
                 markeredgecolor=FUNDO)
    ax.set_title("Por região", loc="left", fontsize=10, fontweight="bold")
    ax.set_ylabel("")
    ax.set_ylim(0, reg["valor"].max() * 1.18)
    ax.legend(title="", frameon=False, fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.62))
    for ax in axes:
        ax.set_xlabel("")
        ax.set_xlim(2001.5, 2023.5)
        ax.set_xticks(range(2002, 2024, 3))
    fig.suptitle("Desembolso real do BNDES por era, 2002–2023", x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.995)
    fig.text(0.01, 0.95, "DESCRITIVO. Crédito elegível (sem EXIM, não reembolsável e Mercado de Capitais), em R$ de 2024 pelo IPCA. "
             "Faixas numeradas = eras; triângulos = anos de queda do PIB anual (IBGE).\n" + legenda_eras(eras), fontsize=8.5, color=TINTA2, va="top")
    fig.text(0.01, 0.01, "Fonte: BNDES (desembolsos mensais), IBGE; eras: linha do tempo do projeto, com fontes primárias (research/contexto_macro.md).",
             fontsize=7.5, color=TINTA2)
    fig.subplots_adjust(top=0.78, bottom=0.08, left=0.06, right=0.99, wspace=0.12)
    fig.savefig(FIG / "t25_desembolso_eras.png", dpi=200)
    plt.close(fig)


def fig_coeficientes(c: pd.DataFrame) -> None:
    """Um painel por unidade de medida (não se compara régua diferente no mesmo eixo)."""
    fam = c[c["tipo"] == "familia_holm"].copy()
    regiao = fam.loc[fam["id"] == "H6:regiao"].iloc[0]
    fam = fam[fam["b"].notna()]
    # H6 região: o teste da família é o conjunto (sem coeficiente único); mostramos cada região, com o p dela sozinha.
    reg = c[(c["tipo"] == "hipotese") & c["id"].str.startswith("H6:reg_")].copy()
    reg["rotulo"] = "H6 região: " + reg["unidade"] + " (p boot. " + reg["p_boot"].map(lambda x: "< 0,001" if x < 0.001 else f"{x:.2f}".replace(".", ",")) + ")"
    reg["contrario"], reg["p_holm"] = False, np.nan
    fam = pd.concat([fam, reg[fam.columns.intersection(reg.columns)]], ignore_index=True)
    fam["grupo"] = np.select(
        [fam["id"].str.startswith(("H1", "H2", "H4", "H5", "H7", "H8")), fam["id"].str.startswith("H6"), fam["id"].str.startswith("PSI")],
        ["A. Efeito acumulado de 1 p.p. do PIB desembolsado (5 anos), em %",
         "B. Focalização (H6): o que acompanha o desembolso por habitante",
         "C. Taxa fixa, proxy do PSI (D-017): média depois de 2015, por +10 p.p. de exposição, em %"], "")
    fam["ci"] = [hi - b for b, (lo, hi) in zip(fam["b"], (ic95(b, se) for b, se in zip(fam["b"], fam["se"])))]  # mesmo IC do relatório (t, 26 g.l.)
    escala = np.where(fam["grupo"].str.startswith("B"), 1, 100)
    fam["b_plot"], fam["ci_plot"] = fam["b"] * escala, fam["ci"] * escala
    grupos = list(dict.fromkeys(fam["grupo"]))
    alt = [len(fam[fam["grupo"] == g]) for g in grupos]
    fig, axes = plt.subplots(len(grupos), 1, figsize=(10, 1.2 + 0.42 * sum(alt) + 0.7 * len(grupos)), gridspec_kw={"height_ratios": alt})
    for ax, g in zip(np.atleast_1d(axes), grupos):
        d = fam[fam["grupo"] == g].reset_index(drop=True)
        ypos = np.arange(len(d))[::-1]
        cor = np.where(d["contrario"].astype(bool), PAL["destaque"],
                       np.where(d["p_holm"] < 0.05, AZUL, np.where(d["p_boot"] < 0.05, PAL["acento_claro"], PAL["neutro"])))
        ax.axvline(0, color=TINTA2, lw=0.8)
        ax.errorbar(d["b_plot"], ypos, xerr=d["ci_plot"], fmt="none", ecolor=cor, elinewidth=2, capsize=0)
        sns.scatterplot(x=d["b_plot"], y=ypos, ax=ax, hue=cor, palette={k: k for k in set(cor)}, legend=False, s=46,
                        edgecolor=FUNDO, linewidth=1.2, zorder=3)
        ax.set_yticks(ypos)
        ax.set_yticklabels([r if pd.isna(ph) else f"{r} (p Holm {ph:.2f})".replace(".", ",") for r, ph in zip(d["rotulo"], d["p_holm"])], fontsize=8)
        ax.set_title(g, loc="left", fontsize=9.5, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylim(-0.6, len(d) - 0.4)
    fig.suptitle("O coeficiente principal de cada hipótese, com intervalo de 95%", x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.995)
    holm_reg = f"{regiao['p_holm']:.3f}".replace(".", ",")
    fig.text(0.01, 0.955,
             "ASSOCIAÇÃO, não efeito causal. Verde forte = passa na correção de Holm; verde claro = só sem correção; cinza = não se distingue de zero; "
             "âmbar = sinal contrário ao que o desenho precisa.\n"
             "Intervalo de 95% pelo erro agrupado por UF; a cor segue o p do bootstrap (mais confiável com 27 UFs), por isso um intervalo que não cruza o zero ainda pode ser cinza.\n"
             "Painel B: PIB por habitante em elasticidade; crescimentos em log de desembolso por 1 p.p.; regiões em log de desembolso por habitante vs Sudeste (0,58 ≈ +79%).\n"
             f"Região: o teste registrado é o conjunto das 4 regiões (p Holm {holm_reg}); cada ponto mostra o p da região sozinha. "
             "Painel C: o 1º estágio deveria ser negativo; a exposição é à taxa fixa, não ao PSI.", fontsize=8, color=TINTA2, va="top")
    fig.subplots_adjust(top=0.84, bottom=0.04, left=0.36, right=0.98, hspace=0.55)
    fig.savefig(FIG / "t25_coeficientes.png", dpi=200)
    plt.close(fig)


def fig_evento_psi(c: pd.DataFrame, eras: pd.DataFrame) -> None:
    es = c[(c["tipo"] == "evento_psi")].copy()
    ys = [("ln_desembolso_real", "Desembolso real (primeiro estágio)"), ("ln_emprego", "Emprego formal"), ("ln_pib_volume", "PIB em volume")]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.9), sharex=True)
    for ax, (y, rot) in zip(axes, ys):
        faixas_eras(ax, eras, y_txt=0.985, xlim=(2009.5, 2023.5))
        ax.axhline(0, color=TINTA2, lw=0.8)
        ax.axvline(PSI_BASE + 0.5, color=TINTA2, lw=0.9, ls="--")
        for base, cor, est in [(PSI_BASE, AZUL, "-"), (PSI_BASE_ALT, PAL["destaque"], ":")]:
            d = es[(es["y"] == y) & (es["base"] == base)].sort_values("ano")
            if base == PSI_BASE:
                ax.fill_between(d["ano"], 100 * (d["b"] - 1.96 * d["se"]), 100 * (d["b"] + 1.96 * d["se"]), color=cor, alpha=0.16, lw=0)
            sns.lineplot(x=d["ano"], y=100 * d["b"], ax=ax, color=cor, lw=1.9 if base == PSI_BASE else 1.3, ls=est, marker="o",
                         markersize=4 if base == PSI_BASE else 3, markeredgecolor=FUNDO,
                         label=f"base {base}" + (" (principal)" if base == PSI_BASE else " (robustez)"))
        d0 = es[(es["y"] == y) & (es["base"] == PSI_BASE)].iloc[0]
        ax.set_title(f"{rot}\nmédia pós-{PSI_BASE}: p bootstrap = {d0['media_pos_p_boot']:.3f}".replace(".", ","), loc="left", fontsize=9.5)
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.set_xlim(2009.5, 2023.5)
        ax.set_xticks([2010, 2013, 2016, 2019, 2022])
        ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    axes[0].set_ylabel("Diferença em relação ao ano-base (%)\npor +10 p.p. de exposição à taxa fixa")
    fig.suptitle("Estudo de evento: fim do PSI (contratações até 31/12/2015)", x=0.01, ha="left", fontsize=13, fontweight="bold", y=0.995)
    fig.text(0.01, 0.93, "Seria CAUSAL só com primeiro estágio NEGATIVO (mais exposto perde mais crédito) e tendências paralelas: não há. "
             "Faixa azul = intervalo de 95% (erro agrupado por UF). Tracejado = fim do PSI.\n" + legenda_eras(eras), fontsize=8.5, color=TINTA2, va="top")
    fig.text(0.01, 0.01, "Exposição = % do valor contratado em 2012–2014 com custo TAXA FIXA (reembolsável, clientes não públicos). Fonte: BNDES, RAIS, IBGE.",
             fontsize=7.5, color=TINTA2)
    fig.subplots_adjust(top=0.71, bottom=0.09, left=0.07, right=0.99, wspace=0.2)
    fig.savefig(FIG / "t25_evento_psi.png", dpi=200)
    plt.close(fig)


def main() -> int:
    estilo()
    eras = carrega_eras()
    p = pd.read_csv(OUT_PANEL)
    c = pd.read_csv(OUT_CSV)
    fig_desembolso(p, eras)
    fig_coeficientes(c)
    fig_evento_psi(c, eras)
    print("ok: outputs/figures/t25_desembolso_eras.png, t25_coeficientes.png, t25_evento_psi.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
