#!/usr/bin/env python3
"""Adendo V2.2 — Especialista 1: recalculo da amostra operacional por cenario.

Responde ao ponto (1) da revisao do Atlas sobre a V2.1 (09/12/2026): o fator
de dependencia n/10,99 foi derivado de decisoes a cada minuto com expiracao
de 15 min e NAO pode ser aplicado automaticamente a estrategias com ~5
operacoes por dia. Este script deriva/simula a estrutura de dependencia em
cada padrao de operacao, em vez de escolher um fator arbitrario.

Trabalho EXCLUSIVAMENTE documental e de simulacao reproduzivel. Nenhuma
implementacao no ORION, nenhum acesso ao holdout (storage/history_4y/).

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_amostra_cenarios.py \
        > docs/v2.2/logs/sim_amostra_cenarios.log 2>&1
Saidas: docs/v2.2/results/sim_amostra_cenarios_*.csv e stdout (log).
Seed mestra: 7 (mesma da V2.1). Python 3.12.3, numpy 2.5.5.

Desenho comum a todos os cenarios (salvo o cenario-limite R0):
  - Preco em log, grade M1, 180 dias x 1440 min/dia (mercado 24/7, cripto).
  - Incremento por minuto: N(0, 1) + drift por minuto (0 no modelo base;
    componentes de dia/semana/regime conforme o cenario).
  - Aposta: expiracao D = 15 min; desfecho Y = 1{dir * S > 0}, com
    S = soma dos 15 incrementos entrada -> expiracao. Payout q = 0,80 fixo
    (apenas contexto: a metrica aqui e n_efetivo, nao EV). Empates e = 0 por
    construcao (modelo continuo; P(S = 0) = 0), como no modelo base da V2.1.
  - R = 400 replicas independentes do periodo de 180 dias por cenario
    (5 trades/dia -> n = 900 trades por replica).
  - Autocorrelacao rho_k: correlacao de Pearson entre Y_i e Y_{i+k} na
    ORDEM DOS TRADES (lag em trades, nao em minutos), estimada por pooling
    das R replicas. SE aproximado 1/sqrt(n_pares).
  - Fator de inflacao da variancia (correlograma):
        F(K) = 1 + 2 * soma_{k=1..K} (1 - k/n) * rho_k
    com corte K_trunc = primeiro lag a partir do qual |rho_k| < 2*SE por
    3 lags consecutivos (regra pre-registrada aqui); reportam-se tambem
    F(30) e F(50) como sensibilidade ao corte.
  - Divisor empirico (sem hipotese de truncamento): razao entre a variancia
    da media por replica, Var(Ȳ_r), e a variancia sob independencia,
    p_bar*(1-p_bar)/n. E a medida direta de Var(Ȳ) e serve de checagem do
    divisor por correlograma.
  - n_efetivo por trade bruto = 1/divisor. Calendario: dias para atingir
    n_eff = 1000 e 2551 a 5 trades/dia = n_eff_alvo * divisor / 5.

Cenarios:
  R0  referencia (limite): 1 decisao/min, D=15 — reproducao da V2.1
      (4000 caminhos x 3000 min, seed 7). Deve devolver 10,99.
  (a) 5/dia bem espacadas: entradas 00:00, 04:48, 09:36, 14:24, 19:12
      (288 min de intervalo; janelas sem sobreposicao). CALL sempre.
  (b) 5/dia concentradas em 2h: entradas 10:00, 10:24, 10:48, 11:12, 11:36
      (24 min de intervalo; ainda sem sobreposicao). CALL sempre.
  (b2) sensibilidade de (b): mesmo horario, mas com drift local
      compartilhado na janela de 2h (15*mu_loc ~ N(0, 1^2) por dia).
  (c) rajadas: 1 rajada/dia de 5 trades, intervalos 1-3 min entre entradas
      (janelas fortemente sobrepostas). CALL sempre.
  (c2) sensibilidade de (c): rajada com intervalo fixo de 1 min.
  (d) regimes: dias de tendencia (alta/baixa) vs. range, com persistencia
      de regime (Markov, P(ficar) = 0,85). Drift do dia: 15*mu ~ N(0, 2^2)
      com o sinal do regime (0 em range). Direcao trend-following: CALL em
      tendencia de alta, PUT em tendencia de baixa; em range, direcao
      sorteada por dia e fixa dentro do dia. Entradas espacadas como (a).
  (d2) sensibilidade de (d): mesmos regimes/drifts, mas direcao sorteada
      por trade (sinal ignora o regime) — isola o mecanismo.
  (e) dependencia entre dias e semanas: drift compartilhado por dia
      (15*mu_d ~ N(0, 1,5^2)) aninhado em drift compartilhado por semana
      (15*mu_w ~ N(0, 1,0^2)). Direcao CALL sempre. Entradas como (a).
"""
import csv
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
D = 15            # expiracao em minutos
DAYS = 180        # dias por replica
MIN_DAY = 1440
T = DAYS * MIN_DAY
R = 400           # replicas por cenario
TRADES_DAY = 5
N_TRADES = DAYS * TRADES_DAY
Q = 0.80          # payout (contexto; nao entra no n_efetivo)


def rho_analytic(k, Dd):
    if k >= Dd:
        return 0.0
    return (2.0 / math.pi) * math.asin((Dd - k) / Dd)


def sum_rho(Dd):
    return sum(rho_analytic(k, Dd) for k in range(1, Dd))


def inflation_analytic(Dd, n=None):
    if n is None:
        return 1.0 + 2.0 * sum_rho(Dd)
    return 1.0 + 2.0 * sum((1.0 - k / n) * rho_analytic(k, Dd)
                           for k in range(1, Dd))


def correlogram(Y, lags):
    """Y: matriz (R, n) de desfechos em ordem de trades. Retorna rho_k, se_k."""
    out = {}
    n_pairs = {}
    for k in lags:
        a = Y[:, :-k].ravel()
        b = Y[:, k:].ravel()
        r = float(np.corrcoef(a, b)[0, 1])
        out[k] = r
        n_pairs[k] = a.size
    return out, n_pairs


def divisor_correlograma(rho, n, k_max, se):
    """F(K) com corte pre-registrado: primeiro lag com |rho|<2*SE por 3 lags
    consecutivos; K_trunc = lag anterior. Retorna (F_trunc, K_trunc)."""
    lags = sorted(rho)
    k_trunc = None
    run = 0
    for k in lags:
        if abs(rho[k]) < 2.0 * se[k]:
            run += 1
            if run >= 3:
                k_trunc = k - 3
                break
        else:
            run = 0
    if k_trunc is None:
        k_trunc = max(lags)
    f = 1.0 + 2.0 * sum((1.0 - k / n) * rho[k] for k in lags if k <= k_trunc)
    return f, k_trunc


def f_upto(rho, n, K):
    return 1.0 + 2.0 * sum((1.0 - k / n) * rho[k]
                           for k in sorted(rho) if k <= K)


def analyze(Y, label):
    """Calcula todas as metricas de uma matriz (R, n) de desfechos."""
    p_bar = float(Y.mean())
    # TODOS os lags inteiros 1..200 (nao amostrar: a soma 1+2*sum(rho_k) exige
    # cada lag; amostrar lags esparsos subestima o fator quando rho decai
    # devagar — erro detectado na primeira execucao em (d)/(e)).
    lags = list(range(1, 201))
    rho, n_pairs = correlogram(Y, lags)
    se = {k: 1.0 / math.sqrt(n_pairs[k]) for k in lags}
    f_trunc, k_trunc = divisor_correlograma(rho, Y.shape[1], 50, se)
    f30 = f_upto(rho, Y.shape[1], 30)
    f50 = f_upto(rho, Y.shape[1], 50)
    f100 = f_upto(rho, Y.shape[1], 100)
    f200 = f_upto(rho, Y.shape[1], 200)
    # Divisor empirico via variancia entre replicas (sem truncamento).
    m = Y.mean(axis=1)
    var_emp = float(m.var(ddof=1))
    var_ind = p_bar * (1.0 - p_bar) / Y.shape[1]
    div_emp = var_emp / var_ind
    se_div_emp = div_emp * math.sqrt(2.0 / (R - 1))
    return {
        "cenario": label,
        "n_trades_replica": Y.shape[1],
        "replicas": R,
        "p_medio": p_bar,
        "rho": rho,
        "se": se,
        "K_trunc": k_trunc,
        "F_trunc": f_trunc,
        "F_30": f30,
        "F_50": f50,
        "F_100": f100,
        "F_200": f200,
        "div_empirico": div_emp,
        "se_div_empirico": se_div_emp,
    }


def simulate(entries, directions, mu_min, rng):
    """Uma replica: entries (n,), directions (n,) em {+1,-1}, mu_min (T,)
    drift por minuto. Retorna Y (n,)."""
    inc = rng.standard_normal(T) + mu_min
    price = np.cumsum(inc)
    price = np.concatenate([[0.0], price])  # price[t] = soma ate t-1
    S = price[entries + D] - price[entries]
    return (directions * S > 0).astype(float)


def day_offsets():
    return np.arange(DAYS) * MIN_DAY


def run_scenario(label, entries_fn, directions_fn, mu_fn, seed):
    rng = np.random.default_rng(seed)
    Y = np.empty((R, N_TRADES))
    offs = day_offsets()
    for r in range(R):
        entries, directions, mu_min = entries_fn(rng, offs), None, None
        directions = directions_fn(rng, offs)
        mu_min = mu_fn(rng, offs)
        Y[r] = simulate(entries, directions, mu_min, rng)
    res = analyze(Y, label)
    return res


# ------------------------- geradores de entradas -------------------------
def entries_spaced(rng, offs):
    base = np.array([0, 288, 576, 864, 1152])
    return (offs[:, None] + base[None, :]).ravel()


def entries_2h(rng, offs):
    base = np.array([600, 624, 648, 672, 696])
    return (offs[:, None] + base[None, :]).ravel()


def entries_burst(rng, offs, gap_lo=1, gap_hi=3):
    starts = rng.integers(0, MIN_DAY - D - 12, size=DAYS)
    gaps = rng.integers(gap_lo, gap_hi + 1, size=(DAYS, TRADES_DAY - 1))
    rel = np.concatenate([np.zeros((DAYS, 1), dtype=int),
                          np.cumsum(gaps, axis=1)], axis=1)
    return (offs[:, None] + starts[:, None] + rel).ravel()


def entries_burst1(rng, offs):
    return entries_burst(rng, offs, gap_lo=1, gap_hi=1)


# ------------------------- geradores de direcao --------------------------
def dir_call(rng, offs):
    return np.ones(N_TRADES)


# ------------------------- geradores de drift ---------------------------
def mu_zero(rng, offs):
    return np.zeros(T)


def mu_local_2h(rng, offs):
    # drift local compartilhado na janela 10:00-12:00 de cada dia:
    # 15*mu_loc ~ N(0, 1^2) por dia.
    mu_day = rng.standard_normal(DAYS) / D  # por minuto
    mu = np.zeros(T)
    for d in range(DAYS):
        mu[d * MIN_DAY + 600: d * MIN_DAY + 720] = mu_day[d]
    return mu


def mu_day_week(rng, offs):
    # 15*mu_d ~ N(0, 1,5^2) por dia; 15*mu_w ~ N(0, 1,0^2) por semana.
    n_weeks = math.ceil(DAYS / 7)
    mu_w = rng.standard_normal(n_weeks) * 1.0 / D
    mu_d = rng.standard_normal(DAYS) * 1.5 / D
    week_of_day = np.arange(DAYS) // 7
    mu_per_day = mu_d + mu_w[week_of_day]
    return np.repeat(mu_per_day, MIN_DAY)


def run_regime(label, direction_mode, seed):
    """Cenario (d)/(d2): regimes Markov por dia + drift do dia + direcao.
    direction_mode: 'trend' (trend-following) ou 'random' (por trade)."""
    rng = np.random.default_rng(seed)
    Y = np.empty((R, N_TRADES))
    offs = day_offsets()
    for r in range(R):
        # Cadeia de Markov de regimes: 0=range, 1=tendencia alta, 2=baixa.
        regimes = np.empty(DAYS, dtype=int)
        regimes[0] = rng.integers(0, 3)
        for d in range(1, DAYS):
            if rng.random() < 0.85:
                regimes[d] = regimes[d - 1]
            else:
                regimes[d] = rng.choice([s for s in range(3)
                                         if s != regimes[d - 1]])
        delta = np.zeros(DAYS)  # drift em unidades de retorno de 15 min
        for d in range(DAYS):
            if regimes[d] == 1:
                delta[d] = abs(rng.standard_normal() * 2.0)
            elif regimes[d] == 2:
                delta[d] = -abs(rng.standard_normal() * 2.0)
            else:
                delta[d] = 0.0
        mu_min = np.repeat(delta / D, MIN_DAY)
        entries = entries_spaced(rng, offs)
        if direction_mode == "trend":
            dir_day = np.where(regimes == 2, -1.0, 1.0)
            # range: direcao sorteada por dia, fixa dentro do dia
            rnd = rng.choice([-1.0, 1.0], size=DAYS)
            dir_day = np.where(regimes == 0, rnd, dir_day)
            directions = np.repeat(dir_day, TRADES_DAY)
        else:  # 'random': direcao sorteada por trade
            directions = rng.choice([-1.0, 1.0], size=N_TRADES)
        Y[r] = simulate(entries, directions, mu_min, rng)
    return analyze(Y, label)


# ------------------------- cenario-limite R0 ----------------------------
def run_R0():
    """Reproducao da V2.1 §2.1 / sim_dependencia.py parte B: 4000 caminhos
    x 3000 min, seed 7, 1 decisao/min, D=15, CALL sempre."""
    print("\n== R0. Cenario-limite: 1 decisao/min (reproducao V2.1) ==")
    rng = np.random.default_rng(SEED)
    n_paths, T0 = 4000, 3000
    inc = rng.standard_normal((n_paths, T0))
    price = np.cumsum(inc, axis=1)
    S = price[:, D:] - price[:, :-D]
    Y = (S > 0).astype(float)
    rows = []
    for k in [1, 2, 3, 5, 10, 14, 15, 30]:
        emp = float(np.corrcoef(Y[:, :-k].ravel(), Y[:, k:].ravel())[0, 1])
        ana = rho_analytic(k, D)
        print(f"lag {k:2d}: analitico={ana:.4f} empirico={emp:.4f} "
              f"dif={emp - ana:+.4f}")
        rows.append({"lag": k, "rho_analitico": ana, "rho_empirico": emp})
    print(f"p_cond empirico={float(Y.mean()):.4f} (esperado 0,5)")
    print(f"sum_rho analitico={sum_rho(D):.4f} "
          f"inflacao analitica={inflation_analytic(D):.4f} "
          f"(V2.1: 4,9955 / 10,99)")
    for n in [150, 1500]:
        m = Y[:, : (Y.shape[1] // n) * n].reshape(n_paths, -1, n).mean(axis=2)
        var_emp = float(m.var(ddof=1))
        print(f"n={n}: inflacao empirica={var_emp / (0.25 / n):.2f} "
              f"prevista (finita)={inflation_analytic(D, n):.2f} "
              f"(V2.1: n=150 -> 10,60; V2: 10,22)")
    Y15 = Y[:, ::15]
    emp15 = float(np.corrcoef(Y15[:, :-1].ravel(), Y15[:, 1:].ravel())[0, 1])
    print(f"nao-sobrepostas (1/15min): corr lag1={emp15:.4f} (esperado ~0)")
    return rows


def main():
    t0 = time.time()
    print(f"sim_amostra_cenarios.py — seed mestra {SEED} — "
          f"numpy {np.__version__}")
    print(f"DAYS={DAYS} R={R} D={D}min q={Q} trades/dia={TRADES_DAY} "
          f"n/replica={N_TRADES}")
    ss = np.random.SeedSequence(SEED)
    child_seeds = ss.spawn(8)
    seeds = {name: int(s.generate_state(1)[0])
             for name, s in zip(["a", "b", "b2", "c", "c2", "d", "d2", "e"],
                                child_seeds)}
    print(f"seeds por cenario (derivadas da mestra {SEED}): {seeds}")

    r0_rows = run_R0()

    scenarios = [
        ("(a) espacadas 5/dia", entries_spaced, dir_call, mu_zero,
         seeds["a"]),
        ("(b) concentradas 2h", entries_2h, dir_call, mu_zero, seeds["b"]),
        ("(b2) concentradas 2h + drift local", entries_2h, dir_call,
         mu_local_2h, seeds["b2"]),
        ("(c) rajadas 1-3min", entries_burst, dir_call, mu_zero,
         seeds["c"]),
        ("(c2) rajadas 1min", entries_burst1, dir_call, mu_zero,
         seeds["c2"]),
        ("(e) drift dia+semana", entries_spaced, dir_call, mu_day_week,
         seeds["e"]),
    ]
    results = []
    for label, ef, df, mf, sd in scenarios:
        print(f"\n== {label} == (seed {sd})")
        res = run_scenario(label, ef, df, mf, sd)
        results.append(res)
        print(f"p_medio={res['p_medio']:.4f} K_trunc={res['K_trunc']} "
              f"F_trunc={res['F_trunc']:.3f} F30={res['F_30']:.3f} "
              f"F50={res['F_50']:.3f} F100={res['F_100']:.3f} "
              f"F200={res['F_200']:.3f} div_emp={res['div_empirico']:.3f} "
              f"(+-{res['se_div_empirico']:.3f})")
        for k in [1, 2, 3, 5, 10]:
            print(f"  rho_{k}={res['rho'][k]:+.4f} (SE~{res['se'][k]:.4f})")

    for label, mode, sd in [("(d) regimes trend-following", "trend",
                             seeds["d"]),
                            ("(d2) regimes, direcao aleatoria", "random",
                             seeds["d2"])]:
        print(f"\n== {label} == (seed {sd})")
        res = run_regime(label, mode, sd)
        results.append(res)
        print(f"p_medio={res['p_medio']:.4f} K_trunc={res['K_trunc']} "
              f"F_trunc={res['F_trunc']:.3f} F30={res['F_30']:.3f} "
              f"F50={res['F_50']:.3f} F100={res['F_100']:.3f} "
              f"F200={res['F_200']:.3f} div_emp={res['div_empirico']:.3f} "
              f"(+-{res['se_div_empirico']:.3f})")
        for k in [1, 2, 3, 5, 10]:
            print(f"  rho_{k}={res['rho'][k]:+.4f} (SE~{res['se'][k]:.4f})")

    # ------------------------- CSVs -------------------------
    ref_div = inflation_analytic(D)
    with open(OUT / "sim_amostra_cenarios_resumo.csv", "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["cenario", "n_trades_replica", "replicas", "p_medio",
                    "K_trunc", "F_trunc_correlograma", "F_30", "F_50",
                    "F_100", "F_200",
                    "divisor_empirico", "se_divisor_empirico",
                    "n_eff_por_trade_bruto_empirico",
                    "divisor_vs_10_99_empirico",
                    "dias_p_1000_eff_5dia", "dias_p_2551_eff_5dia",
                    "n_eff_12meses_5dia"])
        for res in results:
            de = res["div_empirico"]
            w.writerow([res["cenario"], res["n_trades_replica"],
                        res["replicas"], f"{res['p_medio']:.4f}",
                        res["K_trunc"], f"{res['F_trunc']:.3f}",
                        f"{res['F_30']:.3f}", f"{res['F_50']:.3f}",
                        f"{res['F_100']:.3f}", f"{res['F_200']:.3f}",
                        f"{res['div_empirico']:.3f}",
                        f"{res['se_div_empirico']:.3f}",
                        f"{1.0 / de:.3f}", f"{de / ref_div:.3f}",
                        f"{1000 * de / 5:.0f}", f"{2551 * de / 5:.0f}",
                        f"{1825 / de:.0f}"])
    with open(OUT / "sim_amostra_cenarios_correlograma.csv", "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["cenario", "lag_trades", "rho", "se_aprox", "n_pares"])
        for res in results:
            for k in sorted(res["rho"]):
                w.writerow([res["cenario"], k, f"{res['rho'][k]:+.4f}",
                            f"{res['se'][k]:.4f}",
                            R * (N_TRADES - k)])
    with open(OUT / "sim_amostra_cenarios_referencia.csv", "w",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(r0_rows[0].keys()))
        w.writeheader()
        w.writerows(r0_rows)

    print(f"\ntempo total: {time.time() - t0:.1f}s")
    print("CSV: results/sim_amostra_cenarios_resumo.csv, "
          "_correlograma.csv, _referencia.csv")


if __name__ == "__main__":
    main()
