"""Testes dos módulos F (probabilidade), G (EV), H+I (motor+risco)."""
import tempfile
import unittest

from binary.engine import BinaryEngine, EngineConfig
from binary.ev import breakeven_p, evaluate_ev, expected_value, payout_block
from binary.probability import (LabeledOutcome, ProbabilityEstimator,
                                strength_bucket, wilson_interval)
from binary.registry import DecisionRegistry
from binary.risk import BinaryRiskLimits, BinaryRiskState, check_risk
from binary.types import Candle, Decision, ProbabilityEstimate

BASE = 1_700_000_040


def tendencia(n=120, passo=0.001):
    out, p = [], 100.0
    for i in range(n):
        o = p
        p *= (1 + passo)
        out.append(Candle("BTC", BASE + i * 60, o, max(o, p) * 1.0005,
                          min(o, p) * 0.9995, p, 10.0, "test"))
    return out


def estimador_forte():
    outcomes = ([LabeledOutcome(1, b, True) for b in ("baixa", "media", "alta")
                 for _ in range(90)]
                + [LabeledOutcome(1, b, False) for b in ("baixa", "media", "alta")
                   for _ in range(10)])
    return ProbabilityEstimator(min_n_eff=30).fit(outcomes, "treino-teste")


class TestProbabilidade(unittest.TestCase):
    def test_sem_treino_p_nominal_ic_largo_nao_calibrada(self):
        est = ProbabilityEstimator().estimate(1, 0.8)
        self.assertAlmostEqual(est.p_call, 0.5)
        self.assertEqual((est.ci_low, est.ci_high), (0.0, 1.0))
        self.assertFalse(est.calibrated)
        self.assertEqual(est.n_eff, 0.0)

    def test_shrinkage_e_soma_um_com_empates(self):
        outcomes = ([LabeledOutcome(1, "alta", True)] * 7
                    + [LabeledOutcome(1, "alta", False)] * 2
                    + [LabeledOutcome(1, "alta", False, tie=True)])
        est = ProbabilityEstimator(min_n_eff=5).fit(outcomes).estimate(1, 0.9)
        self.assertAlmostEqual(est.p_call + est.p_put + est.p_tie, 1.0)
        # Taxa bruta seria 0,7; com shrinkage Beta(1,1) p_call < 0,7.
        self.assertLess(est.p_call, 0.7)
        self.assertGreater(est.p_tie, 0.0)
        self.assertTrue(est.calibrated)

    def test_direcao_put_sem_treino_put_nao_calibra(self):
        # estimador_forte só treinou CALL: pooling CALL+PUT não pode
        # calibrar PUT nem liberar gate p/ a direção não treinada.
        est = estimador_forte()
        call = est.estimate(1, 0.5)
        put = est.estimate(-1, 0.5)
        self.assertTrue(call.calibrated)
        self.assertGreater(call.p_call, 0.8)
        self.assertFalse(put.calibrated)
        self.assertEqual(put.n_eff, 0.0)

    def test_direcao_tem_contagem_propria(self):
        # CALL ganha sempre, PUT perde sempre: estimativas opostas, sem
        # a simetria agrupada mascarar a diferença.
        outcomes = ([LabeledOutcome(1, "media", True)] * 50
                    + [LabeledOutcome(-1, "media", False)] * 50)
        est = ProbabilityEstimator(min_n_eff=30).fit(outcomes)
        self.assertGreater(est.estimate(1, 0.5).p_call, 0.9)
        self.assertLess(est.estimate(-1, 0.5).p_put, 0.1)

    def test_overlap_reduz_n_eff_e_alarga_ic(self):
        outcomes = [LabeledOutcome(1, "media", True)] * 80 \
            + [LabeledOutcome(1, "media", False)] * 20
        sem = ProbabilityEstimator(min_n_eff=10).fit(outcomes).estimate(1, 0.5)
        com = ProbabilityEstimator(min_n_eff=10, overlap_divisor=10) \
            .fit(outcomes).estimate(1, 0.5)
        self.assertAlmostEqual(com.n_eff, sem.n_eff / 10)
        self.assertLess(com.ci_low, sem.ci_low)
        self.assertFalse(ProbabilityEstimator(min_n_eff=30, overlap_divisor=10)
                         .fit(outcomes).estimate(1, 0.5).calibrated)

    def test_wilson_e_buckets(self):
        lo, hi = wilson_interval(0.5, 100)
        self.assertAlmostEqual(lo, 0.4038, places=3)
        self.assertAlmostEqual(hi, 0.5962, places=3)
        self.assertEqual(wilson_interval(0.5, 0), (0.0, 1.0))
        self.assertEqual(strength_bucket(0.1), "baixa")
        self.assertEqual(strength_bucket(0.5), "media")
        self.assertEqual(strength_bucket(0.9), "alta")


class TestEV(unittest.TestCase):
    def test_breakeven_exato(self):
        self.assertAlmostEqual(breakeven_p(0.8), 1 / 1.8)  # ≈ 0,5556
        self.assertAlmostEqual(breakeven_p(0.8, tie_rate=0.1), 0.9 / 1.8)
        # Empate como derrota: e não reduz o equilíbrio.
        self.assertAlmostEqual(breakeven_p(0.8, tie_rate=0.1, tie_is_loss=True),
                               1 / 1.8)

    def test_ev_com_e_sem_empate(self):
        ev = expected_value(0.6, 0.3, 0.1, 0.8)
        self.assertAlmostEqual(ev.ev_per_unit, 0.6 * 0.8 - 0.3)
        ev_perda = expected_value(0.6, 0.3, 0.1, 0.8, tie_is_loss=True)
        self.assertAlmostEqual(ev_perda.ev_per_unit, 0.6 * 0.8 - 0.4)

    def _prob(self, p, ci_low, calibrated=True):
        return ProbabilityEstimate(p_call=p, p_put=1 - p, p_tie=0.0,
                                   ci_low=ci_low, ci_high=0.99, n_eff=500,
                                   method="teste", calibrated=calibrated)

    def test_gate_usa_ci_low_nao_ponto(self):
        # Ponto 0,70 > p* 0,5556, mas ci_low 0,55 não supera p*+margem.
        avaliacao = evaluate_ev(self._prob(0.70, 0.55), 1, 0.8,
                                margin_base=0.02)
        self.assertFalse(avaliacao.passed)
        self.assertTrue(any("gate EV" in b for b in avaliacao.blocks))
        ok = evaluate_ev(self._prob(0.70, 0.60), 1, 0.8, margin_base=0.02)
        self.assertTrue(ok.passed)
        self.assertAlmostEqual(ok.required_p, 1 / 1.8 + 0.02)

    def test_margem_divergencia_e_nao_calibrada_bloqueiam(self):
        prob = self._prob(0.70, 0.60)
        self.assertFalse(evaluate_ev(prob, 1, 0.8, margin_base=0.02,
                                     divergence_margin=0.05).passed)
        self.assertFalse(evaluate_ev(self._prob(0.9, 0.85, calibrated=False),
                                     1, 0.8).passed)

    def test_payout_invalido_bloqueia(self):
        for q in (0, -0.5, float("nan"), float("inf"), 5.0, None):
            self.assertIsNotNone(payout_block(q), q)
            self.assertFalse(evaluate_ev(self._prob(0.9, 0.85), 1, q).passed)
        self.assertIsNone(payout_block(0.85))


class TestRisco(unittest.TestCase):
    def test_cada_limite_bloqueia(self):
        limites = BinaryRiskLimits()
        casos = [
            (BinaryRiskState(), {"payout": 0.5}),  # payout baixo
            (BinaryRiskState(), {"payout": 0.85, "stale_seconds": 999}),
            (BinaryRiskState(decisions_today=20), {"payout": 0.85}),
            (BinaryRiskState(last_decision_ts=BASE), {"payout": 0.85}),
            (BinaryRiskState(consecutive_losses=3), {"payout": 0.85}),
            (BinaryRiskState(halted=True, halt_reason="manual"),
             {"payout": 0.85}),
        ]
        for estado, kw in casos:
            r = check_risk(limites, estado, now=BASE + 60, **kw)
            self.assertFalse(r.allowed, kw)
            self.assertTrue(r.blocks)
        livre = check_risk(limites, BinaryRiskState(), payout=0.85, now=BASE)
        self.assertTrue(livre.allowed)

    def test_estado_registra_decisao_e_resultado(self):
        estado = BinaryRiskState()
        estado.register_decision(BASE)
        estado.register_result(False)
        estado.register_result(False, tie=True)  # empate não conta
        estado.register_result(False)
        self.assertEqual(estado.consecutive_losses, 2)
        estado.register_result(True)
        self.assertEqual(estado.consecutive_losses, 0)
        estado.reset_day("2026-12-11")
        self.assertEqual(estado.decisions_today, 0)


class TestMotor(unittest.TestCase):
    def setUp(self):
        self.candles = tendencia(120)
        self.now = BASE + 120 * 60

    def test_call_com_evidencia_completa(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        r = motor.decide(self.candles, 0.85, self.now, BinaryRiskState())
        self.assertEqual(r.decision, Decision.CALL, r.blocks)
        self.assertEqual(r.blocks, ())
        self.assertTrue(r.probability.calibrated)
        self.assertGreater(r.ev.ev_per_unit, 0)
        self.assertEqual(len(r.strategy_signals), 4)

    def test_sem_treino_aguarda_mesmo_com_sinal_forte(self):
        motor = BinaryEngine()  # estimador vazio por padrão
        r = motor.decide(self.candles, 0.85, self.now, BinaryRiskState())
        self.assertEqual(r.decision, Decision.AGUARDAR)
        self.assertTrue(any("não calibrada" in b for b in r.blocks))

    def test_risco_bloqueia_mesmo_com_sinal_e_ev_fortes(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        estado = BinaryRiskState(consecutive_losses=3)
        r = motor.decide(self.candles, 0.85, self.now, estado)
        self.assertEqual(r.decision, Decision.AGUARDAR)
        self.assertTrue(any("perdas consecutivas" in b for b in r.blocks))
        # Cooldown: segunda decisão imediata após um CALL também aguarda.
        estado2 = BinaryRiskState()
        primeiro = motor.decide(self.candles, 0.85, self.now, estado2)
        self.assertEqual(primeiro.decision, Decision.CALL)
        segundo = motor.decide(self.candles, 0.85, self.now + 60, estado2)
        self.assertEqual(segundo.decision, Decision.AGUARDAR)
        self.assertTrue(any("cooldown" in b for b in segundo.blocks))

    def test_payout_baixo_e_invalido_aguardam(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        baixo = motor.decide(self.candles, 0.60, self.now, BinaryRiskState())
        self.assertEqual(baixo.decision, Decision.AGUARDAR)
        self.assertTrue(any("payout" in b for b in baixo.blocks))
        invalido = motor.decide(self.candles, -1, self.now, BinaryRiskState())
        self.assertEqual(invalido.decision, Decision.AGUARDAR)

    def test_extremos_vazio_nan_incompleto_atrasado(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        for candles, now in (
                ([], self.now),
                ([Candle("BTC", BASE + i * 60, float("nan"), 1, 1, 1, 1, "t")
                  for i in range(80)], BASE + 80 * 60),
                (self.candles, self.now - 30),       # candle incompleto
                (self.candles, self.now + 7200)):    # atrasado
            r = motor.decide(candles, 0.85, now, BinaryRiskState())
            self.assertEqual(r.decision, Decision.AGUARDAR)
            self.assertTrue(r.blocks)

    def test_quatro_precos_separados_broker_none(self):
        motor = BinaryEngine(probability_estimator=estimador_forte())
        r = motor.decide(self.candles, 0.85, self.now, BinaryRiskState())
        precos = {p.kind: p for p in r.price_observations}
        self.assertEqual(set(precos), {"reference_entry", "broker_entry",
                                       "reference_expiry", "broker_settlement"})
        self.assertAlmostEqual(precos["reference_entry"].price,
                               self.candles[-1].close)
        # Corretora desconhecida é None — nunca igualada à referência.
        self.assertIsNone(precos["broker_entry"].price)
        self.assertIsNone(precos["broker_settlement"].price)
        self.assertIsNone(precos["reference_expiry"].price)

    def test_registro_integrado_e_expiracao_configuravel(self):
        with tempfile.TemporaryDirectory() as tmp:
            registro = DecisionRegistry(tmp)
            motor = BinaryEngine(
                config=EngineConfig(expiry_minutes=10),
                probability_estimator=estimador_forte(), registry=registro)
            r = motor.decide(self.candles, 0.85, self.now, BinaryRiskState())
            self.assertEqual(r.expiry_minutes, 10)
            self.assertIsNotNone(r.decision_id)
            self.assertTrue(registro.verify().ok)
            gravado = registro.read_all()[0]
            self.assertEqual(gravado["decision_id"], r.decision_id)
            self.assertEqual(gravado["payload"]["decision"], "CALL")
            broker = [p for p in gravado["payload"]["price_observations"]
                      if p["kind"] == "broker_entry"][0]
            self.assertIsNone(broker["price"])


if __name__ == "__main__":
    unittest.main()
