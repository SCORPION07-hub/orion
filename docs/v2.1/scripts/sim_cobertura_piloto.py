#!/usr/bin/env python3
"""Adendo V2.1 — Especialista 4: estudo de cobertura (V2 §4.4, versao executada).

RECRIADO (nao e o script original da V2): `sim_cobertura_piloto.py`
citado na V2 §4 nao existe no repositorio (busca em 09/12/2026). Este
script recria o desenho do §4.4 a partir da especificacao escrita:
cenarios S0/S2/S3/S4/S7, metodos Wilson ingenuo / Wilson sobre
subamostra nao-sobreposta / bootstrap por blocos (dia, 6h, semana),
IC 90% da EV, R replicas, n_resamples bootstrap.

VERSAO REDUZIDA DECLARADA (nao e o estudo completo do §4.4):
- T = 30 dias (43.200 min) por replica, como o piloto da V2 §4.3
  (o §4.4 pede 12 meses; 30 dias foi escolhido por custo e porque o
  piloto e a comparacao de metodos nao dependem de T para o mecanismo
  de sobreposicao; a cobertura com 12 meses e blocos mensais NAO foi
  medida aqui e continua pendente).
- R = 500 replicas por cenario/metodo (o §4.4 pede R >= 1.000; R=500
  da erro padrao da cobertura de 1,34 pp e do falso positivo de
  0,97 pp — suficiente para decidir o piloto, insuficiente para o
  veredito final do metodo).
- n_resamples = 2.000 (piloto da V2; o §4.4 pede >= 10.000 para o
  estudo completo).
- Cenários executados: S0, S2, S3, S4, S7 (5 de 9; faltam S1, S5, S6,
  S8 — payout variavel, selecao AR(1), GARCH+regime e empates por tick).
- Metodos: (a) Wilson ingenuo, (j) Wilson/subamostra nao-sobreposta,
  BB dia, BB 6h, BB semana. Nao executados: BB mes (so 1 bloco em
  30 dias — sem sentido), BB 15min/1h, circular, estacionario,
  subsampling, BCa.

Geradores (V2 §4.4.1): passeio aleatorio por minuto, sigma=1, aposta
CALL a cada minuto, expiracao 15 min, payout q=0,80 fixo.
S0: mu=0 (p=0,5; EV=-0,10). S2: mu tal que p=0,58 (EV=+0,044).
S3: mu tal que p=p*=0,5556 (EV=0). S4: drift Markov +/-d, duracao
media 4h, p marginal 0,5. S7: drift Markov +/-d, duracao media 5 dias.
d=0,10/min nos cenarios de regime.

Estatistica: EV por aposta r_i em {+0,8,-1}; IC 90% por percentil
5/95 do bootstrap por blocos de tempo de entrada; cobertura = fracao
de replicas com IC contendo EV_verdadeiro; falso positivo = fracao
com IC_inf(EV) > 0 sob EV_verdadeiro <= 0.

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.1/scripts/sim_cobertura_piloto.py
Saidas: docs/v2.1/results/sim_cobertura_piloto.csv (+ detalhe por replica).
Seeds: mestra 7; replica r usa seed 7 + 1000*cenario_idx + r.
"""
import csv
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
T_DAYS = 30
T = T_DAYS * 1440
D = 15
Q = 0.80
R = 500
N_RESAMPLES = 2000
Z90 = 1.6448536269514722


def mu_for_p(p):
    """Drift/min tal que P(S_15>0)=p, S_15~N(15*mu,15), sigma=1."""
    from math import sqrt
    # Phi^-1 via Acklam / math.erfcinv nao existe; usar statistics.NormalDist
    from statistics import NormalDist
    return NormalDist().inv_cdf(p) / sqrt(D)


def gen_price(scenario, rng):
    """Retorna incrementos por minuto (T,) e EV verdadeiro."""
    if scenario in ("S0",):
        inc = rng.standard_normal(T)
        return inc, -0.10
    if scenario in ("S2", "S3"):
        p = 0.58 if scenario == "S2" else 1 / 1.8
        mu = mu_for_p(p)
        inc = rng.standard_normal(T) + mu
        return inc, p * (1 + Q) - 1
    if scenario in ("S4", "S7"):
        # drift Markov +/-0.10, duracao media 4h (S4) ou 5 dias (S7)
        mean_dur = 4 * 60 if scenario == "S4" else 5 * 1440
        p_switch = 1.0 / mean_dur
        d = 0.10
        # gera duracoes geometricas
        states = []
        cur = 1 if rng.random() < 0.5 else -1
        t = 0
        while t < T:
            dur = int(rng.geometric(p_switch))
            dur = max(1, min(dur, T - t))
            states.append(np.full(dur, cur * d))
            cur = -cur
            t += dur
        drift = np.concatenate(states)[:T]
        inc = rng.standard_normal(T) + drift
        return inc, -0.10  # p marginal 0,5
    raise ValueError(scenario)


def outcomes(inc):
    """Desfechos CALL 15min a cada minuto: win=1 se P[t+15]>P[t]."""
    price = np.concatenate([[0.0], np.cumsum(inc)])
    s = price[D:T] - price[:T - D]
    return (s > 0).astype(float)  # n = T-D entradas t=0..T-D-1


def block_sums(values, block_id, n_blocks):
    """Soma e contagem por bloco (tempo de entrada)."""
    sums = np.bincount(block_id, weights=values, minlength=n_blocks)
    cnts = np.bincount(block_id, minlength=n_blocks).astype(float)
    return sums, cnts


def bb_ci(sums, cnts, rng, n_resamples=N_RESAMPLES):
    """Bootstrap por blocos (percentil 5/95) da media; retorna (lo,hi)."""
    B = len(sums)
    idx = rng.integers(0, B, size=(n_resamples, B))
    s = sums[idx].sum(axis=1)
    c = cnts[idx].sum(axis=1)
    means = s / np.maximum(c, 1)
    return float(np.percentile(means, 5)), float(np.percentile(means, 95))


def wilson_ci(k, n, z=Z90):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def run_scenario(scenario, s_idx):
    n_trades = T - D
    # blocos por tempo de entrada (minuto de entrada t=0..n-1)
    t = np.arange(n_trades)
    blocks = {
        "dia": (t // 1440, T_DAYS),
        "6h": (t // 360, T_DAYS * 4),
        "semana": (t // (7 * 1440), 5),
    }
    res = {m: {"cobre": 0, "fp": 0, "larg": [], "n": 0} for m in
           ["wilson_ingenuo", "wilson_subamostra", "bb_dia", "bb_6h", "bb_semana"]}
    detail = []
    for r in range(R):
        rng = np.random.default_rng(SEED + 1000 * s_idx + r)
        inc, ev_true = gen_price(scenario, rng)
        w = outcomes(inc)
        ret = np.where(w > 0, Q, -1.0)
        ev_hat = float(ret.mean())
        # (a) Wilson ingenuo sobre p_hat (IC 90% de p -> EV = p*1.8-1)
        lo_p, hi_p = wilson_ci(int(w.sum()), n_trades)
        lo, hi = lo_p * (1 + Q) - 1, hi_p * (1 + Q) - 1
        res["wilson_ingenuo"]["cobre"] += (lo <= ev_true <= hi)
        res["wilson_ingenuo"]["fp"] += (lo > 0)
        res["wilson_ingenuo"]["larg"].append(hi - lo)
        # (j) subamostra nao-sobreposta: 1 aposta a cada 15 min
        w15 = w[::15]
        lo_p, hi_p = wilson_ci(int(w15.sum()), len(w15))
        lo, hi = lo_p * (1 + Q) - 1, hi_p * (1 + Q) - 1
        res["wilson_subamostra"]["cobre"] += (lo <= ev_true <= hi)
        res["wilson_subamostra"]["fp"] += (lo > 0)
        res["wilson_subamostra"]["larg"].append(hi - lo)
        # bootstraps por blocos
        for key, mname in [("dia", "bb_dia"), ("6h", "bb_6h"), ("semana", "bb_semana")]:
            bid, nb = blocks[key]
            sums, cnts = block_sums(ret, bid, nb)
            lo, hi = bb_ci(sums, cnts, rng)
            res[mname]["cobre"] += (lo <= ev_true <= hi)
            res[mname]["fp"] += (lo > 0)
            res[mname]["larg"].append(hi - lo)
        for m in res:
            res[m]["n"] += 1
        detail.append({"cenario": scenario, "replica": r, "ev_hat": ev_hat,
                       "ev_true": ev_true})
    out = []
    for m, v in res.items():
        out.append({"cenario": scenario, "metodo": m, "R": R,
                    "cobertura": v["cobre"] / R,
                    "falso_positivo": v["fp"] / R,
                    "largura_media": float(np.mean(v["larg"])),
                    "ev_true": ev_true})
    return out, detail


def main():
    t0 = time.time()
    print(f"sim_cobertura_piloto.py — seed {SEED} — R={R} T={T_DAYS}d "
          f"resamples={N_RESAMPLES} — VERSAO REDUZIDA (§4.4: R=1000, 12m, 9 cen.)")
    scenarios = ["S0", "S2", "S3", "S4", "S7"]
    all_rows, all_detail = [], []
    for i, sc in enumerate(scenarios):
        rows, detail = run_scenario(sc, i)
        all_rows.extend(rows)
        all_detail.extend(detail)
        print(f"--- {sc} ({time.time() - t0:.0f}s) ---")
        for row in rows:
            print(f"  {row['metodo']:18s} cob={row['cobertura']:.3f} "
                  f"FP={row['falso_positivo']:.3f} larg={row['largura_media']:.4f}")
    with open(OUT / "sim_cobertura_piloto.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    with open(OUT / "sim_cobertura_piloto_detalhe.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_detail[0].keys()))
        w.writeheader()
        w.writerows(all_detail)
    print(f"tempo total: {time.time() - t0:.1f}s")
    print("CSVs: results/sim_cobertura_piloto.csv (+_detalhe)")


if __name__ == "__main__":
    main()
