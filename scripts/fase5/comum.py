"""Constantes e verificações comuns da Etapa A da Fase 5.

Preparação registrada em docs/FASE5_ETAPA_A_PRONTIDAO.md. O desenho
congelado é o de docs/FASE5_PRE_REGISTRO_V2.md (commit b72293d);
este módulo não altera código congelado (binary/), parâmetros nem
critérios — apenas fixa, antes de qualquer coleta, os valores que a
V2 já registrou.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Janela registrada (V2 §2.3): avaliação [2023-11-05, 2025-11-05) UTC,
# aquecimento de no máximo 300 candles M1 imediatamente anteriores.
JANELA_INICIO = int(datetime(2023, 11, 5, tzinfo=timezone.utc).timestamp())
JANELA_FIM = int(datetime(2025, 11, 5, tzinfo=timezone.utc).timestamp())
AQUECIMENTO_CANDLES = 300
COLETA_INICIO = JANELA_INICIO - AQUECIMENTO_CANDLES * 60
COLETA_FIM = JANELA_FIM  # exclusivo: último candle começa em FIM-60

PRODUTO = "ETH-USD"
GRANULARIDADE = 60
CHUNK_MINUTOS = 300  # teto da API pública Coinbase (V2 §6.1)
PAUSA_SEGUNDOS = 0.15  # pausa mínima entre requisições (V2 §6.1)

HASH_CONGELAMENTO = (
    "c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d")
HEAD_CONGELADO = "d011499"
COMMIT_PRE_REGISTRO_V2 = "b72293d"

# Análise (V2 §1.2, §6.1): grade 5 min alinhada à epoch, trailing 300,
# entrada open t+1, expiração 15 min, payout de cenário 0,80.
GRADE_SEGUNDOS = 300
TRAILING_CANDLES = 300
EXPIRACAO_MINUTOS = 15
PAYOUT_CENARIO = 0.80
R1_SIMULACOES = 100_000
R1_MIN_SHIFT = 3  # grades (V2 §6.1)
BOOTSTRAP_REPLICAS = 20_000  # blocos de 7 dias (V2 §5/§6.1)
BOOTSTRAP_BLOCO_DIAS = 7
SEED = 20261211  # seed fixa registrada (R1, bootstrap, baseline aleatório)
COMPLETUDE_MINIMA = 0.999  # 99,9% dos minutos da janela (V2 §6.1)

DIR_ETAPA_A = ROOT / "storage" / "fase5" / "etapa_a"
DIR_RAW = DIR_ETAPA_A / "raw"
ARQ_CSV = DIR_ETAPA_A / "ETH-USD_1m.csv"
ARQ_MANIFESTO = DIR_ETAPA_A / "manifesto.json"
ARQ_PROGRESSO = DIR_ETAPA_A / "progresso_coleta.json"
ARQ_QUALIDADE = DIR_ETAPA_A / "qualidade.json"
ARQ_RESULTADOS = DIR_ETAPA_A / "resultados.json"
ARQ_SINAIS = DIR_ETAPA_A / "sinais.csv"
ARQ_LEDGER = DIR_ETAPA_A / "pvalues.jsonl"


def iso(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def sha256_arquivo(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def git_head() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return "desconhecido"


def verificar_hash_congelamento() -> dict:
    """Reproduz o hash da V2 §8.1 a partir dos arquivos atuais.

    A configuração canônica é lida do bloco JSON do próprio documento
    V2, para não depender de transcrição manual.
    """
    import re
    doc = (ROOT / "docs" / "FASE5_PRE_REGISTRO_V2.md").read_text(
        encoding="utf-8")
    m = re.search(r"```json\n(\{.*?\})\n```", doc, re.S)
    if not m:
        raise RuntimeError("configuração canônica não encontrada na V2")
    config = json.loads(m.group(1))
    linhas = [f"HEAD {HEAD_CONGELADO}"]
    for p in sorted((ROOT / "binary").glob("*.py")):
        linhas.append(f"{p.relative_to(ROOT).as_posix()} "
                      f"{sha256_arquivo(p)}")
    linhas.append("CONFIG_JSON " + json.dumps(
        config, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")))
    manifesto = "\n".join(linhas) + "\n"
    obtido = hashlib.sha256(manifesto.encode()).hexdigest()
    return {"esperado": HASH_CONGELAMENTO, "obtido": obtido,
            "confere": obtido == HASH_CONGELAMENTO}
