"""Cache de 15 minutos do ORION (Etapa 2).

Cache em arquivo (CSV + meta JSON) sob storage/cache/.
TTL padrão: 900 segundos. Sem dependência externa.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from config.settings import CACHE_DIR, CACHE_TTL_SECONDS


def _key_path(key):
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
    return CACHE_DIR / f"{digest}.csv", CACHE_DIR / f"{digest}.meta.json"


def _is_fresh(meta_path):
    if not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text())
        fetched = datetime.fromisoformat(meta["fetched_at"])
        age = (datetime.now(timezone.utc) - fetched).total_seconds()
        return age < CACHE_TTL_SECONDS
    except Exception:
        return False


def get_cached(key):
    """Retorna o DataFrame em cache se estiver fresco, senão None."""
    csv_path, meta_path = _key_path(key)
    if not csv_path.exists() or not _is_fresh(meta_path):
        return None
    try:
        df = pd.read_csv(csv_path, parse_dates=["timestamp"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
        return df
    except Exception:
        return None


def set_cached(key, df):
    """Salva o DataFrame no cache com o horário atual (UTC)."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    csv_path, meta_path = _key_path(key)
    df.to_csv(csv_path, index=False)
    meta_path.write_text(json.dumps({
        "key": key,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }))
    return csv_path


def cache_key(source, symbol, params=""):
    """Chave legível para logs; o hash real fica no arquivo."""
    return f"{source}|{symbol}|{params}"
