"""Testes de binary.backtest e binary.validation (dados sintéticos)."""
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from binary.backtest import (
    always_call, always_put, label_outcomes, label_outcomes_detailed,
    momentum_baseline, random_baseline, simulate,
)
from binary.stats import PValueLedger, breakeven_p
from binary.validation import (
    adjust_family_pvalues, evaluate_walk_forward, honest_verdict,
    sensitivity_payout, walk_forward_splits,
)

BASE_TS = 1_700_000_000


def make_candles(closes, opens=None):
    candles = []
    for i, close in enumerate(closes):
        o = opens[i] if opens is not None else (closes[i - 1] if i else close)
        candles.append({"ts": BASE_TS + i * 60, "open": o,
                        "high": max(o, close), "low": min(o, close),
                        "close": close})
    return candles


def trending_candles(n=600):
    closes = [100.0 + 0.05 * i + math.sin(i / 7.0) for i in range(n)]
    return make_candles(closes)


class TestLabelOutcomes(unittest.TestCase):
    def test_entrada_open_t_mais_1_expiracao_close(self):
        # closes sobem; open de t+1 propositalmente diferente do close de t
        closes = [100.0 + i for i in range(40)]
        opens = [1000.0 + i for i in range(40)]  # opens bem acima dos closes
        candles = make_candles(closes, opens=opens)
        [outcome] = label_outcomes(candles, [(5, "CALL")], expiry_minutes=15)
        self.assertEqual(outcome.reference_entry, 1006.0)   # open de t+1=6
        # expiração: candle que termina em entry+15min abre em 6+14=20
        self.assertEqual(outcome.reference_expiry, 120.0)   # close do 20
        self.assertEqual(outcome.entry_ts, BASE_TS + 6 * 60)
        self.assertEqual(outcome.expiry_ts, BASE_TS + 21 * 60)
        self.assertEqual(outcome.result, "loss")  # 120 < 1006
        self.assertIsNone(outcome.broker_entry)
        self.assertIsNone(outcome.broker_expiry)
        self.assertEqual(outcome.expiry_minutes, 15)

    def test_call_put_empate(self):
        closes = [100.0] * 20 + [110.0] * 20
        candles = make_candles(closes, opens=[100.0] * 40)
        outcomes = label_outcomes(
            candles, [(0, "CALL"), (0, "PUT")], expiry_minutes=15)
        # entrada 100, expiração close do candle 15 = 100 -> empate
        self.assertEqual([o.result for o in outcomes], ["tie", "tie"])
        outcomes = label_outcomes(
            candles, [(10, "CALL"), (10, "PUT")], expiry_minutes=15)
        # expiração close do candle 25 = 110 > 100
        self.assertEqual([o.result for o in outcomes], ["win", "loss"])

    def test_sem_candle_de_expiracao_vai_para_skipped(self):
        candles = trending_candles(50)
        del candles[30]  # buraco nos dados
        outcomes, skipped = label_outcomes_detailed(
            candles, [(10, "CALL"), (48, "CALL")], expiry_minutes=15)
        # decisão 10 expira no candle ts de índice 25 (existe);
        # decisão 48 nem tem entrada/expiração completas
        self.assertEqual(len(outcomes), 1)
        self.assertEqual(len(skipped), 1)
        # decisão cuja expiração cai no buraco: entrada 16, expira candle 30
        outcomes, skipped = label_outcomes_detailed(
            candles, [(15, "CALL")], expiry_minutes=15)
        self.assertEqual(outcomes, [])
        self.assertEqual(skipped[0]["reason"], "sem_candle_de_expiracao")

    def test_aguardar_ignorado_e_indice_invalido(self):
        candles = trending_candles(50)
        self.assertEqual(label_outcomes(candles, [(3, "AGUARDAR"), (4, 0)]),
                         [])
        with self.assertRaises(ValueError):
            label_outcomes(candles, [(999, "CALL")])

    def test_sem_lookahead_decisao_nao_muda_com_futuro(self):
        candles = trending_candles(200)
        antes = momentum_baseline(candles, lookback=5,
                                  indices=range(5, 100))
        # altera violentamente todos os candles futuros (>= 100)
        adulterados = [dict(c) for c in candles]
        for c in adulterados[100:]:
            c["close"] = 1.0
            c["open"] = 1.0
        depois = momentum_baseline(adulterados, lookback=5,
                                   indices=range(5, 100))
        self.assertEqual(antes, depois)


class TestSimulate(unittest.TestCase):
    def _outcomes(self):
        candles = make_candles([100.0] * 20 + [110.0] * 20,
                               opens=[100.0] * 40)
        # win (CALL expira 110), loss (PUT), tie (expira 100)
        return label_outcomes(candles, [(10, "CALL"), (10, "PUT"),
                                        (0, "CALL")], expiry_minutes=15)

    def test_payout_heterogeneo_por_operacao(self):
        outcomes = self._outcomes()
        sim = simulate(outcomes, payout=[0.8, 0.5, 0.9], stake=10.0)
        self.assertEqual(sim["pnls"], [8.0, -10.0, 0.0])
        self.assertAlmostEqual(sim["total_pnl"], -2.0)
        self.assertAlmostEqual(sim["ev_per_trade"], -2.0 / 3)
        self.assertEqual(sim["win_rate"], 0.5)
        self.assertAlmostEqual(sim["win_rate_all"], 1 / 3)

    def test_empate_reembolsado_vs_perda(self):
        outcomes = self._outcomes()
        com = simulate(outcomes, payout=0.8, tie_refund=True)
        sem = simulate(outcomes, payout=0.8, tie_refund=False)
        self.assertEqual(com["pnls"][2], 0.0)
        self.assertEqual(sem["pnls"][2], -1.0)
        self.assertAlmostEqual(com["total_pnl"] - sem["total_pnl"], 1.0)

    def test_drawdown_e_curva(self):
        fake = [{"result": r} for r in
                ("win", "loss", "loss", "win", "loss")]
        sim = simulate(fake, payout=1.0)
        self.assertEqual(sim["equity_curve"], [0.0, 1.0, 0.0, -1.0, 0.0, -1.0])
        self.assertEqual(sim["max_drawdown"], 2.0)
        self.assertTrue(sim["n_eff_is_upper_bound"])  # sem timestamps

    def test_payout_lista_errada(self):
        with self.assertRaises(ValueError):
            simulate(self._outcomes(), payout=[0.8, 0.8])


class TestBaselines(unittest.TestCase):
    def test_always(self):
        self.assertEqual(always_call([1, 2]), [(1, "CALL"), (2, "CALL")])
        self.assertEqual(always_put([3]), [(3, "PUT")])

    def test_random_reprodutivel(self):
        a = random_baseline(range(50), seed=7)
        b = random_baseline(range(50), seed=7)
        self.assertEqual(a, b)
        self.assertTrue(all(d in ("CALL", "PUT") for _, d in a))

    def test_momentum_causal(self):
        candles = make_candles([100.0 + i for i in range(30)])
        decisions = momentum_baseline(candles, lookback=5)
        self.assertTrue(all(d == "CALL" for _, d in decisions))
        self.assertEqual(decisions[0][0], 5)


class TestWalkForwardSplits(unittest.TestCase):
    def test_purge_sem_vazamento(self):
        expiry = 15
        splits = walk_forward_splits(1000, n_folds=4, expiry_minutes=expiry)
        self.assertEqual(len(splits), 4)
        for split in splits:
            test_start = min(split.test_indices)
            # outcome da última amostra de treino resolve antes do teste
            self.assertLess(max(split.train_indices) + expiry, test_start)
            self.assertFalse(set(split.train_indices)
                             & set(split.test_indices))
            self.assertEqual(split.test_indices,
                             list(range(test_start,
                                        max(split.test_indices) + 1)))

    def test_embargo_exclui_pos_teste_do_treino_futuro(self):
        # segmento=200, embargo=250: zona pós fold0 = [400, 650)
        splits = walk_forward_splits(1000, n_folds=4, expiry_minutes=15,
                                     embargo_minutes=250)
        fold2_train = set(splits[2].train_indices)
        self.assertFalse(any(400 <= i < 650 for i in fold2_train))
        self.assertIn(399, fold2_train)

    def test_dados_insuficientes_erro_explicito(self):
        with self.assertRaises(ValueError):
            walk_forward_splits(30, n_folds=5, expiry_minutes=15)


class TestEvaluateWalkForward(unittest.TestCase):
    def test_relatorio_e_causalidade_imposta(self):
        candles = trending_candles(600)

        def strategy(history, index):
            # a janela truncada é o contrato: futuro inacessível
            assert len(history) == index + 1
            return ("CALL", 0.6)

        with tempfile.TemporaryDirectory() as tmp:
            ledger = PValueLedger(Path(tmp) / "p.jsonl")
            report = evaluate_walk_forward(
                candles, strategy, expiry_minutes=15, payout=0.8,
                n_folds=3, ledger=ledger, hypothesis="always_call_teste")
            self.assertTrue(ledger.verify())
            # Agregado (R1 + binomial) + por fold (3 folds x 2): todo
            # p-valor calculado entra no ledger (pré-registro).
            self.assertEqual(len(ledger.pvalues()), 8)
            registros = ledger.read_all()
            folds = [r for r in registros
                     if r["context"].get("scope") == "fold"]
            self.assertEqual(len(folds), 6)
            self.assertTrue(all(r["context"]["descriptive"] for r in folds))
        agg = report["aggregate"]
        self.assertEqual(len(report["folds"]), 3)
        self.assertGreater(agg["n_trades"], 300)
        self.assertIsNotNone(agg["win_rate"])
        self.assertLessEqual(agg["n_eff"], agg["n_decisive"])
        self.assertAlmostEqual(agg["breakeven_p"], breakeven_p(0.8))
        self.assertIsNotNone(agg["brier"])
        self.assertIsNotNone(agg["p_r1_circular"])
        self.assertIsNotNone(agg["p_binomial_vs_breakeven"])
        ci = agg["win_rate_ci95"]
        self.assertLessEqual(ci["low"], agg["win_rate"])
        self.assertGreaterEqual(ci["high"], agg["win_rate"])

    def test_calibracao_so_no_treino(self):
        candles = trending_candles(600)
        chamadas = []

        def strategy(history, index):
            return ("CALL", 0.9)  # superconfiante

        def calibrate(train_probs, train_outcomes):
            chamadas.append((len(train_probs), sum(train_outcomes)
                             / len(train_outcomes)))
            base = chamadas[-1][1]
            return lambda p: base  # calibra para a taxa do treino

        report = evaluate_walk_forward(
            candles, strategy, expiry_minutes=15, payout=0.8, n_folds=3,
            calibrate_fn=calibrate)
        self.assertEqual(len(chamadas), 3)  # um ajuste por fold
        self.assertIsNotNone(report["aggregate"]["brier"])
        self.assertIsNotNone(report["aggregate"]["calibration"])

    def test_breakdown_por_regime(self):
        candles = trending_candles(600)
        regimes = ["alta" if i % 2 == 0 else "lateral" for i in range(600)]
        report = evaluate_walk_forward(
            candles, lambda h, i: "CALL", expiry_minutes=15, payout=0.8,
            n_folds=3, regimes=regimes)
        self.assertEqual(set(report["regime_breakdown"]),
                         {"alta", "lateral"})
        total = sum(r["n_trades"]
                    for r in report["regime_breakdown"].values())
        self.assertEqual(total, report["aggregate"]["n_trades"])


class TestSensitivityEVerdict(unittest.TestCase):
    def test_sensibilidade_payout(self):
        fake = [{"result": "win"}] * 6 + [{"result": "loss"}] * 4
        rows = sensitivity_payout(fake, [0.5, 0.8, 1.0])
        # win rate 60%: EV = 0,6*payout - 0,4
        self.assertAlmostEqual(rows[0]["ev_per_trade"], -0.1)
        self.assertAlmostEqual(rows[1]["ev_per_trade"], 0.08)
        self.assertIn("AGUARDAR", rows[0]["verdict"])
        self.assertIn("descritivo", rows[1]["verdict"])

    def test_veredito_exige_todos_os_criterios(self):
        base = dict(ci_low=0.60, breakeven=breakeven_p(0.8), margin=0.02,
                    p_adjusted=0.01, alpha=0.05, n_eff=200, min_n_eff=100)
        self.assertTrue(honest_verdict(**base)["approved"])
        for quebra in ({"ci_low": 0.57},          # abaixo de p*+margem
                       {"p_adjusted": 0.20},      # Holm reprova
                       {"n_eff": 50},             # amostra efetiva curta
                       {"ci_low": None},
                       {"p_adjusted": None}):
            verdict = honest_verdict(**{**base, **quebra})
            self.assertFalse(verdict["approved"], quebra)
            self.assertIn("AGUARDAR", verdict["verdict"])
            self.assertTrue(verdict["reasons"])

    def test_familia_holm(self):
        adj = adjust_family_pvalues({"a": 0.01, "b": 0.04, "c": 0.03})
        self.assertAlmostEqual(adj["a"], 0.03)
        self.assertAlmostEqual(adj["b"], 0.06)
        self.assertAlmostEqual(adj["c"], 0.06)


if __name__ == "__main__":
    unittest.main()
