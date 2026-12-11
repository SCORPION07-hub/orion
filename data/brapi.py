"""Fallback para B3 e FIIs via Brapi (Etapa 2).

Endpoint público: GET https://brapi.dev/api/quote/{SIMBOLO}?range=5d&interval=1d
Resposta: results[0].historicalDataPrice: [{date(unix), open, high, low,
close, volume}]. Só dados diários — por isso é fallback, não primária.

Limitação verificada em 06/12/2026:
- Sem token, só funciona para PETR4, MGLU3, VALE3 e ITUB4.
- Para FIIs (HGLG11, MXRF11) e outros, precisa de token grátis.
  O token é o da conexão custom.brapi (armazenado no cofre seguro
  desde 06/12/2026) e chega às requisições pelo helper do conector
  (~/workspace/custom-connectors/custom.brapi/bin/brapi_quote.py).
  `fetch_ohlcv` ainda aceita BRAPI_TOKEN do ambiente para a
  reprodução da coleta de 2 anos — nunca commite o token. O token
  vai no header `Authorization: Bearer <token>` (M-15), nunca na
  query string.
"""
import os

import pandas as pd

from . import http
from .errors import InvalidSymbol, SourceUnavailable
from .schemas import standardize


def parse_ohlcv(payload, symbol):
    """Converte o JSON bruto da Brapi em OHLCV padronizado."""
    if payload.get("error"):
        raise SourceUnavailable(f"Brapi: {payload.get('message')}")
    try:
        hist = payload["results"][0]["historicalDataPrice"]
    except Exception as exc:
        raise SourceUnavailable(f"Brapi sem histórico para {symbol}: {exc}") from exc
    if not hist:
        raise SourceUnavailable(f"Brapi sem dados para {symbol}")
    df = pd.DataFrame(hist)
    df = df.rename(columns={"date": "timestamp"})
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
    return standardize(df, symbol, "brapi")


def fetch_ohlcv(symbol, range_="5d", interval="1d"):
    """Retorna OHLCV diário padronizado da Brapi.

    range_: 5d, 1mo, 6mo, 1y, 2y, 5y, max, etc. interval: 1d, 1wk, 1mo.
    A Brapi não devolve preço ajustado: os closes são brutos
    (sem ajuste por proventos — ver data/history.py).
    """
    symbol = str(symbol).upper().replace(".SA", "")
    url = f"https://brapi.dev/api/quote/{symbol}"
    params = {"range": range_, "interval": interval}
    token = os.getenv("BRAPI_TOKEN", "")
    headers = None
    if token:
        # M-15 (Wave 3): o token vai no header Authorization, nunca
        # na query string (a URL com token vaza para logs, histórico
        # de requisições e erros).
        headers = {"Authorization": f"Bearer {token}"}
    resp = http.get(url, params=params, headers=headers)
    if resp.status_code == 404:
        raise InvalidSymbol(f"Símbolo não encontrado na Brapi: {symbol}")
    if resp.status_code != 200:
        raise SourceUnavailable(f"Brapi respondeu {resp.status_code}")
    try:
        payload = resp.json()
    except Exception as exc:
        raise SourceUnavailable(f"Resposta inválida da Brapi: {exc}") from exc
    return parse_ohlcv(payload, symbol)
