#!/usr/bin/env python3
"""Adendo V2.2 — Especialista 2: recalculo do poder do teste de EV por operacao.

Responde ao pedido do Atlas (repassado por Kaua em 09/12/2026): recalcular o
poder estatistico considerando payout VARIAVEL, empates/reembolsos, taxas de
acerto e vantagens economicas diferentes, dependencia temporal e frequencias
distintas. O piso da V2.1 (2.551 efetivas, payout FIXO 80%, p_cond=58%) e o
ponto de referencia — aqui ele e reavaliado, nao assumido.

TESTE: teste de EV por operacao (media de r_i). H0: E[r] <= 0 vs H1: E[r] > 0,
unilateral, alfa=5%. NUNCA substituido por teste binomial com payout medio:
o binomial aparece apenas como comparacao didatica do erro (secao F).
Com payout fixo e sem empates, o teste de EV E algebricamente o teste
binomial sobre vitorias (r_barra e funcao linear da contagem de vitorias) —
por isso o 2.551 exato da V2.1 (binomial) e a ancora exata do teste de EV
nesse caso especial; a aproximacao normal da 2.543 (diferenca de 8 = erro
de aproximacao, nao de metodo).

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_poder_ev.py
Saidas: docs/v2.2/results/sim_poder_ev_*.csv e stdout (log).
Seeds: 7 (mestra, mesma da V2.1). Python 3.12.3, numpy 2.5.5.
Nenhum dado real, nenhum acesso ao holdout, nenhuma alteracao no sistema.
"""
import csv
import math
import statistics
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
NORM = statistics.NormalDist()
Z_ALPHA = NORM.inv_cdf(0.95)   # 1.6448536269514722
Z_B80 = NORM.inv_cdf(0.80)     # 0.8416212335729143
Z_B90 = NORM.inv_cdf(0.90)     # 1.2815515655446004
D_EXP = 15                     # expiracao em minutos (hipotese V2/V2.1)

# ---------------------------------------------------------------------------
# Quantil t de Student (sem scipy): beta incompleta por fracao continua
# (Numerical Recipes betacf) + bissecao sobre a CDF. Verificado no log
# contra valores conhecidos: t0.95(df=10)=1.8125, df=30 -> 1.6973,
# df=100 -> 1.6602, df=1000 -> 1.6464.
# ---------------------------------------------------------------------------

def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (a + b + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betainc_reg(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_cdf(x, df):
    xb = df / (df + x * x)
    ib = _betainc_reg(df / 2.0, 0.5, xb)
    return 1.0 - 0.5 * ib if x >= 0 else 0.5 * ib


def t_ppf(p, df):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def wilson(p, n, z=1.959964):
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


# ---------------------------------------------------------------------------
# A. Divisores de n_efetivo por espacamento (modelo base V2.1 §2.1)
#    rho(k) = (2/pi)*arcsin((D-k)/D), k < D. Para espacamento s (min),
#    o fator de inflacao e 1 + 2*sum_{j>=1} rho(j*s).
#    Divisores 10,99 (1 min) e 15 (conservador) sao da V2.1 (executados);
#    os demais sao DERIVADOS da mesma formula analitica — o rascunho do
#    Especialista 1 (sec1_amostra.md) AINDA NAO EXISTE nesta data; quando
#    existir, esta tabela deve ser confrontada com os divisores dele.
# ---------------------------------------------------------------------------

def rho_analytic(k, D=D_EXP):
    if k >= D:
        return 0.0
    return (2.0 / math.pi) * math.asin((D - k) / D)


def divisor_espacamento(s, D=D_EXP):
    tot = 0.0
    j = 1
    while j * s < D:
        tot += rho_analytic(j * s, D)
        j += 1
    return 1.0 + 2.0 * tot


# ---------------------------------------------------------------------------
# B. Cenários de payout. Cada cenário é uma lista de (q, peso) + kappa:
#    p_cond(q) = p_barra - kappa*(q - 0.80). kappa=0: payout independente
#    do desfecho. kappa>0: selecao adversa (payout alto <-> acerto baixo),
#    Cov(p,q) != 0. kappa<0: selecao favoravel.
# ---------------------------------------------------------------------------
SCENARIOS = {
    "QFIX":  {"label": "fixo q=0,80", "qs": [(0.80, 1.0)], "kappa": 0.0},
    "QUNI":  {"label": "q~U[0,70;0,90] indep.", "qs": None, "kappa": 0.0},  # contínuo
    "QDIS":  {"label": "q em {0,70;0,80;0,90} (25/50/25) indep.",
              "qs": [(0.70, 0.25), (0.80, 0.50), (0.90, 0.25)], "kappa": 0.0},
    "QADV":  {"label": "q em {0,70;0,90} (50/50), Cov adversa kappa=+0,6",
              "qs": [(0.70, 0.5), (0.90, 0.5)], "kappa": 0.6},
    "QFAV":  {"label": "q em {0,70;0,90} (50/50), Cov favoravel kappa=-0,6",
              "qs": [(0.70, 0.5), (0.90, 0.5)], "kappa": -0.6},
}


def _moments_q(sc):
    """E[q], E[q^2] do cenario (QUNI: uniforme continuo)."""
    if sc == "QUNI":
        a, b = 0.70, 0.90
        eq = (a + b) / 2
        eq2 = (a * a + a * b + b * b) / 3
        return eq, eq2
    qs = SCENARIOS[sc]["qs"]
    eq = sum(q * w for q, w in qs)
    eq2 = sum(q * q * w for q, w in qs)
    return eq, eq2


def ev_var(p_barra, e, sc):
    """Media e variancia de r_i dado p_cond medio p_barra, fracao de
    empates e, e cenario de payout. Retorna (mu, var, var0) com var0 a
    variancia sob H0 (mesma mistura de q, p0(q)=1/(1+q) por nivel)."""
    kappa = SCENARIOS[sc]["kappa"]
    if sc == "QUNI":
        # p independente de q: integracao analitica sobre q uniforme.
        eq, eq2 = _moments_q(sc)
        mu = (1 - e) * (p_barra * (1 + eq) - 1)
        er2 = (1 - e) * (p_barra * eq2 + (1 - p_barra))
        var = er2 - mu * mu
        p0 = 1.0 / (1 + eq)
        er2_0 = (1 - e) * (p0 * eq2 + (1 - p0))
        return mu, var, er2_0  # mu0 = 0
    qs = SCENARIOS[sc]["qs"]
    mu = er2 = er2_0 = 0.0
    for q, w in qs:
        p = p_barra - kappa * (q - 0.80)
        p0 = 1.0 / (1 + q)
        mu += w * (p * (1 + q) - 1)
        er2 += w * (p * q * q + (1 - p))
        er2_0 += w * (p0 * q * q + (1 - p0))
    mu *= (1 - e)
    er2 *= (1 - e)
    er2_0 *= (1 - e)
    return mu, er2 - mu * mu, er2_0


def p_barra_para_ev(ev_alvo, e, sc):
    """Resolve p_cond medio que produz EV=ev_alvo (linear em p_barra)."""
    mu0, _, _ = ev_var(0.0, e, sc)
    mu1, _, _ = ev_var(1.0, e, sc)
    return (ev_alvo - mu0) / (mu1 - mu0)


def power_analytic(n_eff, mu, sig0, sig1, alpha=0.05):
    """Poder do teste de EV (aprox. normal com critico t, df=n_eff-1)."""
    if mu <= 0:
        return alpha
    df = max(n_eff - 1, 1)
    tcrit = t_ppf(1 - alpha, df)
    z = (tcrit * sig0 - mu * math.sqrt(n_eff)) / sig1
    return 1.0 - NORM.cdf(z)


def n_eff_para_poder(mu, sig0, sig1, poder, alpha=0.05):
    """n_efetivo minimo para o poder alvo (bissecao; critico t)."""
    if mu <= 0:
        return float("inf")
    lo, hi = 1.0, 1e9
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if power_analytic(mid, mu, sig0, sig1, alpha) < poder:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def binom_pmf(k, n, p):
    return math.exp(math.lgamma(n + 1) - math.lgamma(k + 1)
                    - math.lgamma(n - k + 1) + k * math.log(p)
                    + (n - k) * math.log(1 - p))


def power_binom_exato(n, p0, p1, alpha=0.05):
    """Poder exato do teste binomial unilateral (ancora V2.1 §2.4B)."""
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


# ---------------------------------------------------------------------------
# C. Monte Carlo: caminho de preco (passeio aleatorio, drift zero) + shift
#    por trade a(q) = sqrt(D)*Phi^-1(p_cond(q)) — cada trade tem sua
#    probabilidade de vitoria dada pelo seu payout, preservando a estrutura
#    de sobreposicao do preco compartilhado. Empates: fracao e sorteada
#    independentemente do desfecho. Estatistica: t = r_barra/(s/sqrt(n_eff)),
#    n_eff = n_bruto/divisor, rejeita se t > t_{0.95, n_eff-1}.
# ---------------------------------------------------------------------------

def mc_celula(rng, sc, e, p_barra, n_eff_alvo, divisor, espacamento,
              n_paths=400, chunk=100):
    n_bruto = int(math.ceil(n_eff_alvo * divisor))
    n_eff = n_bruto / divisor
    kappa = SCENARIOS[sc]["kappa"]
    tcrit = t_ppf(0.95, max(n_eff - 1, 1))
    rej = 0
    tot = 0
    # tempos de entrada: 0, espacamento, 2*espacamento, ... (n_bruto trades)
    idx = np.arange(n_bruto) * espacamento
    T = int(idx[-1] + D_EXP + 1)
    # q por trade e shift a(q)
    if sc == "QUNI":
        q = rng.uniform(0.70, 0.90, size=n_bruto)
        p_q = np.full(n_bruto, p_barra)
    else:
        qs = SCENARIOS[sc]["qs"]
        vals = np.array([q for q, _ in qs])
        probs = np.array([w for _, w in qs])
        q = rng.choice(vals, size=n_bruto, p=probs)
        p_q = p_barra - kappa * (q - 0.80)
    a = math.sqrt(D_EXP) * np.array([NORM.inv_cdf(min(max(p, 1e-9), 1 - 1e-9))
                                     for p in p_q])
    for start in range(0, n_paths, chunk):
        m = min(chunk, n_paths - start)
        inc = rng.standard_normal((m, T))
        price = np.cumsum(inc, axis=1)
        # S_t = P[t+D]-P[t] nos instantes de entrada
        S = price[:, idx + D_EXP] - price[:, idx]
        win = (S + a[None, :] > 0).astype(float)
        if e > 0:
            tie = (rng.random((m, n_bruto)) < e)
            r = np.where(tie, 0.0, np.where(win > 0, q[None, :], -1.0))
        else:
            r = np.where(win > 0, q[None, :], -1.0)
        rbar = r.mean(axis=1)
        s = r.std(axis=1, ddof=1)
        tstat = rbar / (s / math.sqrt(n_eff))
        rej += int((tstat > tcrit).sum())
        tot += m
    return n_bruto, n_eff, rej / tot


def main():
    t0 = time.time()
    print(f"sim_poder_ev.py — seed mestra {SEED} — numpy {np.__version__}")
    print(f"Python {sys.version.split()[0]} — alfa unilateral 0,05 — D={D_EXP} min")

    # --- verificacao do quantil t ---
    print("\n== 0. Verificacao do quantil t implementado ==")
    for df, ref in [(10, 1.8125), (30, 1.6973), (100, 1.6602), (1000, 1.6464)]:
        print(f"t0.95 df={df}: calculado={t_ppf(0.95, df):.4f} ref={ref}")

    # --- A. divisores por espacamento ---
    print("\n== A. Divisores de n_efetivo por espacamento (D=15 min) ==")
    rows_div = []
    for s, rotulo in [(1, "1 decisao/min (V2.1, executado)"),
                      (2, "1 decisao/2 min (derivado)"),
                      (5, "1 decisao/5 min (derivado)"),
                      (15, "1 decisao/15 min nao-sobrepostas (executado V2.1)")]:
        d = divisor_espacamento(s)
        print(f"espacamento {s:2d} min: divisor={d:.2f}  [{rotulo}]")
        rows_div.append({"espacamento_min": s, "divisor": round(d, 4),
                         "rotulo": rotulo})
    print("divisor conservador V2.1: 15,00 (usado como sensibilidade)")
    rows_div.append({"espacamento_min": "", "divisor": 15.0,
                     "rotulo": "conservador V2.1 (n/15)"})

    # --- B1. ancora: binomial exato vs EV normal (QFIX, e=0, p=0,58) ---
    print("\n== B1. Ancora: QFIX e=0 p_cond=0,58 (EV=4,4%) ==")
    mu, var, var0 = ev_var(0.58, 0.0, "QFIX")
    print(f"EV={mu*100:.2f}%  sigma0={math.sqrt(var0):.4f} "
          f"sigma1={math.sqrt(var):.4f}")
    for n in [2543, 2551, 2555]:
        c, pw = power_binom_exato(n, 1 / 1.8, 0.58)
        print(f"binomial exato n={n}: crit={c} poder={pw:.4f}")
    n_ev80 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.80)
    n_ev90 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.90)
    print(f"teste de EV (aprox. normal c/ critico t): n80={n_ev80:.0f} "
          f"n90={n_ev90:.0f}")

    # --- B2. grade por vantagem economica (EV alvo) ---
    print("\n== B2. Grade por vantagem economica: n_efetivo p/ poder 80/90 ==")
    rows_ev = []
    for sc in ["QFIX", "QUNI", "QDIS", "QADV", "QFAV"]:
        for e in [0.0, 0.02, 0.05]:
            for ev in [0.005, 0.01, 0.02, 0.04]:
                p = p_barra_para_ev(ev, e, sc)
                mu, var, var0 = ev_var(p, e, sc)
                n80 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.80)
                n90 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.90)
                rows_ev.append({"cenario": sc, "e": e, "EV_alvo": ev,
                                "p_cond_necessario": round(p, 5),
                                "sigma0": round(math.sqrt(var0), 4),
                                "sigma1": round(math.sqrt(var), 4),
                                "n_eff_poder80": round(n80),
                                "n_eff_poder90": round(n90)})
                print(f"{sc:5s} e={e:.2f} EV={ev*100:.1f}% -> p_cond={p:.4f} "
                      f"n80={n80:,.0f} n90={n90:,.0f}")

    # --- B3. grade por taxa de acerto ---
    print("\n== B3. Grade por taxa de acerto p_cond ==")
    rows_p = []
    for sc in ["QFIX", "QUNI", "QDIS", "QADV", "QFAV"]:
        for e in [0.0, 0.02, 0.05]:
            for p in [0.55, 0.58, 0.60, 0.65]:
                mu, var, var0 = ev_var(p, e, sc)
                if mu <= 0:
                    n80 = n90 = float("inf")
                else:
                    n80 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.80)
                    n90 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.90)
                rows_p.append({"cenario": sc, "e": e, "p_cond": p,
                               "EV": round(mu, 5),
                               "n_eff_poder80": None if math.isinf(n80) else round(n80),
                               "n_eff_poder90": None if math.isinf(n90) else round(n90)})
                tag = "EV<=0 (sem poder)" if mu <= 0 else f"n80={n80:,.0f} n90={n90:,.0f}"
                print(f"{sc:5s} e={e:.2f} p_cond={p:.2f} EV={mu*100:+.2f}% {tag}")

    # --- B4. poder vs n_efetivo (curva) para cenarios-chave ---
    print("\n== B4. Poder vs n_efetivo (cenarios-chave, e=0) ==")
    rows_pow = []
    grid_n = [100, 166, 250, 500, 1000, 2551, 5000, 10000, 50000]
    for sc, p in [("QFIX", 0.58), ("QFIX", 0.60), ("QUNI", 0.58),
                  ("QADV", 0.58), ("QFAV", 0.58)]:
        mu, var, var0 = ev_var(p, 0.0, sc)
        for n in grid_n:
            pw = power_analytic(n, mu, math.sqrt(var0), math.sqrt(var))
            rows_pow.append({"cenario": sc, "p_cond": p, "EV": round(mu, 5),
                             "n_eff": n, "poder": round(pw, 4)})
        print(f"{sc:5s} p={p:.2f} EV={mu*100:.2f}%: " +
              " ".join(f"n={n}:{power_analytic(n, mu, math.sqrt(var0), math.sqrt(var)):.3f}"
                       for n in grid_n))

    # --- B5. comparacao didatica: binomial com payout medio (ERRADO) ---
    print("\n== B5. Comparacao didatica — binomial c/ payout medio (metodo errado) ==")
    rows_did = []
    for sc, p in [("QUNI", 0.58), ("QDIS", 0.58), ("QADV", 0.58), ("QFAV", 0.58)]:
        mu, var, var0 = ev_var(p, 0.0, sc)
        n_ev = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.80)
        # binomial ingenuo: usa payout medio 0,80 e p medio
        c, pw_bin = power_binom_exato(round(n_ev), 1 / 1.8, p)
        # poder real do teste de EV nesse n (por construcao ~0,80)
        pw_ev = power_analytic(round(n_ev), mu, math.sqrt(var0), math.sqrt(var))
        # n que o binomial ingenuo recomendaria (2.551) e o poder real la
        pw_ev_2551 = power_analytic(2551, mu, math.sqrt(var0), math.sqrt(var))
        rows_did.append({"cenario": sc, "p_cond_medio": p,
                         "EV_verdadeiro": round(mu, 5),
                         "n_eff_EV_poder80": round(n_ev),
                         "poder_binom_ingenuo_em_nEV": round(pw_bin, 4),
                         "poder_EV_em_nEV": round(pw_ev, 4),
                         "poder_EV_em_2551": round(pw_ev_2551, 4)})
        print(f"{sc:5s}: EV verdadeiro={mu*100:+.2f}% nEV80={n_ev:,.0f} | "
              f"binomial ingenuo alega poder {pw_bin:.3f} nesse n; "
              f"poder EV real em n=2551: {pw_ev_2551:.3f}")

    # --- C. Monte Carlo ---
    print("\n== C. Monte Carlo (seed 7) — teste de EV c/ n_eff ==")
    rng = np.random.default_rng(SEED)
    div_1min = divisor_espacamento(1)
    div_15min = divisor_espacamento(15)
    print(f"divisores usados no MC: 1 min -> {div_1min:.2f}; 15 min -> {div_15min:.2f}")
    mc_cells = [
        # (rotulo, cenario, e, p_barra, n_eff_alvo, divisor, espacamento)
        ("M0-nulo", "QFIX", 0.00, 1 / 1.8, 1000, div_1min, 1),
        ("M1-fix-1min", "QFIX", 0.00, 0.58, 500, div_1min, 1),
        ("M1-fix-1min", "QFIX", 0.00, 0.58, 1000, div_1min, 1),
        ("M1-fix-1min", "QFIX", 0.00, 0.58, 2551, div_1min, 1),
        ("M2-fix-15min", "QFIX", 0.00, 0.58, 500, div_15min, 15),
        ("M2-fix-15min", "QFIX", 0.00, 0.58, 1000, div_15min, 15),
        ("M2-fix-15min", "QFIX", 0.00, 0.58, 2551, div_15min, 15),
        ("M3-fix-e5", "QFIX", 0.05, 0.58, 1000, div_1min, 1),
        ("M3-fix-e5", "QFIX", 0.05, 0.58, 2678, div_1min, 1),
        ("M4-uni-1min", "QUNI", 0.00, 0.58, 1000, div_1min, 1),
        ("M4-uni-1min", "QUNI", 0.00, 0.58, 2551, div_1min, 1),
        ("M5-adv-1min", "QADV", 0.00, 0.58, 1000, div_1min, 1),
        ("M5-adv-1min", "QADV", 0.00, 0.58, 2551, div_1min, 1),
        ("M5-adv-1min", "QADV", 0.00, 0.58, 3406, div_1min, 1),
        ("M6-fix-EV1pct", "QFIX", 0.00, 0.5611, 5000, div_15min, 15),
        ("M6-fix-EV1pct", "QFIX", 0.00, 0.5611, 10000, div_15min, 15),
    ]
    rows_mc = []
    for rot, sc, e, p, n_t, div, esp in mc_cells:
        mu, var, var0 = ev_var(p, e, sc)
        pw_an = power_analytic(n_t, mu, math.sqrt(var0), math.sqrt(var))
        nb, ne, pw_mc = mc_celula(rng, sc, e, p, n_t, div, esp)
        rows_mc.append({"celula": rot, "cenario": sc, "e": e, "p_cond": round(p, 4),
                        "EV": round(mu, 5), "n_eff_alvo": n_t,
                        "n_bruto": nb, "divisor": round(div, 2),
                        "poder_analitico": round(pw_an, 4),
                        "poder_mc": round(pw_mc, 4),
                        "R_paths": 400})
        print(f"{rot:14s} {sc:5s} e={e:.2f} p={p:.4f} EV={mu*100:+.2f}% "
              f"n_eff={n_t} (bruto {nb}) poder analitico={pw_an:.3f} "
              f"MC={pw_mc:.3f} (R=400)")

    # --- D. calendario: tempo de coleta p/ n_eff(poder 80) ---
    print("\n== D. Calendario: tempo p/ atingir n_eff (poder 80%) ==")
    rows_cal = []
    divisores = {"d=1,00 (espacadas >=15min)": 1.0,
                 "d=2,36 (espac. 5 min)": divisor_espacamento(5),
                 "d=10,99 (1 decisao/min)": div_1min,
                 "d=15,00 (conservador)": 15.0}
    for sc in ["QFIX", "QADV"]:
        for ev in [0.005, 0.01, 0.02, 0.04]:
            p = p_barra_para_ev(ev, 0.0, sc)
            mu, var, var0 = ev_var(p, 0.0, sc)
            n80 = n_eff_para_poder(mu, math.sqrt(var0), math.sqrt(var), 0.80)
            for dlab, d in divisores.items():
                for freq in [1, 5, 20]:
                    dias = n80 * d / freq
                    rows_cal.append({"cenario": sc, "EV": ev,
                                     "p_cond": round(p, 4),
                                     "n_eff_poder80": round(n80),
                                     "divisor_rotulo": dlab,
                                     "divisor": round(d, 2),
                                     "trades_dia": freq,
                                     "dias": round(dias, 1),
                                     "anos": round(dias / 365, 2)})
            print(f"{sc:5s} EV={ev*100:.1f}% p={p:.4f} n80={n80:,.0f}: "
                  + " | ".join(f"{dlab} 5/dia={n80*d/5/365:.1f}a 20/dia={n80*d/20/365:.1f}a"
                               for dlab, d in divisores.items()))

    # --- escrita dos CSVs ---
    def write_csv(name, rows):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"CSV: results/{name} ({len(rows)} linhas)")

    write_csv("sim_poder_ev_divisores.csv", rows_div)
    write_csv("sim_poder_ev_nefetivo.csv", rows_ev)
    write_csv("sim_poder_ev_por_pcond.csv", rows_p)
    write_csv("sim_poder_ev_poder.csv", rows_pow)
    write_csv("sim_poder_ev_didatico_binomial.csv", rows_did)
    write_csv("sim_poder_ev_mc.csv", rows_mc)
    write_csv("sim_poder_ev_calendario.csv", rows_cal)
    print(f"\ntempo total: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
