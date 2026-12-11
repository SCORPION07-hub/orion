"""Testes do bootstrap em blocos — EXP-0 (só especificação, dados sintéticos).

O bootstrap de estratégias não é executado na EXP-0. Estes testes só
preparam a especificação e o teste técnico com dados sintéticos.
"""
import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.bootstrap import block_bootstrap_expectancy


def _synthetic(n_months=12, per_month=5):
    """Trades sintéticos: 12 meses, 5 trades por mês, retornos fixos."""
    returns = []
    months = []
    for m in range(n_months):
        for i in range(per_month):
            returns.append(0.01 * (1 if (i + m) % 2 == 0 else -1))
            months.append(f"2025-{m + 1:02d}")
    return returns, months


def _sha256_result(result: dict) -> str:
    """sha256 do JSON canônico do resultado (chaves ordenadas)."""
    return hashlib.sha256(
        json.dumps(result, sort_keys=True).encode()).hexdigest()


# M13: saída fixada da configuração de produção (seed 7, 10.000
# resamples) sobre os dados sintéticos de _synthetic(). Qualquer
# mudança legítima de algoritmo exige atualização deliberada deste
# valor — nunca silenciosa.
SHA256_PRODUCAO = ("91607e09293753bdf7b7d7ddd23d79c3f1936dbc7c32957b8a6"
                     "bd17569f730ae")


class TestBlockBootstrap(unittest.TestCase):
    def test_reproducible_with_fixed_seed(self):
        returns, months = _synthetic()
        a = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                       seed=42)
        b = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                       seed=42)
        self.assertEqual(a, b)

    def test_ci_bounds_ordered(self):
        returns, months = _synthetic()
        res = block_bootstrap_expectancy(returns, months, n_resamples=500,
                                         seed=1)
        self.assertLessEqual(res["ci_low"], res["ci_high"])
        self.assertEqual(res["n_months"], 12)
        self.assertEqual(res["n_resamples"], 500)
        self.assertEqual(res["ci"], 0.90)

    def test_observed_expectancy_is_mean(self):
        returns, months = _synthetic()
        res = block_bootstrap_expectancy(returns, months, n_resamples=50,
                                         seed=1)
        expected = sum(returns) / len(returns)
        self.assertAlmostEqual(res["observed_expectancy"], expected)

    def test_positive_returns_ci_above_zero(self):
        returns = [0.02] * 60
        months = [f"2025-{m + 1:02d}" for m in range(12) for _ in range(5)]
        res = block_bootstrap_expectancy(returns, months, n_resamples=200,
                                         seed=3)
        self.assertGreater(res["ci_low"], 0.0)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([], [])
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([0.01], ["2025-01", "2025-02"])
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy([0.01], ["2025-01"], ci=1.0)

    def test_fewer_than_12_months_raises(self):
        # Mínimo de 12 meses completos (Atlas): 1 mês colapsa o IC.
        returns, months = _synthetic(n_months=1)
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy(returns, months, n_resamples=50,
                                       seed=1)
        returns, months = _synthetic(n_months=11)
        with self.assertRaises(ValueError):
            block_bootstrap_expectancy(returns, months, n_resamples=50,
                                       seed=1)

    def test_12_months_runs(self):
        returns, months = _synthetic(n_months=12)
        res = block_bootstrap_expectancy(returns, months, n_resamples=50,
                                         seed=1)
        self.assertEqual(res["n_months"], 12)


class TestDeterminismoProducao(unittest.TestCase):
    """M13 — regressão de determinismo do bootstrap (I-19).

    Configuração de produção do lab (``LabConfig``: seed 7, 10.000
    resamples): duas execuções no mesmo processo e em processos
    separados (``PYTHONHASHSEED=0`` e ``12345``) produzem dicts
    idênticos e o mesmo sha256, fixado aqui. É o teste (b) da Fase 4
    §4.1.3 (C20) — um só teste, sem duplicata com o B5.
    """

    def test_determinismo_config_producao(self):
        returns, months = _synthetic()
        a = block_bootstrap_expectancy(returns, months,
                                       n_resamples=10000, seed=7)
        b = block_bootstrap_expectancy(returns, months,
                                       n_resamples=10000, seed=7)
        self.assertEqual(a, b)
        self.assertEqual(a["seed"], 7)
        self.assertEqual(a["n_resamples"], 10000)
        self.assertEqual(_sha256_result(a), SHA256_PRODUCAO)

    def test_determinismo_entre_processos(self):
        # Mesmo cálculo em dois processos com PYTHONHASHSEED
        # distintos: o hash tem de ser idêntico (e igual ao fixado).
        code = (
            "import hashlib, json, sys; "
            f"sys.path.insert(0, {str(PROJECT_ROOT)!r}); "
            "from strategies.bootstrap import "
            "block_bootstrap_expectancy; "
            "returns = []; months = []; "
            "[(returns.append(0.01 * (1 if (i + m) % 2 == 0 else -1)), "
            "months.append(f'2025-{m + 1:02d}')) "
            "for m in range(12) for i in range(5)]; "
            "r = block_bootstrap_expectancy(returns, months, "
            "n_resamples=10000, seed=7); "
            "print(hashlib.sha256(json.dumps(r, sort_keys=True)"
            ".encode()).hexdigest())"
        )
        hashes = []
        for seed in ("0", "12345"):
            env = dict(os.environ)
            env["PYTHONHASHSEED"] = seed
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True, text=True, env=env, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            hashes.append(proc.stdout.strip())
        self.assertEqual(hashes[0], hashes[1])
        self.assertEqual(hashes[0], SHA256_PRODUCAO)


if __name__ == "__main__":
    unittest.main()
