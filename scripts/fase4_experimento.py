"""Experimento pré-registrado da Fase 4 (docs/FASE4_PRE_REGISTRO.md).

Família primária: 2 ativos (BTC, ETH) x 4 estratégias x 3 expirações
(5/10/15 min) = 24 testes, correção de Holm sobre os p-valores R1.
Baselines descritivos fora da família. Payout primário 0,80; sensibilidade
0,70-0,90 calculada dos outcomes agregados via EV analítico por win rate.

Desenho declarado ANTES de rodar (este arquivo é o registro):
- Grade de decisão a cada 5 minutos (índices i % 5 == 0), janela trailing
  de 300 candles fechados para cada estratégia (causal por construção:
  janela termina no candle de decisão).
- Probabilidade bruta emitida = 0,5 + 0,25 * força (score, não
  probabilidade calibrada); calibração por buckets ajustada SOMENTE no
  treino de cada fold (Beta(1,1) por bucket de 0,1).
- Walk-forward 5 folds expansível, purge = expiração, embargo = expiração.
- Margem do veredito = 0,05 (0,03 base + 0,02 divergência declarada);
  piso n_eff = 2551 (poder V2.2); alfa = 0,05.
- Todo p-valor agregado registrado no ledger evidencias/fase4_pvalues.jsonl.

RODADA 2 (pós-auditoria independente, 11/12/2026): reexecução após as
correções dos 11 achados importantes. Os números desta rodada SUBSTITUEM
os da rodada 1; as linhas da rodada 1 permanecem no ledger (append-only,
nada é apagado) e a nova rodada ANEXA as suas — incluindo, agora, os
p-valores por fold (descritivos), que a rodada 1 não registrava.
Mudanças de método declaradas: R1 com min_shift=ceil(expiração/grade)
(exclui deslocamentos com janelas sobrepostas), binomial sobre n_eff,
veredito com critérios 4/5 (Brier<0,25; maioria dos folds acima do
breakeven), Bonferroni, sensibilidade a payout e EV com empate=perda
reportados por combinação. Ver adendo em docs/FASE4_PRE_REGISTRO.md.

Dados: storage/binary_m1/{BTC,ETH}_1m.csv (Coinbase, referência; ver
docs/FASE4_DADOS_M1.md). Holdout protegido não é tocado. Sem execução real.
"""
import csv
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from binary.strategies import default_strategies  # noqa: E402
from binary.types import Candle  # noqa: E402
from binary.stats import PValueLedger, bonferroni_adjust  # noqa: E402
from binary.validation import (adjust_family_pvalues,  # noqa: E402
                               evaluate_walk_forward, honest_verdict)

GRID = 5
WINDOW = 300
PAYOUT = 0.80
MARGIN = 0.05
MIN_N_EFF = 2551
ALPHA = 0.05


def load(symbol):
    path = ROOT / "storage" / "binary_m1" / f"{symbol}_1m.csv"
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            ts_raw = r["ts"]
            if ts_raw.replace("-", "").isdigit():
                ts = int(ts_raw)
            else:
                from datetime import datetime, timezone
                ts = int(datetime.strptime(
                    ts_raw, "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=timezone.utc).timestamp())
            rows.append({
                "ts": ts, "open": float(r["open"]),
                "high": float(r["high"]), "low": float(r["low"]),
                "close": float(r["close"]), "volume": float(r["volume"]),
            })
    return rows


def precompute_signals(symbol, rows):
    """Direção/prob por índice de grade, causal (janela trailing)."""
    candles = [Candle(symbol=symbol, ts=r["ts"], open=r["open"],
                      high=r["high"], low=r["low"], close=r["close"],
                      volume=r["volume"], source="coinbase")
               for r in rows]
    strategies = default_strategies()
    signals = {s.name: {} for s in strategies}
    for i in range(WINDOW, len(candles)):
        if i % GRID != 0:
            continue
        window = candles[i - WINDOW + 1:i + 1]
        for s in strategies:
            sig = s.evaluate(window)
            if sig.direction != 0:
                signals[s.name][i] = (sig.direction,
                                      0.5 + 0.25 * sig.strength)
    # Baselines descritivos na mesma grade.
    rng = random.Random(42)
    signals["baseline_always_call"] = {
        i: (1, 0.5) for i in range(WINDOW, len(candles)) if i % GRID == 0}
    signals["baseline_always_put"] = {
        i: (-1, 0.5) for i in range(WINDOW, len(candles)) if i % GRID == 0}
    signals["baseline_random"] = {
        i: (rng.choice([1, -1]), 0.5)
        for i in range(WINDOW, len(candles)) if i % GRID == 0}
    mom = {}
    for i in range(WINDOW, len(candles)):
        if i % GRID != 0:
            continue
        d = rows[i]["close"] - rows[i - 5]["close"]
        if d != 0:
            mom[i] = (1 if d > 0 else -1, 0.5)
    signals["baseline_momentum5"] = mom
    return signals


def bucket_calibrator(train_probs, train_outcomes):
    buckets = {}
    for p, y in zip(train_probs, train_outcomes):
        b = min(int(p * 10), 9)
        k, n = buckets.get(b, (0, 0))
        buckets[b] = (k + y, n + 1)
    base = (sum(train_outcomes) + 1) / (len(train_outcomes) + 2)

    def calibrate(p):
        b = min(int(p * 10), 9)
        if b in buckets:
            k, n = buckets[b]
            return (k + 1) / (n + 2)
        return base
    return calibrate


def main():
    ledger_path = ROOT / "evidencias" / "fase4_pvalues.jsonl"
    ledger = PValueLedger(str(ledger_path))
    results = {}
    family_p = {}
    for symbol in ("BTC", "ETH"):
        rows = load(symbol)
        print(f"{symbol}: {len(rows)} candles", flush=True)
        signals = precompute_signals(symbol, rows)
        for name, sig in signals.items():
            is_baseline = name.startswith("baseline_")
            for expiry in (5, 10, 15):
                key = f"{symbol}|{name}|exp{expiry}"
                fn = lambda history, i, sig=sig: sig.get(i, 0)
                rep = evaluate_walk_forward(
                    rows, fn, expiry_minutes=expiry, payout=PAYOUT,
                    n_folds=5, calibrate_fn=bucket_calibrator,
                    embargo_minutes=expiry, seed=42, n_sims_r1=999,
                    ledger=ledger, hypothesis=f"fase4:{key}",
                    r1_min_shift=math.ceil(expiry / GRID))
                agg = rep["aggregate"]
                # Sensibilidade a payout e empate=perda: EV analítico dos
                # counts agregados (mesmos outcomes, payout variado).
                n_trades = agg["n_trades"]
                sensibilidade = []
                for q in (0.70, 0.75, 0.80, 0.85, 0.90):
                    sensibilidade.append({
                        "payout": q, "breakeven_p": 1.0 / (1.0 + q),
                        "ev_per_trade": ((agg["wins"] * q - agg["losses"])
                                         / n_trades if n_trades else None),
                        "ev_tie_is_loss": (
                            (agg["wins"] * q - agg["losses"] - agg["ties"])
                            / n_trades if n_trades else None),
                    })
                results[key] = {
                    "baseline": is_baseline, "aggregate": agg,
                    "folds": [{k: f[k] for k in
                               ("fold", "n_decisions", "metrics")}
                              for f in rep["folds"]],
                    "limitations": rep["limitations"],
                    "payout_sensitivity": sensibilidade,
                    "ev_tie_is_loss": (
                        (agg["wins"] * PAYOUT - agg["losses"] - agg["ties"])
                        / n_trades if n_trades else None),
                }
                if not is_baseline and agg["p_r1_circular"] is not None:
                    family_p[key] = agg["p_r1_circular"]
                print(f"{key}: n={agg['n_trades']} n_eff={agg['n_eff']:.0f} "
                      f"wr={agg['win_rate']} ev={agg['ev_per_trade']} "
                      f"p_r1={agg['p_r1_circular']}", flush=True)
    adjusted = adjust_family_pvalues(family_p)
    bonferroni = dict(zip(family_p, bonferroni_adjust(
        [family_p[k] for k in family_p])))
    for key, p_adj in adjusted.items():
        agg = results[key]["aggregate"]
        results[key]["p_r1_holm"] = p_adj
        results[key]["p_bonferroni"] = bonferroni[key]
        results[key]["verdict"] = honest_verdict(
            agg["win_rate_ci95"]["low"], agg["breakeven_p"], MARGIN,
            p_adj, ALPHA, agg["n_eff"], MIN_N_EFF,
            brier=agg["brier"],
            fold_win_rates=[f["metrics"]["win_rate"]
                            for f in results[key]["folds"]])
    out = {
        "design": {"grid_minutes": GRID, "window": WINDOW,
                   "payout_primary": PAYOUT, "margin": MARGIN,
                   "min_n_eff": MIN_N_EFF, "alpha": ALPHA,
                   "family_size": len(family_p),
                   "round": 2,
                   "round_note": ("rodada 2 pós-auditoria substitui os "
                                  "números da rodada 1; ledger append-only "
                                  "preserva as linhas da rodada 1"),
                   "r1_min_shift": "ceil(expiry/grade) por combinação",
                   "data": "storage/binary_m1 (Coinbase M1 45d)"},
        "results": results,
    }
    out_path = ROOT / "evidencias" / "fase4_experimento_resultados.json"
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"\nFamília primária: {len(family_p)} testes; "
          f"resultados em {out_path}")
    for key in sorted(adjusted):
        v = results[key]["verdict"]
        print(f"{key}: p_holm={adjusted[key]:.4f} -> {v['verdict']}")


if __name__ == "__main__":
    main()
