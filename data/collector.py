"""Orquestrador de coleta do ORION (Etapa 2).

Ordem: cache (15 min) -> fonte primária -> fallback -> erro.
- Cripto: Coinbase (única fonte nesta etapa).
- B3 / FIIs: Yahoo (primária, intraday) -> Brapi (fallback, diário).
  Stooq foi avaliado e descartado: em 06/12/2026 exige verificação
  por JavaScript e não devolve CSV via requests.
Nunca inventa dado: se todas falharem, levanta o erro original.
Salva o resultado em storage/raw/ e no cache.
"""
from . import brapi, cache, coinbase, storage, yahoo
from .errors import InvalidSymbol, OrionDataError


def collect(symbol, market="crypto", use_cache=True):
    """Coleta OHLCV padronizado.

    Retorna (df, fonte_usada, veio_do_cache).
    market: 'crypto' | 'stock' | 'fii'
    """
    market = str(market).lower()
    symbol = str(symbol).upper()
    key = cache.cache_key("coinbase" if market == "crypto" else "yahoo",
                          symbol, market)
    if use_cache:
        cached = cache.get_cached(key)
        if cached is not None and not cached.empty:
            return cached, cached["source"].iloc[0], True

    if market == "crypto":
        df = coinbase.fetch_ohlcv(symbol)
        source = "coinbase"
    elif market in ("stock", "fii"):
        try:
            df = yahoo.fetch_ohlcv(symbol)
            source = "yahoo"
        except InvalidSymbol:
            raise
        except OrionDataError:
            # Fallback diário — Yahoo instável (429 visto em 05/12).
            df = brapi.fetch_ohlcv(symbol)
            source = "brapi"
    else:
        raise ValueError(f"market inválido: {market}")

    storage.save_ohlcv(df, source, symbol)
    cache.set_cached(key, df)
    return df, source, False
