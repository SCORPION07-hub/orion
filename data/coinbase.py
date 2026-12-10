"""Cripto via Coinbase Exchange API pública (Etapa 2).

Sem chave, sem Binance, sem CCXT.
Endpoint: GET /products/{BTC-USD}/candles?granularity=3600
Resposta: [time(unix), low, high, open, close, volume]
"""
import pandas as pd

from . import http
from .errors import InvalidSymbol, SourceUnavailable
from .schemas import standardize

BASE_URL = "https://api.exchange.coinbase.com"
PRODUCTS = {"BTC": "BTC-USD", "ETH": "ETH-USD"}
MAX_CANDLES_PER_REQUEST = 300


def _iso(value):
    """datetime ou string -> ISO 8601 com Z (formato da Coinbase)."""
    if hasattr(value, "isoformat"):
        text = value.isoformat()
        return text[:-6] + "Z" if text.endswith("+00:00") else text
    return str(value)


def fetch_ohlcv(symbol="BTC", granularity=3600, limit=100, start=None, end=None):
    """Retorna OHLCV padronizado da Coinbase. Levanta erro se falhar.

    Sem start/end, devolve os últimos `limit` candles (máx. 300 por
    requisição na API). Com start/end (datetime ou ISO), devolve o
    intervalo pedido — base da paginação do histórico ampliado.
    """
    product = PRODUCTS.get(str(symbol).upper())
    if not product:
        raise InvalidSymbol(f"Cripto não suportada nesta etapa: {symbol}")
    params = {"granularity": granularity}
    if start is not None:
        params["start"] = _iso(start)
    if end is not None:
        params["end"] = _iso(end)
    resp = http.get(f"{BASE_URL}/products/{product}/candles",
                    params=params)
    if resp.status_code == 404:
        raise InvalidSymbol(f"Produto não encontrado: {product}")
    if resp.status_code != 200:
        raise SourceUnavailable(f"Coinbase respondeu {resp.status_code}")
    try:
        rows = resp.json()
    except Exception as exc:
        raise SourceUnavailable(f"Resposta inválida da Coinbase: {exc}") from exc
    if not rows:
        raise SourceUnavailable("Coinbase devolveu lista vazia")
    # Coinbase: [time, low, high, open, close, volume]
    df = pd.DataFrame(rows, columns=["timestamp", "low", "high", "open", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
    df = df.sort_values("timestamp").tail(limit)
    return standardize(df, symbol, "coinbase")


def fetch_price(symbol="BTC"):
    """Preço spot atual (ticker). Só para conferência, não é OHLCV."""
    product = PRODUCTS.get(str(symbol).upper())
    if not product:
        raise InvalidSymbol(f"Cripto não suportada: {symbol}")
    resp = http.get(f"{BASE_URL}/products/{product}/ticker")
    if resp.status_code != 200:
        raise SourceUnavailable(f"Coinbase ticker {resp.status_code}")
    return float(resp.json()["price"])
