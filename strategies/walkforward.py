"""Walk-forward do ORION (Etapa 3).

Avaliação da estratégia fixa em múltiplas janelas cronológicas:
para cada janela, o treino é `[início, início + train)` e o teste é
`[início + train, início + train + test)`, avançando `step` linhas
(padrão: `test`, sem sobreposição dos testes).

Sem vazamento entre janelas:
- Os sinais são causais (cada sinal usa só dados até a sua linha).
- A janela de teste começa zerada: nenhuma posição é carregada do
  treino, e o sinal da última linha do treino não é executado no
  teste (o teste só usa os sinais das suas próprias linhas).
- As regras da estratégia são fixas: não há reotimização de
  parâmetros por janela. Isto é avaliação walk-forward, não
  otimização walk-forward.

Reproduzível: sem aleatoriedade, sem embaralhamento, janelas fixas
e cronológicas. Mesmos dados e mesmos parâmetros dão o mesmo
resultado.

Aritmética do walk-forward por mercado (WF-1, Fase 3 Etapa 2):
6 janelas (treino 4320 + teste 2160, passo = teste, warm-up 250)
exigem 17.530 linhas — ≈ 2,00 anos para BTC 1h (8.760 linhas/ano),
≈ 48,0 anos para 1d cripto (365 dias/ano) e ≈ 69,6 anos para 1d B3
(252 pregões/ano). O doc da Fase 4 dizia "≈48 anos para 1d" — só
vale a 365 dias/ano; para B3/FIIs o valor correto é 69,6 anos
(ver ``wf_arithmetic_by_market``).

Perda metodológica dos blocos (WF-1): os blocos (A8/R4) repartem
os trades de UM ÚNICO backtest global — testam a consistência do
RESULTADO no tempo, não do PROCESSO DE GERAÇÃO DE SINAL. O
walk-forward recalcula os indicadores por janela (cada janela tem
o seu próprio aquecimento e os seus próprios sinais); os blocos
reutilizam os sinais do backtest global. Um bloco com PF > 1 não
demonstra que a estratégia geraria o sinal naquele trecho sem o
histórico completo — só que os trades que caíram naquele trecho
foram lucrativos. Por isso A8 é substituto parcial do WF, nunca
equivalente: a perda deve ser declarada onde A8 for usado como
critério (Fase 4 §8.1 A8).
"""
import statistics

from .backtest import (
    LAB_MIN_WARM_UP,
    _require_explicit_costs_and_warmup,
    _validate_warm_up,
    run_backtest,
)
from .metrics import compute_metrics, profit_factor, win_rate_ci

# Tamanhos de walk-forward congelados por timeframe (E2, P-22):
# 1h (4320, 2160) e 1d (250, 125). Os pares vivem aqui como
# constantes nomeadas e são registrados no descritor e no
# result_summary de cada experimento (learning/lab.py).
WF_1H = (4320, 2160)
WF_1D = (250, 125)

# Períodos por ano de cada mercado (mesma convenção de
# learning/adapters.py::periods_per_year_for).
_PERIODS_PER_YEAR = {
    "BTC 1h": 8760,
    "1d cripto": 365,
    "1d B3": 252,
}


def wf_sizes_for(timeframe: str) -> tuple:
    """Par congelado de WF do timeframe (E2): 1h ou 1d."""
    if timeframe == "1h":
        return WF_1H
    if timeframe == "1d":
        return WF_1D
    raise ValueError(
        f"sem tamanhos de walk-forward congelados para o timeframe "
        f"{timeframe!r} (só '1h' e '1d')")


def rows_needed_for_windows(n_windows, train_size, test_size,
                            warm_up=0, step=None) -> int:
    """Linhas para n janelas completas (passo padrão = teste).

    warm_up + treino + (n−1)·passo + teste. Com warm-up 250,
    treino 4320 e teste 2160, 6 janelas exigem 17.530 linhas.
    """
    n_windows = int(n_windows)
    train_size = int(train_size)
    test_size = int(test_size)
    warm_up = int(warm_up)
    step = test_size if step is None else int(step)
    if n_windows < 1:
        raise ValueError("n_windows deve ser ao menos 1")
    if train_size < 10 or test_size < 5 or step < 1 or warm_up < 0:
        raise ValueError("parâmetros de walk-forward inválidos")
    return warm_up + train_size + (n_windows - 1) * step + test_size


def wf_arithmetic_by_market(n_windows, train_size, test_size,
                            warm_up=0, step=None) -> dict:
    """Aritmética do WF por mercado (WF-1).

    Devolve {"n_rows", "years": {mercado: anos},
    "periods_per_year": {mercado: períodos/ano}}. Os anos são
    n_rows / períodos-por-ano de cada mercado — a mesma contagem
    de linhas dá 2,00 anos (BTC 1h), 48,0 anos (1d cripto) e
    69,6 anos (1d B3) para 6 janelas 4320/2160 com warm-up 250.
    """
    n_rows = rows_needed_for_windows(
        n_windows, train_size, test_size, warm_up=warm_up, step=step)
    return {
        "n_rows": n_rows,
        "years": {market: n_rows / ppy
                  for market, ppy in _PERIODS_PER_YEAR.items()},
        "periods_per_year": dict(_PERIODS_PER_YEAR),
    }


def walk_forward(df_with_signals, train_size, test_size, step=None,
                 initial_capital=10000.0, fee_pct=None, slippage_bps=None,
                 periods_per_year=None, risk_free_rate=0.0, warm_up=None,
                 min_warm_up=None, data_manifest=None):
    """LEGADO — Roda o walk-forward e devolve janelas + resumo agregado.

    Mantido só para os scripts legados (``scripts/reevaluate.py``,
    ``scripts/walkforward_report.py``) e para os testes de regressão.
    O caminho canônico é ``walk_forward_lab`` (modo lab, EXP-1), que
    recalcula os indicadores por janela em vez de reutilizar os
    sinais do histórico completo. Não usar em código novo.

    D-X20 (M-06/I-70): `fee_pct`, `slippage_bps` e `warm_up` são
    EXPLÍCITOS (None = ValueError) — sem default silencioso.

    warm_up: nº de linhas iniciais usadas só para os indicadores —
    nunca pontuadas. As janelas são calculadas sobre as linhas
    avaliadas (após o warm-up); os sinais do teste já foram
    calculados com o histórico anterior (treino + warm-up) como
    aquecimento.
    min_warm_up: mínimo exigido no modo lab (LAB_MIN_WARM_UP = 200);
    None desliga a exigência (modo legacy). Vale para o warm-up da
    avaliação inteira; as janelas internas já são avaliadas.
    """
    _require_explicit_costs_and_warmup(fee_pct, slippage_bps, warm_up)
    if df_with_signals is None or len(df_with_signals) == 0:
        raise ValueError("DataFrame vazio para walk-forward")
    if train_size is None or int(train_size) < 10:
        raise ValueError("train_size deve ser ao menos 10")
    if test_size is None or int(test_size) < 5:
        raise ValueError("test_size deve ser ao menos 5")
    train_size = int(train_size)
    test_size = int(test_size)
    step = test_size if step is None else int(step)
    if step < 1:
        raise ValueError("step deve ser ao menos 1")
    n = len(df_with_signals)
    warm_up = _validate_warm_up(warm_up, n, min_warm_up)
    evaluated = df_with_signals.iloc[warm_up:].reset_index(drop=True)
    n = len(evaluated)
    if n < train_size + test_size:
        raise ValueError(
            f"Dados insuficientes para walk-forward: {n} linhas avaliadas, "
            f"precisa de ao menos {train_size + test_size}"
        )

    windows = []
    test_trades = []
    start = 0
    idx = 0
    while start + train_size + test_size <= n:
        train = evaluated.iloc[start:start + train_size]
        test = evaluated.iloc[start + train_size:start + train_size + test_size]
        train_result = run_backtest(train, initial_capital, fee_pct,
                                    slippage_bps, warm_up=0,
                                    data_manifest=data_manifest)
        test_result = run_backtest(test, initial_capital, fee_pct,
                                   slippage_bps, warm_up=0,
                                   data_manifest=data_manifest)
        test_trades.extend(test_result["trades"])
        windows.append({
            "window": idx,
            "train_start": train["timestamp"].iloc[0],
            "train_end": train["timestamp"].iloc[-1],
            "test_start": test["timestamp"].iloc[0],
            "test_end": test["timestamp"].iloc[-1],
            "train": compute_metrics(train_result, periods_per_year, risk_free_rate),
            "test": compute_metrics(test_result, periods_per_year, risk_free_rate),
        })
        start += step
        idx += 1

    test_returns = [w["test"]["total_return"] for w in windows]
    test_sharpes = [w["test"]["sharpe_ratio"] for w in windows
                    if w["test"]["sharpe_ratio"] is not None]
    pooled_wins = sum(1 for t in test_trades if t["return"] > 0)
    summary = {
        "n_windows": len(windows),
        "train_size": train_size,
        "test_size": test_size,
        "step": step,
        "test_total_trades": len(test_trades),
        "test_mean_return": statistics.mean(test_returns) if test_returns else None,
        "test_median_return": statistics.median(test_returns) if test_returns else None,
        "test_profitable_windows": sum(1 for r in test_returns if r > 0),
        "test_mean_sharpe": statistics.mean(test_sharpes) if test_sharpes else None,
        "test_pooled_win_rate": (pooled_wins / len(test_trades)
                                 if test_trades else None),
        "test_pooled_win_rate_ci": win_rate_ci(pooled_wins, len(test_trades)),
        "test_pooled_profit_factor": profit_factor(test_trades),
    }
    return {"windows": windows, "summary": summary, "warm_up": warm_up}

def walk_forward_lab(df, signal_fn, train_size, test_size, step=None,
                     initial_capital=10000.0, fee_pct=None, slippage_bps=None,
                     periods_per_year=None, risk_free_rate=0.0, warm_up=200,
                     min_warm_up=LAB_MIN_WARM_UP):
    """Walk-forward do modo lab (EXP-1, plano §2.1).

    Diferença para `walk_forward`: os indicadores de cada janela são
    recalculados sobre [início do treino − warm-up, fim do teste] —
    a janela não herda o aquecimento do histórico completo. Só o
    teste é avaliado; o treino é só histórico para os indicadores
    do teste (por isso "train" é None nas janelas). O warm-up nunca
    é pontuado. O mínimo do modo lab (200) vale por padrão.

    D-X20 (M-06/I-70): `fee_pct` e `slippage_bps` são EXPLÍCITOS
    (None = ValueError) — sem default silencioso de custo zero.
    O warm_up tem default 200 (piso do modo lab, não zero
    silencioso) e o portão `min_warm_up` vale por padrão.

    df: OHLC bruto (sem indicadores nem sinais). signal_fn: função
    que recebe o DataFrame com indicadores e devolve a coluna de
    sinais (ex.: trend_rsi_signals). Os indicadores são calculados
    dentro da função, por janela.
    """
    if fee_pct is None:
        raise ValueError(
            "fee_pct explícito exigido (D-X20): o walk-forward lab "
            "não assume custo zero — passe fee_pct (ex.: 0.001)")
    if slippage_bps is None:
        raise ValueError(
            "slippage_bps explícito exigido (D-X20): o walk-forward "
            "lab não assume slippage zero — passe slippage_bps "
            "(ex.: 5)")
    from indicators.compute import compute_all

    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para walk-forward")
    if train_size is None or int(train_size) < 10:
        raise ValueError("train_size deve ser ao menos 10")
    if test_size is None or int(test_size) < 5:
        raise ValueError("test_size deve ser ao menos 5")
    train_size = int(train_size)
    test_size = int(test_size)
    step = test_size if step is None else int(step)
    if step < 1:
        raise ValueError("step deve ser ao menos 1")
    n = len(df)
    warm_up = _validate_warm_up(warm_up, n, min_warm_up)

    windows = []
    test_trades = []
    start = 0
    idx = 0
    while warm_up + start + train_size + test_size <= n:
        # Janela com o próprio aquecimento: [start, fim do teste).
        # start está em coordenadas avaliadas; o corte absoluto do
        # treino é warm_up + start, menos warm_up = start.
        window_slice = df.iloc[start:warm_up + start + train_size + test_size].copy()
        window_slice = compute_all(window_slice)
        window_slice["signal"] = signal_fn(window_slice)
        train = window_slice.iloc[warm_up:warm_up + train_size]
        test = window_slice.iloc[warm_up + train_size:warm_up + train_size + test_size]
        test_result = run_backtest(test, initial_capital, fee_pct,
                                   slippage_bps, warm_up=0)
        test_trades.extend(test_result["trades"])
        windows.append({
            "window": idx,
            "train_start": train["timestamp"].iloc[0],
            "train_end": train["timestamp"].iloc[-1],
            "test_start": test["timestamp"].iloc[0],
            "test_end": test["timestamp"].iloc[-1],
            "train": None,
            "test": compute_metrics(test_result, periods_per_year, risk_free_rate),
        })
        start += step
        idx += 1

    if not windows:
        raise ValueError(
            "Dados insuficientes para walk-forward lab: nenhuma janela "
            f"completa (n={n}, warm_up={warm_up}, treino={train_size}, "
            f"teste={test_size})")
    test_returns = [w["test"]["total_return"] for w in windows]
    test_sharpes = [w["test"]["sharpe_ratio"] for w in windows
                    if w["test"]["sharpe_ratio"] is not None]
    pooled_wins = sum(1 for t in test_trades if t["return"] > 0)
    summary = {
        "n_windows": len(windows),
        "train_size": train_size,
        "test_size": test_size,
        "step": step,
        "test_total_trades": len(test_trades),
        "test_mean_return": statistics.mean(test_returns) if test_returns else None,
        "test_median_return": statistics.median(test_returns) if test_returns else None,
        "test_profitable_windows": sum(1 for r in test_returns if r > 0),
        "test_mean_sharpe": statistics.mean(test_sharpes) if test_sharpes else None,
        "test_pooled_win_rate": (pooled_wins / len(test_trades)
                                 if test_trades else None),
        "test_pooled_win_rate_ci": win_rate_ci(pooled_wins, len(test_trades)),
        "test_pooled_profit_factor": profit_factor(test_trades),
    }
    return {"windows": windows, "summary": summary, "warm_up": warm_up}
