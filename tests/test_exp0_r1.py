"""Testes do benchmark R1 — EXP-0 (só especificação, dados sintéticos).

R1 não é executado contra estratégias reais na EXP-0. Estes testes
só preparam a especificação e a reprodutibilidade.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.r1 import (
    DEFAULT_N_SIMS,
    generate_random_entries,
    k_max_no_limiar,
    m_max_por_marco,
    piso_r1,
    r1_pvalue,
    r1_pvalue_corrigido,
)


class TestA7Piso(unittest.TestCase):
    """A7-1 (Fase 3 Etapa 2, P-13/P-14): N=100.000 torna o A7
    satisfazível nos dois marcos com a família atual (m=14/15).

    Menor p corrigido alcançável = piso × 2m, com piso = 1/(N+1)
    (k=0). Valores de referência: revisão integrada §3.2/§3.4 e
    docs/FASE3_ETAPA1_A7-1_ANALISE.md §2 (recomputação exata).
    """

    def test_piso_r1_permite_a7_m14(self):
        from learning.lab import LabConfig
        n = LabConfig().r1_n_sims
        self.assertEqual(n, 100000)
        self.assertEqual(n, DEFAULT_N_SIMS)
        # Piso medido pelo próprio r1_pvalue (k=0: nenhuma
        # simulação >= observado) == 1/(N+1).
        piso = r1_pvalue(0.01, [0.0] * n)
        self.assertEqual(piso, 1 / (n + 1))
        self.assertEqual(piso, piso_r1(n))
        for m in (14, 15):
            menor_corrigido = r1_pvalue_corrigido(piso, m)
            self.assertLess(menor_corrigido, 0.01,
                            f"m={m}: marco 12m insatisfazível")
            self.assertLess(menor_corrigido, 0.04,
                            f"m={m}: marco 24m insatisfazível")
        # m=14: 28/100001; m=15: 30/100001 (valores exatos).
        self.assertAlmostEqual(
            r1_pvalue_corrigido(piso, 14), 28 / 100001)
        self.assertAlmostEqual(
            r1_pvalue_corrigido(piso, 15), 30 / 100001)

    def test_tetos_de_m_por_marco(self):
        # P-24: com N=100.000, m ≤ 500 (12m) / ≤ 2.000 (24m);
        # referência com N=10.000: 50/200 (decisão rejeitada P-13).
        self.assertEqual(m_max_por_marco(100000, 0.01), 500)
        self.assertEqual(m_max_por_marco(100000, 0.04), 2000)
        self.assertEqual(m_max_por_marco(10000, 0.01), 50)
        self.assertEqual(m_max_por_marco(10000, 0.04), 200)
        self.assertEqual(m_max_por_marco(1000, 0.01), 5)
        self.assertEqual(m_max_por_marco(1000, 0.04), 20)

    def test_k_max_no_limiar(self):
        # Revisão §3.4.1: com N=100.000 e m=15, k ≤ 32 (12m) e
        # k ≤ 132 (24m); com N=10.000, k ≤ 2 e k ≤ 12.
        self.assertEqual(k_max_no_limiar(100000, 15, 0.01), 32)
        self.assertEqual(k_max_no_limiar(100000, 15, 0.04), 132)
        self.assertEqual(k_max_no_limiar(10000, 15, 0.01), 2)
        self.assertEqual(k_max_no_limiar(10000, 15, 0.04), 12)
        self.assertEqual(k_max_no_limiar(100000, 14, 0.01), 34)
        self.assertEqual(k_max_no_limiar(100000, 14, 0.04), 141)

    def test_corrigido_nunca_usa_p_bruto(self):
        # p bruto 0,04 < 0,05 reprovaria "no bruto" e passa no
        # corrigido? Não: ×28 = 1,0. O bruto nunca decide.
        self.assertEqual(r1_pvalue_corrigido(0.04, 14), 1.0)
        self.assertEqual(r1_pvalue_corrigido(0.001, 14), 0.028)
        self.assertIsNone(r1_pvalue_corrigido(None, 14))
        with self.assertRaises(ValueError):
            r1_pvalue_corrigido(0.01, 0)


if __name__ == "__main__":
    unittest.main()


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
