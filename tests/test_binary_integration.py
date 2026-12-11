"""Integração ponta-a-ponta do Motor Binário (Fase 4).

Fluxo exercitado sem atalhos: candles sintéticos causais de treino ->
rotulador do backtest -> adaptador -> estimador treinado -> BinaryEngine
decide -> registry grava decisão e resultado -> risco persistente
bloqueia a repetição imediata. E o fluxo sem treino: AGUARDAR.

Dashboard/forward ficam backlog documentado (não são exercitados aqui
porque não existem nesta fase — ver docs/FASE4_RESULTADOS_EXPERIMENTO.md).
"""
import tempfile
import unittest

from binary.adapter import adapt_backtest_outcomes
from binary.backtest import label_outcomes
from binary.engine import BinaryEngine
from binary.probability import ProbabilityEstimator
from binary.registry import DecisionRegistry
from binary.types import Candle, Decision

BASE = 1_700_000_040


def serie_alta(n, inicio=0, preco0=100.0, passo=0.001):
    """Tendência de alta determinística (sintética, causal)."""
    out, p = [], preco0
    for i in range(n):
        o = p
        p *= (1 + passo)
        out.append(Candle("BTC", BASE + (inicio + i) * 60, o,
                          max(o, p) * 1.0005, min(o, p) * 0.9995, p,
                          10.0, "sintetico"))
    return out


def estimador_treinado_causal():
    """Treina SÓ com outcomes rotulados de um período anterior."""
    treino = serie_alta(700)
    # Decisões espaçadas além da expiração (sem sobreposição), só treino.
    outcomes = label_outcomes(
        treino, [(i, "CALL") for i in range(60, 640, 16)],
        expiry_minutes=15)
    assert len(outcomes) >= 30 and all(o.result == "win" for o in outcomes)
    adaptados = adapt_backtest_outcomes(outcomes, strategy="agregado",
                                        strengths=0.8)
    return ProbabilityEstimator(min_n_eff=30).fit(
        adaptados, train_period="sintetico-treino")


class TestIntegracaoMotor(unittest.TestCase):
    def test_ponta_a_ponta_call_registry_e_risco_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            registro = DecisionRegistry(tmp)
            motor = BinaryEngine(
                probability_estimator=estimador_treinado_causal(),
                registry=registro)
            # Janela de decisão posterior ao treino (sem vazamento).
            janela = serie_alta(120, inicio=700, preco0=200.0)
            now = BASE + (700 + 120) * 60

            r = motor.decide(janela, 0.85, now)
            self.assertEqual(r.decision, Decision.CALL, r.blocks)
            self.assertTrue(r.probability.calibrated)
            self.assertIsNotNone(r.decision_id)

            # Resultado posterior: registro separado, quatro preços
            # (corretora desconhecida continua None).
            registro.record_result(r.decision_id, {
                "result": "win",
                "reference_entry": janela[-1].close,
                "broker_entry": None,
                "reference_expiry": janela[-1].close * 1.01,
                "broker_settlement": None,
            })
            self.assertTrue(registro.verify().ok)
            tipos = [x["type"] for x in registro.read_all()]
            self.assertEqual(tipos, ["decision", "result"])

            # Risco persistente do motor: repetição imediata aguarda
            # (cooldown), mesmo sem risk_state externo.
            r2 = motor.decide(janela, 0.85, now + 60)
            self.assertEqual(r2.decision, Decision.AGUARDAR)
            self.assertTrue(any("cooldown" in b for b in r2.blocks),
                            r2.blocks)

    def test_sem_treino_aguarda_e_registra(self):
        with tempfile.TemporaryDirectory() as tmp:
            registro = DecisionRegistry(tmp)
            motor = BinaryEngine(registry=registro)  # estimador vazio
            janela = serie_alta(120)
            r = motor.decide(janela, 0.85, BASE + 120 * 60)
            self.assertEqual(r.decision, Decision.AGUARDAR)
            self.assertTrue(any("não calibrada" in b for b in r.blocks))
            gravado = registro.read_all()[0]
            self.assertEqual(gravado["payload"]["decision"], "AGUARDAR")
            self.assertTrue(registro.verify().ok)


if __name__ == "__main__":
    unittest.main()
