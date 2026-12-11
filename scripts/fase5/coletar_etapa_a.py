"""Coleta Coinbase M1 ETH-USD da Etapa A (Fase 5) — PREPARADO, NÃO EXECUTADO.

Janela registrada (V2 §2.3): aquecimento de 300 candles +
[2023-11-05T00:00:00Z, 2025-11-05T00:00:00Z). Paginação de 300
candles/requisição com extremos inclusivos (fim = início+299min,
conforme docs/FASE4_DADOS_M1.md §2.1), pausa >= 0,15 s, parada
imediata em HTTP 429 (V2 §6.1).

Travas:
- Sem --confirmo-autorizacao-kaua, recusa rodar (só --dry-run, que
  imprime o plano sem nenhuma requisição de rede).
- Recusa sobrescrever manifesto existente; chunks já coletados e com
  SHA-256 conferindo no progresso são reaproveitados (retomada após
  parada, sem recoletar nem duplicar).
- Recusa qualquer janela diferente da registrada: não há parâmetro
  de janela.

Saídas em storage/fase5/etapa_a/: raw/chunk_<epoch>.json (resposta
bruta por requisição), progresso_coleta.json, ETH-USD_1m.csv
(ts,open,high,low,close,volume) e manifesto.json com SHA-256 por
arquivo, origem e horários de coleta.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

URL = (f"https://api.exchange.coinbase.com/products/{comum.PRODUTO}"
       f"/candles")
HEADERS = {"User-Agent": "orion-fase5-etapa-a/1.0 (coleta historica "
                         "pre-registrada; contato via repositorio)"}


def plano_chunks() -> list[tuple[int, int]]:
    """[(inicio_epoch, fim_epoch_inclusivo)] cobrindo a coleta inteira."""
    chunks = []
    s = comum.COLETA_INICIO
    while s < comum.COLETA_FIM:
        fim = min(s + comum.CHUNK_MINUTOS * 60, comum.COLETA_FIM) - 60
        chunks.append((s, fim))
        s += comum.CHUNK_MINUTOS * 60
    return chunks


def _agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _carregar_progresso() -> dict:
    if comum.ARQ_PROGRESSO.exists():
        return json.loads(comum.ARQ_PROGRESSO.read_text(encoding="utf-8"))
    return {"chunks": {}, "paradas": []}


def _salvar_progresso(prog: dict) -> None:
    comum.DIR_ETAPA_A.mkdir(parents=True, exist_ok=True)
    tmp = comum.ARQ_PROGRESSO.with_suffix(".tmp")
    tmp.write_text(json.dumps(prog, indent=1, ensure_ascii=False),
                   encoding="utf-8")
    tmp.replace(comum.ARQ_PROGRESSO)


def coletar() -> int:
    import requests  # dependência já pinada no requirements.txt

    if comum.ARQ_MANIFESTO.exists():
        print("ERRO: manifesto.json já existe — coleta já finalizada; "
              "recusando sobrescrever.", file=sys.stderr)
        return 2
    verif = comum.verificar_hash_congelamento()
    if not verif["confere"]:
        print(f"ERRO: hash de congelamento não confere "
              f"({verif['obtido']}); abortando antes de coletar.",
              file=sys.stderr)
        return 2

    comum.DIR_RAW.mkdir(parents=True, exist_ok=True)
    prog = _carregar_progresso()
    prog.setdefault("inicio_coleta", _agora())
    prog["git_head"] = comum.git_head()
    chunks = plano_chunks()
    sessao = requests.Session()
    for idx, (s, fim) in enumerate(chunks):
        nome = f"chunk_{s}.json"
        destino = comum.DIR_RAW / nome
        reg = prog["chunks"].get(nome)
        if (reg and destino.exists()
                and comum.sha256_arquivo(destino) == reg["sha256"]):
            continue  # já coletado e íntegro: retomada idempotente
        params = {"granularity": comum.GRANULARIDADE,
                  "start": comum.iso(s), "end": comum.iso(fim)}
        tentativa = 0
        while True:
            tentativa += 1
            try:
                resp = sessao.get(URL, params=params, headers=HEADERS,
                                  timeout=20)
            except requests.RequestException as exc:
                if tentativa >= 3:
                    prog["paradas"].append(
                        {"quando": _agora(), "chunk": nome,
                         "motivo": f"rede: {exc}"})
                    _salvar_progresso(prog)
                    print(f"PARADA (rede) em {nome}: {exc}",
                          file=sys.stderr)
                    return 3
                time.sleep(2 ** tentativa)
                continue
            if resp.status_code == 429:
                prog["paradas"].append(
                    {"quando": _agora(), "chunk": nome,
                     "motivo": "HTTP 429 — parada imediata (V2 §6.1)"})
                _salvar_progresso(prog)
                print(f"PARADA IMEDIATA (429) em {nome}; progresso "
                      f"salvo, retomar só com nova autorização de "
                      f"continuidade.", file=sys.stderr)
                return 3
            if resp.status_code >= 500 and tentativa < 3:
                time.sleep(2 ** tentativa)
                continue
            if resp.status_code != 200:
                prog["paradas"].append(
                    {"quando": _agora(), "chunk": nome,
                     "motivo": f"HTTP {resp.status_code}"})
                _salvar_progresso(prog)
                print(f"PARADA (HTTP {resp.status_code}) em {nome}",
                      file=sys.stderr)
                return 3
            break
        dados = resp.json()
        destino.write_text(json.dumps(dados), encoding="utf-8")
        prog["chunks"][nome] = {
            "inicio": comum.iso(s), "fim_inclusivo": comum.iso(fim),
            "candles": len(dados), "http": resp.status_code,
            "coletado_em": _agora(),
            "sha256": comum.sha256_arquivo(destino)}
        _salvar_progresso(prog)
        if idx % 100 == 0:
            print(f"{idx}/{len(chunks)} chunks", flush=True)
        time.sleep(comum.PAUSA_SEGUNDOS)

    return finalizar(prog)


def finalizar(prog: dict) -> int:
    """Monta CSV deduplicado + manifesto; recusa conflito/sobrescrita."""
    if comum.ARQ_MANIFESTO.exists():
        print("ERRO: manifesto já existe.", file=sys.stderr)
        return 2
    por_ts: dict[int, tuple] = {}
    duplicados = 0
    for nome in sorted(prog["chunks"]):
        linhas = json.loads(
            (comum.DIR_RAW / nome).read_text(encoding="utf-8"))
        for ts, low, high, open_, close, volume in linhas:
            ts = int(ts)
            if not (comum.COLETA_INICIO <= ts < comum.COLETA_FIM):
                print(f"ERRO: candle fora da janela registrada: {ts}",
                      file=sys.stderr)
                return 2
            registro = (float(open_), float(high), float(low),
                        float(close), float(volume))
            if ts in por_ts:
                if por_ts[ts] != registro:
                    print(f"ERRO: duplicado conflitante em {ts}",
                          file=sys.stderr)
                    return 2
                duplicados += 1
            por_ts[ts] = registro
    with open(comum.ARQ_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ts", "open", "high", "low", "close", "volume"])
        for ts in sorted(por_ts):
            w.writerow([ts, *por_ts[ts]])
    manifesto = {
        "etapa": "fase5_etapa_a",
        "fonte": "Coinbase Exchange public candles ETH-USD "
                 "granularity=60",
        "janela_avaliacao": [comum.iso(comum.JANELA_INICIO),
                             comum.iso(comum.JANELA_FIM)],
        "coleta": [comum.iso(comum.COLETA_INICIO),
                   comum.iso(comum.COLETA_FIM)],
        "aquecimento_candles": comum.AQUECIMENTO_CANDLES,
        "candles_unicos": len(por_ts),
        "duplicados_identicos_descartados": duplicados,
        "inicio_coleta": prog.get("inicio_coleta"),
        "fim_coleta": _agora(),
        "paradas": prog.get("paradas", []),
        "git_head": comum.git_head(),
        "hash_congelamento": comum.HASH_CONGELAMENTO,
        "arquivos": {
            str(p.relative_to(comum.DIR_ETAPA_A)):
                comum.sha256_arquivo(p)
            for p in [comum.ARQ_CSV]
            + sorted(comum.DIR_RAW.glob("chunk_*.json"))},
    }
    comum.ARQ_MANIFESTO.write_text(
        json.dumps(manifesto, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(f"Coleta finalizada: {len(por_ts)} candles únicos, "
          f"manifesto em {comum.ARQ_MANIFESTO}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                    help="imprime o plano; nenhuma requisição de rede")
    ap.add_argument("--confirmo-autorizacao-kaua", action="store_true",
                    help="obrigatório para coletar: confirma autorização "
                         "explícita do Kauã para a Etapa A")
    args = ap.parse_args()
    chunks = plano_chunks()
    minutos = (comum.COLETA_FIM - comum.COLETA_INICIO) // 60
    if args.dry_run:
        print(f"Plano (sem rede): {len(chunks)} requisições de até "
              f"{comum.CHUNK_MINUTOS} candles, {minutos} minutos de "
              f"{comum.iso(comum.COLETA_INICIO)} a "
              f"{comum.iso(comum.COLETA_FIM)} (exclusivo), pausa "
              f">= {comum.PAUSA_SEGUNDOS}s, parada imediata em 429.")
        print(f"Primeiro chunk: {comum.iso(chunks[0][0])}.."
              f"{comum.iso(chunks[0][1])}; último: "
              f"{comum.iso(chunks[-1][0])}..{comum.iso(chunks[-1][1])}")
        return 0
    if not args.confirmo_autorizacao_kaua:
        print("RECUSADO: coleta exige --confirmo-autorizacao-kaua "
              "(autorização explícita do Kauã). Use --dry-run para o "
              "plano.", file=sys.stderr)
        return 2
    return coletar()


if __name__ == "__main__":
    raise SystemExit(main())
