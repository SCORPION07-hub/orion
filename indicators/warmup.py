"""Comprovação da tolerância de warm-up (correção da EXP-0).

Decisão do Atlas (06/12/2026): a tolerância máxima de 1e-6 é
aprovada, mas deve ser comprovada com histórico suficiente — não
basta assumir que 200 linhas sempre resolvem.

Como funciona a comprovação: toma-se a série com todo o histórico
disponível (referência) e recalculam-se os indicadores usando só
`warm_up` linhas de aquecimento antes das linhas avaliadas. O erro
é a maior diferença, por coluna, normalizada pela amplitude da
coluna na referência. A comprovação só é válida quando a referência
tem ao menos o dobro de histórico que o warm-up testado — senão o
próprio referencial seria curto demais para provar qualquer coisa.

Cobertura: os indicadores usados pelas estratégias (EMA9, EMA21,
RSI14, MACD, sinal e histograma). OBV/VWAP não entram: são
indicadores de nível (soma acumulada), não de sinal — o warm-up
muda o nível, não a forma.

Warm-up dinâmico (EXP-1, plano §2.1a): o warm-up é o maior
lookback entre os indicadores usados no experimento, com piso de
35 linhas (MACD 26+9, o maior dos indicadores atuais). Se o
experimento usar SMA200 ou EMA200, o warm-up é 200. No modo lab,
o mínimo de 200 linhas (LAB_MIN_WARM_UP) vale por cima — o
warm-up efetivo é o maior dos dois.
"""
import math

from .compute import compute_all

COLUMNS = ("ema9", "ema21", "rsi14", "macd", "macd_signal", "macd_hist")

# Maior lookback dos indicadores usados por cada estratégia v1.
STRATEGY_MAX_LOOKBACK = {"TrendRSI": 21, "MACD": 26}

WARM_UP_FLOOR = 35


def required_warm_up(*periods):
    """Warm-up dinâmico (plano §2.1a): maior lookback, piso de 35.

    periods: os lookbacks dos indicadores usados no experimento.
    Sem períodos, devolve o piso. Se um novo indicador for
    adicionado, o warm-up é recalculado.
    """
    if not periods:
        return WARM_UP_FLOOR
    return max(WARM_UP_FLOOR, max(int(p) for p in periods))


def required_warm_up_for(strategy):
    """Warm-up dinâmico para uma estratégia v1 pelo nome."""
    if strategy not in STRATEGY_MAX_LOOKBACK:
        raise ValueError(f"Estratégia desconhecida: {strategy}")
    return required_warm_up(STRATEGY_MAX_LOOKBACK[strategy])


def warmup_error(df, warm_up, evaluated_rows=200, columns=COLUMNS):
    """Erro dos indicadores com `warm_up` linhas vs histórico completo.

    df: DataFrame OHLC bruto (sem indicadores). As linhas avaliadas
    são as últimas `evaluated_rows`. Retorna (erro_máximo, erros_por_coluna).
    Levanta ValueError sem histórico suficiente para comprovar.
    """
    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para comprovar o warm-up")
    warm_up = int(warm_up)
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    evaluated_rows = int(evaluated_rows)
    if evaluated_rows < 1:
        raise ValueError("evaluated_rows deve ser ao menos 1")
    n_history = len(df) - evaluated_rows
    if n_history < 2 * warm_up:
        raise ValueError(
            f"Histórico insuficiente para comprovar warm-up {warm_up}: "
            f"a referência tem {n_history} linhas antes das avaliadas, "
            f"precisa de ao menos {2 * warm_up}")
    reference = compute_all(df)
    candidate = compute_all(df.iloc[-(warm_up + evaluated_rows):])
    errors = {}
    for col in columns:
        ref_vals = reference[col].iloc[-evaluated_rows:].to_numpy()
        cand_vals = candidate[col].iloc[-evaluated_rows:].to_numpy()
        scale = max(1.0, max(abs(a) for a in ref_vals
                             if math.isfinite(a)))
        errs = [abs(a - b) / scale for a, b in zip(ref_vals, cand_vals)
                if math.isfinite(a) and math.isfinite(b)]
        errors[col] = max(errs) if errs else float("nan")
    return max(errors.values()), errors


def verify_warmup(df, warm_up, evaluated_rows=200, tol=1e-6):
    """Comprova (ou não) a tolerância de warm-up com o histórico dado."""
    max_error, errors = warmup_error(df, warm_up, evaluated_rows)
    return {
        "warm_up": int(warm_up),
        "tol": float(tol),
        "ok": bool(max_error <= tol),
        "max_error": max_error,
        "errors": errors,
        "n_reference_rows": len(df),
        "n_evaluated_rows": int(evaluated_rows),
    }
