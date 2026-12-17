"""Figura e slide "Por que agora" (linha do tempo 2002–2026): fontes, valores lidos do CSV e nada sobre eleição ou governo."""
import re
from pathlib import Path

import pandas as pd

from src.slide_contexto import CSV_FORA, formata, marcos, valores

ROOT = Path(__file__).resolve().parents[1]
PROIBIDO = re.compile(r"elei|reelei|governo|Lula|presidente|posse", re.IGNORECASE)


def test_todo_marco_tem_fonte_e_cai_no_csv_certo():
    d = marcos()  # marcos() já confere fonte, faixa, tipo e o corte 2023/2024
    assert set(d.loc[d["fora"], "id"]) >= {"nib_meta", "recorde_2025", "soberano_3a", "selic_dez2026"}
    assert d.loc[~d["fora"], "x1"].max() <= 2023.5 and d.loc[d["fora"], "x0"].min() >= 2023.5


def test_valores_saem_do_csv():
    f = pd.read_csv(CSV_FORA).set_index("id")
    v = valores()
    assert v["recorde_2025"] == "R$ 169,7 bi" == formata(f.loc["recorde_2025", "valor"], "R$ bi")
    assert v["selic"] == "13,75%" and v["nib_meta"] == "R$ 300 bi" and v["nib_reforco"] == "R$ 70 bi"
    assert v["soberano"] == "R$ 22,6 bi"
    # nenhum número digitado no rótulo: os valores entram por {v1}/{v2}
    assert not f["rotulo"].str.contains(r"\d+,\d|R\$ \d", regex=True).any()


def test_slide_por_que_agora_sem_eleicao_nem_governo():
    d = marcos()
    textos = list(d.loc[d["figura"] == 1, "texto"])
    deck = (ROOT / "site" / "apresentacao.qmd").read_text(encoding="utf-8")
    ini = deck.index("{{< var fig.contexto.titulo >}}")
    slide = deck[ini:deck.index("\n## ", ini)]
    from src.slide_contexto import TITULO
    for t in textos + [slide, TITULO]:
        assert not PROIBIDO.search(t), t


def test_figura_gerada():
    assert (ROOT / "site" / "figuras" / "slide_contexto.png").exists()


def test_selic_anual():
    from src.slide_contexto import selic_anual
    s = selic_anual()
    assert s.index.min() == 2002 and s.index.max() >= 2026
    assert (s.loc[:s.index.max() - 1, "meses"] == 12).all()
    assert 9 < s.loc[2009, "selic"] < 11 and 2 < s.loc[2020, "selic"] < 3.5  # ordem de grandeza conhecida
