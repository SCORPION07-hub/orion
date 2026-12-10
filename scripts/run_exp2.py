"""Execução da EXP-2 — TrendRSI-Breakout V2 (hipótese pré-registrada).

Uso: .venv/bin/python scripts/run_exp2.py
Hipótese, regra, custos e critérios em
docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md (aprovada pelo Atlas
em 06/12/2026). Executa SOMENTE no BTC 1h, SOMENTE nos dados de
desenvolvimento (24 meses, dez/2023–dez/2025). HOLDOUT FECHADO:
a série é truncada no início do holdout antes de qualquer
cálculo. Estratégias v1 intactas (o v1 é recalculado aqui só
para comparação direta, com os mesmos parâmetros). Parâmetros
fixos (Donchian 20). Sem outras variantes, sem ajuste de
parâmetros. Salva storage/reports/exp2_2026-12-06.json e imprime
o relatório. Ao terminar, apresentar os resultados e aguardar
nova autorização — um positivo no desenvolvimento só
justificaria pedir o holdout, nunca aprovar a variante.

Critérios de aprovação (§5 da proposta) — a variante só avança
se cumprir TODOS: (1) expectância líquida positiva no
desenvolvimento; (2) WF com ≥ 20 trades no teste, PF > 1,2,
retorno médio > 0 e maioria das janelas lucrativas; (3)
bootstrap IC 90% com limite inferior > 0 (≥ 12 meses);
(4) R1 valor-p < 0,05; (5) valores-p binomiais corrigidos;
(6) Calmar positivo; (7) superação do v1 (retorno líquido e PF
maiores). Qualquer falha → DESCARTAR (ou SEM EVIDÊNCIA, se a
amostra for insuficiente).
"""
import json
import math
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from data.history import load_history
from indicators.compute import compute_all
from indicators.warmup import verify_warmup
from strategies import (
    block_bootstrap_expectancy,
    bonferroni_adjust,
    bonferroni_confidence,
    compute_metrics,
    generate_random_entries,
    holm_adjust,
    prepare_segment,
    r1_pvalue,
    run_backtest,
    split_development,
    trend_rsi_signals,
    walk_forward_lab,
)
from strategies.trend_rsi_breakout import generate_signals as v2_signals

FEE = 0.001
SLIP_BPS = 5
WARM_UP = 250
DEV_MONTHS = 24
HOLDOUT_MONTHS = 12
TRAIN = 4320
TEST = 2160
PPY = 8760
N_R1_SIMS = 1000
N_BOOTSTRAP = 10000
R1_SEED_BASE = 42
BOOTSTRAP_SEED = 7
FAMILY_SIZE = 1  # uma única hipótese, pré-registrada
FAMILY_SENSITIVITY = 15  # 14 da EXP-1 + esta variante (robustez)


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


def _simulated_trade_return(closes, entry, exit_, fee=FEE,
                            slip_bps=SLIP_BPS):
    slip = slip_bps / 10000.0
    exec_in = closes[entry] * (1 + slip)
    shares = (1 - fee) / exec_in
    exec_out = closes[exit_] * (1 - slip)
    cash = shares * exec_out * (1 - fee)
    return cash - 1.0


def evaluate_strategy(name, fn, df, dev_start_idx, dev_end_idx,
                      wf_df, seed_offset):
    dev_seg = prepare_segment(df, dev_start_idx, dev_end_idx, WARM_UP)
    dev_seg = compute_all(dev_seg)
    dev_seg["signal"] = fn(dev_seg)
    dev_res = run_backtest(dev_seg, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS, warm_up=WARM_UP)
    dev = compute_metrics(dev_res, PPY)
    wf = walk_forward_lab(wf_df, fn, train_size=TRAIN, test_size=TEST,
                          initial_capital=10000.0, fee_pct=FEE,
                          slippage_bps=SLIP_BPS, periods_per_year=PPY,
                          warm_up=WARM_UP)
    r1 = None
    trades = dev_res["trades"]
    if trades:
        closes_eval = dev_seg["close"].iloc[WARM_UP:].tolist()
        durations = [t["exit_idx"] - t["entry_idx"] for t in trades]
        observed = statistics.mean(t["return"] for t in trades)
        simulated = []
        for i in range(N_R1_SIMS):
            entries = generate_random_entries(
                len(closes_eval), durations,
                R1_SEED_BASE + seed_offset * N_R1_SIMS + i)
            simulated.append(statistics.mean(
                [_simulated_trade_return(closes_eval, e, x)
                 for e, x in entries]))
        r1 = {"observed_expectancy": observed,
              "n_sims": N_R1_SIMS,
              "seed_base": R1_SEED_BASE + seed_offset * N_R1_SIMS,
              "pvalue": r1_pvalue(observed, simulated)}
    boot = None
    if trades:
        try:
            boot = block_bootstrap_expectancy(
                [t["return"] for t in trades],
                [t["entry_time"].strftime("%Y-%m") for t in trades],
                n_resamples=N_BOOTSTRAP, seed=BOOTSTRAP_SEED, ci=0.90)
        except ValueError as exc:
            boot = {"insufficient": str(exc)}
    p_raw = dev.get("win_rate_pvalue")
    return {
        "development": dev,
        "walk_forward": wf,
        "r1": r1,
        "bootstrap": boot,
        "pvalue_raw": p_raw,
        "pvalue_bonferroni_m1": bonferroni_adjust(p_raw, FAMILY_SIZE),
        "pvalue_bonferroni_m15": bonferroni_adjust(
            p_raw, FAMILY_SENSITIVITY),
        "verdict": verdict(wf["summary"]),
    }


def check_criteria(v2, v1):
    """Checa os 7 critérios do §5 da proposta. Retorna a lista
    de (critério, passou, detalhe)."""
    dev, wf = v2["development"], v2["walk_forward"]
    s = wf["summary"]
    boot = v2["bootstrap"]
    r1 = v2["r1"]
    checks = []
    checks.append(("1. expectância líquida positiva no desenvolvimento",
                   dev["expectancy"] is not None
                   and dev["expectancy"] > 0,
                   _fmt(dev["expectancy"], 4)))
    checks.append(("2. WF: ≥ 20 trades no teste, PF > 1,2, retorno "
                   "médio > 0, maioria das janelas lucrativas",
                   s["test_total_trades"] >= 20
                   and s["test_pooled_profit_factor"] is not None
                   and s["test_pooled_profit_factor"] > 1.2
                   and s["test_mean_return"] > 0
                   and s["test_profitable_windows"] * 2 > s["n_windows"],
                   f"{s['test_total_trades']} trades, PF "
                   f"{_fmt(s['test_pooled_profit_factor'], 2)}, média "
                   f"{_fmt(s['test_mean_return'])}, "
                   f"{s['test_profitable_windows']}/{s['n_windows']} janelas"))
    boot_ok = (boot is not None and "insufficient" not in boot
               and boot["ci_low"] > 0)
    checks.append(("3. bootstrap IC 90% com limite inferior > 0",
                   boot_ok,
                   f"IC [{_fmt(boot['ci_low'], 4)}, "
                   f"{_fmt(boot['ci_high'], 4)}]"
                   if boot and "insufficient" not in boot
                   else (boot.get("insufficient", "sem trades")
                         if boot else "sem trades")))
    checks.append(("4. R1 valor-p < 0,05",
                   r1 is not None and r1["pvalue"] < 0.05,
                   _fmt(r1["pvalue"], 4) if r1 else "sem trades"))
    checks.append(("5. valores-p binomiais corrigidos (m=1)",
                   v2["pvalue_bonferroni_m1"] is not None
                   and v2["pvalue_bonferroni_m1"] < 0.05,
                   _fmt(v2["pvalue_bonferroni_m1"], 4)))
    checks.append(("6. Calmar positivo",
                   dev["calmar_ratio"] is not None
                   and dev["calmar_ratio"] > 0,
                   _fmt(dev["calmar_ratio"], 4)))
    checks.append(("7. superação do v1 (retorno líquido e PF maiores)",
                   dev["total_return"] > v1["development"]["total_return"]
                   and (dev["profit_factor"] is not None
                        and v1["development"]["profit_factor"] is not None
                        and dev["profit_factor"]
                        > v1["development"]["profit_factor"]),
                   f"V2 retorno {_fmt(dev['total_return'])} PF "
                   f"{_fmt(dev['profit_factor'], 2)} vs v1 retorno "
                   f"{_fmt(v1['development']['total_return'])} PF "
                   f"{_fmt(v1['development']['profit_factor'], 2)}"))
    return checks


def _print_strategy(name, res):
    dev, wf = res["development"], res["walk_forward"]
    s = wf["summary"]
    print(f"\n{name} — veredito: {res['verdict']}")
    print(f"  desenvolvimento ({dev['n_trades']} trades): "
          f"retorno {_fmt(dev['total_return'])} | PF "
          f"{_fmt(dev['profit_factor'], 2)} | expectância "
          f"{_fmt(dev['expectancy'], 4)} | DD {_fmt(dev['max_drawdown'], 4)} "
          f"| Calmar {_fmt(dev['calmar_ratio'], 2)} | vs B&H diluído "
          f"{_fmt(dev['outperformance_diluted'])} | tempo investido "
          f"{_fmt(dev['time_in_market'], 2)} | valor-p binomial "
          f"{_fmt(res['pvalue_raw'])} -> Bonferroni m=1 "
          f"{_fmt(res['pvalue_bonferroni_m1'])} | m=15 "
          f"{_fmt(res['pvalue_bonferroni_m15'])}")
    r1 = res["r1"]
    if r1:
        print(f"  R1: expectância observada {_fmt(r1['observed_expectancy'], 4)} "
              f"| valor-p {_fmt(r1['pvalue'], 4)} ({r1['n_sims']} simulações)")
    else:
        print("  R1: sem trades no desenvolvimento — não executado")
    boot = res["bootstrap"]
    if boot and "insufficient" in boot:
        print(f"  bootstrap: insuficiente — {boot['insufficient']}")
    elif boot:
        print(f"  bootstrap: expectância {_fmt(boot['observed_expectancy'], 4)} "
              f"| IC 90% [{_fmt(boot['ci_low'], 4)}, "
              f"{_fmt(boot['ci_high'], 4)}] | {boot['n_months']} meses")
    else:
        print("  bootstrap: sem trades no desenvolvimento — não executado")
    print(f"  RESUMO WF: {s['n_windows']} janelas, "
          f"{s['test_total_trades']} trades no teste, "
          f"retorno médio {_fmt(s['test_mean_return'])}, "
          f"mediana {_fmt(s['test_median_return'])}, "
          f"lucrativas {s['test_profitable_windows']}/{s['n_windows']}, "
          f"Sharpe médio {_fmt(s['test_mean_sharpe'], 2)}, "
          f"acerto agregado {_fmt(s['test_pooled_win_rate'], 2)}, "
          f"PF agregado {_fmt(s['test_pooled_profit_factor'], 2)}")


def main():
    df, manifest = load_history("coinbase", "BTC", "1h", period="4y")
    warmup_proof = verify_warmup(df, WARM_UP, evaluated_rows=200, tol=1e-6)
    dev_start_idx, dev_end_idx = split_development(
        df, warm_up=WARM_UP, dev_months=DEV_MONTHS,
        holdout_months=HOLDOUT_MONTHS)
    print(f"warm-up 250: comprovado {warmup_proof['ok']} "
          f"(erro máx {warmup_proof['max_error']:.2e}, tol 1e-6)")
    print(f"desenvolvimento "
          f"{df['timestamp'].iloc[dev_start_idx].date()} a "
          f"{df['timestamp'].iloc[dev_end_idx - 1].date()} "
          f"({dev_end_idx - dev_start_idx} linhas)")
    print("holdout: FECHADO — não avaliado neste passo")
    wf_df = df.iloc[dev_start_idx - WARM_UP:dev_end_idx].copy()
    v1 = evaluate_strategy("TrendRSI v1", trend_rsi_signals, df,
                           dev_start_idx, dev_end_idx, wf_df, 0)
    v2 = evaluate_strategy("TrendRSI-Breakout V2", v2_signals, df,
                           dev_start_idx, dev_end_idx, wf_df, 1)
    _print_strategy("TrendRSI v1 (linha de base)", v1)
    _print_strategy("TrendRSI-Breakout V2", v2)
    print("\n===== Critérios de aprovação (§5 da proposta) =====")
    checks = check_criteria(v2, v1)
    all_pass = True
    for label, passed, detail in checks:
        print(f"  [{'OK' if passed else 'FALHOU'}] {label}: {detail}")
        all_pass = all_pass and passed
    overall = ("APROVADA PARA SOLICITAR O HOLDOUT"
               if all_pass else "DESCARTADA")
    print(f"\nVeredito da EXP-2: {overall} "
          f"(veredito do walk-forward: {v2['verdict']})")
    out = {"experiment": "EXP-2 TrendRSI-Breakout V2",
           "hypothesis_doc": "docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md",
           "asset": "BTC", "timeframe": "1h", "source": "coinbase",
           "pandas_version": pd.__version__,
           "python_version": sys.version.split()[0],
           "warm_up": WARM_UP,
           "warmup_proof": warmup_proof,
           "development": {
               "start": df["timestamp"].iloc[dev_start_idx].isoformat(),
               "end": df["timestamp"].iloc[dev_end_idx - 1].isoformat(),
               "rows": dev_end_idx - dev_start_idx},
           "holdout": {"status": "FECHADO — não avaliado neste passo",
                       "start": df["timestamp"].iloc[dev_end_idx].isoformat(),
                       "rows": len(df) - dev_end_idx},
           "family_size": FAMILY_SIZE,
           "family_sensitivity": FAMILY_SENSITIVITY,
           "costs": {"fee_pct": FEE, "slippage_bps": SLIP_BPS},
           "strategies": {"TrendRSI v1": v1, "TrendRSI-Breakout V2": v2},
           "criteria": [{"criterion": label, "passed": passed,
                         "detail": detail}
                        for label, passed, detail in checks],
           "verdict": overall}
    out_path = Path("storage/reports") / (
        f"exp2_{date.today().isoformat()}.json")
    out_path.write_text(json.dumps(_jsonable(out), indent=2),
                        encoding="utf-8")
    print(f"\nResultado salvo em {out_path}")
    print("Holdout: FECHADO — não avaliado neste passo.")


if __name__ == "__main__":
    main()
