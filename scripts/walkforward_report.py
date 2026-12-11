"""Relatório walk-forward (Etapa 3).

Uso: .venv/bin/python scripts/walkforward_report.py
Tenta dados ao vivo (Coinbase 300h, Yahoo 6 meses diário) e cai para
os CSVs armazenados em storage/raw/ se a rede falhar.
Custos de exemplo: fee 0,1% por lado + slippage 5 bps (não é taxa
universal — passe a taxa real da corretora).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from data import coinbase, yahoo
from indicators.compute import compute_all
from reports.format import fmt_number as _fmt
from strategies import macd_signals, trend_rsi_signals, walk_forward

FEE = 0.001
SLIP_BPS = 5


def _show(name, symbol, df, train, test, periods):
    for strat_name, fn in (("TrendRSI", trend_rsi_signals), ("MACD", macd_signals)):
        d2 = df.copy()
        d2["signal"] = fn(d2)
        # D-X20: warm_up=0 EXPLÍCITO (relatório legado, sem
        # aquecimento — declarado, não default silencioso).
        wf = walk_forward(d2, train_size=train, test_size=test,
                          initial_capital=10000.0, fee_pct=FEE,
                          slippage_bps=SLIP_BPS, periods_per_year=periods,
                          warm_up=0)
        print(f"\n{name} {symbol} {strat_name} — {len(df)} linhas, "
              f"treino {train}, teste {test}")
        for w in wf["windows"]:
            t, s = w["train"], w["test"]
            print(f"  janela {w['window']}: teste "
                  f"{w['test_start'].date()} a {w['test_end'].date()} | "
                  f"retorno {_fmt(s['total_return'])} "
                  f"(treino {_fmt(t['total_return'])}) | "
                  f"trades {s['n_trades']} | acerto {_fmt(s['win_rate'], 2)} "
                  f"IC {_fmt(s['win_rate_ci'][0], 2) if s['win_rate_ci'] else 'None'}-"
                  f"{_fmt(s['win_rate_ci'][1], 2) if s['win_rate_ci'] else 'None'} | "
                  f"Sharpe {_fmt(s['sharpe_ratio'], 2)} | "
                  f"Sortino {_fmt(s['sortino_ratio'], 2)} | "
                  f"PF {_fmt(s['profit_factor'], 2)} | "
                  f"expectância {_fmt(s['expectancy'], 4)} | "
                  f"DD {_fmt(s['max_drawdown'], 4)} | "
                  f"vs B&H {_fmt(s['outperformance'])}")
        s = wf["summary"]
        print(f"  RESUMO: {s['n_windows']} janelas, "
              f"trades no teste {s['test_total_trades']}, "
              f"retorno médio no teste {_fmt(s['test_mean_return'])}, "
              f"mediana {_fmt(s['test_median_return'])}, "
              f"janelas lucrativas {s['test_profitable_windows']}/{s['n_windows']}, "
              f"Sharpe médio {_fmt(s['test_mean_sharpe'], 2)}, "
              f"acerto agregado {_fmt(s['test_pooled_win_rate'], 2)}, "
              f"PF agregado {_fmt(s['test_pooled_profit_factor'], 2)}")


def main():
    try:
        btc = coinbase.fetch_ohlcv("BTC", limit=300)
        print("BTC ao vivo via Coinbase: 300 linhas")
    except Exception as exc:
        print(f"BTC ao vivo falhou ({exc}); usando CSV armazenado")
        btc = pd.read_csv("storage/raw/coinbase/BTC_latest.csv",
                          parse_dates=["timestamp"])
    _show("BTC", "BTC", compute_all(btc), 120, 60, 8760)

    try:
        petr = yahoo.fetch_ohlcv("PETR4.SA", range_="6mo", interval="1d")
        print("PETR4 ao vivo via Yahoo: 6 meses diário")
    except Exception as exc:
        print(f"PETR4 ao vivo falhou ({exc}); usando CSV armazenado")
        petr = pd.read_csv("storage/raw/yahoo/PETR4_SA_latest.csv",
                           parse_dates=["timestamp"])
    _show("PETR4", "PETR4.SA", compute_all(petr), 50, 25, 252)


if __name__ == "__main__":
    main()
