"""Identidade visual única das figuras, do site, do deck e do painel.

Por que existe: antes, cada script tinha a sua paleta e o seu tamanho de letra, e os slides
traziam o título "queimado" dentro da imagem, em letra muito grande. Agora:

- uma paleta só, conferida para daltonismo (distância OKLab ≥ 12 entre as três cores de série,
  inclusive na simulação de deuteranopia, protanopia e tritanopia);
- uma fonte só, Public Sans (licença SIL OFL, arquivos em `site/tema/fontes/`), a mesma do site;
- a figura não traz título: o título é escrito a partir dos números e vai para o HTML
  (`registra_texto` grava em `outputs/apresentacao/figuras_textos.json`, que o
  `src/site_numeros.py` lê). Assim o slide e o relatório usam o mesmo texto, com letra do site.

Uso: `from src.estilo import COR, aplica, registra_texto, salva`.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTES = ROOT / "site" / "tema" / "fontes"
TEXTOS = ROOT / "outputs" / "apresentacao" / "figuras_textos.json"
FAMILIA = "Public Sans"

# Paleta (mesmos valores de site/tema/_paleta.scss)
COR = {
    "tinta": "#18222F",      # texto principal
    "texto2": "#4B5664",     # texto secundário, rótulos de eixo
    "mudo": "#7D8794",       # notas, marcas de eixo
    "linha": "#E3E7EB",      # grade
    "base": "#C9CFD6",       # linha de base, eixo
    "fundo": "#FFFFFF",
    "plano": "#F3F5F7",      # faixas de fundo (eras, recessões)
    "neutro": "#A9B1BA",     # série de referência (população, "sem BNDES")
    "acento": "#0E6E6B",     # série principal (crédito, modelo com BNDES)
    "acento_claro": "#79B6AE",
    "destaque": "#C0712F",   # custo, subsídio, o que pede atenção
    "destaque_claro": "#F6E7DA",
}
RAMPA = ["#E3F0EE", "#B4D7D2", "#79B6AE", "#3E8F87", "#0E6E6B", "#0A4F4D"]  # sequencial (mapa)

# Figura para slide e relatório: larga, deixa espaço para o título em HTML acima dela
TAM = (10.5, 4.55)
DPI = 200


def registra_fonte() -> None:
    """Registra a Public Sans no matplotlib (os .ttf ficam no repositório; funciona no Colab)."""
    from matplotlib import font_manager
    for f in FONTES.glob("*.ttf"):
        font_manager.fontManager.addfont(str(f))


def aplica() -> None:
    """Estilo matplotlib: letra contida, eixos discretos, grade clara."""
    import matplotlib.pyplot as plt
    registra_fonte()
    plt.rcParams.update({
        "font.family": FAMILIA, "font.size": 11.5, "axes.titlesize": 12.5, "axes.titleweight": "semibold",
        "axes.titlelocation": "left", "axes.titlepad": 8, "axes.labelsize": 11, "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
        "axes.edgecolor": COR["base"], "axes.labelcolor": COR["texto2"], "axes.titlecolor": COR["tinta"],
        "xtick.color": COR["mudo"], "ytick.color": COR["mudo"], "xtick.labelcolor": COR["texto2"], "ytick.labelcolor": COR["texto2"],
        "text.color": COR["tinta"], "figure.facecolor": COR["fundo"], "axes.facecolor": COR["fundo"],
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "grid.color": COR["linha"], "grid.linewidth": 0.8,
        "legend.frameon": False, "legend.fontsize": 10.5, "axes.unicode_minus": True,
        "axes.prop_cycle": __import__("cycler").cycler(color=[COR["acento"], COR["destaque"], COR["neutro"]]),
    })


def br(x: float, casas: int = 0) -> str:
    """Número no formato brasileiro, com o sinal de menos tipográfico."""
    s = f"{abs(x):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if x < 0 and round(abs(x), casas) != 0 else "") + s


def rs(x: float, casas: int = 0, unidade: str = "") -> str:
    """'R\\$ 1.234' para o matplotlib (a barra evita que '$' vire fórmula)."""
    return ("−" if x < 0 else "") + "R\\$ " + br(abs(x), casas) + (f" {unidade}" if unidade else "")


def registra_texto(nome: str, titulo: str, legenda: str, fonte: str) -> None:
    """Guarda o título (a mensagem), a legenda (o que é a figura) e a fonte para o HTML."""
    TEXTOS.parent.mkdir(parents=True, exist_ok=True)
    d = json.loads(TEXTOS.read_text(encoding="utf-8")) if TEXTOS.exists() else {}
    d[nome] = {"titulo": titulo.replace("R\\$", "R$"), "legenda": legenda.replace("R\\$", "R$"), "fonte": fonte}
    TEXTOS.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def salva(fig, caminho: Path) -> Path:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=DPI, facecolor=COR["fundo"])
    import matplotlib.pyplot as plt
    plt.close(fig)
    print("ok:", caminho.name)
    return caminho
