"""Testes de binary.stats — matemática exata e R1 (dados sintéticos)."""
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from binary.stats import (
    PValueLedger, _circular_hits_all_shifts, binomial_pvalue_vs_breakeven,
    bonferroni_adjust, breakeven_p, breakeven_p_all, brier_score,
    calibration_table, effective_n_from_entry_times, effective_sample_size,
    holm_adjust, r1_block_permutation, r1_circular_pvalue, r1_circular_test,
    wilson_interval, wilson_interval_from_p,
)


class TestBreakeven(unittest.TestCase):
    def test_payout_80(self):
        self.assertAlmostEqual(breakeven_p(0.8), 0.5555555556, places=9)

    def test_payout_100_eh_meio(self):
        self.assertAlmostEqual(breakeven_p(1.0), 0.5)

    def test_com_empates(self):
        # w* = (1-t)/(1+payout) = 0,9/1,8 = 0,5
        self.assertAlmostEqual(breakeven_p_all(0.8, 0.1), 0.5)
        self.assertAlmostEqual(breakeven_p_all(0.8, 0.0), breakeven_p(0.8))

    def test_invalido(self):
        with self.assertRaises(ValueError):
            breakeven_p(0)
        with self.assertRaises(ValueError):
            breakeven_p_all(0.8, 1.0)


class TestWilson(unittest.TestCase):
    def test_valor_conhecido_50_de_100(self):
        low, high = wilson_interval(50, 100)
        self.assertAlmostEqual(low, 0.40383, places=4)
        self.assertAlmostEqual(high, 0.59617, places=4)

    def test_from_p_equivale(self):
        self.assertEqual(wilson_interval(50, 100),
                         wilson_interval_from_p(0.5, 100))

    def test_extremos(self):
        low, high = wilson_interval(0, 100)
        self.assertEqual(low, 0.0)
        self.assertGreater(high, 0.0)
        low, high = wilson_interval(100, 100)
        self.assertEqual(high, 1.0)
        self.assertLess(low, 1.0)

    def test_n_eff_menor_alarga_intervalo(self):
        lo1, hi1 = wilson_interval_from_p(0.6, 1000)
        lo2, hi2 = wilson_interval_from_p(0.6, 50)
        self.assertLess(lo2, lo1)
        self.assertGreater(hi2, hi1)


class TestEffectiveSampleSize(unittest.TestCase):
    def test_sobreposicao_14_de_15(self):
        self.assertAlmostEqual(effective_sample_size(1500, 14, 15), 100.0)

    def test_sem_sobreposicao(self):
        self.assertEqual(effective_sample_size(500, 0, 15), 500.0)

    def test_sobreposicao_total(self):
        self.assertEqual(effective_sample_size(500, 15, 15), 1.0)

    def test_nunca_maior_que_n(self):
        for overlap in (0, 1, 5, 14, 20):
            self.assertLessEqual(effective_sample_size(300, overlap, 15), 300)

    def test_teto_trades_por_dia(self):
        # 2880 trades em 1 dia, expiry 15 -> no máx 96 janelas independentes
        self.assertAlmostEqual(
            effective_sample_size(2880, 0, 15, trades_per_day=2880), 96.0)

    def test_guloso_por_entry_times(self):
        entries = [i * 60 for i in range(31)]  # a cada 1 min
        self.assertEqual(effective_n_from_entry_times(entries, 15), 3.0)
        self.assertEqual(effective_n_from_entry_times([], 15), 0.0)


class TestCalibration(unittest.TestCase):
    def test_brier(self):
        self.assertEqual(brier_score([1.0, 0.0], [1, 0]), 0.0)
        self.assertAlmostEqual(brier_score([0.5, 0.5], [1, 0]), 0.25)

    def test_tabela(self):
        probs = [0.05, 0.15, 0.85, 0.95, 1.0]
        outcomes = [0, 0, 1, 1, 1]
        table = calibration_table(probs, outcomes, bins=10)
        self.assertEqual(len(table), 10)
        self.assertEqual(table[0]["n"], 1)
        self.assertEqual(table[0]["observed_rate"], 0.0)
        # última faixa inclui 1,0: 0,95 e 1,0
        self.assertEqual(table[9]["n"], 2)
        self.assertEqual(table[9]["observed_rate"], 1.0)
        # faixa vazia: None, nunca zero inventado
        self.assertEqual(table[5]["n"], 0)
        self.assertIsNone(table[5]["observed_rate"])


class TestMultipleTesting(unittest.TestCase):
    def test_holm_exato(self):
        # ordenados: 0,01*3=0,03; 0,03*2=0,06; 0,04*1=0,04 -> monot. 0,06
        adj = holm_adjust([0.01, 0.04, 0.03])
        self.assertEqual([round(a, 10) for a in adj], [0.03, 0.06, 0.06])

    def test_holm_um_so(self):
        self.assertEqual(holm_adjust([0.04]), [0.04])
        self.assertEqual(holm_adjust([]), [])

    def test_bonferroni(self):
        self.assertEqual(bonferroni_adjust([0.01, 0.5]), [0.02, 1.0])


class TestBinomialVsBreakeven(unittest.TestCase):
    def test_nulo_nao_eh_meio(self):
        # 10/10 acertos, payout 0,8: p = (5/9)^10, não (1/2)^10
        p = binomial_pvalue_vs_breakeven(10, 10, 0.8)
        self.assertAlmostEqual(p, (5 / 9) ** 10, places=12)
        self.assertGreater(p, 0.5 ** 10)

    def test_zero_acertos(self):
        self.assertEqual(binomial_pvalue_vs_breakeven(0, 50, 0.8), 1.0)

    def test_no_breakeven_p_nao_pequeno(self):
        # 56/100 com breakeven 55,56%: nada de significância
        p = binomial_pvalue_vs_breakeven(56, 100, 0.8)
        self.assertGreater(p, 0.3)


class TestR1Circular(unittest.TestCase):
    def test_fft_confere_com_forca_bruta(self):
        rng = np.random.default_rng(7)
        signal = rng.choice([-1, 0, 1], size=37)
        outcome = rng.choice([-1, 0, 1], size=37)
        hits = _circular_hits_all_shifts(signal, outcome)
        for shift in range(37):
            brute = int(np.sum((np.roll(signal, -shift) != 0)
                               & (np.roll(signal, -shift) == outcome)))
            self.assertEqual(int(hits[shift]), brute)

    def test_sinal_perfeito_p_pequeno(self):
        rng = np.random.default_rng(123)
        outcome = rng.choice([-1, 1], size=120)
        p = r1_circular_pvalue(outcome.copy(), outcome, n_sims=999, seed=42)
        self.assertLessEqual(p, 0.002)

    def test_sinal_aleatorio_p_nao_pequeno(self):
        rng = np.random.default_rng(2024)
        outcome = rng.choice([-1, 1], size=200)
        signal = rng.choice([-1, 1], size=200)
        p = r1_circular_pvalue(signal, outcome, n_sims=999, seed=42)
        self.assertGreater(p, 0.05)

    def test_detalhes_e_reprodutibilidade(self):
        rng = np.random.default_rng(5)
        outcome = rng.choice([-1, 0, 1], size=80)
        signal = rng.choice([-1, 0, 1], size=80)
        a = r1_circular_test(signal, outcome, n_sims=499, seed=1)
        b = r1_circular_test(signal, outcome, n_sims=499, seed=1)
        self.assertEqual(a, b)
        self.assertEqual(a["method"], "r1_circular_shift")

    def test_blocos_dia_sinal_perfeito(self):
        rng = np.random.default_rng(99)
        days, outcome = [], []
        for d in range(20):
            outcome.extend(rng.choice([-1, 1], size=30).tolist())
            days.extend([d] * 30)
        outcome = np.array(outcome)
        p = r1_block_permutation(outcome.copy(), outcome, days,
                                 n_sims=999, seed=42)
        self.assertLessEqual(p, 0.01)

    def test_blocos_dia_exige_dois_dias(self):
        with self.assertRaises(ValueError):
            r1_block_permutation([1, -1, 1], [1, -1, 1], [0, 0, 0])


class TestPValueLedger(unittest.TestCase):
    def test_append_verify_e_familia(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = PValueLedger(Path(tmp) / "pvalues.jsonl")
            self.assertTrue(ledger.verify())  # arquivo ausente
            r0 = ledger.append("hipótese A", "r1_circular_shift", 0.03,
                               context={"n": 100},
                               timestamp="2026-12-11T00:00:00+00:00")
            r1 = ledger.append("hipótese B", "binomial_vs_breakeven", 0.40,
                               timestamp="2026-12-11T00:01:00+00:00")
            self.assertEqual(r0["seq"], 0)
            self.assertEqual(r1["prev_hash"], r0["hash"])
            self.assertTrue(ledger.verify())
            self.assertEqual(ledger.pvalues(), [0.03, 0.40])

    def test_adulteracao_detectada_e_append_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pvalues.jsonl"
            ledger = PValueLedger(path)
            ledger.append("A", "r1", 0.03, timestamp="t0")
            ledger.append("B", "r1", 0.50, timestamp="t1")
            lines = path.read_text(encoding="utf-8").splitlines()
            rec = json.loads(lines[0])
            rec["p_value"] = 0.001  # "melhorar" o p depois do fato
            lines[0] = json.dumps(rec)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(ledger.verify())
            with self.assertRaises(ValueError):
                ledger.append("C", "r1", 0.02, timestamp="t2")

    def test_remocao_detectada(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pvalues.jsonl"
            ledger = PValueLedger(path)
            for i in range(3):
                ledger.append(f"H{i}", "r1", 0.1 * (i + 1), timestamp=f"t{i}")
            lines = path.read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join([lines[0], lines[2]]) + "\n",
                            encoding="utf-8")
            self.assertFalse(ledger.verify())


if __name__ == "__main__":
    unittest.main()
