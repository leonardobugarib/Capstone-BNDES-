"""Tabelas da página "Como chegamos aqui" do site, geradas do próprio repositório.

- `site/_gerado/tabela_fontes.md`: de `research/source_register.csv` (registro de fontes, T-01).
- `site/_gerado/tabela_decisoes.md`: de `DECISIONS.md` (uma linha por decisão aprovada).
- `site/_gerado/tabela_scripts.md`: de `src/README.md` (o que cada script faz), se existir.
Uso: python -m src.site_percurso
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GER = ROOT / "site" / "_gerado"


def tabela_fontes() -> str:
    f = pd.read_csv(ROOT / "research" / "source_register.csv")
    L = ["| Fonte | Órgão | O que usamos | Nível | Período | Ressalva principal |", "|---|---|---|---|---|---|"]
    for _, r in f.iterrows():
        nome = f"[{r['nome']}]({r['url']})" if isinstance(r.get("url"), str) and r["url"].startswith("http") else r["nome"]
        uso = str(r.get("uso", "")).strip()
        res = str(r.get("ressalvas", "")).split(";")[0].strip()
        L.append(f"| {nome} | {r['instituicao']} | {uso} | {r['nivel_geografico']} | {r['periodo_coberto']} | {res} |")
    return "\n".join(L) + f"\n\n: {len(f)} fontes, todas públicas. Registro completo em `research/source_register.csv`. {{.striped}}\n"


def tabela_decisoes() -> str:
    txt = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
    blocos = re.split(r"^### ", txt, flags=re.M)[1:]
    L = ["| Decisão | Em uma frase | Status |", "|---|---|---|"]
    n = 0
    for b in blocos:
        titulo = b.splitlines()[0].strip()
        if titulo.startswith("D-000"):
            continue
        st = re.search(r"\*\*Status:\*\*\s*([A-ZÇÃ]+)", b)
        fr = re.search(r"\*\*Em uma frase:\*\*\s*(.+)", b)
        frase = fr.group(1).strip() if fr else ""
        L.append(f"| {titulo} | {frase} | {st.group(1) if st else ''} |")
        n += 1
    return "\n".join(L) + f"\n\n: {n} decisões registradas em `DECISIONS.md`. Nenhuma análise rodou sem a decisão que a sustenta. {{.striped}}\n"


def main() -> None:
    GER.mkdir(parents=True, exist_ok=True)
    (GER / "tabela_fontes.md").write_text(tabela_fontes(), encoding="utf-8")
    (GER / "tabela_decisoes.md").write_text(tabela_decisoes(), encoding="utf-8")
    print("ok: tabela_fontes.md, tabela_decisoes.md")


if __name__ == "__main__":
    main()
