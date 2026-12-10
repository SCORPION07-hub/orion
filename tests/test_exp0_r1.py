"""Testes do benchmark R1 — EXP-0 (só especificação, dados sintéticos).

R1 não é executado contra estratégias reais na EXP-0. Estes testes
só preparam a especificação e a reprodutibilidade.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.r1 import generate_random_entries, r1_pvalue


class TestR1Generation(unittest.TestCase):
    def test_reproducible_with_fixed_seed(self):
        a = generate_random_entries(500, [10, 20, 15, 5, 30], seed=42)
        b = generate_random_entries(500, [10, 20, 15, 5, 30], seed=42)
        self.assertEqual(a, b)

    def test_durations_preserved(self):
        durations = [10, 20, 15, 5, 30]
        entries = generate_random_entries(500, durations, seed=7)
        self.assertEqual(len(entries), len(durations))
        got = sorted(e - s for s, e in entries)
        self.assertEqual(got, sorted(durations))

    def test_no_overlap(self):
        entries = generate_random_entries(500, [10, 20, 15, 5, 30], seed=7)
        occupied = set()
        for start, end in entries:
            for i in range(start, end):
                self.assertNotIn(i, occupied)
                occupied.add(i)

    def test_sorted_and_within_bounds(self):
        entries = generate_random_entries(500, [10, 20], seed=1)
        self.assertEqual(entries, sorted(entries))
        for start, end in entries:
            self.assertGreaterEqual(start, 0)
            self.assertLessEqual(end, 500)

    def test_impossible_raises(self):
        with self.assertRaises(ValueError):
            generate_random_entries(10, [8, 8], seed=1)

    def test_dense_case_always_fits(self):
        # Ocupação densa (pegadas 31×3 = 93 de 100 linhas): o sorteio
        # sequencial ganancioso podia falhar aqui mesmo havendo
        # encaixe; a composição aleatória sempre encaixa quando a
        # soma das pegadas <= n_rows.
        for seed in range(20):
            entries = generate_random_entries(
                100, [30, 30, 30], seed=seed)
            self.assertEqual(len(entries), 3)
            got = sorted(e - s for s, e in entries)
            self.assertEqual(got, [30, 30, 30])
            for start, end in entries:
                self.assertGreaterEqual(start, 0)
                self.assertLessEqual(end, 99)

    def test_exactly_full(self):
        # Pegadas 21 + 26 + 16 = 63 = n_rows: os trades preenchem
        # [0, 63) sem folga; a ordem é embaralhada, então só o
        # conjunto das durações e a cobertura total são fixos.
        entries = generate_random_entries(63, [20, 25, 15], seed=3)
        self.assertEqual(sorted(e - s for s, e in entries), [15, 20, 25])
        self.assertEqual(entries[0][0], 0)
        self.assertEqual(entries[-1][1], 62)
        for (s1, e1), (s2, _) in zip(entries, entries[1:]):
            self.assertEqual(e1 + 1, s2)

    def test_empty_durations(self):
        self.assertEqual(generate_random_entries(100, [], seed=1), [])

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            generate_random_entries(0, [5], seed=1)
        with self.assertRaises(ValueError):
            generate_random_entries(100, [0], seed=1)


class TestR1PValue(unittest.TestCase):
    def test_pvalue_formula(self):
        # 2 de 4 simulações >= observado -> (1+2)/(1+4) = 0,6.
        self.assertAlmostEqual(
            r1_pvalue(0.01, [0.02, 0.005, 0.01, -0.01]), 0.6)

    def test_pvalue_never_zero(self):
        # p = (1 + count) / (1 + total): nunca é zero (mínimo 1/(1+n));
        # pode ser 1,0 quando todas as simulações superam o observado.
        self.assertGreater(r1_pvalue(0.05, [0.01, 0.02]), 0.0)
        self.assertLessEqual(r1_pvalue(-0.05, [0.01, 0.02]), 1.0)
        self.assertEqual(r1_pvalue(-0.05, [0.01, 0.02]), 1.0)

    def test_pvalue_empty_raises(self):
        with self.assertRaises(ValueError):
            r1_pvalue(0.01, [])


if __name__ == "__main__":
    unittest.main()
