"""Estudo de cobertura do bootstrap do spot (I-69, D-X19).

Pergunta: o IC de 90% de ``strategies.bootstrap.block_bootstrap_expectancy``
(o bootstrap do spot, usado pelo lab) cobre o valor verdadeiro em ~90%
das repetições? A auditoria testou a hipótese S4 sem falha catastrófica,
mas a cobertura nunca foi demonstrada — este estudo a mede por
simulação controlada, com distribuições conhecidas (média verdadeira
conhecida) e o resultado reportado honestamente, seja ele qual for.

Uso: python3 scripts/estudo_cobertura_bootstrap.py
Saída: tabela por cenário + cobertura global. Parâmetros padrão:
200 repetições por cenário, 1.000 reamostragens por IC, IC 90%,
semente fixa (determinístico — mesma semente, mesmo resultado).

Cenários (todos com 5 trades/mês, salvo indicação):
- normal_positiva: N(mu=0,01, sigma=0,05), 24 meses (verdade +0,01).
- normal_zero: N(mu=0, sigma=0,05), 24 meses (verdade 0 — fronteira).
- normal_negativa: N(mu=-0,01, sigma=0,05), 24 meses (verdade -0,01).
- assimetrica: mistura 90% N(-0,02, 0,03) + 10% N(+0,15, 0,05),
  24 meses (verdade -0,003 — cauda pesada à direita, como retornos).
- poucos_meses_12: N(mu=0,01, sigma=0,05), 12 meses x 10 trades/mês
  (fronteira de validade do bootstrap, MIN_MONTHS=12).

Nenhum acesso a dados reais, holdout ou banco — só simulação.
"""
import random
import statistics
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from strategies.bootstrap import MIN_MONTHS, block_bootstrap_expectancy

CI = 0.90
DEFAULT_SEED = 20261211
DEFAULT_N_REPS = 200
DEFAULT_N_RESAMPLES = 1000

# true_mean: média verdadeira da distribuição (conhecida).
SCENARIOS = {
    "normal_positiva": {
        "kind": "normal", "mu": 0.01, "sigma": 0.05,
        "n_months": 24, "trades_per_month": 5, "true_mean": 0.01,
    },
    "normal_zero": {
        "kind": "normal", "mu": 0.0, "sigma": 0.05,
        "n_months": 24, "trades_per_month": 5, "true_mean": 0.0,
    },
    "normal_negativa": {
        "kind": "normal", "mu": -0.01, "sigma": 0.05,
        "n_months": 24, "trades_per_month": 5, "true_mean": -0.01,
    },
    "assimetrica": {
        "kind": "mixture",
        "components": [(0.9, -0.02, 0.03), (0.1, 0.15, 0.05)],
        "n_months": 24, "trades_per_month": 5, "true_mean": -0.003,
    },
    "poucos_meses_12": {
        "kind": "normal", "mu": 0.01, "sigma": 0.05,
        "n_months": 12, "trades_per_month": 10, "true_mean": 0.01,
    },
}


def _true_mean_mixture(components):
    return sum(p * mu for p, mu, _ in components)


def _generate_returns(spec, rng):
    """Retornos sintéticos + meses (``YYYY-MM`` distintos)."""
    returns, months = [], []
    for m in range(spec["n_months"]):
        month = f"{2024 + m // 12:04d}-{m % 12 + 1:02d}"
        for _ in range(spec["trades_per_month"]):
            if spec["kind"] == "normal":
                value = rng.gauss(spec["mu"], spec["sigma"])
            elif spec["kind"] == "mixture":
                pick = rng.random()
                acc = 0.0
                value = None
                for p, mu, sigma in spec["components"]:
                    acc += p
                    if pick <= acc:
                        value = rng.gauss(mu, sigma)
                        break
                if value is None:  # arredondamento: última componente
                    _, mu, sigma = spec["components"][-1]
                    value = rng.gauss(mu, sigma)
            else:  # pragma: no cover - cenário inválido não chega aqui
                raise ValueError(f"kind desconhecido: {spec['kind']!r}")
            returns.append(value)
            months.append(month)
    return returns, months


def run_coverage_study(n_reps=DEFAULT_N_REPS,
                       n_resamples=DEFAULT_N_RESAMPLES, seed=DEFAULT_SEED,
                       scenarios=None, ci=CI):
    """Mede a cobertura empírica do IC do bootstrap do spot.

    Para cada cenário e cada repetição: gera trades de distribuição
    conhecida, calcula o IC com ``block_bootstrap_expectancy`` (o
    bootstrap do spot, sem reimplementação) e conta se o IC contém
    a média verdadeira. Devolve dict com os parâmetros e, por
    cenário, ``coverage`` (fração de acertos), ``n``, ``true_mean``,
    ``mean_width`` (largura média do IC) e ``mean_observed``
    (expectância observada média). Determinístico na semente.
    """
    names = list(scenarios) if scenarios is not None \
        else sorted(SCENARIOS)
    for name in names:
        if name not in SCENARIOS:
            raise ValueError(
                f"cenário desconhecido: {name!r} "
                f"(conhecidos: {sorted(SCENARIOS)})")
    rows = []
    for name in names:
        spec = SCENARIOS[name]
        assert spec["n_months"] >= MIN_MONTHS
        hits = 0
        widths = []
        observeds = []
        for rep in range(int(n_reps)):
            # Deslocamento por cenário via crc32 (estável entre
            # processos — hash() de str é aleatório por processo e
            # quebraria a reprodutibilidade do estudo).
            offset = zlib.crc32(name.encode("utf-8")) % 1000
            rng = random.Random(int(seed) + 100003 * rep + offset)
            returns, months = _generate_returns(spec, rng)
            result = block_bootstrap_expectancy(
                returns, months, n_resamples=int(n_resamples),
                seed=int(seed) + rep, ci=ci)
            true_mean = spec["true_mean"]
            if result["ci_low"] <= true_mean <= result["ci_high"]:
                hits += 1
            widths.append(result["ci_high"] - result["ci_low"])
            observeds.append(result["observed_expectancy"])
        rows.append({
            "name": name,
            "true_mean": spec["true_mean"],
            "n_months": spec["n_months"],
            "trades_per_month": spec["trades_per_month"],
            "n": int(n_reps),
            "coverage": hits / int(n_reps),
            "mean_width": statistics.mean(widths),
            "mean_observed": statistics.mean(observeds),
        })
    return {
        "seed": int(seed),
        "n_reps": int(n_reps),
        "n_resamples": int(n_resamples),
        "ci": ci,
        "scenarios": rows,
    }


def main():
    result = run_coverage_study()
    print("Cobertura empírica do IC de "
          f"{result['ci'] * 100:.0f}% do bootstrap do spot (I-69)")
    print(f"repetições/cenário: {result['n_reps']} | reamostragens: "
          f"{result['n_resamples']} | semente: {result['seed']}")
    print()
    print(f"{'cenário':<18} {'verdade':>8} {'meses':>6} "
          f"{'n':>4} {'cobertura':>10} {'largura média':>14}")
    total_hits = 0
    total_n = 0
    for row in result["scenarios"]:
        print(f"{row['name']:<18} {row['true_mean']:>8.3f} "
              f"{row['n_months']:>6} {row['n']:>4} "
              f"{row['coverage']:>10.3f} {row['mean_width']:>14.4f}")
        total_hits += row["coverage"] * row["n"]
        total_n += row["n"]
    print()
    print(f"Cobertura global: {total_hits / total_n:.3f} "
          f"({int(total_hits)}/{total_n}) — nominal: {result['ci']:.2f}")
    return result


if __name__ == "__main__":
    main()
