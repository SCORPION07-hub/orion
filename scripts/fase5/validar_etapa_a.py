"""Validação de qualidade dos dados da Etapa A (V2 §6.1).

Verifica, sem interpolar nem corrigir nada: SHA-256 do CSV contra o
manifesto, completude dos minutos da janela de avaliação
(>= 99,9% exigido), lacunas, duplicações, alinhamento de timestamps,
consistência OHLC e contagem de candles de volume zero.

Uso real:  python3 scripts/fase5/validar_etapa_a.py
Escreve storage/fase5/etapa_a/qualidade.json (recusa sobrescrever
relatório divergente do mesmo CSV; idempotente se idêntico).
As funções aceitam caminhos alternativos para o teste sintético.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402


def carregar_csv(path: Path) -> list[tuple]:
    """Linhas (ts, open, high, low, close, volume) — tuplas p/ caber
    1,05M candles em memória com folga."""
    linhas = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            linhas.append((int(r["ts"]), float(r["open"]),
                           float(r["high"]), float(r["low"]),
                           float(r["close"]), float(r["volume"])))
    return linhas


def validar(linhas: list[tuple]) -> dict:
    esperado_coleta = set(range(comum.COLETA_INICIO, comum.COLETA_FIM, 60))
    esperado_janela = set(range(comum.JANELA_INICIO, comum.JANELA_FIM, 60))
    vistos: dict[int, int] = {}
    for r in linhas:
        vistos[r[0]] = vistos.get(r[0], 0) + 1
    presentes = set(vistos)
    lacunas_janela = sorted(esperado_janela - presentes)
    # Maior lacuna consecutiva na janela de avaliação (minutos).
    maior_lacuna = atual = 0
    anterior = None
    for ts in lacunas_janela:
        atual = atual + 1 if anterior is not None and ts - anterior == 60 \
            else 1
        maior_lacuna = max(maior_lacuna, atual)
        anterior = ts
    inconsistentes = sum(
        1 for r in linhas
        if not (r[3] <= min(r[1], r[4]) <= max(r[1], r[4]) <= r[2]))
    completude = (len(esperado_janela & presentes)
                  / len(esperado_janela))
    return {
        "linhas_csv": len(linhas),
        "timestamps_unicos": len(presentes),
        "duplicados": sum(c - 1 for c in vistos.values() if c > 1),
        "fora_da_coleta": len(presentes - esperado_coleta),
        "desalinhados": sum(1 for ts in presentes if ts % 60 != 0),
        "minutos_esperados_janela": len(esperado_janela),
        "minutos_presentes_janela": len(esperado_janela & presentes),
        "completude_janela": completude,
        "completude_minima_exigida": comum.COMPLETUDE_MINIMA,
        "qualidade_aprovada": completude >= comum.COMPLETUDE_MINIMA,
        "lacunas_janela": len(lacunas_janela),
        "maior_lacuna_minutos": maior_lacuna,
        "aquecimento_presentes": len(
            presentes & set(range(comum.COLETA_INICIO,
                                  comum.JANELA_INICIO, 60))),
        "ohlc_inconsistentes": inconsistentes,
        "volume_zero": sum(1 for r in linhas if r[5] == 0),
        "volume_negativo": sum(1 for r in linhas if r[5] < 0),
        "precos_nao_positivos": sum(
            1 for r in linhas
            if min(r[1], r[2], r[3], r[4]) <= 0),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=Path, default=comum.ARQ_CSV)
    ap.add_argument("--manifesto", type=Path, default=comum.ARQ_MANIFESTO)
    ap.add_argument("--saida", type=Path, default=comum.ARQ_QUALIDADE)
    args = ap.parse_args()
    if not args.csv.exists() or not args.manifesto.exists():
        print("ERRO: CSV/manifesto ausentes — coleta não executada ou "
              "incompleta.", file=sys.stderr)
        return 2
    manifesto = json.loads(args.manifesto.read_text(encoding="utf-8"))
    sha_csv = comum.sha256_arquivo(args.csv)
    registrado = manifesto.get("arquivos", {}).get(args.csv.name)
    if registrado != sha_csv:
        print("ERRO: SHA-256 do CSV diverge do manifesto.",
              file=sys.stderr)
        return 2
    relatorio = {"csv": args.csv.name, "sha256_csv": sha_csv,
                 "hash_congelamento": comum.HASH_CONGELAMENTO,
                 **validar(carregar_csv(args.csv))}
    texto = json.dumps(relatorio, indent=1, ensure_ascii=False)
    if args.saida.exists():
        if args.saida.read_text(encoding="utf-8") == texto:
            print("Qualidade já registrada e idêntica (idempotente).")
            return 0
        print("ERRO: qualidade.json existente diverge; recusando "
              "sobrescrever.", file=sys.stderr)
        return 2
    args.saida.write_text(texto, encoding="utf-8")
    print(json.dumps(relatorio, indent=1, ensure_ascii=False))
    return 0 if relatorio["qualidade_aprovada"] else 4


if __name__ == "__main__":
    raise SystemExit(main())
