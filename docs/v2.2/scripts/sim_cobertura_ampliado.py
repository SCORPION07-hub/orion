#!/usr/bin/env python3
"""Adendo V2.2 — Especialista 3: cobertura do BB dia — investigacao da
divergencia 0,888/0,908 (V2.1) vs 0,855 (V2) + re-verificacao.

CONTEXTO DA DIVERGENCIA (corrigir o pareamento antes de investigar):
a V2 §4.3, tabela do piloto, regista BB dia = 0,855 no Cenario A
(BM puro, R=200, 30 dias, IC 90% de p_cond, largura 0,0256 em p) e
0,860 no Cenario B (drift por regime). A V2.1, re-executando o piloto,
obteve BB dia S0 = 0,908 e S3 = 0,888 (R=500). O numero "0,888" da
tarefa e o S3 da V2.1 — NAO ha numero S3 na V2 para comparar; o par
correto e S0 0,908 vs 0,855 (Cenario A), e S3 0,888 vs Cenario B 0,860
e apenas aproximado (cenarios diferentes: S3 tem EV=0 com drift
constante; o Cenario B tem drift por regime com p marginal 0,5).
Este script investiga AMBOS os pares.

HIPOTESES TESTADAS POR EXECUCAO (todas sobre S0 e S3, T=30d, IC 90%):
  H1 ruido Monte Carlo: R=200 (V2) tem EP ~2,5 pp; R=500 (V2.1),
       ~1,34 pp. A diferenca 5,3 pp e 1,87 EP combinados — ver parte
       analitica. Teste: R=2000 com a implementacao V2.1 (estimativa
       apertada da cobertura VERDADEIRA dessa implementacao) +
       varredura de sementes mestras {7,8,11,13,21} a R=500 (dispersao
       das estimativas) + cobertura dos primeiros 200 replicas do
       R=500 (o que um R=200 veria).
  H2 n_resamples: 2000 (V2 e V2.1) vs 10.000 vs 200.
  H3 metodo de IC do bootstrap: percentil simples (V2.1) vs BCa vs
       basico (pivotal). A V2 nao regista qual usou.
  H4 unidade reamostrada: pares (soma, contagem) por bloco (V2.1) vs
       medias de bloco com peso igual (ignora contagens).
  H5 definicao de bloco: tempo de ENTRADA (V2.1; V2 §4.2.1 C4 exige
       entrada) vs tempo de EXPIRACAO (bloco de t+D).
  H6 semente: varredura de sementes (H1) cobre-a; nenhuma hipotese de
       implementacao precisa de semente para explicar 5,3 pp se H1
       bastar — o criterio de decisao esta em §5 do rascunho.

REPRODUTIBILIDADE: a variante "base" replica a V2.1 EXATAMENTE
(mesmo consumo de RNG por replica: rng continua de gen_price para o
bootstrap; seeds 7 + 1000*s_idx + r) — deve reproduzir S0 0,908 e
S3 0,888 a R=500. As restantes variantes usam RNGs proprios,
derivados de (seed_mestra, variante, replica), sem perturbar o fluxo
da base, sobre as MESMAS series de preco (comparacoes pareadas).

Geradores: copiados da V2.1 (sim_cobertura_piloto.py): S0 (mu=0,
EV=-0,10), S3 (mu tal que p=1/1,8, EV=0). CALL a cada minuto,
expiracao 15 min, payout q=0,80 fixo.

Uso:
    ~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_cobertura_ampliado.py
Saidas: docs/v2.2/results/sim_cobertura_ampliado.csv (+_detalhe,
+_analitico). Seeds: mestra 7 (base) + varredura {8,11,13,21}.
"""
import csv
import math
import time
from pathlib import Path
from statistics import NormalDist

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 7
T_DAYS = 30
T = T_DAYS * 1440
D = 15
Q = 0.80
N_RESAMPLES = 2000
Z90 = 1.6448536269514722
ND = NormalDist()

# variantes: (codigo, rotulo)
VARIANTS = [
    (0, "base_percentil_soma-contagem_entrada_R2000"),  # placeholder; ver run()
]


def mu_for_p(p):
    return ND.inv_cdf(p) / math.sqrt(D)


def gen_price(scenario, rng):
    if scenario == "S0":
        inc = rng.standard_normal(T)
        return inc, -0.10
    if scenario == "S3":
        p = 1 / 1.8
        mu = mu_for_p(p)
        inc = rng.standard_normal(T) + mu
        return inc, p * (1 + Q) - 1
    raise ValueError(scenario)


def outcomes(inc):
    price = np.concatenate([[0.0], np.cumsum(inc)])
    s = price[D:T] - price[:T - D]
    return (s > 0).astype(float)


def block_sums(values, block_id, n_blocks):
    sums = np.bincount(block_id, weights=values, minlength=n_blocks)
    cnts = np.bincount(block_id, minlength=n_blocks).astype(float)
    return sums, cnts


def boot_means(sums, cnts, rng, n_resamples):
    B = len(sums)
    idx = rng.integers(0, B, size=(n_resamples, B))
    s = sums[idx].sum(axis=1)
    c = cnts[idx].sum(axis=1)
    return s / np.maximum(c, 1)


def ci_percentil(means, lo_q=5, hi_q=95):
    return float(np.percentile(means, lo_q)), float(np.percentile(means, hi_q))


def ci_basic(means, obs):
    lo_b, hi_b = np.percentile(means, [5, 95])
    return float(2 * obs - hi_b), float(2 * obs - lo_b)


def ci_bca(means, obs, sums, cnts):
    """BCa com jackknife por blocos (B=30)."""
    B = len(sums)
    tot_s, tot_c = sums.sum(), cnts.sum()
    jack = (tot_s - sums) / np.maximum(tot_c - cnts, 1)
    m_jack = jack.mean()
    num = float(np.sum((m_jack - jack) ** 3))
    den = 6.0 * (float(np.sum((m_jack - jack) ** 2)) ** 1.5)
    a = num / den if den != 0 else 0.0
    z0 = ND.inv_cdf(float(np.mean(means < obs)))
    z1, z2 = ND.inv_cdf(0.05), ND.inv_cdf(0.95)
    a1 = ND.cdf(z0 + (z0 + z1) / (1 - a * (z0 + z1)))
    a2 = ND.cdf(z0 + (z0 + z2) / (1 - a * (z0 + z2)))
    a1 = min(max(a1, 1e-6), 1 - 1e-6)
    a2 = min(max(a2, 1e-6), 1 - 1e-6)
    return (float(np.percentile(means, 100 * a1)),
            float(np.percentile(means, 100 * a2)))


def ci_equal_weight_means(sums, cnts, rng, n_resamples):
    means_blk = sums / np.maximum(cnts, 1)
    B = len(means_blk)
    idx = rng.integers(0, B, size=(n_resamples, B))
    m = means_blk[idx].mean(axis=1)
    return ci_percentil(m)


def variant_rng(seed_master, code, r):
    s = (int(seed_master) * 100000 + int(code) * 1000 + int(r)) % (2 ** 32)
    return np.random.default_rng(s)


def run_config(scenario, s_idx, seed_master, R, variants, detail_rows):
    """Uma configuracao (cenario, semente, R): gera R series de preco e
    aplica cada variante. Devolve linhas-resumo por variante.

    variants: lista de (code, nome, kwargs). code 0 = base V2.1 exata
    (usa o rng da replica, fluxo continuado)."""
    n_trades = T - D
    t = np.arange(n_trades)
    bid_entrada = (t // 1440, T_DAYS)
    bid_expiracao = ((t + D) // 1440, T_DAYS)
    res = {name: {"cobre": 0, "fp": 0, "larg": []} for _, name, _ in variants}
    first200 = {name: {"cobre": 0, "n": 0} for _, name, _ in variants}
    for r in range(R):
        rng = np.random.default_rng(seed_master + 1000 * s_idx + r)
        inc, ev_true = gen_price(scenario, rng)
        w = outcomes(inc)
        ret = np.where(w > 0, Q, -1.0)
        ev_hat = float(ret.mean())
        sums_e, cnts_e = block_sums(ret, *bid_entrada)
        sums_x, cnts_x = block_sums(ret, *bid_expiracao)
        for code, name, kw in variants:
            kind = kw["kind"]
            if code == 0:
                rng_v = rng  # fluxo continuado: identico a V2.1
            else:
                rng_v = variant_rng(seed_master, code, r)
            nrs = kw.get("n_resamples", N_RESAMPLES)
            if kind == "percentil":
                means = boot_means(sums_e, cnts_e, rng_v, nrs)
                lo, hi = ci_percentil(means)
            elif kind == "bca":
                means = boot_means(sums_e, cnts_e, rng_v, nrs)
                lo, hi = ci_bca(means, ev_hat, sums_e, cnts_e)
            elif kind == "basic":
                means = boot_means(sums_e, cnts_e, rng_v, nrs)
                lo, hi = ci_basic(means, ev_hat)
            elif kind == "equal_weight":
                lo, hi = ci_equal_weight_means(sums_e, cnts_e, rng_v, nrs)
            elif kind == "expiracao":
                means = boot_means(sums_x, cnts_x, rng_v, nrs)
                lo, hi = ci_percentil(means)
            else:
                raise ValueError(kind)
            cobre = int(lo <= ev_true <= hi)
            fp = int(lo > 0)
            res[name]["cobre"] += cobre
            res[name]["fp"] += fp
            res[name]["larg"].append(hi - lo)
            if r < 200:
                first200[name]["cobre"] += cobre
                first200[name]["n"] += 1
            detail_rows.append({"cenario": scenario, "seed_mestra": seed_master,
                                "R_config": R, "replica": r, "variante": name,
                                "cobre": cobre, "fp": fp, "largura": hi - lo,
                                "ev_hat": ev_hat, "ev_true": ev_true})
    rows = []
    for _, name, _ in variants:
        v = res[name]
        row = {"cenario": scenario, "variante": name, "seed_mestra": seed_master,
               "R": R, "cobertura": v["cobre"] / R,
               "falso_positivo": v["fp"] / R,
               "largura_media": float(np.mean(v["larg"])),
               "ev_true": ev_true,
               "cobertura_primeiros_200": (first200[name]["cobre"] / 200
                                           if R >= 200 else float("nan"))}
        rows.append(row)
    return rows


# ---------------- parte analitica ----------------

def binom_pmf(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def binom_cdf(n, k, p):
    return sum(binom_pmf(n, i, p) for i in range(0, k + 1))


def analytic_rows():
    """Probabilidades exatas (binomial) e teste de duas proporcoes para
    os pares em disputa. Nao dependem de simulacao."""
    rows = []
    # H1a: se a cobertura verdadeira da implementacao V2.1 fosse 0,90,
    # qual a P de um piloto R=200 observar <= 0,855 (171/200)?
    rows.append({"analise": "H1a: P(X<=171/200 | p_verd=0.90)",
                 "valor": binom_cdf(200, 171, 0.90),
                 "nota": "171/200=0,855; se p_verd=0,90, ver <=0,855 tem "
                         "prob. 2,7% (unilateral) — invulgar, nao impossivel"})
    # H1b: e se p_verd=0,908 (estimativa V2.1 S0)?
    rows.append({"analise": "H1b: P(X<=171/200 | p_verd=0.908)",
                 "valor": binom_cdf(200, 171, 0.908),
                 "nota": "prob. 0,98% — ver 0,855 num R=200 seria muito "
                         "invulgar se a cobertura verdadeira fosse 0,908"})
    # H1c: P de R=500 observar >= 0,908 (454/500) se p_verd=0,855?
    rows.append({"analise": "H1c: P(X>=454/500 | p_verd=0.855)",
                 "valor": 1 - binom_cdf(500, 453, 0.855),
                 "nota": "se a V2 estivesse certa (0,855), a V2.1 ver "
                         "0,908 tem prob. 0,02%"})
    # H1d: teste de duas proporcoes 454/500 vs 171/200
    p1, n1, p2, n2 = 454 / 500, 500, 171 / 200, 200
    pp = (454 + 171) / (500 + 200)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    p_two = 2 * (1 - ND.cdf(abs(z)))
    rows.append({"analise": "H1d: duas proporcoes 0,908 (454/500) vs 0,855 (171/200)",
                 "valor": p_two,
                 "nota": f"z={z:.2f} (EP agrupado); p bilateral={p_two:.4f}; "
                         f"EP nao-agrupado = "
                         f"{math.sqrt(0.908*0.092/500 + 0.855*0.145/200):.4f} "
                         f"(5,3 pp = 1,89 EP nao-agrupados)"})
    # H1f/H1g: com a estimativa apertada desta missao (R=2000: 0,890),
    # a distancia ao piloto encolhe para 3,5 pp.
    rows.append({"analise": "H1f: P(X<=171/200 | p_verd=0.890)",
                 "valor": binom_cdf(200, 171, 0.890),
                 "nota": "0,890 e a cobertura base R=2000 desta missao; "
                         "ver <=0,855 num R=200 tem prob. 7,1% — ruido "
                         "plausivel, nao explicacao provada"})
    p1, n1, p2, n2 = 1780 / 2000, 2000, 171 / 200, 200
    pp = (1780 + 171) / (2000 + 200)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    p_two = 2 * (1 - ND.cdf(abs(z)))
    rows.append({"analise": "H1g: duas proporcoes 0,890 (1780/2000) vs 0,855 (171/200)",
                 "valor": p_two,
                 "nota": f"z={z:.2f}; p bilateral={p_two:.4f} — com R=2000 "
                         f"a diferenca deixa de ser significativa a 5%"})
    # H1e: o mesmo para S3 0,888 (444/500) vs Cenario B 0,860 (172/200)
    p1, n1, p2, n2 = 444 / 500, 500, 172 / 200, 200
    pp = (444 + 172) / (500 + 200)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    p_two = 2 * (1 - ND.cdf(abs(z)))
    rows.append({"analise": "H1e: duas proporcoes S3 0,888 (444/500) vs Cen.B 0,860 (172/200)",
                 "valor": p_two,
                 "nota": f"z={z:.2f}; p bilateral={p_two:.4f} — cenarios "
                         f"diferentes, comparacao apenas indicativa"})
    # EP de cada estimativa
    for lab, p, n in [("EP S0 V2.1 (0,908; R=500)", 0.908, 500),
                      ("EP piloto V2 (0,855; R=200)", 0.855, 200),
                      ("EP S3 V2.1 (0,888; R=500)", 0.888, 500)]:
        rows.append({"analise": lab, "valor": math.sqrt(p * (1 - p) / n),
                     "nota": "erro padrao binomial da cobertura"})
    return rows


def main():
    t0 = time.time()
    print(f"sim_cobertura_ampliado.py — seed base {SEED} — T={T_DAYS}d "
          f"IC90% BB dia — variantes: percentil/base, BCa, basico, "
          f"peso-igual, expiracao, n_resamples")
    detail_rows, all_rows = [], []
    base_variants = [
        (0, "base_percentil", {"kind": "percentil", "n_resamples": 2000}),
        (1, "bca", {"kind": "bca", "n_resamples": 2000}),
        (2, "basic_pivotal", {"kind": "basic", "n_resamples": 2000}),
        (3, "equal_weight_means", {"kind": "equal_weight", "n_resamples": 2000}),
        (4, "bloco_expiracao", {"kind": "expiracao", "n_resamples": 2000}),
        (5, "percentil_nres200", {"kind": "percentil", "n_resamples": 200}),
        (6, "percentil_nres10000", {"kind": "percentil", "n_resamples": 10000}),
    ]
    # B0/B2: base R=2000 (replicas 0-499 identicas a V2.1) + variantes, S0 e S3
    for i, sc in enumerate(["S0", "S3"]):
        print(f"--- {sc} base R=2000 seed 7 ({time.time() - t0:.0f}s) ---")
        rows = run_config(sc, i, SEED, 2000, base_variants, detail_rows)
        all_rows.extend(rows)
        for row in rows:
            print(f"  {row['variante']:22s} cob={row['cobertura']:.3f} "
                  f"(1os200={row['cobertura_primeiros_200']:.3f}) "
                  f"FP={row['falso_positivo']:.3f} larg={row['largura_media']:.4f}")
    # B3: varredura de sementes, R=500, so base + BCa (as candidatas a explicar)
    sweep_variants = [
        (0, "base_percentil", {"kind": "percentil", "n_resamples": 2000}),
        (1, "bca", {"kind": "bca", "n_resamples": 2000}),
    ]
    for seed_m in [8, 11, 13, 21]:
        for i, sc in enumerate(["S0", "S3"]):
            rows = run_config(sc, i, seed_m, 500, sweep_variants, detail_rows)
            all_rows.extend(rows)
            print(f"--- {sc} seed {seed_m} R=500 ({time.time() - t0:.0f}s): " +
                  " ".join(f"{r['variante']}={r['cobertura']:.3f}"
                           for r in rows))
    with open(OUT / "sim_cobertura_ampliado.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    with open(OUT / "sim_cobertura_ampliado_detalhe.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(detail_rows[0].keys()))
        w.writeheader()
        w.writerows(detail_rows)
    arows = analytic_rows()
    with open(OUT / "sim_cobertura_ampliado_analitico.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(arows[0].keys()))
        w.writeheader()
        w.writerows(arows)
    for r in arows:
        print(f"[analitico] {r['analise']}: {r['valor']:.4f} — {r['nota']}")
    print(f"tempo total: {time.time() - t0:.1f}s")
    print("CSVs: results/sim_cobertura_ampliado.csv (+_detalhe, +_analitico)")


if __name__ == "__main__":
    main()
