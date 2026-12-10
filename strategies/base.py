"""Base de estratégias do ORION (Etapa 4).

Sinais são só análise — COMPRAR / VENDER / ESPERAR. Nada é executado.
Toda estratégia recebe um DataFrame já com indicadores (Etapa 3) e
devolve uma Series de sinais, sem lookahead: o sinal da linha i só
usa indicadores até a linha i. A execução no backtest é sempre na
próxima vela (ver backtest.py).
"""
from enum import Enum

import pandas as pd


class Signal(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    WAIT = "WAIT"


def require_indicators(df, cols):
    """Levanta ValueError se faltar coluna de indicador."""
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("DataFrame vazio para estratégia")
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Indicadores ausentes para a estratégia: {missing}")
    if "close" not in df.columns:
        raise ValueError("Coluna 'close' ausente")


def _wait_series(df):
    # Usar strings simples ("WAIT"), não membros Enum: o pandas
    # truncaria membros str-Enum ao inferir dtype de array numpy.
    return pd.Series([Signal.WAIT.value] * len(df), index=df.index, dtype=object)
