"""Grava a resposta da Perplexity (JSON bruto de `src/perplexity_mcp.py`) em Markdown, sem editar o texto.

Por que existe: a regra do projeto é guardar a resposta integral. Este script só junta um
cabeçalho (ferramenta, data, onde está a pergunta), o texto da resposta tal como veio, as
fontes citadas (se o JSON trouxer) e a pergunta enviada, no fim. Nenhuma palavra da resposta muda.

Uso: python -m src.perplexity_md BRUTO.json PERGUNTA.txt SAIDA.md --titulo T28_cempre --ferramenta perplexity_research
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bruto")
    ap.add_argument("pergunta")
    ap.add_argument("saida")
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--ferramenta", default="perplexity_research")
    a = ap.parse_args(argv)
    res = json.loads(Path(a.bruto).read_text(encoding="utf-8"))["result"]
    if res.get("isError"):
        raise SystemExit(f"a resposta é um erro, não gravo: {res['content'][0]['text'][:200]}")
    texto = "\n".join(c.get("text", "") for c in res["content"] if c.get("type") == "text")
    hoje = dt.date.today().isoformat()
    L = [f"# {a.titulo} — resposta do Perplexity ({a.ferramenta} via MCP, {hoje})", "",
         f"> Resposta **integral e sem edição** da ferramenta `{a.ferramenta}` (servidor MCP de `.mcp.json`). "
         f"Mensagem de sistema = `PERPLEXITY.md` (abaixo da linha). JSON bruto: `{Path(a.bruto).as_posix()}`. "
         f"Pergunta enviada: ver o fim deste arquivo (`{Path(a.pergunta).as_posix()}`). Chamada feita pelo Claude com `src/perplexity_mcp.py`.", "",
         "---", "", texto, "", "---", "", "## Pergunta enviada", "", "```", Path(a.pergunta).read_text(encoding="utf-8").rstrip(), "```", ""]
    Path(a.saida).write_text("\n".join(L), encoding="utf-8")
    print("ok", a.saida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
