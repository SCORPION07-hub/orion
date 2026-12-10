"""Fallback diário para B3 e FIIs via Stooq (Etapa 2) — AVALIADO E DESCARTADO.

Em 06/12/2026 o Stooq passou a exigir verificação por JavaScript
e devolve HTML, não CSV, via requests. Mantido só como registro da
avaliação; o collector usa Brapi como fallback, não este módulo.
"""
import io

import pandas as pd

from . import http
from .errors import InvalidSymbol, SourceUnavailable
from .schemas import standardize


def fetch_ohlcv(symbol):
    """Retorna OHLCV diário padronizado do Stooq."""
    symbol = str(symbol).upper()
    url = "https://stooq.com/q/d/l/"
    resp = http.get(url, params={"s": symbol.lower(), "i": "d"})
    if resp.status_code == 404:
        raise InvalidSymbol(f"Símbolo não encontrado no Stooq: {symbol}")
    if resp.status_code != 200:
        raise SourceUnavailable(f"Stooq respondeu {resp.status_code}")
    try:
        df = pd.read_csv(io.StringIO(resp.text))
    except Exception as exc:
        raise SourceUnavailable(f"CSV inválido do Stooq para {symbol}: {exc}") from exc
    if df.empty or "Close" not in df.columns:
        raise SourceUnavailable(f"Stooq sem dados para {symbol}")
    df = df.rename(columns={
        "Date": "timestamp", "Open": "open", "High": "high",
        "Low": "low", "Close": "close", "Volume": "volume",
    })
    return standardize(df, symbol, "stooq")
