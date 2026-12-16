"""O notebook de reprodução chama todos os scripts do pipeline, na ordem do src/README.md, e nada além disso."""

import re
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
FORA = {"perplexity_mcp", "perplexity_md", "hypotheses_fase2", "estilo", "apresentacao_offline"}  # ferramentas, módulos importados por outros scripts ou que precisam do Quarto (ausente no Colab)


def _ordem_readme() -> list[str]:
    txt = (ROOT / "src" / "README.md").read_text(encoding="utf-8")
    nomes = re.findall(r"`([a-z0-9_]+)\.py`", txt)
    return [n for n in dict.fromkeys(nomes) if n not in FORA]


def _chamadas_notebook() -> list[str]:
    nb = nbformat.read(ROOT / "notebooks" / "00_reproduzir_tudo.ipynb", as_version=4)
    nbformat.validate(nb)
    codigo = "\n".join(c.source for c in nb.cells if c.cell_type == "code")
    return re.findall(r'rodar\("([a-z0-9_]+)"', codigo)


def test_notebook_segue_o_readme():
    readme, nb = _ordem_readme(), _chamadas_notebook()
    assert set(nb) == set(readme), (set(readme) - set(nb), set(nb) - set(readme))
    assert nb == [n for n in readme if n in nb]  # mesma ordem
    for n in nb:
        assert (ROOT / "src" / f"{n}.py").exists(), n


def test_notebook_nao_tem_logica_propria():
    nb = nbformat.read(ROOT / "notebooks" / "00_reproduzir_tudo.ipynb", as_version=4)
    codigo = "\n".join(c.source for c in nb.cells if c.cell_type == "code")
    for proibido in ("pd.read_csv", "import pandas", "groupby", "to_csv"):
        assert proibido not in codigo, proibido


def test_celulas_compilam():
    """Cada célula de código é Python válido (as linhas `!` e `%` do Colab viram `pass`)."""
    nb = nbformat.read(ROOT / "notebooks" / "00_reproduzir_tudo.ipynb", as_version=4)
    for i, c in enumerate(c for c in nb.cells if c.cell_type == "code"):
        src = "\n".join(re.sub(r"^(\s*)[!%].*$", r"\1pass", l) for l in c.source.splitlines())
        compile(src, f"celula_{i}", "exec")
