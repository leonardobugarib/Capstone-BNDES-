"""Apresentação em um arquivo HTML autônomo, para abrir sem o site e sem internet.

Por que existe: na banca, o projetor ou a rede podem falhar. Este script renderiza
`site/apresentacao.qmd` com `embed-resources: true` (figuras, fontes, CSS e JavaScript
dentro do próprio HTML) e grava em `outputs/apresentacao/`:

- `apresentacao.html`: o deck inteiro num arquivo só;
- `painel.html`: o painel interativo, ao lado, porque o slide da demonstração o abre
  por um link relativo (um iframe não pode ser embutido).

Basta copiar a pasta `outputs/apresentacao/` para um pen drive e abrir `apresentacao.html`.
Precisa do Quarto instalado e de `python -m src.site_numeros` rodado antes.
Uso: python -m src.apresentacao_offline
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DESTINO = ROOT / "outputs" / "apresentacao"



def quarto() -> str:
    """Caminho do executável do Quarto (PATH ou instalação por usuário no Windows)."""
    q = shutil.which("quarto")
    if q:
        return q
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "Apps" / "Quarto" / "bin" / "quarto.exe"
    if local.exists():
        return str(local)
    raise SystemExit("Quarto não encontrado. Instale em https://quarto.org e rode de novo.")


def main() -> int:
    # Cópia temporária do deck com embed-resources ligado no cabeçalho (a opção pela linha de comando não vale para
    # formatos de um projeto). Para o Quarto ler as variáveis do projeto (_variables.yml), a cópia entra na lista
    # de páginas do _quarto.yml só durante a renderização; o arquivo original é restaurado no fim.
    src = (SITE / "apresentacao.qmd").read_text(encoding="utf-8")
    if "    embed-resources: false" not in src:
        raise SystemExit("cabeçalho de site/apresentacao.qmd mudou: ajuste apresentacao_offline.py")
    cfg = SITE / "_quarto.yml"
    cfg_original = cfg.read_text(encoding="utf-8")
    if "    - apresentacao.qmd\n" not in cfg_original:
        raise SystemExit("lista de páginas do _quarto.yml mudou: ajuste apresentacao_offline.py")
    temp = SITE / "apresentacao_offline.qmd"
    temp.write_text(src.replace("    embed-resources: false", "    embed-resources: true", 1), encoding="utf-8")
    try:
        cfg.write_text(cfg_original.replace("    - apresentacao.qmd\n", "    - apresentacao.qmd\n    - apresentacao_offline.qmd\n", 1),
                       encoding="utf-8")
        subprocess.run([quarto(), "render", str(temp)], check=True, cwd=ROOT)
    finally:
        cfg.write_text(cfg_original, encoding="utf-8")
        temp.unlink(missing_ok=True)
    nome = temp.with_suffix(".html").name
    gerado = next(p for p in (SITE / nome, SITE / "_site" / nome) if p.exists())
    DESTINO.mkdir(parents=True, exist_ok=True)
    shutil.move(str(gerado), DESTINO / "apresentacao.html")
    for resto in (SITE / "apresentacao_offline_files", SITE / "_site" / "apresentacao_offline_files"):
        shutil.rmtree(resto, ignore_errors=True)
    shutil.copy2(SITE / "painel.html", DESTINO / "painel.html")
    tam = (DESTINO / "apresentacao.html").stat().st_size / 1e6
    print(f"ok: outputs/apresentacao/apresentacao.html ({tam:.1f} MB) e painel.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
