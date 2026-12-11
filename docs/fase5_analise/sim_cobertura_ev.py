#!/usr/bin/env python3
"""Simulacoes de cobertura e poder para a analise do EV operacional (Fase 5).

Perguntas:
1) Cobertura do limite superior unilateral de 95% para a fracao adversa de
   viradas p_adv sob agrupamento por sessao (beta-binomial, ICC variado),
   para: Clopper-Pearson com n_eff plug-in (regra do pre-registro §4.7),
   bootstrap por sessoes (percentil e BCa) e posterior hierarquica
   beta-binomial (grade sobre p e rho, priors uniformes).
2) Poder / falso positivo do criterio C-OP3 (limite inferior do IC do
   EV_op > 0) no teto de coleta, em tres abordagens:
   (a) EV direto so das operacoes demo;
   (b) EV de referencia (Etapa B, n_eff=2551) menos custo de divergencia
       estimado na Etapa C com posterior hierarquica (propagacao completa);
   (c) desenho atual: veto C_div_op <= 3pp (U_final) E EV_op (bootstrap
       ingenuo, como no §9.1 atual).
   Tambem reporta a variante (b) com limite inferior bilateral IC95
   (percentil 2,5%) vs unilateral 95% (percentil 5%).

Modelo de dados da Etapa C: S sessoes, operacoes por sessao ~ Poisson(0.6)
(frequencia esperada da Fase 4); probabilidade adversa por sessao
p_j ~ Beta com media p e ICC rho (beta-binomial). Viradas favoraveis:
taxa fixa de 0,5 pp quando aplicavel (EV), independentes por operacao
(aproximacao declarada; o custo liquido c = p_adv - p_fav).

Uso: python3 sim_cobertura_ev.py [--reps-cob 1000] [--reps-ev 4000]
Saidas: cobertura.csv, poder_ev.csv neste diretorio.
"""
import argparse
import csv
import math
import os
from collections import Counter

import numpy as np
from scipy import stats

SEED = 20261211
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- grade para posterior beta-binomial ----------
P_GRID = np.linspace(0.0002, 0.30, 300)
RHO_GRID = np.array([0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6])
# loglik pre-computado por (m,k): matriz (len(P_GRID), len(RHO_GRID))
_LL = {}


def _loglik_mk(m, k):
    if (m, k) in _LL:
        return _LL[(m, k)]
    p = P_GRID[:, None]
    rho = RHO_GRID[None, :]
    # beta-binomial: a = p*(1/rho - 1), b = (1-p)*(1/rho - 1); rho=0 -> binomial
    with np.errstate(divide="ignore", invalid="ignore"):
        conc = np.where(rho > 0, 1.0 / np.maximum(rho, 1e-9) - 1.0, np.inf)
    a = p * conc
    b = (1 - p) * conc
    ll = np.empty_like(a)
    binom_ll = stats.binom.logpmf(k, m, P_GRID)
    ll[:, 0] = binom_ll
    if m == 0:
        ll[:] = 0.0
    else:
        ll[:, 1:] = stats.betabinom.logpmf(k, m, a[:, 1:], b[:, 1:])
    _LL[(m, k)] = ll
    return ll


def posterior_p_adv(ms, ks, rng, n_draws=4000, jeffreys=False):
    """Amostras da posterior de p_adv (priors uniformes em p e rho)."""
    counts = Counter(zip(ms.tolist(), ks.tolist()))
    ll = None
    for (m, k), c in counts.items():
        if m == 0:
            continue
        term = c * _loglik_mk(int(m), int(k))
        ll = term if ll is None else ll + term
    if ll is None:
        return rng.uniform(0, 0.3, n_draws)
    if jeffreys:
        ll = ll + (-0.5*np.log(P_GRID) - 0.5*np.log(1-P_GRID))[:, None]
    ll = ll - ll.max()
    w = np.exp(ll)
    w /= w.sum()
    idx = rng.choice(w.size, size=n_draws, p=w.ravel())
    p_idx = idx // len(RHO_GRID)
    # jitter dentro da celula da grade
    step = P_GRID[1] - P_GRID[0]
    return np.clip(P_GRID[p_idx] + rng.uniform(-step / 2, step / 2, n_draws), 0, 1)


def icc_anova(ms, ks):
    """ICC metodo dos momentos (ANOVA 1 fator) para dados binarios agrupados."""
    sel = ms > 0
    ms, ks = ms[sel].astype(float), ks[sel].astype(float)
    J = len(ms)
    n = ms.sum()
    if J < 2 or n == 0:
        return 0.0
    p_j = ks / ms
    p = ks.sum() / n
    msb = (ms * (p_j - p) ** 2).sum() / (J - 1)
    msw = (ks * (1 - p_j)).sum() / max(n - J, 1)
    m0 = (n - (ms ** 2).sum() / n) / (J - 1)
    if msb + (m0 - 1) * msw <= 0:
        return 0.0
    return float((msb - msw) / (msb + (m0 - 1) * msw))


def cp_upper_neff(ms, ks):
    """Regra §4.7: piso Clopper-Pearson generalizado sobre n_eff plug-in."""
    n = int(ms.sum())
    k = int(ks.sum())
    if n == 0:
        return 1.0
    m_star = (ms.astype(float) ** 2).sum() / n
    if k < 5:  # k_adv + k_fav < 5 -> rho = 0,30 (aqui so adversas observadas)
        rho = 0.30
    else:
        rho = min(0.50, max(icc_anova(ms, ks), 0.10))
    deff = 1 + (m_star - 1) * rho
    n_eff = n / deff
    k_eff = k / deff
    return float(stats.beta.ppf(0.95, k_eff + 1, n_eff - k_eff))


def boot_upper(ms, ks, rng, B=400, bca=False):
    """Limite superior unilateral 95% da fracao adversa, bootstrap por sessoes."""
    S = len(ms)
    idx = rng.integers(0, S, size=(B, S))
    n_b = ms[idx].sum(axis=1)
    k_b = ks[idx].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        frac = np.where(n_b > 0, k_b / np.maximum(n_b, 1), 0.0)
    if not bca:
        return float(np.percentile(frac, 95))
    # BCa com jackknife por sessao
    n, k = ms.sum(), ks.sum()
    if n == 0 or k == 0:
        return float(np.percentile(frac, 95))
    theta = k / n
    prop_below = np.mean(frac < theta)
    if prop_below in (0.0, 1.0):
        return float(np.percentile(frac, 95))
    z0 = stats.norm.ppf(prop_below)
    jk = (k - ks) / np.maximum(n - ms, 1)
    jk = jk[n - ms > 0]
    d = jk.mean() - jk
    denom = 6 * (np.sum(d ** 2) ** 1.5)
    acc = np.sum(d ** 3) / denom if denom > 0 else 0.0
    z = stats.norm.ppf(0.95)
    alpha_adj = stats.norm.cdf(z0 + (z0 + z) / (1 - acc * (z0 + z)))
    return float(np.percentile(frac, 100 * alpha_adj))


def gen_sessions(rng, S, p, rho, lam=0.6):
    ms = rng.poisson(lam, S)
    if rho == 0 or p == 0:
        pj = np.full(S, p)
    else:
        conc = 1.0 / rho - 1.0
        pj = rng.beta(p * conc, (1 - p) * conc, S)
    ks = rng.binomial(ms, pj)
    return ms, ks


def sim_cobertura(reps):
    rng = np.random.default_rng(SEED)
    rows = []
    for S in (50, 78, 165):  # n bruto esperado ~30 / 47 / 99
        for rho in (0.0, 0.1, 0.3, 0.5):
            for p in (0.005, 0.01, 0.02, 0.03):
                cov = {"cp_neff": 0, "boot_pct": 0, "boot_bca": 0, "post_hier": 0}
                wid = {k: [] for k in cov}
                zero = 0
                zero_bound = {k: [] for k in cov}
                ns = []
                for _ in range(reps):
                    ms, ks = gen_sessions(rng, S, p, rho)
                    ns.append(ms.sum())
                    bounds = {
                        "cp_neff": cp_upper_neff(ms, ks),
                        "boot_pct": boot_upper(ms, ks, rng),
                        "boot_bca": boot_upper(ms, ks, rng, bca=True),
                        "post_hier": float(np.percentile(
                            posterior_p_adv(ms, ks, rng, 2000), 95)),
                    }
                    for meth, u in bounds.items():
                        cov[meth] += u >= p
                        wid[meth].append(u)
                        if ks.sum() == 0:
                            zero_bound[meth].append(u)
                    zero += ks.sum() == 0
                for meth in cov:
                    rows.append({
                        "sessoes": S, "n_medio": round(float(np.mean(ns)), 1),
                        "icc": rho, "p_adv": p, "metodo": meth,
                        "cobertura": round(cov[meth] / reps, 4),
                        "limite_medio": round(float(np.mean(wid[meth])), 4),
                        "frac_zero_eventos": round(zero / reps, 3),
                        "limite_medio_zero": round(float(np.mean(zero_bound[meth])), 4)
                        if zero_bound[meth] else "",
                    })
                print(f"S={S} rho={rho} p={p}: " +
                      " ".join(f"{m}={cov[m]/reps:.3f}" for m in cov), flush=True)
    with open(os.path.join(OUT, "cobertura.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def sim_poder_ev(reps):
    """C-OP3 no teto: S=78 sessoes, ~47 operacoes; Etapa B n_eff=2551."""
    rng = np.random.default_rng(SEED + 1)
    q = 0.80
    p_fav = 0.005
    rows = []
    for ev_op in (0.0, 0.02, 0.044):
        p_broker = (1 + ev_op) / (1 + q)  # prob. de ganho na corretora
        for c in (0.0, 0.01, 0.02, 0.03):  # custo liquido de divergencia
            p_ref = p_broker + c
            p_adv = c + p_fav
            for rho in (0.1, 0.3):
                res = Counter()
                se_b = math.sqrt(p_ref * (1 - p_ref) / 2551)
                for _ in range(reps):
                    # Etapa B: estimativa da prob. de referencia
                    p_hat = rng.normal(p_ref, se_b)
                    # Etapa C: operacoes agrupadas, viradas adversas/favoraveis
                    ms, k_adv = gen_sessions(rng, 78, p_adv, rho)
                    n = int(ms.sum())
                    k_fav = rng.binomial(n, p_fav) if n else 0
                    # (a) direto demo: payoffs das operacoes executadas
                    if n > 0:
                        wins = rng.binomial(n, p_broker)
                        ev_demo = (wins * q - (n - wins)) / n
                        sd_demo = math.sqrt(max(ev_demo + 1, 0.01) *
                                            max(q - ev_demo, 0.01) / n)
                        lo_a = ev_demo - 1.645 * sd_demo
                        hi_a = ev_demo + 1.645 * sd_demo
                    else:
                        lo_a, hi_a = -1.0, 1.0
                    # (b) combinado hierarquico: posterior de p_adv e p_fav
                    draws_adv = posterior_p_adv(ms, k_adv, rng, 3000)
                    draws_fav = rng.beta(k_fav + 1, n - k_fav + 1, 3000) \
                        if n else np.zeros(3000)
                    c_draws = draws_adv - draws_fav
                    p_ref_draws = rng.normal(p_hat, se_b, 3000)
                    ev_draws = (p_ref_draws - c_draws) * (1 + q) - 1
                    lo_b_uni = np.percentile(ev_draws, 5)
                    lo_b_bi = np.percentile(ev_draws, 2.5)
                    hi_b = np.percentile(ev_draws, 95)
                    # (b2) como (b), mas 70% do custo vem da divergencia
                    # exibida estimada nas ~900 obs. pareadas (n_eff=300
                    # declarado) e 30% do residuo efetivo x das operacoes.
                    n_d = 300
                    k_d = rng.binomial(n_d, 0.7 * c + 0.003)
                    c_disp_draws = rng.beta(k_d + 1, n_d - k_d + 1, 3000) - 0.003
                    draws_adv_x = posterior_p_adv(ms, k_adv, rng, 3000)
                    # reescala: posterior de p_adv total -> residuo de 30%
                    c_x_draws = 0.3 * (draws_adv_x - draws_fav)
                    ev_draws2 = (p_ref_draws - c_disp_draws - c_x_draws) \
                        * (1 + q) - 1
                    lo_b2_uni = np.percentile(ev_draws2, 5)
                    hi_b2 = np.percentile(ev_draws2, 95)
                    # (c) desenho atual: veto U_final<=3pp E EV bootstrap ingenuo
                    u_final = max(cp_upper_neff(ms, k_adv),
                                  boot_upper(ms, k_adv, rng, B=300))
                    c_hat = (k_adv.sum() - k_fav) / n if n else 0.0
                    ev_naive = (p_hat - c_hat) * (1 + q) - 1
                    lo_naive = ev_naive - 1.645 * (1 + q) * se_b
                    veto_ok = u_final <= 0.03
                    res["a_pos"] += lo_a > 0
                    res["a_neg"] += hi_a < 0
                    res["b_pos_uni"] += lo_b_uni > 0
                    res["b_pos_bi"] += lo_b_bi > 0
                    res["b_neg"] += hi_b < 0
                    draws_adv_j = posterior_p_adv(ms, k_adv, rng, 3000, jeffreys=True)
                    draws_fav_j = rng.beta(k_fav + 0.5, n - k_fav + 0.5, 3000) if n else np.zeros(3000)
                    ev_j = (p_ref_draws - (draws_adv_j - draws_fav_j)) * (1 + q) - 1
                    res["bj_pos_uni"] += np.percentile(ev_j, 5) > 0
                    c_disp_j = rng.beta(k_d + 0.5, n_d - k_d + 0.5, 3000) - 0.003
                    ev2_j = (p_ref_draws - c_disp_j - 0.3*(draws_adv_j - draws_fav_j)) * (1 + q) - 1
                    res["b2j_pos_uni"] += np.percentile(ev2_j, 5) > 0
                    res["b2j_neg"] += np.percentile(ev2_j, 95) < 0
                    res["b2_pos_uni"] += lo_b2_uni > 0
                    res["b2_neg"] += hi_b2 < 0
                    res["c_pos"] += bool(veto_ok and lo_naive > 0)
                    res["veto_ok"] += bool(veto_ok)
                row = {"ev_op_true": ev_op, "c_pp": c * 100, "icc": rho,
                       **{k: round(v / reps, 4) for k, v in sorted(res.items())}}
                rows.append(row)
                print(row, flush=True)
    with open(os.path.join(OUT, "poder_ev.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps-cob", type=int, default=1000)
    ap.add_argument("--reps-ev", type=int, default=4000)
    args = ap.parse_args()
    print(f"seed={SEED} reps_cob={args.reps_cob} reps_ev={args.reps_ev}")
    if args.reps_cob > 0:
        sim_cobertura(args.reps_cob)
    sim_poder_ev(args.reps_ev)
    print("OK: cobertura.csv, poder_ev.csv")
