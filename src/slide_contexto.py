"""Figura "Por que agora": linha do tempo 2002–2026 em três faixas (economia; política e programas; o BNDES).

Por que existe: a banca precisa ver, numa tela, que a combinação de juros altos, economia fraca
e BNDES em expansão já apareceu em 2009 e voltou em 2024–2026. A figura é DESCRITIVA:
coincidência de datas não prova que um marco causou uma mudança no crédito.

De onde vêm as coisas (nada é digitado no código):
- as sete eras e os anos de recessão (CODACE) e de queda do PIB (IBGE): `src/timeline.py`;
- os marcos de 2002–2023: `research/contexto_2002_2023.csv`;
- a Selic do ano (faixa de economia): série mensal do BCB (SGS 4390) em `data/raw/bcb_selic_mensal_*.json`,
  acumulada nos meses completos do ano; o ano corrente é anualizado (ex.: 2026 = janeiro a outubro);
- os marcos de 2024–2026, fora do período dos dados: `research/contexto_2024_2026.csv`.
  Cada linha dos dois CSVs tem a coluna `fonte` (link). Os rótulos usam `{v1}` e `{v2}`,
  preenchidos com `valor`/`unidade` e `valor2`/`unidade2`, para que cada número saia do CSV.

Colunas de desenho dos CSVs: `faixa` (economia, politica, bndes), `tipo` (faixa = barra com início e fim,
ponto, texto = só rótulo), `linha` (1 a 3, de cima para baixo dentro da faixa), `alinha` (esq: o rótulo
começa no marco; dir: termina nele), `figura` (0 = fica só na tabela).

Saída: `site/figuras/slide_contexto.png` e o título, a legenda e a fonte em `figuras_textos.json`.
Uso: python -m src.slide_contexto
"""
from __future__ import annotations

import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from src.estilo import COR, TAM, aplica, br, registra_texto, salva  # noqa: E402
from src.profile_data import ROOT  # noqa: E402
from src.timeline import QUEDA_PIB_IBGE, RECESSAO_CODACE, eras  # noqa: E402

CSV_DADOS = ROOT / "research" / "contexto_2002_2023.csv"
CSV_FORA = ROOT / "research" / "contexto_2024_2026.csv"
OUT = ROOT / "site" / "figuras" / "slide_contexto.png"
FAIXAS = {"economia": (2, "Economia"), "politica": (1, "Política e\nprogramas"), "bndes": (0, "O BNDES")}
ALTURA_LINHA = {1: 0.70, 2: 0.42, 3: 0.14}  # posição de cada linha dentro da faixa (a faixa vai de 0 a 1)
Y_SELIC = (2.40, 0.52, 25.0)  # faixa de economia: Selic 0% em y = 2,40 e 25% em y = 2,92
Y_QUEDA_PIB, Y_RECESSAO = 2.27, 2.11
TITULO = "Juros altos, economia fraca e BNDES em expansão: a combinação de 2009 está de volta"


# ----------------------------------------------------------------------------- dados
def selic_anual() -> pd.DataFrame:
    """Selic do ano, % (taxa mensal do BCB acumulada nos meses completos; ano incompleto anualizado).

    O mês do download (data no nome do arquivo bruto) fica fora, porque está incompleto.
    """
    from src.rates import latest, sgs
    arq = latest("bcb_selic_mensal", "json")
    corte = pd.Timestamp(arq.stem[-10:]).to_period("M").to_timestamp()
    m = sgs("bcb_selic_mensal")
    m = m[(m.index < corte) & (m.index.year >= 2002)].dropna()
    g = m.groupby(m.index.year)
    d = pd.DataFrame({"selic": g.apply(lambda s: ((1 + s / 100).prod() ** (12 / len(s)) - 1) * 100), "meses": g.size()})
    assert (d.loc[:d.index.max() - 1, "meses"] == 12).all(), "ano sem os 12 meses da Selic"
    return d


def y_selic(v: float) -> float:
    base, altura, topo = Y_SELIC
    return base + altura * v / topo


def formata(valor: float, unidade: str) -> str:
    """Número do CSV no formato da figura: 'R$ 169,7 bi', '13,75%', '−0,4%', '+27%'."""
    casas = 0 if float(valor).is_integer() else len(repr(float(valor)).split(".")[1])
    n = br(valor, casas)
    if unidade == "R$ bi":
        return f"R$ {n} bi"
    if unidade == "+%":
        return f"+{n}%"
    return f"{n}{unidade}"


def rotulo(r: pd.Series) -> str:
    """Rótulo com os valores do próprio CSV."""
    v1 = formata(r["valor"], r["unidade"]) if pd.notna(r["valor"]) else ""
    v2 = formata(r["valor2"], r["unidade2"]) if pd.notna(r["valor2"]) else ""
    return r["rotulo"].replace("{v1}", v1).replace("{v2}", v2)


def ano_dec(aaaa_mm: str, fim: bool = False) -> float:
    """'2009-07' -> posição no eixo anual (cada ano ocupa de ano−0,5 a ano+0,5)."""
    a, m = (int(x) for x in str(aaaa_mm).split("-"))
    return a - 0.5 + (m - (0 if fim else 1)) / 12


def marcos() -> pd.DataFrame:
    """Os dois CSVs juntos, conferidos (fonte preenchida, faixa e tipo válidos), com o rótulo final e as posições."""
    d = pd.concat([pd.read_csv(CSV_DADOS).assign(fora=False), pd.read_csv(CSV_FORA).assign(fora=True)], ignore_index=True)
    assert d["id"].is_unique, "id repetido nos CSVs de contexto"
    assert d["fonte"].fillna("").str.startswith("http").all(), "marco sem fonte"
    assert d["faixa"].isin(FAIXAS).all() and d["tipo"].isin(["faixa", "ponto", "texto"]).all()
    d["texto"] = d.apply(rotulo, axis=1)
    d["x0"] = d["inicio"].map(ano_dec)
    d["x1"] = [ano_dec(f, fim=True) if pd.notna(f) else x0 for f, x0 in zip(d["fim"], d["x0"])]
    assert ((d["x0"] >= 2023.5) == d["fora"]).all(), "marco de 2024–2026 no CSV errado (ou o contrário)"
    return d


def valores() -> dict:
    """Números de 2024–2026 para o site e o deck (bloco `contexto` do _variables.yml)."""
    d = pd.read_csv(CSV_FORA).set_index("id")
    f = lambda i, c="valor", u="unidade": formata(d.loc[i, c], d.loc[i, u])  # noqa: E731
    return {"selic": f("selic_dez2026"), "pib_3t": f("pib_3t2026"), "recorde_2025": f("recorde_2025"),
            "recorde_alta": f("recorde_2025", "valor2", "unidade2"), "nib_meta": f("nib_meta"),
            "nib_reforco": f("nib_meta", "valor2", "unidade2"), "soberano": f("soberano_3a"),
            "soberano_tesouro": f("soberano_3a", "valor2", "unidade2"), **selic_vars()}


def selic_vars() -> dict:
    """Selic do ano em 2008, 2009, 2025 e no ano corrente (com os meses usados), para as notas e o relatório."""
    s = selic_anual()
    ult = int(s.index.max())
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    return {"selic_2008": br(s.loc[2008, "selic"], 1) + "%", "selic_2009": br(s.loc[2009, "selic"], 1) + "%",
            "selic_2025": br(s.loc[2025, "selic"], 1) + "%", "selic_atual": br(s.loc[ult, "selic"], 1) + "%",
            "selic_atual_periodo": f"{ult}, jan–{meses[int(s.loc[ult, 'meses']) - 1]}"}


# ----------------------------------------------------------------------------- desenho
CHAR_POL = 0.072  # largura média de um caractere a 8,6 pt na Public Sans, em polegadas
FONTE_MARCO = 8.6


def pol_por_ano(ax) -> float:
    """Quantas polegadas da figura cabem em um ano do eixo."""
    larg = ax.get_position().width * ax.figure.get_figwidth()
    return larg / (ax.get_xlim()[1] - ax.get_xlim()[0])


def cabe(texto: str, espaco_anos: float, ax) -> str:
    """Quebra o rótulo em linhas que cabem no espaço disponível (em anos do eixo)."""
    n = max(12, int(espaco_anos * pol_por_ano(ax) / CHAR_POL))
    return "\n".join(textwrap.wrap(texto, n, break_long_words=False)) if len(texto) > n else texto


def desenha_marco(ax, r: pd.Series) -> None:
    xmin, xmax = ax.get_xlim()
    base = FAIXAS[r["faixa"]][0]
    y = base + ALTURA_LINHA[int(r["linha"])]
    if r["id"] == "selic_dez2026":  # a meta do Copom fica na mesma escala da linha da Selic, com o rótulo em cima
        y = y_selic(r["valor"])
        ax.plot(r["x0"], y, "o", color=COR["destaque"], markersize=6.5, markeredgecolor="white", markeredgewidth=1, zorder=5)
        ax.text(r["x0"], y + 0.07, r["texto"], ha="right", va="bottom", fontsize=FONTE_MARCO, color=COR["tinta"], zorder=5)
        return
    cor = COR["destaque"] if r["fora"] else COR["acento"]
    txt = r["texto"]
    if r["tipo"] == "texto":
        ax.text((r["x0"] + r["x1"]) / 2, y, txt, ha="center", va="center", fontsize=9.5,
                fontweight="semibold", color=COR["tinta"], zorder=4)
        return
    dir_ = r["alinha"] == "dir"
    folga = 0.07 / pol_por_ano(ax)  # 0,07 polegada entre o ponto e o texto
    if r["tipo"] == "faixa":
        ax.plot([max(r["x0"], xmin), min(r["x1"], xmax)], [y, y], color=cor, lw=4.2, solid_capstyle="butt", zorder=3)
        x = r["x1"] if dir_ else r["x0"]
        txt = cabe(txt, (x - xmin) if dir_ else (xmax - x), ax)
        ax.text(x, y + 0.07, txt.replace("$", r"\$"), ha="right" if dir_ else "left", va="bottom", fontsize=FONTE_MARCO,
                color=COR["tinta"], linespacing=1.1, zorder=4)
    else:
        ax.plot(r["x0"], y, "o", color=cor, markersize=6.5, markeredgecolor="white", markeredgewidth=1, zorder=4)
        x = r["x0"] - folga if dir_ else r["x0"] + folga
        txt = cabe(txt, (x - xmin) if dir_ else (xmax - x), ax)
        ax.text(x, y, txt.replace("$", r"\$"), ha="right" if dir_ else "left", va="center", fontsize=FONTE_MARCO,
                color=COR["tinta"], linespacing=1.1, zorder=4)


def prepara_eixo(ax, xmin: float, xmax: float) -> None:
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(0, 3)
    ax.set_yticks([])
    for s in ("left", "top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(COR["base"])
    ax.tick_params(axis="x", length=0, pad=4)
    for y in (1, 2):
        ax.axhline(y, color=COR["base"], lw=0.8, zorder=1)


def figura(d: pd.DataFrame) -> plt.Figure:
    e = eras()
    fig = plt.figure(figsize=(TAM[0], TAM[1] + 0.35))
    esq = fig.add_axes([0.105, 0.075, 0.5, 0.735])
    dir_ = fig.add_axes([0.625, 0.075, 0.37, 0.735])
    prepara_eixo(esq, 2001.5, 2023.5)
    prepara_eixo(dir_, 2023.5, 2026.5)

    # eras ao fundo, com o nome em cima (alternando a altura para os nomes não se tocarem)
    for i, r in e.reset_index(drop=True).iterrows():
        if i % 2 == 0:
            esq.axvspan(r["inicio"] - 0.5, r["fim"] + 0.5, color=COR["plano"], zorder=0, lw=0)
        anos = r["fim"] - r["inicio"] + 1
        nome = "\n".join(textwrap.wrap(r["era"], max(8, int(anos * 4.6)), break_long_words=False))
        y = 3.07 if i % 2 == 0 else 3.42
        esq.text((r["inicio"] + r["fim"]) / 2, y, nome, ha="center", va="bottom", fontsize=8.2, color=COR["texto2"],
                 linespacing=1.1, clip_on=False)
    esq.set_xticks(e["inicio"].tolist())
    esq.set_xticklabels([str(a) for a in e["inicio"]], fontsize=9.5)

    # 2024–2026: fora dos dados
    dir_.axvspan(2023.5, 2026.5, color=COR["destaque_claro"], zorder=0, lw=0)
    dir_.text(2025, 3.07, "2024–2026\nfora dos dados", ha="center", va="bottom", fontsize=9, fontweight="semibold",
              color=COR["destaque"], linespacing=1.1, clip_on=False)
    dir_.set_xticks([2024, 2025, 2026])
    dir_.set_xticklabels(["2024", "2025", "2026"], fontsize=9.5)

    # economia: anos com trimestre em recessão (CODACE) e anos de queda do PIB (IBGE), de src/timeline.py
    for a in RECESSAO_CODACE:
        esq.plot([a - 0.42, a + 0.42], [Y_RECESSAO] * 2, color=COR["destaque"], lw=4.2, solid_capstyle="butt", zorder=3)
    esq.plot(QUEDA_PIB_IBGE, [Y_QUEDA_PIB] * len(QUEDA_PIB_IBGE), "v", color=COR["tinta"], markersize=6.5, zorder=3)

    # Selic do ano: linha na metade de cima da faixa de economia, nos dois painéis
    s = selic_anual()
    for ax, (a0, a1) in ((esq, (2002, 2023)), (dir_, (2024, 2026))):
        x = s.loc[a0:a1]
        ax.plot(x.index, [y_selic(v) for v in x["selic"]], color=COR["texto2"], lw=1.5, zorder=3)
        cheio = x[x["meses"] == 12]
        ax.plot(cheio.index, [y_selic(v) for v in cheio["selic"]], "o", color=COR["texto2"], markersize=2.8, zorder=3)
        parcial = x[x["meses"] < 12]
        ax.plot(parcial.index, [y_selic(v) for v in parcial["selic"]], "o", mfc="white", mec=COR["texto2"], markersize=4, zorder=3)
    dentro = s.loc[2002:2023, "selic"]
    for a in dict.fromkeys([int(dentro.idxmax()), 2009, int(dentro.idxmin())]):
        esq.text(a, y_selic(dentro[a]) + 0.045, br(dentro[a], 1) + "%", ha="center", va="bottom", fontsize=7.8,
                 color=COR["texto2"], zorder=4)

    for _, r in d[d["figura"] == 1].iterrows():
        desenha_marco(dir_ if r["fora"] else esq, r)

    # nomes das faixas e chave da faixa de economia
    for _, (base, nome) in FAIXAS.items():
        fig.text(0.008, esq.transData.transform((0, base + 0.86))[1] / fig.bbox.height, nome, ha="left", va="top",
                 fontsize=10.5, fontweight="semibold", color=COR["tinta"], linespacing=1.1)
    y_chave = lambda y: esq.transData.transform((0, y))[1] / fig.bbox.height  # noqa: E731
    fig.add_artist(plt.Line2D([0.008, 0.02], [y_chave(2.56)] * 2, color=COR["texto2"], lw=1.5, transform=fig.transFigure))
    fig.text(0.026, y_chave(2.56), "Selic do ano", fontsize=8, va="center", color=COR["texto2"])
    fig.add_artist(plt.Line2D([0.014], [y_chave(Y_QUEDA_PIB)], marker="v", color=COR["tinta"], markersize=6, transform=fig.transFigure))
    fig.text(0.026, y_chave(Y_QUEDA_PIB), "PIB do ano caiu", fontsize=8, va="center", color=COR["texto2"])
    fig.add_artist(plt.Line2D([0.008, 0.02], [y_chave(Y_RECESSAO)] * 2, color=COR["destaque"], lw=4.2, solid_capstyle="butt",
                              transform=fig.transFigure))
    fig.text(0.026, y_chave(Y_RECESSAO), "recessão no ano", fontsize=8, va="center", color=COR["texto2"])
    return fig


def main() -> int:
    aplica()
    d = marcos()
    salva(figura(d), OUT)
    registra_texto(
        "contexto", TITULO,
        "Linha do tempo em três faixas. Fundo cinza: as sete eras do período dos dados (2002–2023). "
        "À direita, 2024–2026, fora do período dos dados: serve de contexto e não entra nos modelos. "
        "Valores de 2024–2026 em R$ correntes, de fontes oficiais e de imprensa, a conferir no Relatório Anual 2025 do BNDES. "
        "Selic do ano: taxa mensal do BCB acumulada no ano; 2026 (ponto vazio) vai de janeiro a outubro, anualizada; "
        "o ponto em âmbar de dez/2026 é a meta definida pelo Copom. "
        "Recessão no ano: algum trimestre em recessão (CODACE/FGV). Análise descritiva: coincidência de datas não é causa.",
        "Linha do tempo do projeto (BNDES, TCU, leis federais, CODACE/FGV, IBGE); Selic: BCB (série 4390); 2024–2026: Agência Gov, BNDES, "
        "Copom/BCB e imprensa. A fonte de cada marco está em research/contexto_2002_2023.csv e research/contexto_2024_2026.csv.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
