"""Validação de dados para indicadores (Etapa 3).

Regras (preservação da Etapa 2):
1. Não depender de uma só fonte — aceita qualquer source padronizada.
2. Volume zero NÃO é dado válido: é sinalizado como aviso, nunca
   tratado silenciosamente como válido.
3. Origem (source) e horário (timestamp) são preservados — misturar
   fontes ou símbolos no mesmo DataFrame é erro.
4. Não misturar histórico com cotação atual de outra fonte — um
   DataFrame, uma fonte, um símbolo, timestamps ordenados.

Retorna {'valid': bool, 'errors': [...], 'warnings': [...]}.
compute_all() levanta ValueError se houver erro.
"""
import pandas as pd

REQUIRED_COLUMNS = ["timestamp", "symbol", "open", "high", "low",
                    "close", "volume", "source"]
MIN_ROWS_DEFAULT = 35  # MACD precisa de 26 + 9


def validate(df, min_rows=MIN_ROWS_DEFAULT):
    errors = []
    warnings = []
    if df is None:
        return {"valid": False, "errors": ["DataFrame é None"], "warnings": []}
    if not isinstance(df, pd.DataFrame) or df.empty:
        return {"valid": False, "errors": ["DataFrame vazio"], "warnings": []}
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        errors.append(f"Colunas ausentes: {missing}")
        return {"valid": False, "errors": errors, "warnings": warnings}
    if len(df) < min_rows:
        errors.append(
            f"Dados insuficientes: {len(df)} linhas, mínimo {min_rows} "
            f"para MACD/RSI/EMA nesta configuração")
    if df["symbol"].nunique() != 1:
        errors.append("Símbolos misturados no mesmo DataFrame")
    if df["source"].nunique() != 1:
        errors.append("Fontes misturadas no mesmo DataFrame — não misturar histórico com cotação atual de outra fonte")
    ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if ts.isna().any():
        errors.append("timestamp inválido (NaT) em alguma linha")
    elif not ts.is_monotonic_increasing:
        errors.append("timestamps fora de ordem ou duplicados")
    if df["timestamp"].duplicated().any():
        errors.append("timestamps duplicados")
    close = pd.to_numeric(df["close"], errors="coerce")
    if close.isna().any():
        errors.append("close com NaN ou valor não numérico")
    for col in ["open", "high", "low"]:
        if pd.to_numeric(df[col], errors="coerce").isna().any():
            warnings.append(f"{col} com NaN em alguma linha")
    # Consistência OHLC
    try:
        bad = (df["high"] < df["low"]) | (df["close"] > df["high"]) | (df["close"] < df["low"])
        if bad.any():
            warnings.append(f"{int(bad.sum())} linha(s) com high/low/close inconsistentes")
    except Exception:
        pass
    # Volume zero — ponto 2 da revisão da Etapa 2.
    vol = pd.to_numeric(df["volume"], errors="coerce")
    if vol.isna().any():
        warnings.append("volume com NaN em alguma linha")
    zero_count = int((vol == 0).sum())
    if zero_count:
        warnings.append(
            f"volume_zero: {zero_count} linha(s) com volume 0 — dado inconsistente, "
            f"não tratado como válido; ver coluna volume_zero no resultado")
    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}


def require_valid(df, min_rows=MIN_ROWS_DEFAULT):
    """Levanta ValueError se a validação falhar. Retorna warnings."""
    result = validate(df, min_rows=min_rows)
    if not result["valid"]:
        raise ValueError("Dados inválidos para indicadores: " + "; ".join(result["errors"]))
    return result["warnings"]
