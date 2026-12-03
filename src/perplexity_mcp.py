"""Cliente mínimo do servidor MCP da Perplexity (o mesmo configurado em `.mcp.json`).

Por que existe: quando o servidor MCP não está carregado como ferramenta na sessão do
Claude, esta é a forma reprodutível de chamar `perplexity_research` (ou outra ferramenta)
com a chave `PERPLEXITY_API_KEY`. A resposta é gravada sem edição; quem decide o que fazer
com ela é o Leonardo.

Uso:
    python -m src.perplexity_mcp list
    python -m src.perplexity_mcp perplexity_research PERGUNTA.txt SAIDA.json [--sistema PERPLEXITY.md]

Com `--sistema`, o texto de `PERPLEXITY.md` abaixo da primeira linha `---` vira a mensagem de sistema.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests

URL = "https://api.perplexity.ai/mcp"


def _headers() -> dict:
    return {"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}",
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}


def _parse(r: requests.Response) -> dict:
    """Aceita resposta em JSON puro ou em fluxo SSE (fica com a última mensagem `data:`)."""
    if "event-stream" in r.headers.get("content-type", ""):
        out = None
        for line in r.text.splitlines():
            if line.startswith("data:"):
                out = json.loads(line[5:].strip())
        return out
    return r.json()


def session() -> dict:
    """Abre a sessão MCP (initialize + initialized) e devolve os cabeçalhos com o id da sessão."""
    h = _headers()
    r = requests.post(URL, headers=h, timeout=60, json={
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "capstone-client", "version": "1"}}})
    r.raise_for_status()
    if sid := r.headers.get("mcp-session-id"):
        h["mcp-session-id"] = sid
    requests.post(URL, headers=h, timeout=60, json={"jsonrpc": "2.0", "method": "notifications/initialized"})
    return h


def call(h: dict, method: str, params: dict, timeout: int = 1500) -> dict:
    r = requests.post(URL, headers=h, timeout=timeout, json={"jsonrpc": "2.0", "id": 2, "method": method, "params": params})
    r.raise_for_status()
    return _parse(r)


def texto(res: dict) -> str:
    """Junta os blocos de texto da resposta de uma ferramenta."""
    return "\n".join(c.get("text", "") for c in res["result"]["content"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ferramenta")
    ap.add_argument("pergunta", nargs="?")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--sistema")
    a = ap.parse_args(argv)
    h = session()
    if a.ferramenta == "list":
        for t in call(h, "tools/list", {})["result"]["tools"]:
            print(t["name"])
        return 0
    msgs = []
    if a.sistema:
        s = Path(a.sistema).read_text(encoding="utf-8")
        msgs.append({"role": "system", "content": s.split("\n---\n", 1)[1]})
    msgs.append({"role": "user", "content": Path(a.pergunta).read_text(encoding="utf-8")})
    res = call(h, "tools/call", {"name": a.ferramenta, "arguments": {"messages": msgs}})
    Path(a.saida).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", a.saida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
