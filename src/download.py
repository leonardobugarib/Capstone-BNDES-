"""Baixa os dados brutos do projeto para `data/raw/`.

Por que existe: toda análise precisa partir dos arquivos originais, sem edição
manual. Este script baixa cada fonte, salva com a data do download no nome
(`fonte_AAAA-MM-DD.ext`, regra do `data/raw/README.md`) e registra num
manifesto a URL, o tamanho e o hash SHA-256 de cada arquivo. O hash é uma
"impressão digital": se alguém baixar de novo e o hash mudar, a fonte mudou.

Uso (a partir da raiz do repositório):
    python -m src.download                 # baixa tudo que ainda não existe
    python -m src.download --only bndes    # só as fontes cujo id começa com "bndes"
    python -m src.download --skip-large    # pula arquivos acima de 500 MB

Nunca sobrescreve um arquivo que já existe em `data/raw/`.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
MANIFEST = ROOT / "outputs" / "tables" / "download_manifest.csv"

BNDES = "https://dadosabertos.bndes.gov.br/dataset"
SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial={ini}&dataFinal={fim}"
SIDRA = "https://apisidra.ibge.gov.br/values"


@dataclass(frozen=True)
class Source:
    """Uma fonte a baixar.

    id: nome curto, vira o prefixo do arquivo.
    url: endereço exato (ou lista de URLs, no caso de séries do BCB em blocos).
    ext: extensão do arquivo salvo.
    approx_mb: tamanho aproximado, para o filtro --skip-large.
    note: para que serve no projeto.
    """

    id: str
    url: str | list[str]
    ext: str
    approx_mb: float
    note: str


def _sgs_urls(code: int, start_year: int = 2000, end_year: int = 2026) -> list[str]:
    """A API do BCB limita cada consulta a 10 anos; quebra o período em blocos."""
    urls = []
    for ini in range(start_year, end_year + 1, 10):
        fim = min(ini + 9, end_year)
        urls.append(SGS.format(code=code, ini=f"01/01/{ini}", fim=f"31/12/{fim}"))
    return urls


SOURCES: list[Source] = [
    # --- BNDES: operações contratadas (base do subsídio por operação, gate de 11/11)
    Source(
        "bndes_operacoes_nao_automaticas",
        f"{BNDES}/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/6f56b78c-510f-44b6-8274-78a5b7e931f4/download/operacoes-financiamento-operacoes-nao-automaticas.csv",
        "csv", 20, "Operações diretas e indiretas não automáticas, com taxa, prazo e UF",
    ),
    Source(
        "bndes_operacoes_indiretas_automaticas",
        f"{BNDES}/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/612faa0b-b6be-4b2c-9317-da5dc2c0b901/download/operacoes-financiamento-operacoes-indiretas-automaticas.csv",
        "csv", 1210, "Operações indiretas automáticas (FINAME, repasses por bancos)",
    ),
    Source(
        "bndes_dicionario_nao_automaticas",
        f"{BNDES}/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/9dcdee83-de84-4547-946b-bff5335428db/download/dicionario-de-dados-operacoes-contratadas-na-forma-indireta-direta-nao-automatica.pdf",
        "pdf", 0.1, "Dicionário de dados das operações não automáticas",
    ),
    Source(
        "bndes_dicionario_indiretas_automaticas",
        f"{BNDES}/10e21ad1-568e-45e5-a8af-43f2c05ef1a2/resource/e713bb2d-427c-43a3-b2a9-9e29ea6e57bf/download/dicionario-de-dados-operacoes-contratadas-na-forma-indireta-automatica.pdf",
        "pdf", 0.1, "Dicionário de dados das operações indiretas automáticas",
    ),
    # --- BNDES: desembolsos (o dinheiro que efetivamente saiu, por mês)
    Source(
        "bndes_desembolsos_mensais",
        f"{BNDES}/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/179950b8-b504-4cc7-b0db-9c9eed99e9ba/download/desembolsos-mensais.csv",
        "csv", 755, "Desembolsos mensais por cliente, UF, município, setor e produto",
    ),
    Source(
        "bndes_dicionario_desembolsos_mensais",
        f"{BNDES}/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/d11d3295-abb5-438d-8a1d-847b0a135eff/download/dicionario-de-dados-desembolsos-mensais-do-sistema-bndes.pdf",
        "pdf", 0.1, "Dicionário de dados dos desembolsos mensais",
    ),
    Source(
        "bndes_mapeamento_cnae",
        f"{BNDES}/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/94ca01fe-7554-49a2-9200-e9625a304b88/download/desembolsos-mensais-mapeamento-de-bndes-para-cnae.csv",
        "csv", 0.1, "De-para entre setor BNDES e CNAE",
    ),
    Source(
        "bndes_desembolsos_por_uf",
        f"{BNDES}/e8af6ed2-c028-4e63-bd28-dff6c31e42d5/resource/51094971-4f4f-4c43-9912-3b2f1c9c60ed/download/desembolsos-por-uf-desembolsos.csv",
        "csv", 0.2, "Total oficial de desembolsos por UF (para conciliação)",
    ),
    # --- BCB (SGS): juros e inflação, séries mensais
    Source("bcb_selic_mensal", _sgs_urls(4390), "json", 0.1, "SGS 4390: Selic acumulada no mês (% a.m.)"),
    Source("bcb_tjlp", _sgs_urls(256), "json", 0.1, "SGS 256: TJLP (% a.a.)"),
    Source("bcb_ipca_mensal", _sgs_urls(433), "json", 0.1, "SGS 433: IPCA, variação mensal (%)"),
    Source("bcb_tlp_27572", _sgs_urls(27572, 2018), "json", 0.1,
           "SGS 27572: série mensal que começa em jan/2018, compatível com a parcela real pré-fixada da TLP (nome oficial a confirmar)"),
    # --- BCB (Focus): expectativa de IPCA para os 12 meses seguintes (D-023, T-12), diária, desde dez/2001
    Source(
        "bcb_focus_ipca_12m",
        "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoInflacao12Meses"
        "?%24filter=Indicador%20eq%20'IPCA'%20and%20Suavizada%20eq%20'S'%20and%20baseCalculo%20eq%200"
        "&%24orderby=Data%20asc&%24select=Indicador,Data,Suavizada,Mediana,baseCalculo&%24format=json&%24top=100000",
        "json", 1, "Focus (BCB): mediana da expectativa de IPCA 12 meses à frente, suavizada, base de cálculo 0 (diária)",
    ),
    # --- Tesouro Direto: preços e taxas diários de todos os títulos (NTN-B para o cenário 3 da D-001a)
    Source(
        "tesouro_direto_precos_taxas",
        "https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/precotaxatesourodireto.csv",
        "csv", 80, "Taxas dos títulos ofertados pelo Tesouro Direto (diário, por título e vencimento)",
    ),
    # --- IBGE (SIDRA): PIB por UF e população
    Source(
        "ibge_pib_uf",
        f"{SIDRA}/t/5938/n3/all/v/37/p/all?formato=json",
        "json", 0.5, "SIDRA 5938, v37: PIB a preços correntes (R$ mil), por UF",
    ),
    Source(
        "ibge_populacao_uf",
        f"{SIDRA}/t/6579/n3/all/v/9324/p/all?formato=json",
        "json", 0.2, "SIDRA 6579, v9324: população residente estimada, por UF",
    ),
    # A série de estimativas (6579) não tem os anos de contagem/censo. Eles vêm das
    # tabelas oficiais de cada levantamento (T-05, 2026-11-22).
    Source(
        "ibge_pop_contagem2007_uf",
        f"{SIDRA}/t/793/n3/all/v/93/p/2007?formato=json",
        "json", 0.01, "SIDRA 793, v93: população residente na Contagem 2007 (1º/4/2007), por UF",
    ),
    Source(
        "ibge_pop_censo2010_uf",
        f"{SIDRA}/t/202/n3/all/v/93/p/2010?formato=json",
        "json", 0.01, "SIDRA 202, v93: população residente no Censo 2010 (1º/8/2010), por UF",
    ),
    Source(
        "ibge_pop_censo2022_uf",
        f"{SIDRA}/t/4709/n3/all/v/93/p/2022?formato=json",
        "json", 0.01, "SIDRA 4709, v93: população residente no Censo 2022 (1º/8/2022), por UF",
    ),
    # T-22 / D-015 (2026-11-22): população coerente com o Censo 2022 e PIB em volume
    Source(
        "ibge_projecao_pop_2024_tab4",
        "https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/projecoes_2024_tab4_indicadores.xlsx",
        "xlsx", 2, "Projeções da População, revisão 2024 (IBGE): indicadores por UF e ano, 2000-2070, inclui população total",
    ),
    Source(
        "ibge_contas_regionais_especiais_2002_2023",
        "https://ftp.ibge.gov.br/Contas_Regionais/2023/xls/Especiais_2002_2023_xls.zip",
        "zip", 1, "Contas Regionais 2002-2023 (IBGE), tabelas especiais; Tabela 3 = série encadeada do volume do PIB por UF",
    ),
    # T-11 (a) / D-002 (2026-12-12): PIB dos Municípios, para o teste com o município como unidade.
    # Um pedido por ano (o SIDRA limita o número de valores por consulta).
    Source(
        "ibge_pib_municipios",
        [f"{SIDRA}/t/5938/n6/all/v/37/p/{a}?formato=json" for a in range(2002, 2024)],
        "json", 30, "SIDRA 5938, v37: PIB a preços correntes (R$ mil), por município, 2002-2023 (S-004)",
    ),
    # T-39 (2026-12-17): população estimada por município em 2006, para separar municípios pequenos e grandes.
    Source(
        "ibge_pop_municipios_2006",
        f"{SIDRA}/t/6579/n6/all/v/9324/p/2006?formato=json",
        "json", 1, "SIDRA 6579, v9324: população residente estimada (pessoas), por município, 2006",
    ),
    # T-29 / D-027 (2026-12-12): salário da H5 pelo CEMPRE do IBGE (S-014). Duas tabelas porque a
    # série muda de metodologia em 2022: 1685 (2006-2021, encerrada) e 9509 (2022 em diante).
    # v708 assalariados em 31/12; v5944 assalariado médio; v662 salários (R$ mil); v10143 salário médio mensal (R$).
    Source(
        "ibge_cempre_1685_uf",
        f"{SIDRA}/t/1685/n3/all/v/708,5944,662,10143/p/all?formato=json",
        "json", 0.3, "SIDRA 1685 (CEMPRE, série encerrada em 2021): assalariados, salários e salário médio mensal por UF, 2006-2021",
    ),
    Source(
        "ibge_cempre_9509_uf",
        f"{SIDRA}/t/9509/n3/all/v/708,5944,662,10143/p/all?formato=json",
        "json", 0.1, "SIDRA 9509 (CEMPRE, série nova desde 2022): assalariados, salários e salário médio mensal por UF, 2022-2024",
    ),
    # T-31/T-33 (2026-12-12): contorno das UFs para o mapa e o painel (API de malhas do IBGE, qualidade mínima: leve para o celular).
    Source(
        "ibge_malha_uf",
        "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=UF",
        "geojson", 0.3, "Malha das 27 UFs (IBGE, API de malhas v3, qualidade mínima); `codarea` = código IBGE da UF",
    ),
    # T-12b / D-027 (3) (2026-12-12): calibração contra a série oficial do subsídio implícito (T-30).
    Source(
        "tesouro_boletim_subsidios_bndes_5bim2026",
        "https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56337_1841847/"
        "Boletim%20de%20Subs%C3%ADdios%20do%20Tesouro%20Nacional%20ao%20BNDES%20e%20a%20FINEP%20-%205%C2%BA%20Bimestre%202026.pdf",
        "pdf", 1, "Boletim de Subsídios do Tesouro ao BNDES e à FINEP, 5º bimestre de 2026; Tabela I (p. 4): explícito e implícito por ano, R$ correntes",
    ),
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _download_stream(url: str, dest: Path, retries: int = 8) -> None:
    """Baixa em pedaços (arquivos de 1 GB não cabem bem na memória).

    Se a conexão cair no meio, retoma de onde parou (cabeçalho HTTP Range),
    em vez de recomeçar do zero.
    """
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        done = tmp.stat().st_size if tmp.exists() else 0
        headers = {"Range": f"bytes={done}-"} if done else {}
        try:
            with requests.get(url, stream=True, timeout=120, headers=headers) as r:
                if r.status_code == 416:  # nada mais a baixar
                    break
                r.raise_for_status()
                if done and r.status_code != 206:  # servidor ignorou o Range: recomeça
                    done = 0
                with tmp.open("ab" if done else "wb") as f:
                    for chunk in r.iter_content(chunk_size=1 << 20):
                        f.write(chunk)
            break
        except (requests.ConnectionError, requests.exceptions.ChunkedEncodingError) as e:
            print(f"  conexão caiu (tentativa {attempt}/{retries}), retomando: {e}", file=sys.stderr)
            if attempt == retries:
                raise
    tmp.rename(dest)


def _download_json_blocks(urls: list[str], dest: Path) -> None:
    """Junta as respostas em blocos do BCB num único JSON (lista de registros)."""
    records: list[dict] = []
    for url in urls:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        records.extend(r.json())
    dest.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")


def _append_manifest(row: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    new = not MANIFEST.exists()
    with MANIFEST.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def existing_file(source: Source) -> Path | None:
    """Devolve o download mais recente desta fonte, se houver."""
    files = sorted(RAW_DIR.glob(f"{source.id}_????-??-??.{source.ext}"))
    return files[-1] if files else None


def download(source: Source, today: str) -> Path:
    """Baixa uma fonte, se ainda não existir, e registra no manifesto."""
    found = existing_file(source)
    if found:
        print(f"[já existe] {found.name}")
        return found
    dest = RAW_DIR / f"{source.id}_{today}.{source.ext}"
    print(f"[baixando] {source.id} -> {dest.name}")
    if isinstance(source.url, list):
        _download_json_blocks(source.url, dest)
    else:
        try:
            _download_stream(source.url, dest)
        except requests.RequestException as e:
            # o CDN do Tesouro às vezes não responde ao requests no tempo limite, mas responde ao curl (12/12)
            if not shutil.which("curl"):
                raise
            print(f"  requests falhou ({e.__class__.__name__}); tentando com curl", file=sys.stderr)
            subprocess.run(["curl", "-sSL", "-A", "Mozilla/5.0", "--max-time", "300", "-o", str(dest), source.url], check=True)
    _append_manifest({
        "id": source.id,
        "arquivo": dest.name,
        "url": source.url if isinstance(source.url, str) else " | ".join(source.url),
        "data_download": today,
        "bytes": dest.stat().st_size,
        "sha256": _sha256(dest),
        "nota": source.note,
    })
    return dest


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", help="baixa só as fontes cujo id começa com este prefixo")
    p.add_argument("--skip-large", action="store_true", help="pula arquivos acima de 500 MB")
    args = p.parse_args(argv)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    failures = []
    for s in SOURCES:
        if args.only and not s.id.startswith(args.only):
            continue
        if args.skip_large and s.approx_mb > 500:
            print(f"[pulado, grande] {s.id} (~{s.approx_mb:.0f} MB)")
            continue
        try:
            download(s, today)
        except Exception as e:  # registra e segue para a próxima fonte
            print(f"[FALHOU] {s.id}: {e}", file=sys.stderr)
            failures.append(s.id)
    if failures:
        print(f"Falharam: {', '.join(failures)}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
