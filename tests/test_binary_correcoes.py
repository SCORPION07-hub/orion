"""Regressões da auditoria independente da Fase 4 (11 importantes).

Cada teste detecta o defeito original: se a correção for revertida,
o teste correspondente falha. Sem mascaramento: critério nenhum foi
afrouxado para passar.
"""
import math
import tempfile
import unittest
from pathlib import Path

from binary.adapter import adapt_backtest_outcomes
from binary.backtest import label_outcomes, label_outcomes_detailed
from binary.engine import BinaryEngine, EngineConfig
from binary.ev import breakeven_p as ev_breakeven_p
from binary.ev import evaluate_ev
from binary.probability import LabeledOutcome, ProbabilityEstimator
from binary.registry import DecisionRegistry
from binary.risk import BinaryRiskLimits, BinaryRiskState
from binary.stats import (PValueLedger, breakeven_p, brier_score,
                          r1_circular_test)
from binary.types import Candle, Decision
from binary.validation import evaluate_walk_forward, honest_verdict

BASE = 1_700_000_040


def tendencia(n=120, passo=0.001):
    out, p = [], 100.0
    for i in range(n):
        o = p
        p *= (1 + passo)
        out.append(Candle("BTC", BASE + i * 60, o, max(o, p) * 1.0005,
                          min(o, p) * 0.9995, p, 10.0, "test"))
    return out


def estimador_forte(direcao=1):
    outcomes = ([LabeledOutcome(direcao, b, True)
                 for b in ("baixa", "media", "alta") for _ in range(90)]
                + [LabeledOutcome(direcao, b, False)
                   for b in ("baixa", "media", "alta") for _ in range(10)])
    return ProbabilityEstimator(min_n_eff=30).fit(outcomes, "treino-teste")


class TestRiscoPersistenteEConfig(unittest.TestCase):
    def test_tres_decide_sem_estado_externo_nao_geram_tres_call(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        candles, now = tendencia(), BASE + 120 * 60
        decisoes = [motor.decide(candles, 0.85, now).decision
                    for _ in range(3)]
        self.assertEqual(decisoes.count(Decision.CALL), 1, decisoes)
        self.assertEqual(decisoes[0], Decision.CALL)
        self.assertEqual(motor.risk_state.decisions_today, 1)

    def test_config_invalida_nao_constroi(self):
        for kwargs in ({"margin_base": -0.10}, {"divergence_margin": -0.01},
                       {"min_strength": 1.5}, {"min_strength": -0.1},
                       {"margin_base": float("nan")},
                       {"expiry_minutes": 0}, {"warmup_candles": 0}):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                EngineConfig(**kwargs)
        for kwargs in ({"cooldown_seconds": -1},
                       {"max_decisions_per_day": 0},
                       {"max_decisions_per_day": 10 ** 9},
                       {"max_consecutive_losses": 0},
                       {"min_payout": float("nan")},
                       {"max_stale_seconds": -5},
                       {"context_divergence_er": 2.0}):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                BinaryRiskLimits(**kwargs)

    def test_reset_diario_automatico_utc(self):
        estado = BinaryRiskState()
        estado.register_decision(BASE)
        estado.register_result(False)
        estado.ensure_day(BASE + 3600)  # mesmo dia UTC: mantém
        self.assertEqual(estado.decisions_today, 1)
        estado.ensure_day(BASE + 86400)  # virou o dia: zera
        self.assertEqual(estado.decisions_today, 0)
        self.assertEqual(estado.consecutive_losses, 0)
        self.assertIsNone(estado.last_decision_ts)


class TestProbabilidadeSemPooling(unittest.TestCase):
    def test_treino_so_put_nao_calibra_call_nem_libera_gate(self):
        est = estimador_forte(direcao=-1)
        put = est.estimate(-1, 0.5)
        call = est.estimate(1, 0.5)
        self.assertTrue(put.calibrated)
        self.assertFalse(call.calibrated)
        self.assertFalse(evaluate_ev(call, 1, 0.85).passed)

    def test_adaptador_converte_e_fit_conta(self):
        candles = [{"ts": BASE + i * 60, "open": 100.0 + i,
                    "high": 101.0 + i, "low": 99.0 + i,
                    "close": 100.5 + i} for i in range(600)]
        outcomes = label_outcomes(
            candles, [(i, "CALL") for i in range(0, 500, 16)],
            expiry_minutes=15)
        self.assertGreaterEqual(len(outcomes), 30)
        adaptados = adapt_backtest_outcomes(outcomes, strategy="teste",
                                            strengths=0.8)
        self.assertTrue(all(a.direction == 1 and a.win for a in adaptados))
        self.assertTrue(all(a.strength_bucket == "alta" for a in adaptados))
        # fit aceita direto os outcomes do backtest (via adaptador).
        est = ProbabilityEstimator(min_n_eff=30).fit(outcomes)
        self.assertEqual(est.n_train, len(outcomes))
        self.assertTrue(est.estimate(1, 0.8).calibrated)
        self.assertFalse(est.estimate(-1, 0.8).calibrated)

    def test_fit_tipo_desconhecido_erro_claro(self):
        with self.assertRaises(TypeError):
            ProbabilityEstimator().fit([object()])
        with self.assertRaises(ValueError):
            ProbabilityEstimator().fit([{"sem_direcao": 1}])


class TestEstatistica(unittest.TestCase):
    def test_r1_min_shift_exclui_deslocamentos_pequenos(self):
        # Alternado: shift par = acerto total, ímpar = zero.
        serie = [1, -1] * 10
        sem = r1_circular_test(serie, serie, n_sims=999, seed=1)
        self.assertLess(sem["p_value"], 0.6)
        # min_shift=9 em n=20 deixa só o shift 10 (par, acerto total).
        com = r1_circular_test(serie, serie, n_sims=99, seed=1, min_shift=9)
        self.assertEqual(com["min_shift"], 9)
        self.assertEqual(com["n_allowed_shifts"], 1)
        self.assertEqual(com["p_value"], 1.0)
        with self.assertRaises(ValueError):
            r1_circular_test(serie, serie, min_shift=10)

    def test_binomial_usa_n_eff_nao_n_bruto(self):
        candles = [{"ts": BASE + i * 60, "open": 100.0 + 0.05 * i,
                    "high": 101.0 + 0.05 * i, "low": 99.0 + 0.05 * i,
                    "close": 100.5 + 0.05 * i} for i in range(600)]
        rep = evaluate_walk_forward(candles, lambda h, i: "CALL",
                                    expiry_minutes=15, payout=0.8, n_folds=3)
        agg = rep["aggregate"]
        self.assertLess(agg["n_eff"], agg["n_decisive"])  # sobreposição
        self.assertEqual(agg["p_binomial_n_eff"], round(agg["n_eff"]))
        self.assertEqual(agg["p_binomial_wins_eff"],
                         round(agg["win_rate"] * agg["n_eff"]))
        self.assertIn("n_eff", agg["p_binomial_note"])

    def test_veredito_criterios_4_e_5(self):
        base = dict(ci_low=0.65, breakeven=breakeven_p(0.8), margin=0.02,
                    p_adjusted=0.01, alpha=0.05, n_eff=3000, min_n_eff=2551)
        ok = honest_verdict(**base, brier=0.20,
                            fold_win_rates=[0.60, 0.61, 0.50, 0.62, 0.59])
        self.assertTrue(ok["approved"], ok["reasons"])
        brier_ruim = honest_verdict(**base, brier=0.26,
                                    fold_win_rates=[0.6] * 5)
        self.assertFalse(brier_ruim["approved"])
        self.assertFalse(brier_ruim["criteria"]["brier_below_0_25"])
        um_fold = honest_verdict(**base, brier=0.20,
                                 fold_win_rates=[0.90, 0.40, 0.40, 0.40, 0.40])
        self.assertFalse(um_fold["approved"])
        self.assertFalse(
            um_fold["criteria"]["majority_folds_above_breakeven"])

    def test_breakeven_e_brier_nan_levantam(self):
        for q in (float("nan"), float("inf"), -0.5):
            with self.assertRaises(ValueError):
                breakeven_p(q)
            with self.assertRaises(ValueError):
                ev_breakeven_p(q)
        with self.assertRaises(ValueError):
            brier_score([float("nan")], [1.0])
        with self.assertRaises(ValueError):
            brier_score([0.5], [float("nan")])


class TestRotuladorEQualidade(unittest.TestCase):
    def _candles(self, n=60):
        return [{"ts": BASE + i * 60, "open": 100.0 + i,
                 "high": 101.0 + i, "low": 99.0 + i, "close": 100.5 + i}
                for i in range(n)]

    def test_buraco_pre_entrada_descarta_com_motivo(self):
        candles = self._candles()
        del candles[6]  # entrada de t=5 seria o candle 6
        outcomes, skipped = label_outcomes_detailed(
            candles, [(5, "CALL")], expiry_minutes=15)
        self.assertEqual(outcomes, [])
        self.assertEqual(skipped[0]["reason"], "buraco_pre_entrada")

    def test_nan_entrada_ou_expiracao_descarta_com_motivo(self):
        candles = self._candles()
        candles[6] = dict(candles[6], open=float("nan"))
        outcomes, skipped = label_outcomes_detailed(
            candles, [(5, "CALL")], expiry_minutes=15)
        self.assertEqual(outcomes, [])
        self.assertEqual(skipped[0]["reason"],
                         "candle_de_entrada_nao_finito")
        candles = self._candles()
        candles[20] = dict(candles[20], close=float("inf"))
        outcomes, skipped = label_outcomes_detailed(
            candles, [(5, "CALL")], expiry_minutes=15)
        self.assertEqual(outcomes, [])
        self.assertEqual(skipped[0]["reason"],
                         "candle_de_expiracao_nao_finito")

    def test_ultimo_candle_nan_bloqueia_motor(self):
        candles = tendencia()
        ultimo = candles[-1]
        candles[-1] = Candle("BTC", ultimo.ts, float("nan"), 1, 1, 1,
                             10.0, "test")
        motor = BinaryEngine(probability_estimator=estimador_forte())
        r = motor.decide(candles, 0.85, BASE + 120 * 60)
        self.assertEqual(r.decision, Decision.AGUARDAR)
        self.assertTrue(any("rejeitado" in b and "recente" in b
                            for b in r.blocks), r.blocks)


class TestAppendOnlyHonesto(unittest.TestCase):
    def test_registry_recusa_resultado_duplicado_e_conflitante(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = DecisionRegistry(tmp)
            rec = reg.record_decision({"decision": "CALL"})
            reg.record_result(rec["decision_id"], {"result": "win"})
            with self.assertRaises(ValueError):
                reg.record_result(rec["decision_id"], {"result": "win"})
            with self.assertRaises(ValueError):
                reg.record_result(rec["decision_id"], {"result": "loss"})

    def test_ledger_detecta_adulteracao_interna_nao_truncamento(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "p.jsonl"
            ledger = PValueLedger(str(path))
            ledger.append("h1", "r1", 0.01)
            ledger.append("h2", "r1", 0.02)
            linhas = path.read_text().splitlines()
            # Truncamento de sufixo: limite documentado, verify NÃO pega
            # sem âncora externa — o teste fixa esse comportamento honesto.
            path.write_text(linhas[0] + "\n")
            self.assertTrue(ledger.verify())
            # Adulteração interna: detectada.
            path.write_text(linhas[0].replace("0.01", "0.99") + "\n"
                            + linhas[1] + "\n")
            self.assertFalse(ledger.verify())


class TestMenores(unittest.TestCase):
    def test_payout_ilegivel_aguarda_sem_derrubar(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        r = motor.decide(tendencia(), "abc", BASE + 120 * 60)
        self.assertEqual(r.decision, Decision.AGUARDAR)
        self.assertTrue(any("payout" in b for b in r.blocks))

    def test_symbol_minusculo_normalizado(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        r = motor.decide(tendencia(), 0.85, BASE + 120 * 60, symbol="btc")
        self.assertEqual(r.symbol, "BTC")
        self.assertEqual(r.decision, Decision.CALL, r.blocks)

    def test_referencia_decisao_explicita(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        candles = tendencia()
        r = motor.decide(candles, 0.85, BASE + 120 * 60)
        self.assertTrue(any("open de t+1" in x for x in r.reasons))
        ref = [p for p in r.price_observations
               if p.kind == "reference_entry"][0]
        self.assertAlmostEqual(ref.price, candles[-1].close)


if __name__ == "__main__":
    unittest.main()
