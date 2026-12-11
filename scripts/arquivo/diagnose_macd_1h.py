# ARQUIVADO (Wave 2a, 10/12/2026) — NÃO EXECUTAR.
# Ver scripts/arquivo/README.md. Este script lê o holdout sem
# HoldoutSession (H1/P-38) e é recusado pela guarda atual.
# Preservado como registro histórico (git log --follow).
"""Investigação diagnóstica do BTC 1h MACD (escopo do Atlas, 06/12/2026).

Uso: .venv/bin/python scripts/diagnose_macd_1h.py
Somente dados de desenvolvimento (24 meses, dez/2023 a dez/2025).
Não abre nem consulta o holdout. Não altera parâmetros, código ou
estratégia. Não cria estratégias nem otimiza. Não declara vantagem
nem reclassifica o MACD. Preserva todos os resultados originais.

Escopo (Atlas):
1. Comparação MACD x TrendRSI: quais fatores dos trades explicam
   a diferença de desempenho no desenvolvimento.
2. Walk-forward: as 6 janelas separadamente — as 2 positivas e as
   4 negativas.
3. Perfil dos trades: duração, horário/período, ganhos, perdas,
   tamanho das perdas e concentração dos resultados.
4. Robustez descritiva: poucos trades ou eventos concentraram boa
   parte do resultado?
5. Limitações: amostras pequenas, incertezas e explicações que os
   dados não permitem confirmar.

Confirmação do R1 (exigida antes de analisar): todos os valores-p
do R1 usados aqui vêm da única execução completa do lab (16:57 de
06/12/2026), após as duas correções do gerador (16:55). As duas
execuções anteriores falharam antes de produzir qualquer valor-p.
Nenhuma análise aqui depende de valor-p do R1 anterior à correção.

Saída: imprime a análise e salva
storage/reports/diagnostico_macd_btc1h_2026-12-06.json.
"""
import json
import math
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data.history import load_history
from indicators.compute import compute_all
from strategies import (
    compute_metrics,
    macd_signals,
    prepare_segment,
    run_backtest,
    split_development,
    trend_rsi_signals,
)

FEE = 0.001
SLIP_BPS = 5
WARM_UP = 250
TRAIN = 4320
TEST = 2160
PPY = 8760


def _fmt(x, digits=4):
    if x is None:
        return "None"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{digits}f}"


def _pnl(trade):
    return trade["exit_capital"] - trade["entry_capital"]


def _trade_stats(trades):
    if not trades:
        return {"n_trades": 0}
    pnls = [_pnl(t) for t in trades]
    rets = [t["return"] for t in trades]
    durs = [t["exit_idx"] - t["entry_idx"] for t in trades]
    wins = [t for t in trades if t["return"] > 0]
    losses = [t for t in trades if t["return"] <= 0]
    gross_profit = sum(_pnl(t) for t in wins)
    gross_loss = sum(_pnl(t) for t in losses)
    top_wins = sorted(wins, key=_pnl, reverse=True)
    top_losses = sorted(losses, key=_pnl)
    top3_share = (sum(_pnl(t) for t in top_wins[:3]) / gross_profit
                  if gross_profit > 0 else None)
    top5_share = (sum(_pnl(t) for t in top_wins[:5]) / gross_profit
                  if gross_profit > 0 else None)
    pnl_no_top3 = sum(pnls) - sum(_pnl(t) for t in top_wins[:3])
    pnl_no_top1 = sum(pnls) - (_pnl(top_wins[0]) if top_wins else 0)
    # Quantos trades (ordenados por lucro) fazem 50% do lucro bruto.
    n_half = 0
    acc = 0.0
    for t in top_wins:
        acc += _pnl(t)
        n_half += 1
        if acc >= gross_profit / 2:
            break
    hours = {}
    for t in trades:
        h = t["entry_time"].hour
        hours[h] = hours.get(h, 0) + 1
    return {
        "n_trades": len(trades),
        "total_pnl": sum(pnls),
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "win_rate": len(wins) / len(trades),
        "avg_win": statistics.mean([_pnl(t) for t in wins]) if wins else None,
        "avg_loss": statistics.mean([_pnl(t) for t in losses])
        if losses else None,
        "avg_win_ret": statistics.mean([t["return"] for t in wins])
        if wins else None,
        "avg_loss_ret": statistics.mean([t["return"] for t in losses])
        if losses else None,
        "max_win": max(rets),
        "max_loss": min(rets),
        "duration_mean_h": statistics.mean(durs),
        "duration_median_h": statistics.median(durs),
        "duration_max_h": max(durs),
        "top3_winners_share_gross_profit": top3_share,
        "top5_winners_share_gross_profit": top5_share,
        "trades_for_half_gross_profit": n_half,
        "pnl_without_top1_winner": pnl_no_top1,
        "pnl_without_top3_winners": pnl_no_top3,
        "top3_losers_share_gross_loss": (
            sum(_pnl(t) for t in top_losses[:3]) / gross_loss
            if gross_loss < 0 else None),
        "entry_hour_counts_utc": {str(h): c for h, c in sorted(hours.items())},
        "top_wins": [{
            "entry": t["entry_time"].isoformat(),
            "exit": t["exit_time"].isoformat(),
            "return": t["return"], "pnl": _pnl(t),
            "duration_h": t["exit_idx"] - t["entry_idx"],
        } for t in top_wins[:5]],
        "top_losses": [{
            "entry": t["entry_time"].isoformat(),
            "exit": t["exit_time"].isoformat(),
            "return": t["return"], "pnl": _pnl(t),
            "duration_h": t["exit_idx"] - t["entry_idx"],
        } for t in top_losses[:5]],
    }


def _wf_windows(wf_df, signal_fn):
    """Reexecuta as janelas do walk-forward lab e devolve os trades
    de teste por janela (mesma lógica de walk_forward_lab)."""
    windows = []
    start = 0
    idx = 0
    n = len(wf_df)
    while WARM_UP + start + TRAIN + TEST <= n:
        sl = wf_df.iloc[start:WARM_UP + start + TRAIN + TEST].copy()
        sl = compute_all(sl)
        sl["signal"] = signal_fn(sl)
        test = sl.iloc[WARM_UP + TRAIN:WARM_UP + TRAIN + TEST]
        res = run_backtest(test, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS)
        m = compute_metrics(res, PPY)
        windows.append({
            "window": idx,
            "test_start": test["timestamp"].iloc[0].isoformat(),
            "test_end": test["timestamp"].iloc[-1].isoformat(),
            "metrics": m,
            "trades": _trade_stats(res["trades"]),
        })
        start += TEST
        idx += 1
    return windows


def main():
    df, _ = load_history("coinbase", "BTC", "1h", period="4y")
    dev_start, dev_end = split_development(
        df, warm_up=WARM_UP, dev_months=24, holdout_months=12)
    wf_df = df.iloc[dev_start - WARM_UP:dev_end].copy()
    out = {
        "asset": "BTC", "timeframe": "1h", "source": "coinbase",
        "development": {
            "start": df["timestamp"].iloc[dev_start].isoformat(),
            "end": df["timestamp"].iloc[dev_end - 1].isoformat(),
            "rows": dev_end - dev_start},
        "holdout": "FECHADO — não avaliado",
        "r1_confirmation": (
            "Todos os valores-p do R1 usados vêm da execução completa "
            "do lab de 06/12/2026 às 16:57, após as correções do "
            "gerador (16:55). Execuções anteriores falharam antes de "
            "produzir qualquer valor-p."),
        "costs": {"fee_pct": FEE, "slippage_bps": SLIP_BPS},
        "warm_up": WARM_UP,
        "strategies": {},
    }
    lab = json.loads(Path(
        "storage/reports/reevaluation_lab_4y_2026-12-06.json").read_text())
    lab_btc1h = next(r for r in lab
                     if r["asset"] == "BTC" and r["timeframe"] == "1h")
    for name, fn in (("TrendRSI", trend_rsi_signals),
                     ("MACD", macd_signals)):
        seg = prepare_segment(df, dev_start, dev_end, WARM_UP)
        seg = compute_all(seg)
        seg["signal"] = fn(seg)
        res = run_backtest(seg, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS, warm_up=WARM_UP)
        metrics = compute_metrics(res, PPY)
        lab_strat = lab_btc1h["strategies"][name]
        out["strategies"][name] = {
            "development_metrics": metrics,
            "development_trades": _trade_stats(res["trades"]),
            "r1_pvalue": lab_strat["r1"]["pvalue"] if lab_strat["r1"] else None,
            "bootstrap": lab_strat["bootstrap"],
            "walk_forward_windows": _wf_windows(wf_df, fn),
        }
    out_dir = Path("storage/reports")
    out_path = out_dir / f"diagnostico_macd_btc1h_{date.today().isoformat()}.json"
    out_path.write_text(json.dumps(out, indent=2, default=str),
                        encoding="utf-8")
    print(f"Resultado salvo em {out_path}")
    for name, s in out["strategies"].items():
        m = s["development_metrics"]
        t = s["development_trades"]
        print(f"\n===== {name} — desenvolvimento =====")
        print(f"  trades {t['n_trades']} | retorno {_fmt(m['total_return'])} "
              f"| PF {_fmt(m['profit_factor'], 2)} | expectância "
              f"{_fmt(m['expectancy'], 4)} | acerto {_fmt(m['win_rate'], 2)} "
              f"| DD {_fmt(m['max_drawdown'], 4)} | tempo investido "
              f"{_fmt(m['time_in_market'], 2)}")
        print(f"  lucro bruto {_fmt(t['gross_profit'], 2)} | perda bruta "
              f"{_fmt(t['gross_loss'], 2)} | ganho médio "
              f"{_fmt(t['avg_win_ret'], 4)} | perda média "
              f"{_fmt(t['avg_loss_ret'], 4)} | maior ganho "
              f"{_fmt(t['max_win'], 4)} | maior perda {_fmt(t['max_loss'], 4)}")
        print(f"  duração média {_fmt(t['duration_mean_h'], 1)}h | mediana "
              f"{_fmt(t['duration_median_h'], 1)}h | máx "
              f"{t['duration_max_h']}h")
        print(f"  top 3 ganhos = {_fmt(t['top3_winners_share_gross_profit'], 2)} "
              f"do lucro bruto | top 5 = "
              f"{_fmt(t['top5_winners_share_gross_profit'], 2)} | "
              f"{t['trades_for_half_gross_profit']} trades fazem metade do "
              f"lucro bruto")
        print(f"  P&L sem o maior ganho: {_fmt(t['pnl_without_top1_winner'], 2)} "
              f"| sem top 3: {_fmt(t['pnl_without_top3_winners'], 2)} "
              f"(P&L total {_fmt(t['total_pnl'], 2)})")
        print(f"  top 3 perdas = "
              f"{_fmt(t['top3_losers_share_gross_loss'], 2)} da perda bruta")
        print(f"  horas de entrada (UTC): {t['entry_hour_counts_utc']}")
        for w in s["walk_forward_windows"]:
            wm = w["metrics"]
            wt = w["trades"]
            print(f"  janela {w['window']} ({w['test_start'][:10]} a "
                  f"{w['test_end'][:10]}): retorno "
                  f"{_fmt(wm['total_return'])} | trades {wt['n_trades']} | "
                  f"PF {_fmt(wm['profit_factor'], 2)} | acerto "
                  f"{_fmt(wm['win_rate'], 2)} | maior ganho "
                  f"{_fmt(wt['max_win'], 4)} | maior perda "
                  f"{_fmt(wt['max_loss'], 4)}")


if __name__ == "__main__":
    main()
