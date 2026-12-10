#!/usr/bin/env python3
"""Adendo V2.1 — Especialista 4: reexecucao independente das simulacoes da V2 §4.

RECRIADO (nao e o script original da V2): os scripts originais
`sim_dependencia.py` / `sim_cobertura_piloto.py` citados na V2 §4 NAO
existem no repositorio (busca em docs/ e no repo em 09/12/2026 nao os
encontrou; a V2 §4.8 e o Apendice registram que os numeros de Monte
Carlo do §4 nao foram re-executados pelo montador). Este script recria,
a partir das formulas e do desenho do §4.4, a verificacao das
correlacoes analiticas, do n_efetivo e do poder — com seeds fixas.

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.1/scripts/sim_dependencia.py
Saidas: docs/v2.1/results/sim_dependencia_*.csv e stdout (log).
Seeds: 7 (mestra). numpy 2.5.5, Python 3.12.3.
"""
import math
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7


def rho_analytic(k, D):
    """Corr(Y_t, Y_{t+k}) = (2/pi) * arcsin((D-k)/D), k < D; 0 caso contrario."""
    if k >= D:
        return 0.0
    return (2.0 / math.pi) * math.asin((D - k) / D)


def sum_rho(D):
    return sum(rho_analytic(k, D) for k in range(1, D))


def inflation(D, n=None):
    """Fator de inflacao da variancia; com n finito usa (1-k/n)."""
    if n is None:
        return 1.0 + 2.0 * sum_rho(D)
    return 1.0 + 2.0 * sum((1.0 - k / n) * rho_analytic(k, D)
                           for k in range(1, D))


def wilson(p, n, z=1.959964):
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def binom_pmf(k, n, p):
    return math.exp(math.lgamma(n + 1) - math.lgamma(k + 1)
                    - math.lgamma(n - k + 1) + k * math.log(p)
                    + (n - k) * math.log(1 - p))


def power_exact(n, p0, p1, alpha=0.05):
    """Poder exato do teste binomial unilateral H0: p=p0 vs p1>p0."""
    s = 0.0
    c = None
    for k in range(n, -1, -1):
        s += binom_pmf(k, n, p0)
        if s <= alpha:
            c = k
        else:
            break
    pw = sum(binom_pmf(k, n, p1) for k in range(c, n + 1))
    return c, pw


def main():
    t0 = time.time()
    print(f"sim_dependencia.py — seed mestra {SEED} — numpy {np.__version__}")
    rows_corr = []
    # --- Parte A: tabela analitica por expiracao D ---
    print("\n== A. n_efetivo analitico por expiracao ==")
    for D in [5, 10, 15, 30, 60]:
        s = sum_rho(D)
        inf = 1 + 2 * s
        print(f"D={D:2d} sum_rho={s:.4f} infl={inf:.4f} n_eff=n/{inf:.2f} "
              f"n/D subestima n_eff em {(1 - inf / D) * 100:.1f}%")
        rows_corr.append({"D": D, "sum_rho": s, "inflacao": inf,
                          "n_eff_divisor": inf})
    # --- Parte B: Monte Carlo das correlacoes por lag (V2 §4.1.2) ---
    # 4000 caminhos x 3000 min, CALL a cada minuto, D=15.
    print("\n== B. Monte Carlo: correlacoes por lag (D=15) ==")
    rng = np.random.default_rng(SEED)
    n_paths, T, D = 4000, 3000, 15
    inc = rng.standard_normal((n_paths, T))
    price = np.cumsum(inc, axis=1)
    # S_t = P[t+D]-P[t]; Y_t = 1{S_t>0}; t=0..T-D-1
    S = price[:, D:] - price[:, :-D]
    Y = (S > 0).astype(float)
    for k in [1, 2, 5, 10, 14, 15, 30]:
        a = Y[:, :-k] if k < Y.shape[1] else None
        emp = float(np.corrcoef(Y[:, :-k].ravel(), Y[:, k:].ravel())[0, 1])
        ana = rho_analytic(k, D)
        print(f"lag {k:2d}: analitico={ana:.4f} empirico={emp:.4f} "
              f"dif={emp - ana:+.4f}")
        rows_corr.append({"lag": k, "rho_analitico": ana, "rho_empirico": emp})
    p_emp = float(Y.mean())
    print(f"p_cond empirico={p_emp:.4f} (esperado 0,5)")
    # variancia da media: empirica vs prevista (n=150 e n=1500, subseries)
    for n in [150, 1500]:
        # medias de janelas nao-sobrepostas de n apostas consecutivas
        m = Y[:, : (Y.shape[1] // n) * n].reshape(n_paths, -1, n).mean(axis=2)
        var_emp = float(m.var(ddof=1))
        var_ind = 0.25 / n
        print(f"n={n}: Var(media) empirica={var_emp:.6f} "
              f"inflacao empirica={var_emp / var_ind:.2f} "
              f"prevista (finita)={inflation(D, n):.2f}")
    # apostas nao-sobrepostas (1 a cada 15 min): correlacao lag 1
    Y15 = Y[:, ::15]
    emp15 = float(np.corrcoef(Y15[:, :-1].ravel(), Y15[:, 1:].ravel())[0, 1])
    print(f"nao-sobrepostas (1/15min): corr lag1={emp15:.4f} (esperado ~0)")
    # --- Parte C: poder exato (V2 §4.7.1) ---
    print("\n== C. Poder exato: detectar p=0,58 vs p*=0,5556 (alfa 5% unilateral) ==")
    p0, p1 = 1 / 1.8, 0.58
    for n in [2543, 2551, 2555]:
        c, pw = power_exact(n, p0, p1)
        print(f"n={n}: crit={c} poder={pw:.4f}")
    print(f"n_bruto base (x10,99) p/ n=2551: {2551 * inflation(15):.0f}; "
          f"conservador (x15): {2551 * 15}")
    # --- Parte D: larguras de Wilson (bruto vs efetivo) ---
    print("\n== D. Wilson 95% (p_hat=0,60 e f_flip=0,08) ==")
    for p, n, lab in [(0.60, 1000, "p=0,60 n=1000"),
                      (0.60, 91, "p=0,60 n_eff=91 (base)"),
                      (0.60, 67, "p=0,60 n_eff=67 (cons)"),
                      (0.08, 1000, "f=8% n=1000"),
                      (0.08, 91, "f=8% n_eff=91 (base)"),
                      (0.08, 67, "f=8% n_eff=67 (cons)")]:
        lo, hi = wilson(p, n)
        print(f"{lab}: [{lo * 100:.2f}%, {hi * 100:.2f}%] "
              f"largura={(hi - lo) * 100:.2f}pp exclui p*=55,56%? {lo > 1 / 1.8}")
    import csv
    rows_a = [r for r in rows_corr if "D" in r]
    rows_b = [r for r in rows_corr if "lag" in r]
    with open(OUT / "sim_dependencia_nefetivo.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_a[0].keys()))
        w.writeheader()
        w.writerows(rows_a)
    with open(OUT / "sim_dependencia_correlacoes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_b[0].keys()))
        w.writeheader()
        w.writerows(rows_b)
    print(f"\ntempo total: {time.time() - t0:.1f}s")
    print("CSV: results/sim_dependencia_correlacoes.csv")


if __name__ == "__main__":
    main()
