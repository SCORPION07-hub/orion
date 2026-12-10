"""Histórico ampliado do ORION (Etapa 4).

Objetivo: pelo menos 2 anos de dados por ativo, quando disponíveis,
com fonte, timeframe e período registrados por ativo.

Fontes:
- Cripto: Coinbase com paginação (máx. 300 candles por requisição).
- B3/FIIs: Brapi (range longo) com fallback para Yahoo quando a Brapi
  não libera o ativo (FIIs sem token, por exemplo). A fonte usada
  fica registrada no manifesto de cada ativo.

Timeframe: nunca substituído silenciosamente. Cada arquivo carrega
o timeframe no nome e no manifesto (ex.: BTC_1h, PETR4_1d).

Proventos (FIIs e ações) — decisão registrada:
- Yahoo com `adjusted=True`: usa o preço ajustado (adjclose), que
  ajusta por dividendos e desdobramentos. É o tratamento padrão
  para FIIs: o backtest mede retorno total.
- Brapi: não devolve preço ajustado. O histórico via Brapi é
  "price_only": o backtest mede só o preço e ignora os dividendos.
  Para FIIs isso subestima o retorno total — fica registrado no
  manifesto e no relatório de qualidade.
- Cripto: sem proventos ("n/a").

Qualidade: candles incompletos são descartados (o candle em
formação, ex.: a hora atual ou o dia atual), duplicados, closes
NaN, OHLC inconsistentes e volumes negativos são removidos e
contados. Gaps são reportados, não preenchidos — nunca inventar dado.
"""
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from config.settings import HISTORY_4Y_DIR, HISTORY_DIR
from . import brapi, coinbase, yahoo
from .errors import OrionDataError

MAX_CHUNK_CANDLES = 300
PROVENTOS_NA = "n/a"
PROVENTOS_ADJUSTED = "adjusted"
PROVENTOS_PRICE_ONLY = "price_only"

_TIMEFRAME_NAMES = {3600: "1h", 86400: "1d"}


def timeframe_name(granularity_seconds):
    """3600 -> '1h', 86400 -> '1d', outros -> '3600s'."""
    return _TIMEFRAME_NAMES.get(granularity_seconds, f"{granularity_seconds}s")


def fetch_coinbase_history(symbol="BTC", granularity=3600, days=730,
                           end=None, sleep_s=0.2):
    """Histórico cripto via Coinbase, paginado em blocos de 300 candles."""
    end = end or datetime.now(timezone.utc)
    end = pd.to_datetime(end, utc=True).to_pydatetime()
    start = end - timedelta(days=days)
    chunk = timedelta(seconds=MAX_CHUNK_CANDLES * granularity)
    frames = []
    cursor = start
    while cursor < end:
        chunk_end = min(cursor + chunk, end)
        frames.append(coinbase.fetch_ohlcv(
            symbol, granularity=granularity, limit=MAX_CHUNK_CANDLES,
            start=cursor, end=chunk_end))
        cursor = chunk_end
        if cursor < end:
            time.sleep(sleep_s)
    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values("timestamp").drop_duplicates(
        subset=["timestamp"], keep="last").reset_index(drop=True)
    return df


def fetch_b3_history(symbol, range_="2y", interval="1d"):
    """Histórico B3/FII: Brapi primeiro, Yahoo (ajustado) como fallback.

    Retorna (df, fonte_usada, tratamento_proventos).
    """
    symbol = str(symbol).upper()
    try:
        return brapi.fetch_ohlcv(symbol, range_=range_, interval=interval), \
            "brapi", PROVENTOS_PRICE_ONLY
    except OrionDataError:
        # Yahoo exige o sufixo .SA para B3/FIIs.
        yahoo_symbol = symbol if "." in symbol else symbol + ".SA"
        df = yahoo.fetch_ohlcv(yahoo_symbol, range_=range_,
                               interval=interval, adjusted=True)
        return df, "yahoo", PROVENTOS_ADJUSTED


def detect_incomplete_candles(df, granularity_seconds, now=None):
    """Separa o candle em formação (último, se ainda não fechou).

    Retorna (df_completo, n_descartados).
    """
    if df is None or df.empty:
        return df, 0
    now = now or datetime.now(timezone.utc)
    now = pd.to_datetime(now, utc=True)
    last = pd.to_datetime(df["timestamp"].max(), utc=True)
    if last + pd.Timedelta(seconds=granularity_seconds) > now:
        return df[df["timestamp"] < last].reset_index(drop=True), 1
    return df, 0


def _gap_threshold_seconds(granularity_seconds, market):
    # Diário de B3/FII: sexta -> segunda são 3 dias, normal.
    if granularity_seconds == 86400 and market in ("stock", "fii"):
        return int(3.5 * 86400)
    return int(1.5 * granularity_seconds)


def _missing_in_gap(gap_start, gap_end, granularity_seconds, market):
    if granularity_seconds == 86400 and market in ("stock", "fii"):
        days = pd.bdate_range(gap_start + pd.Timedelta(days=1),
                              gap_end - pd.Timedelta(days=1))
        return len(days)
    diff = (gap_end - gap_start).total_seconds()
    return max(0, round(diff / granularity_seconds) - 1)


def validate_history(df, granularity_seconds, market="crypto"):
    """Relatório de qualidade dos dados (não altera o DataFrame)."""
    quality = {
        "rows_raw": int(len(df)) if df is not None else 0,
        "dropped_duplicates": 0,
        "dropped_nan_close": 0,
        "dropped_invalid_ohlc": 0,
        "dropped_negative_volume": 0,
        "dropped_incomplete": 0,
        "n_gaps": 0,
        "missing_periods": 0,
        "gaps": [],
        "period_start": None,
        "period_end": None,
    }
    if df is None or df.empty:
        return quality
    ts = pd.to_datetime(df["timestamp"], utc=True)
    quality["dropped_duplicates"] = int(ts.duplicated().sum())
    closes = pd.to_numeric(df["close"], errors="coerce")
    quality["dropped_nan_close"] = int(closes.isna().sum())
    ohlc = df[["open", "high", "low", "close"]].apply(
        pd.to_numeric, errors="coerce")
    has_close = ~closes.isna()
    bad_ohlc = has_close & (
        ohlc[["open", "high", "low", "close"]].isna().any(axis=1)
        | (ohlc["high"] < ohlc[["open", "close"]].max(axis=1))
        | (ohlc["low"] > ohlc[["open", "close"]].min(axis=1))
        | (ohlc["high"] < ohlc["low"])
    )
    quality["dropped_invalid_ohlc"] = int(bad_ohlc.sum())
    volumes = pd.to_numeric(df["volume"], errors="coerce")
    quality["dropped_negative_volume"] = int((volumes < 0).sum())
    quality["period_start"] = ts.min().isoformat()
    quality["period_end"] = ts.max().isoformat()

    clean_ts = ts.sort_values().drop_duplicates()
    threshold = _gap_threshold_seconds(granularity_seconds, market)
    gaps = []
    prev = None
    for current in clean_ts:
        if prev is not None:
            diff = (current - prev).total_seconds()
            if diff > threshold:
                missing = _missing_in_gap(prev, current,
                                          granularity_seconds, market)
                gaps.append({
                    "start": prev.isoformat(), "end": current.isoformat(),
                    "missing": int(missing),
                })
        prev = current
    quality["n_gaps"] = len(gaps)
    quality["missing_periods"] = sum(g["missing"] for g in gaps)
    quality["gaps"] = gaps[:10]
    return quality


def clean_history(df, granularity_seconds, market="crypto", now=None):
    """Limpa o histórico e devolve (df_limpo, relatório_de_qualidade)."""
    quality = validate_history(df, granularity_seconds, market)
    if df is None or df.empty:
        return df, quality
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True)
    out = out.sort_values("timestamp").drop_duplicates(
        subset=["timestamp"], keep="last")
    out = out.dropna(subset=["close"])
    ohlc = out[["open", "high", "low", "close"]].apply(
        pd.to_numeric, errors="coerce")
    bad_ohlc = (
        ohlc.isna().any(axis=1)
        | (ohlc["high"] < ohlc[["open", "close"]].max(axis=1))
        | (ohlc["low"] > ohlc[["open", "close"]].min(axis=1))
        | (ohlc["high"] < ohlc["low"])
    )
    out = out[~bad_ohlc]
    volumes = pd.to_numeric(out["volume"], errors="coerce")
    out = out[~(volumes < 0)]
    out, n_incomplete = detect_incomplete_candles(
        out, granularity_seconds, now=now)
    quality["dropped_incomplete"] = int(n_incomplete)
    out = out.reset_index(drop=True)
    quality["rows_clean"] = int(len(out))
    if len(out):
        quality["period_start"] = pd.to_datetime(
            out["timestamp"].min(), utc=True).isoformat()
        quality["period_end"] = pd.to_datetime(
            out["timestamp"].max(), utc=True).isoformat()
    return out, quality


def _history_dir(period):
    """Diretório do período: '2y' (padrão, existente) ou '4y' (EXP-1)."""
    if period == "2y":
        return HISTORY_DIR
    if period == "4y":
        return HISTORY_4Y_DIR
    raise ValueError("period deve ser '2y' ou '4y'")


def save_history(df, source, symbol, timeframe, quality, proventos,
                 granularity_seconds=None, period="2y"):
    """Salva CSV + manifesto JSON em storage/history/<fonte>/.

    period='4y' salva em storage/history_4y/<fonte>/ (EXP-1) — os
    arquivos de 2 anos nunca são apagados nem sobrescritos.
    """
    if df is None or df.empty:
        raise ValueError("DataFrame vazio — nada para salvar")
    dest_dir = _history_dir(period) / str(source).lower()
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe = str(symbol).upper().replace("-", "_").replace(".", "_")
    base = f"{safe}_{timeframe}"
    csv_path = dest_dir / f"{base}.csv"
    manifest_path = dest_dir / f"{base}.json"
    df.to_csv(csv_path, index=False)
    manifest = {
        "symbol": str(symbol).upper(),
        "source": str(source),
        "timeframe": str(timeframe),
        "granularity_seconds": granularity_seconds,
        "period_start": quality.get("period_start"),
        "period_end": quality.get("period_end"),
        "rows": int(len(df)),
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "proventos": proventos,
        "proventos_note": {
            PROVENTOS_NA: "Cripto: sem proventos.",
            PROVENTOS_ADJUSTED: "Preço ajustado por dividendos e "
                                "desdobramentos (Yahoo adjclose). "
                                "Backtest mede retorno total.",
            PROVENTOS_PRICE_ONLY: "Preço bruto, sem ajuste por "
                                  "proventos (Brapi não devolve "
                                  "ajustado). Backtest mede só o preço; "
                                  "dividendos de FIIs/ações excluídos.",
        }[proventos],
        "quality": quality,
        "file": f"{base}.csv",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return csv_path, manifest_path


def load_history(source, symbol, timeframe, period="2y"):
    """Carrega CSV + manifesto do histórico. Retorna (df, manifesto).

    period='4y' lê de storage/history_4y/<fonte>/ (EXP-1).
    """
    safe = str(symbol).upper().replace("-", "_").replace(".", "_")
    base = f"{safe}_{timeframe}"
    dest_dir = _history_dir(period) / str(source).lower()
    csv_path = dest_dir / f"{base}.csv"
    manifest_path = dest_dir / f"{base}.json"
    if not csv_path.exists():
        raise FileNotFoundError(f"Histórico não encontrado: {csv_path}")
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) \
        if manifest_path.exists() else {}
    return df, manifest
