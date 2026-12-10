"""B3 e FIIs via Yahoo Finance — API pública de gráfico (Etapa 2).

Avaliação da fonte (registrada na Etapa 2):
- Prós: cobre PETR4.SA, VALE3.SA, HGLG11.SA, MXRF11.SA; intraday 1h e diário;
  sem chave, sem custo, via requests (sem yfinance — menos dependência).
- Contras: instável. Em 05/12/2026 o endpoint direto retornou 429.
  Por isso o collector usa Stooq como fallback diário.
- Se o Yahoo falhar, NÃO é erro fatal: o erro é propagado e o fallback assume.

Endpoint: GET https://query1.finance.yahoo.com/v8/finance/chart/{symbol}
"""
import pandas as pd

from . import http
from .errors import InvalidSymbol, RateLimited, SourceUnavailable
from .schemas import standardize


def fetch_ohlcv(symbol, range_="5d", interval="1h", adjusted=False):
    """Retorna OHLCV padronizado do Yahoo. Levanta erro se falhar.

    adjusted=True usa o preço ajustado (adjclose) como close — é o
    tratamento de proventos para B3/FIIs: ajusta por dividendos e
    desdobramentos. Padrão False preserva o comportamento anterior
    (close bruto).
    """
    symbol = str(symbol).upper()
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    headers = {"User-Agent": "Mozilla/5.0 (ORION/1.0)"}
    try:
        resp = http.get(url, params={"range": range_, "interval": interval},
                        headers=headers)
    except RateLimited:
        raise
    except SourceUnavailable:
        raise
    if resp.status_code == 404:
        raise InvalidSymbol(f"Símbolo não encontrado no Yahoo: {symbol}")
    if resp.status_code != 200:
        raise SourceUnavailable(f"Yahoo respondeu {resp.status_code}")
    try:
        data = resp.json()["chart"]["result"][0]
    except Exception as exc:
        raise SourceUnavailable(f"Resposta inválida do Yahoo para {symbol}: {exc}") from exc
    timestamps = data.get("timestamp") or []
    quote = (data.get("indicators", {}).get("quote") or [{}])[0]
    if not timestamps or not quote.get("close"):
        raise SourceUnavailable(f"Yahoo sem dados para {symbol}")
    closes = quote.get("close")
    opens = quote.get("open")
    highs = quote.get("high")
    lows = quote.get("low")
    if adjusted:
        adj = (data.get("indicators", {}).get("adjclose") or [{}])[0].get("adjclose")
        if adj:
            # Ajusta OHLC pelo mesmo fator do close (adj/close), para
            # o OHLC continuar consistente com o close ajustado.
            # Volume não é ajustado.
            def _adjust(values):
                out = []
                for value, raw_close, adj_close in zip(values, closes, adj):
                    if value is None or raw_close in (None, 0) or adj_close is None:
                        out.append(value)
                    else:
                        out.append(value * adj_close / raw_close)
                return out
            opens = _adjust(opens)
            highs = _adjust(highs)
            lows = _adjust(lows)
            closes = adj
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(timestamps, unit="s", utc=True),
        "open": opens,
        "high": highs,
        "low": lows,
        "close": closes,
        "volume": quote.get("volume"),
    })
    return standardize(df, symbol, "yahoo")
