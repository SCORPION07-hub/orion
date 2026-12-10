#!/usr/bin/env python3
"""Adendo V2.1 — Especialista 3: R1 binario — comparacao de nulos.

Compara tres metodos de geracao do nulo do R1 binario (V2 §2.2) em
cenarios nulos controlados, medindo taxa de falso positivo empirica
(alfa nominal 5%) e uniformidade dos p-valores.

Metodos:
  (a)  sorteio uniforme com reposicao dentro do bloco-dia (V2 §2.2.6),
       direcoes/payouts embaralhados dentro do bloco;
  (a') (a) com payout do instante sorteado (q do novo instante);
  (b)  deslocamento circular da sequencia completa de sinais (um unico
       offset aleatorio; preserva ordem, rajadas e espacamentos);
  (c)  permutacao de blocos-dia de sinais (preserva estrutura
       intra-dia; destroi alinhamento entre dias);
  (c') (c) com payout do instante sorteado.

Cenarios nulos (todos com estrategia sem habilidade — sinais
independentes dos retornos FUTUROS; EV_obs deve ser comparavel as
replicas se o nulo for justo):
  S-N1 nulo puro: passeio aleatorio drift 0; sinais em rajadas
       (Markov: P=0,6 apos sinal, 0,03 caso contrario); CALL sempre;
       payout fixo 0,80. EV_verdadeiro = -0,10.
  S-N2 nulo com clustering de volatilidade: sigma_t Markov 2 estados
       (calmo 0,5 / tempestade 2,0); sinais mais frequentes na
       tempestade (0,20 vs 0,02) + rajadas; drift 0; CALL sempre.
       Testa se o nulo (a) — que espalha os sinais — estreita a
       distribuicao nula e fabrica significancia.
  S-N3 nulo com covariancia payout x acerto: episodios de drift
       Markov (6h; +0,20 / -0,20 / 0); payout do instante q=1,00 em
       episodio de alta, 0,60 em queda, 0,80 plano; sinais CALL em
       rajadas, independentes do preco. Cov(p,q) != 0 por construcao:
       a estrategia CALL acerta mais quando o payout e maior.
       Testa payout embaralhado (multiconjunto) vs payout do instante.

Parametros: T = 10 dias M1 (14.400 min); expiracao 15 min;
N_rep = 200 replicas de R1 por dataset; R_ds = 100 datasets por
cenario. Estatistica: EV por aposta em stakes. p-valor:
(1 + #{EV_rep >= EV_obs})/(1 + N_rep), unilateral superior.

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.1/scripts/sim_r1_nulos.py
Saidas: docs/v2.1/results/sim_r1_nulos.csv (+ diagnosticos).
Seeds: mestra 7; dataset d usa seed 7 + 100*d + indice.
"""
import csv
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
T_DAYS = 10
D = 15
T = T_DAYS * 1440 + D  # N_ELIG = T-D = 10 dias exatos (permutacao de dias preserva elegibilidade)
N_ELIG = T - D
N_REP = 200
R_DS = 100


# ---------------- geradores ----------------

def gen_signals_bursty(rng, n=T, p_after=0.6, p_base=0.03):
    sig = np.zeros(n, dtype=bool)
    prev = False
    for t in range(n):
        p = p_after if prev else p_base
        prev = rng.random() < p
        sig[t] = prev
    return sig


def markov_states(rng, n, states, mean_durs):
    """Serie de estados Markov com duracoes geometricas; estados: lista de valores."""
    out = np.empty(n, dtype=float)
    t = 0
    cur = int(rng.integers(0, len(states)))
    while t < n:
        dur = int(rng.geometric(1.0 / mean_durs[cur]))
        dur = max(1, min(dur, n - t))
        out[t:t + dur] = states[cur]
        t += dur
        cur = int(rng.integers(0, len(states)))
    return out


def gen_dataset(scenario, rng):
    """Retorna (closes, entries_obs, q_obs) com entries < N_ELIG."""
    if scenario == "S-N1":
        inc = rng.standard_normal(T)
        sig = gen_signals_bursty(rng)
        q_of_t = np.full(T, 0.80)
    elif scenario == "S-N2":
        sig_state = markov_states(rng, T, [0.5, 2.0], [1440, 360])
        inc = rng.standard_normal(T) * sig_state
        # sinais: prob por minuto depende do estado de vol + rajada
        sig = np.zeros(T, dtype=bool)
        prev = False
        for t in range(T):
            p = 0.6 if prev else (0.20 if sig_state[t] > 1 else 0.02)
            prev = rng.random() < p
            sig[t] = prev
        q_of_t = np.full(T, 0.80)
    elif scenario == "S-N3":
        drift = markov_states(rng, T, [0.20, -0.20, 0.0], [360, 360, 360])
        inc = rng.standard_normal(T) + drift
        sig = gen_signals_bursty(rng)
        q_of_t = np.where(drift > 0, 1.00, np.where(drift < 0, 0.60, 0.80))
    else:
        raise ValueError(scenario)
    closes = np.concatenate([[100.0], 100.0 + np.cumsum(inc)])
    entries = np.where(sig[:N_ELIG])[0]
    q_obs = q_of_t[entries]
    return closes, entries, q_obs, q_of_t


def ev_of(closes, entries, q):
    """EV por aposta CALL: win se close[entry+D] > close[entry]."""
    w = (closes[entries + D] > closes[entries]).astype(float)
    return float(np.mean(q * w - (1 - w)))


# ---------------- metodos de nulo ----------------

def null_uniform(entries, q_obs, q_of_t, rng, payout_from_instant):
    """(a)/(a'): sorteio uniforme com reposicao dentro do dia."""
    n = len(entries)
    days = entries // 1440
    rep_entries = np.empty(n, dtype=int)
    for d in range(T_DAYS):
        mask = days == d
        k = int(mask.sum())
        if k == 0:
            continue
        lo = d * 1440
        hi = min((d + 1) * 1440, N_ELIG)
        rep_entries[mask] = rng.integers(lo, hi, size=k)
    # embaralha (direcao, payout) dentro do bloco: aqui so payout (CALL sempre)
    rep_q = np.empty(n)
    for d in range(T_DAYS):
        mask = days == d
        rep_q[mask] = rng.permutation(q_obs[mask])
    if payout_from_instant:
        rep_q = q_of_t[rep_entries]
    return rep_entries, rep_q


def null_circular(entries, q_obs, q_of_t, rng):
    """(b): um unico deslocamento circular aplicado a toda a sequencia."""
    k = int(rng.integers(1, N_ELIG))
    rep_entries = (entries + k) % N_ELIG
    rep_q = q_of_t[rep_entries]  # payout do novo instante
    return rep_entries, rep_q


def null_blockperm(entries, q_obs, q_of_t, rng, payout_from_instant):
    """(c)/(c'): permuta blocos-dia inteiros de sinais."""
    days = entries // 1440
    perm = rng.permutation(T_DAYS)
    shift = np.array([perm[d] - d for d in range(T_DAYS)]) * 1440
    rep_entries = entries + shift[days]
    rep_q = q_obs.copy()  # payout viaja com o sinal
    if payout_from_instant:
        rep_q = q_of_t[rep_entries]
    return rep_entries, rep_q


METHODS = [
    ("a_uniform_shuffle", lambda e, q, qt, r: null_uniform(e, q, qt, r, False)),
    ("a_uniform_instant", lambda e, q, qt, r: null_uniform(e, q, qt, r, True)),
    ("b_circular", null_circular),
    ("c_blockperm_shuffle", lambda e, q, qt, r: null_blockperm(e, q, qt, r, False)),
    ("c_blockperm_instant", lambda e, q, qt, r: null_blockperm(e, q, qt, r, True)),
]


def ks_uniform(pvals):
    """Estatistica KS contra Uniforme(0,1); limiar 5% ~ 1,36/sqrt(n)."""
    x = np.sort(np.asarray(pvals))
    n = len(x)
    ecdf = np.arange(1, n + 1) / n
    d = float(np.max(np.maximum(np.abs(ecdf - x),
                                np.abs((np.arange(n)) / n - x))))
    return d, 1.36 / math.sqrt(n)


def run_scenario(scenario, s_idx):
    pvals = {name: [] for name, _ in METHODS}
    ev_obs_list = []
    diag = []
    for ds in range(R_DS):
        rng = np.random.default_rng(SEED + 100 * s_idx + ds)
        closes, entries, q_obs, q_of_t = gen_dataset(scenario, rng)
        if len(entries) < 50:
            continue
        ev_obs = ev_of(closes, entries, q_obs)
        ev_obs_list.append(ev_obs)
        for name, fn in METHODS:
            ev_rep = np.empty(N_REP)
            for rep in range(N_REP):
                re_, rq = fn(entries, q_obs, q_of_t, rng)
                ev_rep[rep] = ev_of(closes, re_, rq)
            p = (1 + int(np.sum(ev_rep >= ev_obs))) / (1 + N_REP)
            pvals[name].append(p)
            if ds == 0:
                diag.append({"cenario": scenario, "metodo": name,
                             "ev_obs": ev_obs,
                             "ev_rep_media": float(ev_rep.mean()),
                             "ev_rep_sd": float(ev_rep.std(ddof=1)),
                             "n_sinais": len(entries)})
    rows = []
    for name, _ in METHODS:
        pv = np.array(pvals[name])
        fp = float(np.mean(pv < 0.05))
        dks, crit = ks_uniform(pv)
        rows.append({"cenario": scenario, "metodo": name, "R_ds": len(pv),
                     "N_rep": N_REP, "falso_positivo": fp,
                     "p_medio": float(pv.mean()), "KS_D": dks,
                     "KS_crit_5pct": crit,
                     "KS_rejeita_uniforme": bool(dks > crit),
                     "ev_obs_media": float(np.mean(ev_obs_list))})
        print(f"  {name:22s} FP={fp:.3f} p_medio={pv.mean():.3f} "
              f"KS_D={dks:.3f} (crit {crit:.3f}) ev_obs={np.mean(ev_obs_list):.4f}")
    return rows, diag


def diagnostics_burstiness():
    """Preservacao estrutural: 1 dataset S-N2, 20 replicas por metodo."""
    rng = np.random.default_rng(SEED + 999)
    closes, entries, q_obs, q_of_t = gen_dataset("S-N2", rng)
    grid = np.zeros(N_ELIG, dtype=float)
    grid[entries] = 1.0

    def feats(ent):
        g = np.zeros(N_ELIG, dtype=float)
        g[ent] = 1.0
        ac1 = float(np.corrcoef(g[:-1], g[1:])[0, 1])
        # max simultaneos abertos (janela 15 min)
        c = np.convolve(g, np.ones(D), mode="full")[:N_ELIG]
        per_day = [int(((ent // 1440) == d).sum()) for d in range(T_DAYS)]
        return ac1, float(c.max()), per_day
    ac_obs, mx_obs, pd_obs = feats(entries)
    print(f"\nDiagnostico estrutural (S-N2, 1 dataset, n={len(entries)}): "
          f"obs ac1={ac_obs:.3f} max_simult={mx_obs:.0f} sinais/dia={pd_obs}")
    for name, fn in METHODS:
        acs, mxs = [], []
        for _ in range(20):
            re_, _ = fn(entries, q_obs, q_of_t, rng)
            a, m, _ = feats(re_)
            acs.append(a)
            mxs.append(m)
        print(f"  {name:22s} ac1_replica={np.mean(acs):.3f} "
              f"max_simult={np.mean(mxs):.1f} (obs {ac_obs:.3f}/{mx_obs:.0f})")


def main():
    t0 = time.time()
    print(f"sim_r1_nulos.py — seed {SEED} — R_ds={R_DS} N_rep={N_REP} "
          f"T={T_DAYS}d D={D}min")
    all_rows, all_diag = [], []
    for i, sc in enumerate(["S-N1", "S-N2", "S-N3"]):
        print(f"--- {sc} ({time.time() - t0:.0f}s) ---")
        rows, diag = run_scenario(sc, i)
        all_rows.extend(rows)
        all_diag.extend(diag)
    diagnostics_burstiness()
    with open(OUT / "sim_r1_nulos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    with open(OUT / "sim_r1_nulos_detalhe.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_diag[0].keys()))
        w.writeheader()
        w.writerows(all_diag)
    print(f"tempo total: {time.time() - t0:.1f}s")
    print("CSVs: results/sim_r1_nulos.csv (+_detalhe)")


if __name__ == "__main__":
    main()
