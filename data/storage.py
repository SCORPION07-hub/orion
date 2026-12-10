"""Armazenamento local do ORION (Etapa 2).

Salva CSVs em storage/raw/<fonte>/<SIMBOLO>_latest.csv
e uma cópia datada <SIMBOLO>_YYYY-MM-DD.csv.
Nada é enviado para fora; só disco local.
"""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from config.settings import RAW_DIR


def _safe_symbol(symbol):
    return str(symbol).upper().replace("-", "_").replace(".", "_")


def save_ohlcv(df, source, symbol):
    """Salva o DataFrame padronizado. Retorna o caminho do arquivo latest."""
    if df is None or df.empty:
        raise ValueError("DataFrame vazio — nada para salvar")
    dest_dir = RAW_DIR / str(source).lower()
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe = _safe_symbol(symbol)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    dated = dest_dir / f"{safe}_{today}.csv"
    latest = dest_dir / f"{safe}_latest.csv"
    df.to_csv(dated, index=False)
    df.to_csv(latest, index=False)
    return latest


def load_ohlcv(source, symbol):
    """Carrega o latest salvo, ou None se não existir."""
    path = RAW_DIR / str(source).lower() / f"{_safe_symbol(symbol)}_latest.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, parse_dates=["timestamp"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df


def list_stored():
    """Lista todos os CSVs armazenados."""
    if not RAW_DIR.exists():
        return []
    return sorted(str(p.relative_to(RAW_DIR)) for p in RAW_DIR.rglob("*.csv"))
