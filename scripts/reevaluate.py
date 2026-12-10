"""Reavaliação das estratégias no histórico ampliado (2 anos).

Uso: .venv/bin/python scripts/reevaluate.py
Lê storage/history/, calcula indicadores, roda backtest completo
(70/30) + walk-forward, com custos de exemplo (fee 0,1% por lado +
slippage 5 bps — não é taxa universal). Salva o resultado em
storage/reports/reevaluation_2026-12-06.json e imprime o relatório.

Regras: parâmetros fixos (sem otimização), timeframes separados,
preços brutos vs ajustados identificados por ativo.

Veredito (sobre o walk-forward, amostra do teste):
- 0 trades no teste -> DESCARTAR
- < 20 trades -> SEM EVIDÊNCIA (amostra pequena, PF alto não prova nada)
- >= 20 trades, PF > 1,2, retorno médio > 0 e maioria das janelas
  lucrativas -> EVIDÊNCIA DE VANTAGEM
- >= 20 trades, PF < 1 e retorno médio < 0 -> DESCARTAR
- demais casos -> INVESTIGAR
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from data.history import load_history
from indicators.compute import compute_all
from strategies import (
    compute_metrics,
    evaluate_strategy,
    macd_signals,
    trend_rsi_signals,
    walk_forward,
)

FEE = 0.001
SLIP_BPS = 5

# (símbolo, fonte, timeframe, treino, teste, períodos/ano, proventos)
# Períodos/ano: cripto 1h = 8760; cripto diário = 365 (calendário
# contínuo — correção pós-auditoria do Loide, autorizada pelo
# Atlas; antes usava 252, o que subestimava CAGR/Sharpe/Sortino);
# B3 e FIIs diários = 252 (pregões).
ASSETS = [
    ("BTC", "coinbase", "1h", 4320, 2160, 8760, "n/a"),
    ("BTC", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("ETH", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("PETR4", "brapi", "1d", 180, 90, 252, "price_only (bruto)"),
    ("VALE3", "brapi", "1d", 180, 90, 252, "price_only (bruto)"),
    ("HGLG11", "yahoo", "1d", 180, 90, 252, "adjusted (retorno total)"),
    ("MXRF11", "yahoo", "1d", 180, 90, 252, "adjusted (retorno total)"),
]


def verdict(summary):
    n = summary["test_total_trades"]
    if n == 0:
        return "DESCARTAR — 0 trades no teste"
    if n < 20:
        return "SEM EVIDÊNCIA — amostra pequena (< 20 trades)"
    pf = summary["test_pooled_profit_factor"]
    mean_ret = summary["test_mean_return"]
    prof = summary["test_profitable_windows"]
    n_windows = summary["n_windows"]
    if pf is not None and pf > 1.2 and mean_ret > 0 and prof * 2 > n_windows:
        return "EVIDÊNCIA DE VANTAGEM"
    if pf is not None and pf < 1.0 and mean_ret < 0:
        return "DESCARTAR — PF < 1 e retorno médio negativo"
    return "INVESTIGAR — resultado misto ou inconsistente"


def _fmt(x, digits=4):
    if x is None:
        return "None"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{digits}f}"


def _jsonable(obj):
    if isinstance(obj, float) and (math.isinf(obj) or math.isnan(obj)):
        return "inf" if math.isinf(obj) and obj > 0 else None
    if isinstance(obj, tuple):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_jsonable(v) for v in obj]
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return obj


def evaluate_one(symbol, source, timeframe, train, test, ppy, proventos):
    df, manifest = load_history(source, symbol, timeframe)
    # Indicadores calculados no histórico COMPLETO antes de qualquer
    # fatiamento (70/30 e walk-forward fatiam a série já com sinais).
    # Auditoria do Loide: confirmado em reevaluate.py — sem partida
    # a frio nas janelas.
    df = compute_all(df)
    out = {"asset": symbol, "timeframe": timeframe, "source": source,
           "proventos": proventos, "rows": len(df),
           "period": [manifest["quality"]["period_start"],
                      manifest["quality"]["period_end"]],
           "pandas_version": pd.__version__,
           "python_version": sys.version.split()[0],
           "strategies": {}}
    for name, fn in (("TrendRSI", trend_rsi_signals), ("MACD", macd_signals)):
        d2 = df.copy()
        d2["signal"] = fn(d2)
        ev = evaluate_strategy(d2, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS)
        full = compute_metrics(ev["full"], ppy)
        out_sample = compute_metrics(ev["out_sample"], ppy)
        wf = walk_forward(d2, train_size=train, test_size=test,
                          initial_capital=10000.0, fee_pct=FEE,
                          slippage_bps=SLIP_BPS, periods_per_year=ppy)
        out["strategies"][name] = {
            "full": full,
            "out_sample": out_sample,
            "walk_forward": wf,
            "verdict": verdict(wf["summary"]),
        }
    return out


def _print_strategy(asset, tf, name, res):
    full, out_s, wf = res["full"], res["out_sample"], res["walk_forward"]
    s = wf["summary"]
    print(f"\n{asset} {tf} {name} — veredito: {res['verdict']}")
    print(f"  full 2 anos: retorno {_fmt(full['total_return'])} "
          f"(bruto {_fmt(full['total_return_gross'])}) | "
          f"trades {full['n_trades']} | acerto {_fmt(full['win_rate'], 2)} "
          f"IC {_fmt(full['win_rate_ci'][0], 2) if full['win_rate_ci'] else 'None'}-"
          f"{_fmt(full['win_rate_ci'][1], 2) if full['win_rate_ci'] else 'None'} | "
          f"Sharpe {_fmt(full['sharpe_ratio'], 2)} | "
          f"Sortino {_fmt(full['sortino_ratio'], 2)} | "
          f"PF {_fmt(full['profit_factor'], 2)} | "
          f"expectância {_fmt(full['expectancy'], 4)} | "
          f"DD {_fmt(full['max_drawdown'], 4)} | "
          f"vs B&H {_fmt(full['outperformance'])}")
    print(f"  out-of-sample 70/30: retorno {_fmt(out_s['total_return'])} | "
          f"trades {out_s['n_trades']} | acerto "
          f"{_fmt(out_s['win_rate'], 2)} | PF {_fmt(out_s['profit_factor'], 2)}")
    for w in wf["windows"]:
        t = w["test"]
        print(f"  janela {w['window']} ({w['test_start'].date()} a "
              f"{w['test_end'].date()}): retorno {_fmt(t['total_return'])} | "
              f"trades {t['n_trades']} | acerto {_fmt(t['win_rate'], 2)} | "
              f"Sharpe {_fmt(t['sharpe_ratio'], 2)} | "
              f"PF {_fmt(t['profit_factor'], 2)} | "
              f"DD {_fmt(t['max_drawdown'], 4)} | vs B&H {_fmt(t['outperformance'])}")
    print(f"  RESUMO WF: {s['n_windows']} janelas, "
          f"{s['test_total_trades']} trades no teste, "
          f"retorno médio {_fmt(s['test_mean_return'])}, "
          f"mediana {_fmt(s['test_median_return'])}, "
          f"lucrativas {s['test_profitable_windows']}/{s['n_windows']}, "
          f"Sharpe médio {_fmt(s['test_mean_sharpe'], 2)}, "
          f"acerto agregado {_fmt(s['test_pooled_win_rate'], 2)}, "
          f"PF agregado {_fmt(s['test_pooled_profit_factor'], 2)}")
    if s["test_total_trades"] < 20 and s["test_pooled_profit_factor"] \
            and s["test_pooled_profit_factor"] > 2:
        print("  AVISO: PF alto com poucos trades — não é prova de vantagem.")


def main():
    results = []
    for symbol, source, tf, train, test, ppy, prov in ASSETS:
        print(f"\n===== {symbol} {tf} — fonte {source}, proventos {prov} =====",
              flush=True)
        res = evaluate_one(symbol, source, tf, train, test, ppy, prov)
        results.append(res)
        for name, strat in res["strategies"].items():
            _print_strategy(symbol, tf, name, strat)
    out_dir = Path("storage/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "reevaluation_2026-12-06.json"
    out_path.write_text(json.dumps(_jsonable(results), indent=2),
                        encoding="utf-8")
    print(f"\nResultado salvo em {out_path}")


if __name__ == "__main__":
    main()
