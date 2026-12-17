"""O que é público (site, deck, notas do apresentador, painel, títulos e legendas das figuras) não traz códigos internos.

Os códigos (D-0xx, T-xx, R-xx, H1…H8) continuam no repositório: DECISIONS.md, TASKS.md, outputs/tables/*.md.
No site, só a página "Como chegamos aqui" (percurso) os mostra, na tabela de decisões e no registro de fontes.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CODIGO = re.compile(r"\bD-0\d{2}[a-z]?\b|\bT-\d{2}[a-z]?\b|\bR-\d{2}\b|\bH[1-8]\b")
EXCECOES = {"percurso.qmd", "tabela_decisoes.md", "tabela_fontes.md"}


def _publicos() -> list[Path]:
    arqs = list(SITE.glob("*.qmd")) + list((SITE / "_gerado").glob("*.md")) + [SITE / "_variables.yml", SITE / "painel.html",
                                                                                 ROOT / "outputs" / "apresentacao" / "figuras_textos.json"]
    return [a for a in arqs if a.exists() and a.name not in EXCECOES]


def test_nenhum_codigo_interno_no_que_e_publico():
    achados = []
    for a in _publicos():
        for n, linha in enumerate(a.read_text(encoding="utf-8").splitlines(), 1):
            for m in CODIGO.finditer(linha):
                achados.append(f"{a.relative_to(ROOT)}:{n}: {m.group()}")
    assert not achados, "códigos internos em arquivos públicos:\n" + "\n".join(achados[:30])


def test_percurso_explica_o_registro():
    txt = (SITE / "percurso.qmd").read_text(encoding="utf-8")
    assert "registro interno numerado" in txt and "DECISIONS.md" in txt


def test_rotulos_de_analise_sem_caixa_alta():
    """'Análise descritiva', não 'DESCRITIVO': o rótulo em maiúsculas parecia um grito no site e no deck."""
    caixa_alta = re.compile(r"\b(DESCRITIV[OA]S?|PREDITIV[OA]S?|PRESCRITIV[OA]S?|ASSOCIAÇÃO|CAUSAL)\b")
    achados = [f"{a.relative_to(ROOT)}:{n}" for a in _publicos() + [SITE / "percurso.qmd"]
               for n, linha in enumerate(a.read_text(encoding="utf-8").splitlines(), 1) if caixa_alta.search(linha)]
    assert not achados, achados[:20]
    css = (SITE / "tema" / "tema.scss").read_text(encoding="utf-8") + (SITE / "tema" / "site.scss").read_text(encoding="utf-8")
    assert "uppercase" not in css
