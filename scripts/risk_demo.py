"""Demonstração do módulo risk (Etapa 5).

Uso: python3 scripts/risk_demo.py
Aplica o RiskManager aos sinais TrendRSI do BTC 1h (estratégia
descartada na reavaliação) e compara com o backtest sem risco.

Isto é uma demonstração, não uma nova estratégia: as regras de
sinal são as mesmas, os parâmetros não foram otimizados. O objetivo
é mostrar as proteções funcionando: dimensionamento por risco,
stop-loss/take-profit, limite de perda diária e limite de drawdown.

O módulo risk está INTEGRADO aqui (I-09/I-35, D-X8): a demo
dimensiona TODAS as entradas por ``RiskManager.plan_position`` —
autoridade única que decide tamanho E bloqueio num só chamado.
``reset_day()`` é chamado SEM capital: só zera a perda diária; o
pico de equity persiste entre dias e o bloqueio por drawdown
engaja de fato (a causa raiz do I-35 era o ``reset_day(capital=...)``
diário, que reiniciava o pico todo dia e tornava o limite de 10%
inalcançável — DD 58,43% medido na re-auditoria).

Semântica do limite: o bloqueio veta NOVAS entradas; a posição já
aberta continua gerida por stop/take. O DD realizado pode exceder
o limite nominal pela perda limitada da operação em aberto (risco
1%/trade) — o limite é um portão de entrada, não um teto rígido
sobre a curva de equity.

Custos de exemplo: fee 0,1% por lado + slippage 5 bps (iguais aos
do backtest de referência). Limites padrão do RiskLimits, com
max_open_positions=1 (um ativo por vez nesta demonstração).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from data.history import load_history
from indicators.compute import compute_all
from risk import RiskLimits, RiskManager
from strategies import run_backtest, trend_rsi_signals
from strategies.metrics import max_drawdown

FEE = 0.001
SLIP = 5 / 10000.0


def simulate_with_risk(df, capital=10000.0):
    """Simula os sinais com o RiskManager. Devolve estatísticas."""
    mgr = RiskManager(
        RiskLimits(max_open_positions=1), capital=capital)
    cash = float(capital)
    shares = 0.0
    entry_price = None
    entry_cash = None
    entry_value = None
    equity_curve = []
    stats = {"trades": 0, "blocked": {}, "stop_exits": 0,
             "take_exits": 0, "signal_exits": 0, "days_blocked": set()}
    current_day = None

    closes = df["close"].tolist()
    opens = df["open"].tolist()
    lows = df["low"].tolist()
    highs = df["high"].tolist()
    signals = df["signal"].tolist()
    timestamps = df["timestamp"].tolist()

    for i in range(len(df)):
        day = pd.to_datetime(timestamps[i], utc=True).date()
        if day != current_day:
            current_day = day
            # I-35: reset SEM capital — só zera a perda diária. O
            # pico persiste entre dias; passar a equity corrente
            # aqui reiniciaria o pico todo dia e neutralizaria o
            # limite de drawdown (DD 58,43% na re-auditoria).
            mgr.reset_day()
        equity = cash + shares * closes[i]
        mgr.update_equity(equity)
        equity_curve.append(equity)

        if i == 0:
            continue
        sig = signals[i - 1]
        price = closes[i]

        if shares > 0:
            exit_kind, exit_price = mgr.should_exit_ohlc(
                entry_price, lows[i], highs[i], open_price=opens[i])
            if exit_kind is None and sig == "SELL":
                exit_kind, exit_price = "SIGNAL", price
            if exit_kind is not None:
                # Stop (ordem a mercado): executa no preço limite com
                # slippage — sem assumir execução ideal (correção
                # pós-auditoria do Loide, autorizada pelo Atlas).
                # Take (ordem limite): executa no limite (ou melhor),
                # sem slippage. Sinal: close com slippage.
                # Nos três casos paga a taxa.
                if exit_kind == "SIGNAL":
                    gross = shares * price * (1 - SLIP)
                elif exit_kind == "STOP":
                    gross = shares * exit_price * (1 - SLIP)
                else:
                    gross = shares * exit_price
                fee = gross * FEE
                pnl = (gross - fee) - entry_cash
                mgr.close_position(entry_value, pnl)
                cash = cash + gross - fee
                shares = 0.0
                stats["trades"] += 1
                if exit_kind == "STOP":
                    stats["stop_exits"] += 1
                elif exit_kind == "TAKE":
                    stats["take_exits"] += 1
                else:
                    stats["signal_exits"] += 1
                entry_price = None
                entry_cash = None
                entry_value = None
        elif sig == "BUY":
            # I-35/D-X8: TODA entrada passa pela autoridade única
            # de dimensionamento — plan_position decide tamanho E
            # bloqueio (drawdown, perda diária, exposição, posições).
            plan = mgr.plan_position(equity, price)
            if not plan["allowed"]:
                stats["blocked"][plan["reason"]] = \
                    stats["blocked"].get(plan["reason"], 0) + 1
                stats["days_blocked"].add(day)
                continue
            size = plan["size"]
            value = plan["value"]
            # Registro da posição (re-confere o gate; defesa em
            # profundidade — plan já vetou, então recusar aqui
            # seria um estado inconsistente do gerenciador).
            allowed, reason = mgr.open_position(value)
            if not allowed:
                stats["blocked"][reason] = \
                    stats["blocked"].get(reason, 0) + 1
                stats["days_blocked"].add(day)
                continue
            exec_price = price * (1 + SLIP)
            fee = value * FEE
            shares = (value - fee) / exec_price
            entry_cash = value
            entry_value = value
            cash = cash - value
            entry_price = exec_price

    if shares > 0:
        gross = shares * closes[-1] * (1 - SLIP)
        fee = gross * FEE
        pnl = (gross - fee) - entry_cash
        mgr.close_position(entry_value, pnl)
        cash = cash + gross - fee
        shares = 0.0
        stats["trades"] += 1
        stats["signal_exits"] += 1

    stats["final_capital"] = cash
    stats["total_return"] = cash / capital - 1
    stats["max_drawdown"] = max_drawdown(equity_curve)
    stats["days_blocked"] = len(stats["days_blocked"])
    return stats


def main():
    df, _ = load_history("coinbase", "BTC", "1h")
    df = compute_all(df)
    d2 = df.copy()
    d2["signal"] = trend_rsi_signals(d2)

    # D-X20: warm_up=0 EXPLÍCITO (o backtest de referência da demo é
    # o legado warm_up=0, como em scripts/reevaluate.py — declarado,
    # não default silencioso).
    base = run_backtest(d2, 10000.0, fee_pct=FEE, slippage_bps=5,
                        warm_up=0)
    print("BTC 1h TrendRSI, 2 anos — sem risk (referência):")
    print(f"  retorno {base['total_return']:.4f} | trades {base['n_trades']} | "
          f"acerto {base['win_rate']:.2f} | DD {base['max_drawdown']:.4f} | "
          f"final {base['final_capital']:.2f}")

    stats = simulate_with_risk(d2)
    print("\nBTC 1h TrendRSI, 2 anos — com RiskManager (demonstração):")
    print(f"  retorno {stats['total_return']:.4f} | "
          f"final {stats['final_capital']:.2f} | "
          f"DD {stats['max_drawdown']:.4f}")
    print(f"  trades {stats['trades']} (stop {stats['stop_exits']}, "
          f"take {stats['take_exits']}, sinal {stats['signal_exits']})")
    print(f"  entradas bloqueadas: {stats['blocked']}")
    print(f"  dias com bloqueio: {stats['days_blocked']}")
    print("\nLimites usados (padrão): risco 1% por trade, SL 2%, TP 4%, "
          "perda diária 2%, drawdown 10%, 1 posição aberta.")


if __name__ == "__main__":
    main()
