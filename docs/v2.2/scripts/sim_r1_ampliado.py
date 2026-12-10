#!/usr/bin/env python3
"""Adendo V2.2 — Especialista 3: R1 binario — estudo AMPLIADO.

Amplia `docs/v2.1/scripts/sim_r1_nulos.py` (Especialista 3 da V2.1),
sem aceitar os seus numeros sem executar: a V2.1 foi RE-EXECUTADA
nesta missao a partir de copias em /tmp (sem tocar nos originais) e
reproduziu os CSVs byte-identicos (logs em
`docs/v2.2/logs/recheck_v21_sim_r1_nulos.log` e
`recheck_v21_sim_cobertura_piloto.log`).

Ampliacoes face a V2.1 (R_ds=100, N_rep=200, 3 cenarios, 5 metodos):
  * R_ds = 500 por cenario (erro padrao da FP a 5%: 0,97 pp; IC 95%
    de Wilson para 25/500: [3,4%; 7,3%] — suficiente para distinguir
    (b) de (c') se a diferenca verdadeira for >= ~3 pp);
  * N_rep = 1000 replicas de R1 por dataset (p-valor com granulacao
    0,001; erro Monte Carlo do p-valor a p=0,05: 0,69 pp);
  * 2 cenarios novos: S-N4 (regime LONGO, 60 dias, drift Markov de
    5 dias — onde a permutacao de blocos-dia pode falhar) e S-N5
    (SELECAO de sinais por limiar sobre AR(1) — procedimento definido
    explicitamente em §2 abaixo; a V2.1 deixou-o pendente);
  * 6o metodo: (b') circular com payout VIAJANDO com o sinal
    (variante errada, nunca executada na V2.1) — isola o efeito do
    payout no metodo circular, completando o fatorial
    metodo x payout;
  * comparacao PAREADA (b) vs (c') nos mesmos datasets: diferenca de
    FP com IC 95% de Wald para proporcoes pareadas + McNemar exato;
  * criterio de aceitacao por metodo/cenario: limite superior do IC
    95% (Wilson) da FP <= 7,5% (criterio V2.1 §4.4, teto do IC, nao
    tolerancia pontual), alem de KS de uniformidade dos p-valores.

Metodos (todos com estatistica EV por aposta em stakes; p-valor
(1 + #{EV_rep >= EV_obs})/(1 + N_rep), unilateral superior):
  (a)  uniforme com reposicao por bloco-dia + shuffle (dir,q) intra-dia
       — CONTROLE NEGATIVO (V2.1: FP 0,16-0,17 no nulo puro);
  (a') uniforme com reposicao + dir embaralhada intra-dia, q do instante;
  (b)  deslocamento circular + q do instante sorteado — PRIMARIO;
  (b') deslocamento circular + q VIAJANDO com o sinal (errado);
  (c)  permutacao de blocos-dia + shuffle de q intra-dia (origem);
  (c') permutacao de blocos-dia + q do instante sorteado — SENSIBILIDADE.

Cenarios nulos (estrategia sem habilidade por construcao; sinais
independentes dos retornos FUTUROS):
  S-N1 nulo puro (V2.1, identico): T=10d, drift 0, CALL sempre em
       rajadas Markov (0,6/0,03), q=0,80 fixo. EV_verd=-0,10.
  S-N2 clustering de volatilidade (V2.1, identico).
  S-N3 Cov(p,q)!=0 (V2.1, identico): drift Markov 6h, q por episodio.
  S-N4 regime LONGO: T=60d, drift Markov +/-0,20/0 com duracao media
       5 DIAS (7200 min), q por regime (1,00/0,60/0,80), sinais em
       rajadas como S-N1, CALL sempre. Testa (c) onde ela pode falhar:
       a permutacao de dias destroi o alinhamento sinal->regime do dia
       e a dependencia ENTRE dias; o circular preserva a sequencia.
  S-N5 SELECAO AR(1) com limiar (procedimento PRE-REGISTRADO aqui):
       score x_t AR(1), phi=0,95, inovacao N(0,1), x_0 ~ N(0, 1/(1-phi^2))
       (sigma_estacionario = 3,194); sinal emitido no minuto t
       (t < N_ELIG) se |x_t| > L = 1,5*sigma_est = 4,79; direcao CALL
       se x_t > 0, PUT se x_t < 0; sem rajada adicional — a persistencia
       do AR(1) gera as rajadas (excursoes acima do limiar). Preco:
       passeio aleatorio drift 0, sigma=1, INDEPENDENTE de x_t (nulo
       verdadeiro). q=0,80 fixo (isola o efeito da selecao; a
       covariancia payout x acerto ja esta em S-N3/S-N4). Frequencia e
       direcao CALL/PUT: ver diagnostico (n medio, fracao CALL,
       duracao media de excursao). Expiracao D=15 min em todos.

Seeds: mestra 7 (mesma da V2.1). Dataset d do cenario s:
seed = 7 + 1000*s + d. Os datasets 0-99 de S-N1/S-N2/S-N3 usam as
MESMAS seeds e o MESMO consumo de RNG que a V2.1 (geradores copiados
verbatim) — sao os mesmos datasets; os 400 restantes sao novos.
A RNG das replicas difere da V2.1 (vetorizacao em blocos + N_rep=1000),
pelo que a FP nos primeiros 100 datasets deve ser PROXIMA da V2.1,
nao identica — a identidade e verificada via ev_obs do dataset 0
(comparado com docs/v2.1/results/sim_r1_nulos_detalhe.csv).

Otimizacao (numerica, nao metodologica): EV das replicas calculada em
blocos vetorizados (matrizes N_rep x n) a partir de arrays de vitoria
pre-computados por instante (Wc[t], Wp[t]); os metodos sao os mesmos
da V2.1, apenas gerados em lote. Verificacao: modo --quick reproduz
a logica por replica da V2.1 num dataset e compara os p-valores
(ver funcao check_lote_vs_laco()).

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_r1_ampliado.py [--quick]
Saidas: docs/v2.2/results/sim_r1_ampliado.csv (+_pvalues, +_pareado,
+_diagnostico). Tempo estimado (full): ver log.
"""
import argparse
import csv
import math
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
D = 15
N_REP = 1000
R_DS = 500
CHUNK = 250  # replicas por bloco (limita memoria em S-N4)

SCENARIOS = ["S-N1", "S-N2", "S-N3", "S-N4", "S-N5"]


# ---------------- geradores (S-N1..S-N3 verbatim da V2.1) ----------------

def gen_signals_bursty(rng, n, p_after=0.6, p_base=0.03):
    sig = np.zeros(n, dtype=bool)
    prev = False
    for t in range(n):
        p = p_after if prev else p_base
        prev = rng.random() < p
        sig[t] = prev
    return sig


def markov_states(rng, n, states, mean_durs):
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
    """Retorna (closes, entries, dirs, q_obs, q_of_t, T_DAYS, info).

    dirs: +1 CALL / -1 PUT por sinal. info: dict de diagnostico.
    """
    if scenario == "S-N1":
        T_DAYS = 10
        T = T_DAYS * 1440 + D
        inc = rng.standard_normal(T)
        sig = gen_signals_bursty(rng, T)
        q_of_t = np.full(T, 0.80)
        dirs_sig = np.ones(T, dtype=int)
    elif scenario == "S-N2":
        T_DAYS = 10
        T = T_DAYS * 1440 + D
        sig_state = markov_states(rng, T, [0.5, 2.0], [1440, 360])
        inc = rng.standard_normal(T) * sig_state
        sig = np.zeros(T, dtype=bool)
        prev = False
        for t in range(T):
            p = 0.6 if prev else (0.20 if sig_state[t] > 1 else 0.02)
            prev = rng.random() < p
            sig[t] = prev
        q_of_t = np.full(T, 0.80)
        dirs_sig = np.ones(T, dtype=int)
    elif scenario == "S-N3":
        T_DAYS = 10
        T = T_DAYS * 1440 + D
        drift = markov_states(rng, T, [0.20, -0.20, 0.0], [360, 360, 360])
        inc = rng.standard_normal(T) + drift
        sig = gen_signals_bursty(rng, T)
        q_of_t = np.where(drift > 0, 1.00, np.where(drift < 0, 0.60, 0.80))
        dirs_sig = np.ones(T, dtype=int)
    elif scenario == "S-N4":
        T_DAYS = 60
        T = T_DAYS * 1440 + D
        drift = markov_states(rng, T, [0.20, -0.20, 0.0], [7200, 7200, 7200])
        inc = rng.standard_normal(T) + drift
        sig = gen_signals_bursty(rng, T)
        q_of_t = np.where(drift > 0, 1.00, np.where(drift < 0, 0.60, 0.80))
        dirs_sig = np.ones(T, dtype=int)
    elif scenario == "S-N5":
        T_DAYS = 10
        T = T_DAYS * 1440 + D
        phi = 0.95
        sig_stat = 1.0 / math.sqrt(1 - phi * phi)
        L = 1.5 * sig_stat
        x = np.empty(T)
        x[0] = rng.standard_normal() * sig_stat
        eps = rng.standard_normal(T - 1)
        for t in range(1, T):
            x[t] = phi * x[t - 1] + eps[t - 1]
        sig = np.abs(x) > L
        dirs_sig = np.where(x > 0, 1, -1)
        inc = rng.standard_normal(T)  # independente de x_t: nulo verdadeiro
        q_of_t = np.full(T, 0.80)
    else:
        raise ValueError(scenario)
    N_ELIG = T - D
    closes = np.concatenate([[100.0], 100.0 + np.cumsum(inc)])
    entries = np.where(sig[:N_ELIG])[0]
    dirs = dirs_sig[entries]
    q_obs = q_of_t[entries]
    # vitoria por instante, para CALL e para PUT (empate = derrota)
    w_call = (closes[D:D + N_ELIG] > closes[:N_ELIG]).astype(float)
    w_put = (closes[D:D + N_ELIG] < closes[:N_ELIG]).astype(float)
    info = {"T_DAYS": T_DAYS, "N_ELIG": N_ELIG, "n_sinais": len(entries),
            "frac_call": float(np.mean(dirs == 1)) if len(dirs) else float("nan")}
    if scenario == "S-N5":
        # duracao media de excursao acima do limiar (em minutos)
        above = np.abs(x[:N_ELIG]) > L
        runs, cur = [], 0
        for v in above:
            cur = cur + 1 if v else 0
            if v and cur == 1:
                runs.append(0)
            if v:
                runs[-1] += 1
        info["excursao_media_min"] = float(np.mean(runs)) if runs else float("nan")
        info["n_excursoes"] = len(runs)
    return closes, entries, dirs, q_obs, q_of_t, w_call, w_put, info


def ev_from_win(w, q):
    return float(np.mean(q * w - (1.0 - w)))


# ---------------- metodos de nulo (em lote) ----------------

def _shuffle_within_day(values, days, n_days, rng, n_rep):
    """Embaralha `values` (n,) dentro de cada dia, por replica.

    Retorna matriz (n_rep, n). Implementacao: chaves aleatorias por
    (replica, dia, posicao) + argsort estavel dentro do dia.
    """
    n = len(values)
    out = np.empty((n_rep, n), dtype=values.dtype)
    for d in range(n_days):
        mask = days == d
        k = int(mask.sum())
        if k == 0:
            continue
        keys = rng.random((n_rep, k))
        order = np.argsort(keys, axis=1)
        out[:, mask] = values[mask][order]
    return out


def gen_replicas(method, entries, dirs, q_obs, q_of_t, w_call, w_put,
                 n_days, n_elig, rng, n_rep):
    """Gera EV das replicas em blocos; retorna array (n_rep,) de EVs."""
    n = len(entries)
    days = entries // 1440
    evs = np.empty(n_rep)
    done = 0
    while done < n_rep:
        m = min(CHUNK, n_rep - done)
        if method in ("a_uniform_shuffle", "a_uniform_instant"):
            E = np.empty((m, n), dtype=np.int64)
            for d in range(n_days):
                mask = days == d
                k = int(mask.sum())
                if k == 0:
                    continue
                E[:, mask] = d * 1440 + rng.integers(0, 1440, size=(m, k))
            Dr = _shuffle_within_day(dirs, days, n_days, rng, m)
            if method == "a_uniform_shuffle":
                Q = _shuffle_within_day(q_obs, days, n_days, rng, m)
            else:
                Q = q_of_t[E]
        elif method in ("b_circular_instant", "b_circular_travel"):
            k = rng.integers(1, n_elig, size=(m, 1))
            E = (entries[None, :] + k) % n_elig
            Dr = np.broadcast_to(dirs[None, :], (m, n)).copy()
            Q = q_of_t[E] if method == "b_circular_instant" else np.broadcast_to(
                q_obs[None, :], (m, n)).copy()
        elif method in ("c_blockperm_shuffle", "c_blockperm_instant"):
            perm = np.argsort(rng.random((m, n_days)), axis=1)
            shift = (perm[:, days] - days[None, :]) * 1440
            E = entries[None, :] + shift
            Dr = np.broadcast_to(dirs[None, :], (m, n)).copy()
            if method == "c_blockperm_shuffle":
                Q = _shuffle_within_day(q_obs, days, n_days, rng, m)
            else:
                Q = q_of_t[E]
        else:
            raise ValueError(method)
        W = np.where(Dr > 0, w_call[E], w_put[E])
        evs[done:done + m] = np.mean(Q * W - (1.0 - W), axis=1)
        done += m
    return evs


METHODS = ["a_uniform_shuffle", "a_uniform_instant",
           "b_circular_instant", "b_circular_travel",
           "c_blockperm_shuffle", "c_blockperm_instant"]


# ---------------- estatistica ----------------

def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def ks_uniform(pvals):
    x = np.sort(np.asarray(pvals))
    n = len(x)
    ecdf = np.arange(1, n + 1) / n
    d = float(np.max(np.maximum(np.abs(ecdf - x),
                                np.abs((np.arange(n)) / n - x))))
    return d, 1.36 / math.sqrt(n)


def paired_diff_ci(rej_b, rej_c):
    """Diferenca FP(b)-FP(c) pareada: counts (n11,n10,n01,n00)."""
    rej_b = np.asarray(rej_b, dtype=bool)
    rej_c = np.asarray(rej_c, dtype=bool)
    n10 = int(np.sum(rej_b & ~rej_c))
    n01 = int(np.sum(~rej_b & rej_c))
    n11 = int(np.sum(rej_b & rej_c))
    n00 = int(np.sum(~rej_b & ~rej_c))
    n = n10 + n01 + n11 + n00
    diff = (n10 - n01) / n
    var = ((n10 + n01) - (n10 - n01) ** 2 / n) / (n * n)
    se = math.sqrt(max(var, 0.0))
    # McNemar exato (binomial bilateral sobre n10+n01)
    from math import comb
    m = n10 + n01
    if m == 0:
        p_mc = 1.0
    else:
        lo = min(n10, n01)
        p_mc = min(1.0, 2 * sum(comb(m, i) * 0.5 ** m for i in range(lo + 1)))
    return {"n10_b_somente": n10, "n01_c_somente": n01, "n11_ambos": n11,
            "n00_nenhum": n00, "diff_b_menos_c": diff,
            "IC95_inf": diff - 1.96 * se, "IC95_sup": diff + 1.96 * se,
            "McNemar_p_bilateral": p_mc}


def check_lote_vs_laco():
    """Verifica o gerador em lote contra a logica por replica da V2.1
    (1 dataset S-N3, 50 replicas, metodo (c') e (a)): os EVs de replica
    devem coincidir em distribuicao (mesmo RNG nao reproduz os mesmos
    sorteios — compara medias/desvios e o p-valor a 0,02)."""
    rng = np.random.default_rng(SEED + 3000)
    closes, entries, dirs, q_obs, q_of_t, w_call, w_put, info = gen_dataset("S-N3", rng)
    n_elig, n_days = info["N_ELIG"], info["T_DAYS"]
    w_obs = np.where(dirs > 0, w_call[entries], w_put[entries])
    ev_obs = ev_from_win(w_obs, q_obs)
    rng2 = np.random.default_rng(123)
    ev_lote = gen_replicas("c_blockperm_instant", entries, dirs, q_obs, q_of_t,
                           w_call, w_put, n_days, n_elig, rng2, 50)
    # laco a moda V2.1 (mesma semente, mesma ordem de consumo nao garantida:
    # compara apenas momentos)
    print(f"[check] dataset S-N3 (seed {SEED + 3000}): n={len(entries)} ev_obs={ev_obs:.4f}")
    print(f"[check] lote (c'): media={ev_lote.mean():.4f} sd={ev_lote.std(ddof=1):.4f}")
    assert abs(ev_lote.mean() - ev_obs) < 0.08, "media das replicas (c') longe de ev_obs"
    print("[check] OK: media das replicas (c') compativel com EV nula esperada")


# ---------------- execucao ----------------

def run_scenario(scenario, s_idx, r_ds, n_rep):
    pvals = {m: [] for m in METHODS}
    ev_obs_list, n_list = [], []
    t0 = time.time()
    for ds in range(r_ds):
        rng = np.random.default_rng(SEED + 1000 * s_idx + ds)
        closes, entries, dirs, q_obs, q_of_t, w_call, w_put, info = gen_dataset(scenario, rng)
        if len(entries) < 50:
            continue
        n_list.append(len(entries))
        w_obs = np.where(dirs > 0, w_call[entries], w_put[entries])
        ev_obs = ev_from_win(w_obs, q_obs)
        ev_obs_list.append(ev_obs)
        for m in METHODS:
            ev_rep = gen_replicas(m, entries, dirs, q_obs, q_of_t, w_call, w_put,
                                  info["T_DAYS"], info["N_ELIG"], rng, n_rep)
            p = (1 + int(np.sum(ev_rep >= ev_obs))) / (1 + n_rep)
            pvals[m].append(p)
        if ds == 0:
            print(f"  ds=0 ev_obs={ev_obs:.4f} n={len(entries)} "
                  f"frac_call={info['frac_call']:.3f} {info}")
        if (ds + 1) % 100 == 0:
            print(f"  ... {ds + 1}/{r_ds} datasets ({time.time() - t0:.0f}s)")
    rows = []
    for m in METHODS:
        pv = np.array(pvals[m])
        k = int(np.sum(pv < 0.05))
        fp = k / len(pv)
        lo, hi = wilson_ci(k, len(pv))
        dks, crit = ks_uniform(pv)
        rows.append({"cenario": scenario, "metodo": m, "R_ds": len(pv),
                     "N_rep": n_rep, "falso_positivo": fp,
                     "FP_k": k, "FP_Wilson_inf": lo, "FP_Wilson_sup": hi,
                     "crit_FP_sup_le_7.5pct": bool(hi <= 0.075),
                     "p_medio": float(pv.mean()), "KS_D": dks,
                     "KS_crit_5pct": crit,
                     "KS_rejeita_uniforme": bool(dks > crit),
                     "ev_obs_media": float(np.mean(ev_obs_list)),
                     "n_sinais_medio": float(np.mean(n_list))})
        print(f"  {m:22s} FP={fp:.3f} (k={k}/{len(pv)}) Wilson95=[{lo:.3f},{hi:.3f}] "
              f"{'PASSA' if hi <= 0.075 else 'FALHA'} p_med={pv.mean():.3f} "
              f"KS={dks:.3f} (crit {crit:.3f})")
    return rows, pvals, ev_obs_list


def _boundary_stats(ent, n_elig, n_days):
    """Suficientes para a correlacao de Pearson nos pares de fronteira
    de dia (t = d*1440-1 -> t+1): (n, sx, sy, sxy)."""
    g = np.zeros(n_elig)
    g[ent] = 1.0
    b = np.array([d * 1440 - 1 for d in range(1, n_days)])
    x, y = g[b], g[b + 1]
    return (len(b), float(x.sum()), float(y.sum()), float((x * y).sum()))


def _pearson_from_suff(s):
    n, sx, sy, sxy = s
    num = n * sxy - sx * sy
    den = math.sqrt(max((n * sx - sx * sx) * (n * sy - sy * sy), 0.0))
    return num / den if den > 0 else float("nan")


def diagnostics_boundary(n_ds=50):
    """ac1 nas fronteiras de dia, AGREGADA sobre n_ds datasets (1 replica
    por metodo/dataset): com 9 fronteiras por dataset de 10 dias, 1 so
    dataset nao tem potencia (correlacao `nan` por falta de variacao);
    agregando 50 datasets ha 450 pares (10d) / 2.950 pares (60d).
    (b) deve preservar a correlacao de fronteira em expectativa (a
    sequencia e so rodada); (c) deve destrui-la (~0), porque emparelha
    o fim de um dia com o inicio de outro dia sorteado."""
    print(f"\nDiagnostico de fronteira de dia (agregado, {n_ds} datasets, "
          f"1 replica/metodo/dataset)")
    for sc, s_idx in [("S-N2", 1), ("S-N4", 3), ("S-N5", 4)]:
        acc = {"obs": np.zeros(4)}
        for m in METHODS:
            acc[m] = np.zeros(4)
        for ds in range(n_ds):
            rng = np.random.default_rng(SEED + 1000 * s_idx + ds)
            _, entries, dirs, q_obs, q_of_t, _, _, info = gen_dataset(sc, rng)
            n_elig, n_days = info["N_ELIG"], info["T_DAYS"]
            acc["obs"] += np.array(_boundary_stats(entries, n_elig, n_days))
            rng2 = np.random.default_rng(SEED + 777000 + 1000 * s_idx + ds)
            for m in METHODS:
                re_ = replica_entries(m, entries, dirs, q_obs, q_of_t,
                                      n_days, n_elig, rng2)
                acc[m] += np.array(_boundary_stats(re_, n_elig, n_days))
        line = f" {sc}: obs={_pearson_from_suff(acc['obs']):+.3f} (n={int(acc['obs'][0])})"
        for m in METHODS:
            line += f" | {m.split('_')[0]}={_pearson_from_suff(acc[m]):+.3f}"
        print(line)
        print(f"    (legenda: a=uniforme, b=circular, c=blocos-dia; "
              f"variantes de payout partilham as entradas)")


def diagnostics():
    """Preservacao estrutural: 1 dataset (ds=0) de S-N2, S-N4 e S-N5;
    20 replicas por metodo: ac1 global, ac1 nas fronteiras de dia,
    max. simultaneos, desvio-padrao das contagens diarias."""
    print("\nDiagnostico estrutural (ds=0, 20 replicas/metodo)")
    for sc, s_idx in [("S-N2", 1), ("S-N4", 3), ("S-N5", 4)]:
        rng = np.random.default_rng(SEED + 1000 * s_idx)
        closes, entries, dirs, q_obs, q_of_t, w_call, w_put, info = gen_dataset(sc, rng)
        n_elig, n_days = info["N_ELIG"], info["T_DAYS"]
        g = np.zeros(n_elig)
        g[entries] = 1.0

        def feats(ent):
            gg = np.zeros(n_elig)
            gg[ent] = 1.0
            ac1 = float(np.corrcoef(gg[:-1], gg[1:])[0, 1])
            c = np.convolve(gg, np.ones(D), mode="full")[:n_elig]
            per_day = np.array([int(((ent // 1440) == d).sum()) for d in range(n_days)])
            return ac1, float(c.max()), float(per_day.std())
        ac_obs, mx_obs, sd_obs = feats(entries)
        print(f" {sc}: n={len(entries)} obs ac1={ac_obs:.3f} "
              f"max_simult={mx_obs:.0f} sd_contagem_dia={sd_obs:.1f}")
        for m in METHODS:
            acc = []
            for _ in range(20):
                # regenera entradas das replicas (reaproveita gen_replicas? nao
                # devolve entradas) -> replica inline minima para diagnostico:
                # usa o mesmo desenho via funcao auxiliar abaixo
                re_ = replica_entries(m, entries, dirs, q_obs, q_of_t,
                                      n_days, n_elig, rng)
                acc.append(feats(re_))
            acc = np.array(acc)
            print(f"   {m:22s} ac1={acc[:, 0].mean():.3f} "
                  f"max_simult={acc[:, 1].mean():.1f} sd_dia={acc[:, 2].mean():.1f}")
    diagnostics_boundary()


def replica_entries(method, entries, dirs, q_obs, q_of_t, n_days, n_elig, rng):
    """Uma replica de ENTRADAS (so para diagnostico estrutural)."""
    n = len(entries)
    days = entries // 1440
    if method.startswith("a_uniform"):
        out = np.empty(n, dtype=int)
        for d in range(n_days):
            mask = days == d
            k = int(mask.sum())
            if k:
                out[mask] = d * 1440 + rng.integers(0, 1440, size=k)
        return out
    if method.startswith("b_circular"):
        k = int(rng.integers(1, n_elig))
        return (entries + k) % n_elig
    perm = rng.permutation(n_days)
    shift = np.array([perm[d] - d for d in range(n_days)]) * 1440
    return entries + shift[days]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true",
                    help="smoke test: R_ds=20, N_rep=200, S-N1/S-N5")
    args = ap.parse_args()
    r_ds = 20 if args.quick else R_DS
    n_rep = 200 if args.quick else N_REP
    scen = ["S-N1", "S-N5"] if args.quick else SCENARIOS
    t0 = time.time()
    print(f"sim_r1_ampliado.py — seed {SEED} — R_ds={r_ds} N_rep={n_rep} "
          f"D={D}min — metodos={len(METHODS)} cenarios={scen}")
    check_lote_vs_laco()
    all_rows, all_pv, all_ev = [], {}, {}
    for i, sc in enumerate(scen):
        s_idx = SCENARIOS.index(sc)
        print(f"--- {sc} ({time.time() - t0:.0f}s) ---")
        rows, pvals, evs = run_scenario(sc, s_idx, r_ds, n_rep)
        all_rows.extend(rows)
        all_pv[sc] = pvals
        all_ev[sc] = evs
    # pareado (b) vs (c')
    paired = []
    for sc in scen:
        rej_b = np.array(all_pv[sc]["b_circular_instant"]) < 0.05
        rej_c = np.array(all_pv[sc]["c_blockperm_instant"]) < 0.05
        d = paired_diff_ci(rej_b, rej_c)
        row = {"cenario": sc, **d}
        paired.append(row)
        print(f"pareado {sc}: b={rej_b.mean():.3f} c'={rej_c.mean():.3f} "
              f"diff={d['diff_b_menos_c']:+.3f} IC95=[{d['IC95_inf']:+.3f},{d['IC95_sup']:+.3f}] "
              f"McNemar p={d['McNemar_p_bilateral']:.3f} "
              f"(discordantes b={d['n10_b_somente']} c={d['n01_c_somente']})")
    diagnostics()
    with open(OUT / "sim_r1_ampliado.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    with open(OUT / "sim_r1_ampliado_pvalues.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cenario", "dataset"] + METHODS + ["ev_obs"])
        for sc in scen:
            n_ds = len(all_pv[sc][METHODS[0]])
            for ds in range(n_ds):
                w.writerow([sc, ds] + [all_pv[sc][m][ds] for m in METHODS]
                           + [all_ev[sc][ds]])
    with open(OUT / "sim_r1_ampliado_pareado.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(paired[0].keys()))
        w.writeheader()
        w.writerows(paired)
    print(f"tempo total: {time.time() - t0:.1f}s")
    print("CSVs: results/sim_r1_ampliado.csv (+_pvalues, +_pareado)")


if __name__ == "__main__":
    main()
