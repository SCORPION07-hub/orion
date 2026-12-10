"""Backtesting do ORION (Etapa 4, revisão aprovada em 06/12/2026).

Simulação long-only, sem alavancagem, sem short, sem execução real.
Uma única simulação gera trades e equity juntos (antes eram duas).
- Sinal na linha i é executado no close da linha i+1 (sem lookahead).
- BUY só se estiver fora do mercado; SELL só se estiver comprado.
- Ao fim, liquida a posição no último close.
- Warm-up (correção da EXP-0): as primeiras `warm_up` linhas são
  usadas só para calcular os indicadores — nunca são pontuadas
  (nenhum trade, nenhuma métrica, B&H a partir do close de
  `warm_up`). Padrão 0 (comportamento antigo, preservado para o
  modo legacy).
- O resultado apresenta separadamente o capital final a mercado
  (`final_capital_mark_to_market` = último ponto da equity) e o
  capital após liquidação (`final_capital`), com o custo de saída
  (`liquidation_cost` = MTM − liquidação).
- Métricas: retorno total, nº de trades, taxa de acerto, drawdown máximo,
  capital final e retorno de buy-and-hold para comparação.
- Taxa de acerto é None quando não há trades (0,0% seria enganoso).
- Validação: close sem NaN e > 0, timestamps ordenados e únicos,
  sinais só BUY/SELL/WAIT, um único símbolo e uma única fonte
  (quando essas colunas existem), capital inicial > 0.
- Custos parametrizáveis (sem taxa universal inventada — padrão zero):
  `fee_pct` é a taxa por lado (ex.: 0,001 = 0,1% na entrada e na saída)
  e `slippage_bps` é o deslizamento em pontos-base por execução
  (compra executa pior, venda executa pior). O resultado traz retorno
  líquido (`total_return`) e bruto (`total_return_gross`), além do
  total de taxas (`total_fees`). A equity é líquida; o buy-and-hold
  continua bruto, como referência sem custos.
- Validação fora da amostra: divisão cronológica 70/30 (in-sample /
  out-of-sample), sem embaralhar. Cada parte começa zerada e precisa
  ter ao menos 5 linhas.
"""
import pandas as pd

from .base import Signal
from .metrics import max_drawdown as _max_drawdown

_ALLOWED_SIGNALS = {Signal.BUY.value, Signal.SELL.value, Signal.WAIT.value}
_MIN_ROWS_PER_PART = 5


def _normalize_signals(raw):
    """Converte membros Signal ou strings para 'BUY'/'SELL'/'WAIT'.

    Rejeita qualquer outro valor.
    """
    out = []
    for sig in raw:
        value = sig.value if isinstance(sig, Signal) else str(sig)
        if value not in _ALLOWED_SIGNALS:
            raise ValueError(f"Sinal inválido para backtest: {sig!r}")
        out.append(value)
    return out


def _validate_costs(fee_pct, slippage_bps):
    """Valida os custos: taxa por lado e slippage em pontos-base."""
    try:
        fee = float(fee_pct)
        slip_bps = float(slippage_bps)
    except (TypeError, ValueError):
        raise ValueError("fee_pct e slippage_bps devem ser números") from None
    if not 0 <= fee < 1:
        raise ValueError("fee_pct deve estar entre 0 e 1 (ex.: 0,001 = 0,1%)")
    if not 0 <= slip_bps < 10000:
        raise ValueError("slippage_bps deve estar entre 0 e 10000")
    return fee, slip_bps / 10000.0


def _validate_warm_up(warm_up, n_rows, min_warm_up=None):
    """Valida o warm-up: inteiro >= 0 e menor que o nº de linhas.

    min_warm_up (modo lab, autorizado pelo Atlas após a auditoria
    do Loide): quando informado, warm_up abaixo dele é erro
    explícito — o modo lab exige aquecimento suficiente (mínimo
    LAB_MIN_WARM_UP = 200). Padrão None: sem mínimo (modo legacy,
    warm_up=0 preservado).
    """
    if warm_up is None:
        warm_up = 0
    try:
        warm_up = int(warm_up)
    except (TypeError, ValueError):
        raise ValueError("warm_up deve ser um inteiro") from None
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    if warm_up >= n_rows:
        raise ValueError(
            f"warm_up ({warm_up}) deve ser menor que o nº de linhas ({n_rows})")
    if min_warm_up is not None:
        try:
            min_warm_up = int(min_warm_up)
        except (TypeError, ValueError):
            raise ValueError("min_warm_up deve ser um inteiro") from None
        if warm_up < min_warm_up:
            raise ValueError(
                f"warm_up ({warm_up}) abaixo do mínimo do modo lab "
                f"({min_warm_up}) — indicadores sem aquecimento suficiente")
    return warm_up


# Mínimo de warm-up exigido no modo lab (autorização do Atlas).
LAB_MIN_WARM_UP = 200


def _validate(df, initial_capital):
    """Valida o DataFrame e o capital antes de simular."""
    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para backtest")
    for col in ("close", "signal", "timestamp"):
        if col not in df.columns:
            raise ValueError(f"Backtest exige coluna '{col}'")
    if initial_capital is None or float(initial_capital) <= 0:
        raise ValueError("Capital inicial deve ser maior que zero")

    closes = pd.to_numeric(df["close"], errors="coerce")
    if closes.isna().any():
        raise ValueError("Coluna 'close' com NaN ou valor não numérico")
    if (closes <= 0).any():
        raise ValueError("Coluna 'close' com preço zero ou negativo")

    timestamps = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    if timestamps.isna().any():
        raise ValueError("Coluna 'timestamp' com valor inválido")
    if not timestamps.is_monotonic_increasing:
        raise ValueError("Timestamps fora de ordem para backtest")
    if timestamps.duplicated().any():
        raise ValueError("Timestamps duplicados para backtest")

    if "symbol" in df.columns and df["symbol"].nunique() > 1:
        raise ValueError("Backtest com símbolos misturados")
    if "source" in df.columns and df["source"].nunique() > 1:
        raise ValueError("Backtest com fontes misturadas")
    return closes.tolist(), _normalize_signals(df["signal"].tolist()), timestamps.tolist()


def _run(df, initial_capital, fee_pct=0.0, slippage_bps=0.0, warm_up=0,
         min_warm_up=None):
    """Uma única simulação: executa os sinais e registra trades e equity.

    Custos: a compra executa a preço * (1 + slip) e a venda a
    preço * (1 - slip); a taxa incide sobre o nocional de cada lado.
    O retorno do trade é líquido (após custos); `return_gross` é o
    retorno sem custos, pelos closes brutos.
    Warm-up: as primeiras `warm_up` linhas não são pontuadas — os
    sinais delas não executam, a equity começa na primeira linha
    avaliada e o buy-and-hold vai do close de `warm_up` ao último.
    """
    closes, signals, timestamps = _validate(df, initial_capital)
    fee, slip = _validate_costs(fee_pct, slippage_bps)
    warm_up = _validate_warm_up(warm_up, len(df), min_warm_up)
    cash = float(initial_capital)
    shares = 0.0
    entry_price = None
    entry_raw_price = None
    entry_time = None
    entry_idx = None
    entry_cash = None
    entry_fee = 0.0
    trades = []
    equity = []

    for i in range(len(df)):
        if i > 0 and i > warm_up:
            sig = signals[i - 1]
            price = closes[i]
            time = timestamps[i]
            if sig == Signal.BUY.value and shares == 0 and cash > 0 and price > 0:
                exec_price = price * (1 + slip)
                entry_fee = cash * fee
                shares = (cash - entry_fee) / exec_price
                entry_cash = cash
                cash = 0.0
                entry_price = exec_price
                entry_raw_price = price
                entry_time = time
                entry_idx = i
            elif sig == Signal.SELL.value and shares > 0 and price > 0:
                exec_price = price * (1 - slip)
                gross = shares * exec_price
                exit_fee = gross * fee
                cash = gross - exit_fee
                ret = (cash / entry_cash - 1) if entry_cash else 0.0
                ret_gross = (price / entry_raw_price - 1) \
                    if entry_raw_price else 0.0
                trades.append({
                    "entry_time": entry_time, "entry_price": entry_price,
                    "exit_time": time, "exit_price": exec_price,
                    "return": ret, "return_gross": ret_gross,
                    "fees": entry_fee + exit_fee,
                    "entry_capital": entry_cash, "exit_capital": cash,
                    "entry_idx": entry_idx, "exit_idx": i,
                })
                shares = 0.0
                entry_price = None
                entry_raw_price = None
                entry_time = None
                entry_idx = None
                entry_cash = None
                entry_fee = 0.0
        if i >= warm_up:
            equity.append(cash + shares * closes[i])

    # Liquidação final no último close (também paga custos).
    if shares > 0:
        price_last = closes[-1]
        exec_price = price_last * (1 - slip)
        gross = shares * exec_price
        exit_fee = gross * fee
        cash = gross - exit_fee
        ret = (cash / entry_cash - 1) if entry_cash else 0.0
        ret_gross = (price_last / entry_raw_price - 1) \
            if entry_raw_price else 0.0
        trades.append({
            "entry_time": entry_time, "entry_price": entry_price,
            "exit_time": timestamps[-1], "exit_price": exec_price,
            "return": ret, "return_gross": ret_gross,
            "fees": entry_fee + exit_fee,
            "entry_capital": entry_cash, "exit_capital": cash,
            "entry_idx": entry_idx, "exit_idx": len(df) - 1,
        })
        shares = 0.0

    final_capital = cash
    # Marcação a mercado: último ponto da equity (antes da liquidação).
    # Quando não há posição aberta, é igual ao capital final.
    final_capital_mtm = float(equity[-1]) if equity else float(final_capital)
    liquidation_cost = float(final_capital_mtm - final_capital)
    total_return = (final_capital / initial_capital - 1) if initial_capital else 0.0
    gross_capital = float(initial_capital)
    for t in trades:
        gross_capital *= (1 + t["return_gross"])
    total_return_gross = (gross_capital / initial_capital - 1) \
        if initial_capital else 0.0
    total_fees = sum(t["fees"] for t in trades)
    wins = sum(1 for t in trades if t["return"] > 0)
    win_rate = (wins / len(trades)) if trades else None
    buy_hold = (closes[-1] / closes[warm_up] - 1) \
        if closes and closes[warm_up] else 0.0
    return {
        "initial_capital": float(initial_capital),
        "final_capital": float(final_capital),
        "final_capital_mark_to_market": final_capital_mtm,
        "liquidation_cost": liquidation_cost,
        "warm_up": warm_up,
        "total_return": float(total_return),
        "total_return_gross": float(total_return_gross),
        "total_fees": float(total_fees),
        "n_trades": len(trades),
        "win_rate": win_rate,
        "max_drawdown": float(_max_drawdown(equity)),
        "buy_and_hold_return": float(buy_hold),
        "trades": trades,
        "equity": equity,
    }


def run_backtest(df, initial_capital=10000.0, fee_pct=0.0, slippage_bps=0.0,
                 warm_up=0, min_warm_up=None):
    """Roda o backtest no DataFrame com colunas close/signal/timestamp.

    fee_pct: taxa por lado (0,001 = 0,1%). slippage_bps: deslizamento
    por execução em pontos-base (5 = 0,05%). Padrão zero: sem custos.
    warm_up: nº de linhas iniciais usadas só para os indicadores —
    nunca pontuadas. Padrão 0 (comportamento antigo).
    min_warm_up: mínimo exigido no modo lab (LAB_MIN_WARM_UP = 200);
    None desliga a exigência (modo legacy).
    """
    return _run(df.reset_index(drop=True), initial_capital, fee_pct,
                slippage_bps, warm_up, min_warm_up)


def evaluate_strategy(df_with_signals, initial_capital=10000.0, split=0.7,
                      fee_pct=0.0, slippage_bps=0.0, warm_up=0,
                      min_warm_up=None):
    """Full + in-sample (70%) + out-of-sample (30%), cronológico.

    O warm-up é excluído antes do split: o 70/30 é calculado sobre
    as linhas avaliadas (após o warm-up). Cada parte começa zerada e
    precisa ter ao menos 5 linhas. O mínimo de warm-up do modo lab
    vale para a avaliação inteira; as partes internas já são
    avaliadas (warm_up=0 nelas).
    """
    if len(df_with_signals) < 10:
        raise ValueError("Dados insuficientes para avaliação 70/30")
    if not 0 < split < 1:
        raise ValueError("split deve estar entre 0 e 1")
    warm_up = _validate_warm_up(warm_up, len(df_with_signals), min_warm_up)
    n_eval = len(df_with_signals) - warm_up
    cut_eval = int(n_eval * split)
    if cut_eval < _MIN_ROWS_PER_PART or n_eval - cut_eval < _MIN_ROWS_PER_PART:
        raise ValueError(
            f"Split 70/30 deixa parte com menos de {_MIN_ROWS_PER_PART} linhas"
        )
    full = run_backtest(df_with_signals, initial_capital, fee_pct,
                        slippage_bps, warm_up, min_warm_up)
    in_sample = run_backtest(
        df_with_signals.iloc[warm_up:warm_up + cut_eval], initial_capital,
        fee_pct, slippage_bps, 0)
    out_sample = run_backtest(
        df_with_signals.iloc[warm_up + cut_eval:], initial_capital,
        fee_pct, slippage_bps, 0)
    return {"full": full, "in_sample": in_sample, "out_sample": out_sample}
