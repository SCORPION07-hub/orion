# ARQUIVADO (Wave 2a, 10/12/2026) — NÃO EXECUTAR.
# Ver scripts/arquivo/README.md. Este script lê o holdout sem
# HoldoutSession (H1/P-38) e é recusado pela guarda atual.
# Preservado como registro histórico (git log --follow).
"""Coleta do histórico de 4 anos (EXP-1, passo 3).

Uso: .venv/bin/python scripts/collect_history_4y.py [SIMBOLOS...]
Coleta ~4 anos (dez/2022 a dez/2026) por ativo, limpa, salva em
storage/history_4y/ com manifesto e imprime o relatório de
qualidade. Os arquivos de 2 anos não são tocados. Só coleta e
valida — não roda estratégias nem backtests.

Fontes (plano §2.2 e §5):
- Cripto (BTC 1h/1d, ETH 1d): Coinbase, paginado, 1.460 dias.
- B3 (PETR4, VALE3): Brapi com token, via helper do conector
  custom.brapi (o token nunca passa por este script). Preço bruto.
- FIIs (HGLG11, MXRF11): Yahoo ajustado (retorno total) — o Yahoo
  continua sendo a fonte primária de FIIs mesmo com o token Brapi.

A Brapi e o Yahoo só oferecem range 5y para 4 anos: coleta 5 anos
e corta para o início da janela de 4 anos (2022-12-06 para cripto;
2022-11-01 para B3/FIIs — o orçamento corrigido do plano §2.2
exige 250 candles de aquecimento antes dos 24 meses de
desenvolvimento, e 4 anos civis de B3 só têm 998 pregões).
"""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data import brapi, history, yahoo
from indicators.compute import compute_all
from strategies.holdout import split_development

DAYS = 1460
WINDOW_START = pd.Timestamp("2022-12-06", tz="UTC")
WINDOW_START_B3 = pd.Timestamp("2022-11-01", tz="UTC")
BRAPI_HELPER = (
    Path.home() / "workspace" / "custom-connectors" / "custom.brapi"
    / "bin" / "brapi_quote.py"
)


def _trim_to_window(df):
    """Corta o histórico para a janela de 4 anos do plano."""
    out = df[df["timestamp"] >= WINDOW_START].copy()
    return out.reset_index(drop=True)


def _trim_to_window_b3(df):
    """Corta B3/FIIs para a janela estendida (ver docstring)."""
    out = df[df["timestamp"] >= WINDOW_START_B3].copy()
    return out.reset_index(drop=True)


def _fetch_brapi_via_connector(symbol, range_="5y", interval="1d"):
    """Brapi com o token do cofre, via helper do conector."""
    if not BRAPI_HELPER.exists():
        raise RuntimeError(f"Helper do conector não encontrado: {BRAPI_HELPER}")
    proc = subprocess.run(
        [sys.executable, str(BRAPI_HELPER), symbol,
         "--range", range_, "--interval", interval],
        capture_output=True, text=True, timeout=120, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Brapi (conector) falhou para {symbol}: "
            f"{proc.stderr.strip()[-300:]}")
    return brapi.parse_ohlcv(json.loads(proc.stdout), symbol)


def _collect_crypto(symbol, granularity):
    tf = history.timeframe_name(granularity)
    print(f"{symbol} {tf} via Coinbase (4 anos, paginado)...", flush=True)
    raw = history.fetch_coinbase_history(symbol, granularity=granularity,
                                         days=DAYS)
    clean, quality = history.clean_history(raw, granularity, market="crypto")
    csv_path, _ = history.save_history(
        clean, "coinbase", symbol, tf, quality, history.PROVENTOS_NA,
        granularity_seconds=granularity, period="4y")
    _check_indicators(clean, symbol, tf)
    return symbol, tf, "coinbase", quality, csv_path, clean


def _collect_b3_brapi(symbol):
    print(f"{symbol} 1d via Brapi com token (5y, cortado para 4 anos)...",
          flush=True)
    raw = _fetch_brapi_via_connector(symbol, range_="5y", interval="1d")
    raw = _trim_to_window_b3(raw)
    market = "fii" if symbol.endswith("11") else "stock"
    clean, quality = history.clean_history(raw, 86400, market=market)
    csv_path, _ = history.save_history(
        clean, "brapi", symbol, "1d", quality, history.PROVENTOS_PRICE_ONLY,
        granularity_seconds=86400, period="4y")
    _check_indicators(clean, symbol, "1d")
    return symbol, "1d", "brapi", quality, csv_path, clean


def _collect_fii_yahoo(symbol):
    print(f"{symbol} 1d via Yahoo ajustado (5y, cortado para 4 anos)...",
          flush=True)
    raw = yahoo.fetch_ohlcv(symbol + ".SA", range_="5y", interval="1d",
                            adjusted=True)
    raw = _trim_to_window_b3(raw)
    clean, quality = history.clean_history(raw, 86400, market="fii")
    csv_path, _ = history.save_history(
        clean, "yahoo", symbol, "1d", quality, history.PROVENTOS_ADJUSTED,
        granularity_seconds=86400, period="4y")
    _check_indicators(clean, symbol, "1d")
    return symbol, "1d", "yahoo", quality, csv_path, clean


def _check_indicators(df, symbol, tf):
    out = compute_all(df)
    n_ind = len([c for c in out.columns if c not in
                 ("timestamp", "symbol", "open", "high", "low", "close",
                  "volume", "source")])
    print(f"  indicadores OK: {len(out)} linhas, {n_ind} colunas calculadas")


def _budget_check(tf, df):
    # Orçamento corrigido do plano §2.2 (Atlas, 06/12/2026): warm-up
    # 250 + desenvolvimento 24 meses + holdout 12 meses. O holdout
    # precisa ter no mínimo 240 linhas avaliadas (diário) ou 2.000
    # (horário). O piso diário é 240, não 250: 12 meses de B3 têm
    # 248–253 pregões conforme os feriados (esta janela tem 248),
    # e o que a regra protege é a duração de 12 meses, não o número
    # redondo. Se não couber, a coleta é estendida — nunca se corta
    # a validação.
    minimum = 2000 if tf == "1h" else 240
    try:
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
    except ValueError as exc:
        print(f"  orçamento: INSUFICIENTE — {exc}")
        return False
    dev_rows = dev_end - dev_start
    holdout_rows = len(df) - dev_end
    status = "OK" if holdout_rows >= minimum else "INSUFICIENTE"
    print(f"  orçamento: {len(df)} linhas -> aquecimento 250, "
          f"desenvolvimento {dev_rows}, holdout {holdout_rows} "
          f"(mínimo {minimum}) — {status}")
    return status == "OK"


def _report(symbol, tf, source, quality, csv_path, df):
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
    return _budget_check(tf, df)


def main():
    only = [s.upper() for s in sys.argv[1:]]
    results = []
    if not only or "BTC" in only:
        results.append(_collect_crypto("BTC", 3600))
        results.append(_collect_crypto("BTC", 86400))
    if not only or "ETH" in only:
        results.append(_collect_crypto("ETH", 86400))
    for symbol in ("PETR4", "VALE3"):
        if not only or symbol in only:
            results.append(_collect_b3_brapi(symbol))
    for symbol in ("HGLG11", "MXRF11"):
        if not only or symbol in only:
            results.append(_collect_fii_yahoo(symbol))
    print("\n===== RELATÓRIO DE QUALIDADE (4 ANOS) =====")
    ok = True
    for symbol, tf, source, quality, csv_path, df in results:
        ok = _report(symbol, tf, source, quality, csv_path, df) and ok
    print("\nOrçamento de validação:", "OK" if ok else "INSUFICIENTE — "
          "estender a coleta (ver plano §2.2)")


if __name__ == "__main__":
    main()
