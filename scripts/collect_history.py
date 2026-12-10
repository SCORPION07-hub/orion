"""Coleta do histórico ampliado (Etapa 4).

Uso: .venv/bin/python scripts/collect_history.py
Coleta 2 anos por ativo, limpa, salva em storage/history/ com
manifesto (fonte, timeframe, período, qualidade, proventos) e
imprime o relatório de qualidade. Só coleta e valida — não roda
estratégias nem backtests.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data import history
from indicators.compute import compute_all

DAYS = 730


def _collect_crypto(symbol, granularity):
    tf = history.timeframe_name(granularity)
    print(f"{symbol} {tf} via Coinbase (2 anos, paginado)...", flush=True)
    raw = history.fetch_coinbase_history(symbol, granularity=granularity,
                                         days=DAYS)
    clean, quality = history.clean_history(raw, granularity, market="crypto")
    csv_path, _ = history.save_history(
        clean, "coinbase", symbol, tf, quality, history.PROVENTOS_NA,
        granularity_seconds=granularity)
    _check_indicators(clean, symbol, tf)
    return symbol, tf, "coinbase", quality, csv_path


def _collect_b3(symbol):
    print(f"{symbol} 1d via Brapi (fallback Yahoo ajustado)...", flush=True)
    raw, source, prov = history.fetch_b3_history(symbol, range_="2y",
                                                 interval="1d")
    market = "fii" if symbol.endswith("11") else "stock"
    clean, quality = history.clean_history(raw, 86400, market=market)
    csv_path, _ = history.save_history(
        clean, source, symbol, "1d", quality, prov, granularity_seconds=86400)
    _check_indicators(clean, symbol, "1d")
    return symbol, "1d", source, quality, csv_path


def _check_indicators(df, symbol, tf):
    out = compute_all(df)
    n_ind = len([c for c in out.columns if c not in
                 ("timestamp", "symbol", "open", "high", "low", "close",
                  "volume", "source")])
    print(f"  indicadores OK: {len(out)} linhas, {n_ind} colunas calculadas")


def _report(symbol, tf, source, quality, csv_path):
    print(f"\n{symbol} {tf} — fonte {source}")
    print(f"  arquivo: {csv_path}")
    print(f"  período: {quality['period_start']} a {quality['period_end']}")
    print(f"  linhas: {quality['rows_raw']} brutas -> "
          f"{quality['rows_clean']} limpas")
    print(f"  descartados: duplicatas {quality['dropped_duplicates']}, "
          f"NaN {quality['dropped_nan_close']}, "
          f"OHLC inválido {quality['dropped_invalid_ohlc']}, "
          f"volume negativo {quality['dropped_negative_volume']}, "
          f"incompleto {quality['dropped_incomplete']}")
    print(f"  gaps: {quality['n_gaps']}, "
          f"períodos faltando: {quality['missing_periods']}")
    for gap in quality["gaps"]:
        print(f"    gap {gap['start']} -> {gap['end']} "
              f"(faltam ~{gap['missing']})")


def main():
    only = [s.upper() for s in sys.argv[1:]]
    results = []
    if not only or "BTC" in only:
        results.append(_collect_crypto("BTC", 3600))
        results.append(_collect_crypto("BTC", 86400))
    if not only or "ETH" in only:
        results.append(_collect_crypto("ETH", 86400))
    for symbol in ("PETR4", "VALE3", "HGLG11", "MXRF11"):
        if not only or symbol in only:
            results.append(_collect_b3(symbol))
    print("\n===== RELATÓRIO DE QUALIDADE =====")
    for symbol, tf, source, quality, csv_path in results:
        _report(symbol, tf, source, quality, csv_path)


if __name__ == "__main__":
    main()
