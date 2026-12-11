"""Orquestrador de coleta do ORION (Etapa 2).

Ordem: cache (15 min) -> fonte primária -> fallback -> erro.
- Cripto: Coinbase (única fonte nesta etapa).
- B3 / FIIs: Brapi (primária, diária, fonte configurada com
  credencial) -> Yahoo (fallback). A Brapi só serve 1d: pedido 1h
  vai direto ao Yahoo (única fonte intraday); se o Yahoo 1h falhar,
  o fallback Brapi 1d só acontece com allow_timeframe_fallback=True
  (e fica registrado) — nunca em silêncio (Q2/I-46, D-X24).
  Stooq foi avaliado e descartado: em 06/12/2026 exige verificação
  por JavaScript e não devolve CSV via requests.
Nunca inventa dado: se todas falharem, levanta o erro original.

Regra Q2/I-46 (Wave 2a, fail-closed): o fallback NUNCA troca o
timeframe em silêncio. `collect()` recebe o timeframe pedido
("1h" ou "1d"; padrão 1h, o comportamento anterior do Yahoo
intraday) e:
- o fallback só assume quando serve o MESMO timeframe pedido
  (a troca de fonte fica registrada em df.attrs["orion"]);
- se o fallback serviria outro timeframe (ex.: Yahoo 1h falha e a
  Brapi só serve 1d), a coleta é RECUSADA com TimeframeMismatch,
  sem nem chamar o fallback — a menos que o chamador peça
  explicitamente allow_timeframe_fallback=True, e aí a troca fica
  registrada em df.attrs["orion"] (requested_timeframe, timeframe,
  timeframe_fallback=True).
O cache também é isolado por timeframe: a chave inclui o timeframe,
então um cache de 1h nunca serve um pedido 1d.
"""
from . import brapi, cache, coinbase, storage, yahoo
from .errors import InvalidSymbol, OrionDataError, TimeframeMismatch

# Timeframes que collect() sabe pedir (e o que cada fonte serve).
_TIMEFRAMES = {"1h": 3600, "1d": 86400}
# O que o fallback B3 serve quando a primária falha (só diário).
_BRAPI_TIMEFRAME = "1d"
_DEFAULT_TIMEFRAME = "1h"


def _requested_timeframe(timeframe):
    """Normaliza o timeframe pedido; padrão 1h (comportamento antigo)."""
    if timeframe is None:
        return _DEFAULT_TIMEFRAME
    timeframe = str(timeframe)
    if timeframe not in _TIMEFRAMES:
        raise ValueError(
            f"timeframe desconhecido: {timeframe!r} (só '1h' e '1d')")
    return timeframe


def _tag(df, source, requested_timeframe, timeframe, fallback):
    """Registra a coleta no DataFrame (origem + timeframe efetivo)."""
    df = df.copy()
    df.attrs["orion"] = {
        "source": source,
        "requested_timeframe": requested_timeframe,
        "timeframe": timeframe,
        "timeframe_fallback": bool(fallback),
    }
    return df


def collect(symbol, market="crypto", use_cache=True, timeframe=None,
            allow_timeframe_fallback=False):
    """Coleta OHLCV padronizado.

    Retorna (df, fonte_usada, veio_do_cache).
    market: 'crypto' | 'stock' | 'fii'
    timeframe: '1h' | '1d' (padrão '1h'). O df devolvido carrega
    df.attrs["orion"] com fonte, timeframe pedido e efetivo, e se
    houve troca de timeframe no fallback.
    allow_timeframe_fallback: False (padrão) recusa com
    TimeframeMismatch quando o fallback serviria outro timeframe;
    True permite a troca e a registra explicitamente. Nunca há troca
    silenciosa (Q2/I-46).
    """
    market = str(market).lower()
    symbol = str(symbol).upper()
    requested = _requested_timeframe(timeframe)
    key = cache.cache_key("coinbase" if market == "crypto" else "brapi",
                          symbol, f"{market}|{requested}")
    if use_cache:
        cached = cache.get_cached(key)
        if cached is not None and not cached.empty:
            return (_tag(cached, cached["source"].iloc[0], requested,
                         requested, False),
                    cached["source"].iloc[0], True)

    if market == "crypto":
        df = coinbase.fetch_ohlcv(
            symbol, granularity=_TIMEFRAMES[requested])
        source = "coinbase"
        served = requested
        fallback = False
    elif market in ("stock", "fii"):
        # I-67/D-X24: Brapi primeiro (fonte B3 configurada, com
        # credencial); Yahoo como fallback, no MESMO timeframe.
        # A Brapi só serve 1d: pedido 1h vai direto ao Yahoo.
        if requested == "1d":
            try:
                df = brapi.fetch_ohlcv(symbol, interval="1d")
                source = "brapi"
                served = "1d"
                fallback = False
            except InvalidSymbol:
                raise
            except OrionDataError:
                df = yahoo.fetch_ohlcv(symbol, interval="1d")
                source = "yahoo"
                served = "1d"
                fallback = False
        else:  # requested == "1h": só o Yahoo serve intraday.
            try:
                df = yahoo.fetch_ohlcv(symbol, interval="1h")
                source = "yahoo"
                served = "1h"
                fallback = False
            except InvalidSymbol:
                raise
            except OrionDataError:
                # Q2: a Brapi só serve 1d. Se o pedido era 1h,
                # servir 1d seria trocar o timeframe em silêncio —
                # recusado, salvo pedido explícito
                # (allow_timeframe_fallback=True).
                if not allow_timeframe_fallback:
                    raise TimeframeMismatch(
                        f"fallback recusado: pedido {requested} via "
                        f"Yahoo, que falhou; o fallback Brapi só "
                        f"serve {_BRAPI_TIMEFRAME} — trocar o "
                        f"timeframe seria silencioso (Q2/I-46). "
                        f"Peça timeframe={_BRAPI_TIMEFRAME!r} ou "
                        "allow_timeframe_fallback=True para registrar "
                        "a troca explicitamente") from None
                df = brapi.fetch_ohlcv(symbol, interval=_BRAPI_TIMEFRAME)
                source = "brapi"
                served = _BRAPI_TIMEFRAME
                fallback = served != requested
    else:
        raise ValueError(f"market inválido: {market}")

    df = _tag(df, source, requested, served, fallback)
    storage.save_ohlcv(df, source, symbol)
    # Q2: dado servido noutro timeframe nunca vai para o cache da
    # chave pedida — senão um cache de 1h serviria dado 1d depois.
    if not fallback:
        cache.set_cached(key, df)
    return df, source, False
