"""Padronização de dados do ORION (Etapa 2).

Toda fonte devolve o mesmo formato:
  timestamp (UTC, tz-aware), symbol (str), open, high, low, close,
  volume (float), source (str)

Sem indicadores aqui — só padronização.
"""
import pandas as pd

COLUMNS = ["timestamp", "symbol", "open", "high", "low", "close", "volume", "source"]


def standardize(df, symbol, source):
    """Padroniza um DataFrame bruto para o formato ORION."""
    out = df.copy()
    # timestamp: aceita unix (s), ISO ou datetime; normaliza para UTC.
    if "timestamp" not in out.columns:
        raise ValueError("DataFrame sem coluna 'timestamp'")
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True, errors="coerce")
    out = out.dropna(subset=["timestamp"])
    for col in ["open", "high", "low", "close", "volume"]:
        if col not in out.columns:
            out[col] = float("nan")
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out = out.dropna(subset=["close"])
    out["symbol"] = str(symbol).upper()
    out["source"] = str(source)
    out = out.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="last")
    return out[COLUMNS].reset_index(drop=True)


def empty_df(symbol, source):
    """DataFrame vazio no formato padrão (para falhas controladas)."""
    df = pd.DataFrame(columns=COLUMNS)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df
