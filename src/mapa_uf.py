"""T-31: mapas de crédito e subsídio por habitante por UF (2011–2023) e tabela por região. DESCRITIVO.

Lê o ranking por UF da T-12 (`outputs/tables/t12_custo_fiscal.csv`, já com a T-12b) e a malha
oficial das UFs do IBGE (`data/raw/ibge_malha_uf_*.geojson`, baixada por `src/download.py`).
População = a mesma população média 2011–2023 da T-12 (recuperada como subsídio ÷ subsídio por habitante).

Saídas: `outputs/figures/t31_mapa_uf.png`, `outputs/tables/t31_uf_por_habitante.csv`, `t31_regioes.csv`.
Uso: python -m src.mapa_uf
(12/12: a versão da sessão na nuvem lia um GeoJSON externo sem origem registrada; trocado pela malha do IBGE.)
"""

from __future__ import annotations

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from src.download_rais import UF_IBGE  # noqa: E402
from src.profile_data import ROOT, latest  # noqa: E402

TAB = ROOT / "outputs" / "tables"
FIG = ROOT / "outputs" / "figures"
REGIOES = {"Norte": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"], "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
           "Centro-Oeste": ["DF", "GO", "MT", "MS"], "Sudeste": ["ES", "MG", "RJ", "SP"], "Sul": ["PR", "RS", "SC"]}
REGIAO_DA_UF = {uf: r for r, l in REGIOES.items() for uf in l}
AZUL = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
LARANJA = ["#fde3cc", "#f7b98a", "#ef8a47", "#c9621f", "#8a3d0c"]
TINTA, QUIETO, FUNDO = "#14213D", "#5A6478", "#FFFFFF"


def malha_uf() -> gpd.GeoDataFrame:
    """Contorno das 27 UFs (IBGE), com a sigla e a região."""
    f = latest("ibge_malha_uf", "geojson")
    if f is None:
        raise FileNotFoundError("malha do IBGE não baixada: python -m src.download --only ibge_malha")
    g = gpd.read_file(f)
    g["sigla"] = g["codarea"].astype(int).map(UF_IBGE)
    g["reg"] = g["sigla"].map(REGIAO_DA_UF)
    if g["sigla"].isna().any() or len(g) != 27:
        raise ValueError("malha do IBGE sem as 27 UFs")
    return g


def tabelas() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Por UF e por região: crédito e subsídio (DPMFi) por habitante, fatias do crédito e da população."""
    t = pd.read_csv(TAB / "t12_custo_fiscal.csv")
    u = t[t["tabela"] == "ranking_uf"].copy()
    u["pop"] = u["subs_dpmfi_bi"] * 1e9 / u["pc_dpmfi"]
    u["cred_pc"] = u["valor_bi"] * 1e9 / u["pop"]
    u["reg"] = u["grupo"].map(REGIAO_DA_UF)
    assert u["reg"].notna().all() and len(u) == 27
    r = u.groupby("reg").agg(valor=("valor_bi", "sum"), subs=("subs_dpmfi_bi", "sum"), pop=("pop", "sum"))
    r["cred_pc"] = r["valor"] * 1e9 / r["pop"]
    r["subs_pc"] = r["subs"] * 1e9 / r["pop"]
    r["share"] = 100 * r["valor"] / r["valor"].sum()
    r["share_pop"] = 100 * r["pop"] / r["pop"].sum()
    return u, r


def _rs(x: float) -> str:
    return f"R\\$ {x:,.0f}".replace(",", ".")  # barra antes do $: sem isso o matplotlib lê "$...$" como fórmula


def desenha(ax, g: gpd.GeoDataFrame, col: str, limites: list[float], paleta: list[str], titulo: str, negativo: bool = False) -> None:
    """Mapa coroplético com faixas fixas; com `negativo`, zero ou menos fica em cinza."""
    cm, nm = ListedColormap(paleta), BoundaryNorm(limites, len(paleta))
    gg = g.copy()
    if negativo:
        g[g[col] <= 0].plot(ax=ax, color="#e6e6e6", edgecolor="white", linewidth=0.8)
        gg = gg[gg[col] > 0]
    gg.plot(ax=ax, column=col, cmap=cm, norm=nm, edgecolor="white", linewidth=0.8)
    g.dissolve("reg").boundary.plot(ax=ax, color=TINTA, linewidth=1.4)
    for _, row in g.iterrows():
        p, v = row.geometry.representative_point(), row[col]
        escuro = (not negativo or v > 0) and v >= limites[3]
        ax.annotate(row["sigla"], (p.x, p.y), ha="center", va="center", fontsize=9, fontweight="bold", color="white" if escuro else TINTA)
    ax.set_title(titulo, fontsize=15, color=TINTA, loc="left", fontweight="bold", pad=10)
    ax.axis("off")
    rot = [f"{_rs(limites[i])} a {_rs(limites[i + 1])}" for i in range(len(paleta))]
    rot[-1] = f"acima de {_rs(limites[-2])}"
    hs = [Patch(facecolor=c, edgecolor="none", label=lb) for c, lb in zip(paleta, rot)]
    if negativo:
        hs = [Patch(facecolor="#e6e6e6", label="zero ou negativo")] + hs
    ax.legend(handles=hs, loc="lower left", frameon=False, fontsize=10, labelcolor=QUIETO)


def main() -> int:
    u, r = tabelas()
    g = malha_uf().merge(u.drop(columns="reg"), left_on="sigla", right_on="grupo", how="left", validate="one_to_one")
    assert g["valor_bi"].notna().all()
    u.to_csv(TAB / "t31_uf_por_habitante.csv", index=False)
    r.to_csv(TAB / "t31_regioes.csv")
    fig, axs = plt.subplots(1, 2, figsize=(16, 8.2), dpi=150)
    fig.patch.set_facecolor(FUNDO)
    desenha(axs[0], g, "cred_pc", [0, 1000, 2500, 5000, 7500, 1e9], AZUL, "Crédito por habitante (R$ de 2024)")
    desenha(axs[1], g, "pc_dpmfi", [0, 100, 250, 500, 750, 1e9], LARANJA, "Subsídio por habitante (R$ de 2024, cenário DPMFi)", negativo=True)
    fig.text(0.01, 0.01, "2011 a 2023, crédito reembolsável a empresas, UF informada no contrato (contratos \"IE\" fora). Linhas escuras: regiões. "
             "Fonte: BNDES Dados Abertos, IBGE (malha e população); cálculo do projeto (T-12, T-12b).", fontsize=10, color=QUIETO)
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    fig.savefig(FIG / "t31_mapa_uf.png", facecolor=FUNDO, dpi=150)
    plt.close(fig)
    print(r.round(1).sort_values("cred_pc", ascending=False).to_string())
    print("ok: outputs/figures/t31_mapa_uf.png, outputs/tables/t31_*.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
