"""Fase 6 frente 1: monitor de saúde + pipeline fonte->motor->registro.

Sondas/fontes falsas aqui são MOCK rotulados (sem rede).
"""
import tempfile
import unittest
from pathlib import Path

from binary import Candle
from binary.probability import LabeledOutcome
from sistema.config import SystemConfig
from sistema.fontes import SourceError, SyntheticSource
from sistema.monitor import HealthMonitor, log_evento, redact
from sistema.pipeline import OrionSystem, input_hash_candles
from sistema.registro import SystemRegistry

START = 1700000100


def serie_tendencia(n=300, padrao=(0.003, -0.0015), source="mock:serie_tendencia"):
    """Série construída (mock) com direção agregada CALL."""
    candles, preco = [], 100.0
    for i in range(n):
        open_ = preco
        preco *= (1 + padrao[i % len(padrao)])
        candles.append(Candle("ETH-USD", START + i * 60, open_,
                              max(open_, preco) * 1.0005,
                              min(open_, preco) * 0.9995, preco, 10.0,
                              source))
    return candles


class FonteMock:
    """MOCK de fonte: devolve candles fixos ou falha, rotulado mock."""

    def __init__(self, candles=None, erro=None):
        self.candles = candles or []
        self.erro = erro

    def fetch_candles(self, symbol, limit):
        if self.erro:
            raise SourceError(self.erro)
        return list(self.candles[-limit:])

    def health(self):
        return {"fonte": "mock", "ok": self.erro is None,
                "ultimo_erro": self.erro}


class BaseSistema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = SystemConfig(data_dir=Path(self.tmp.name) / "dados")

    def tearDown(self):
        self.tmp.cleanup()

    def sistema(self, fonte=None, monitor=None):
        return OrionSystem(
            self.cfg, source=fonte or FonteMock(serie_tendencia()),
            monitor=monitor or HealthMonitor(self.cfg))


class TestMonitor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = SystemConfig(data_dir=Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_relogio_fora_do_limite_e_desconhecido_criticos(self):
        candles = serie_tendencia()
        agora = candles[-1].close_ts + 180
        monitor = HealthMonitor(self.cfg, clock_probe=lambda: 1.5)
        r = monitor.check(candles=candles, now=agora,
                          verificar_relogio=True,
                          exigir_assentamento=True)
        self.assertEqual(r["estado"], "inseguro")
        self.assertFalse(r["seguro_para_decidir"])
        self.assertIn("RELOGIO_FORA_DO_LIMITE",
                      [a["codigo"] for a in r["alertas"]])

        monitor2 = HealthMonitor(self.cfg, clock_probe=lambda: None)
        r2 = monitor2.check(candles=candles, now=agora,
                            verificar_relogio=True)
        self.assertEqual(r2["estado"], "inseguro")
        self.assertIn("RELOGIO_DESCONHECIDO",
                      [a["codigo"] for a in r2["alertas"]])

        monitor3 = HealthMonitor(self.cfg, clock_probe=lambda: 0.2)
        r3 = monitor3.check(candles=candles, now=agora,
                            verificar_relogio=True,
                            exigir_assentamento=True)
        self.assertEqual(r3["estado"], "ok")
        self.assertTrue(r3["seguro_para_decidir"])

    def test_disco_memoria_heartbeat_registry(self):
        reg = SystemRegistry(Path(self.tmp.name) / "reg")
        reg.append("evento", {})
        monitor = HealthMonitor(
            self.cfg, min_free_disk_bytes=10 ** 18,
            max_memory_bytes=1, heartbeat_timeout_seconds=60)
        r = monitor.check(now=START, registry=reg,
                          heartbeat_ts=START - 3600)
        codigos = [a["codigo"] for a in r["alertas"]]
        self.assertIn("DISCO_BAIXO", codigos)
        self.assertIn("MEMORIA_ALTA", codigos)
        self.assertIn("SERVICO_PARADO", codigos)
        self.assertEqual(r["estado"], "inseguro")

    def test_log_redige_segredos(self):
        linha = log_evento("info", "teste", api_key="SEGREDO123",
                           token="abc", detalhe={"senha": "x", "ok": 1})
        self.assertNotIn("SEGREDO123", linha)
        self.assertNotIn('"abc"', linha)
        self.assertIn("***", linha)
        self.assertEqual(redact({"Authorization": "Bearer z"}),
                         {"Authorization": "***"})


class TestPipeline(BaseSistema):
    def test_contrato_fonte_pipeline_registro_sem_calibracao(self):
        candles = serie_tendencia()
        agora = candles[-1].close_ts + 180
        sistema = self.sistema()
        r = sistema.analisar(now=agora, origem="mock")
        self.assertEqual(r["decisao"], "AGUARDAR")  # sem calibração
        self.assertFalse(r["probabilidade"]["calibrated"])
        self.assertTrue(any("não calibrada" in b for b in r["blocks"]))
        self.assertEqual(r["origem"], "mock")
        self.assertEqual(r["decision_ts"], candles[-1].close_ts)
        self.assertEqual(r["input_hash"], input_hash_candles(candles))
        self.assertEqual(len(r["sinais"]), 4)
        self.assertIn("trend", r["contexto"])
        # Registrado antes de devolver, cadeia íntegra.
        registros = sistema.registry.read_all()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0]["type"], "decisao")
        self.assertEqual(registros[0]["payload"]["decision_id"],
                         r["decision_id"])
        self.assertTrue(sistema.registry.verify()["ok"])

    def test_treinar_estimador_libera_call_e_registra_treino(self):
        candles = serie_tendencia()
        agora = candles[-1].close_ts + 180
        sistema = self.sistema()
        info = sistema.treinar_estimador(
            [LabeledOutcome(1, "alta", True)] * 180
            + [LabeledOutcome(1, "alta", False)] * 20,
            train_period="mock_teste")
        self.assertEqual(info["n_train"], 200)
        r = sistema.analisar(now=agora, origem="mock")
        self.assertEqual(r["decisao"], "CALL")
        self.assertTrue(r["probabilidade"]["calibrated"])
        self.assertIsNotNone(r["ev"])
        tipos = [x["type"] for x in sistema.registry.read_all()]
        self.assertEqual(tipos, ["treino_estimador", "decisao"])

    def test_risco_bloqueando(self):
        candles = serie_tendencia()
        agora = candles[-1].close_ts + 180
        sistema = self.sistema()
        sistema.treinar_estimador(
            [LabeledOutcome(1, "alta", True)] * 180
            + [LabeledOutcome(1, "alta", False)] * 20)
        sistema.risk_state.consecutive_losses = 3  # limite do motor
        r = sistema.analisar(now=agora, origem="mock")
        self.assertEqual(r["decisao"], "AGUARDAR")
        self.assertTrue(any("risco:" in b and "perdas consecutivas" in b
                            for b in r["blocks"]), r["blocks"])

    def test_bloqueio_dado_atrasado_jovem_incompleto(self):
        # Rótulo coinbase: condições de mercado atual (assentamento/
        # atraso só se aplicam a essa origem).
        candles = serie_tendencia(source="coinbase")
        sistema = self.sistema()
        # Jovem: fechou há 60s < assentamento 180s (mercado atual).
        r = sistema.analisar(candles=candles,
                             now=candles[-1].close_ts + 60,
                             origem="mercado_atual")
        self.assertEqual(r["decisao"], "AGUARDAR")
        self.assertTrue(r["bloqueado_por_monitor"])
        self.assertIn("CANDLE_JOVEM", [a["codigo"] for a in r["alertas"]])
        # Atrasado: além de assentamento + stale_limit.
        r2 = sistema.analisar(
            candles=candles,
            now=candles[-1].close_ts + 180 + 180 + 600,
            origem="mercado_atual")
        self.assertEqual(r2["decisao"], "AGUARDAR")
        self.assertIn("DADOS_ATRASADOS",
                      [a["codigo"] for a in r2["alertas"]])
        # Incompleto: último candle ainda aberto.
        r3 = sistema.analisar(candles=candles, now=candles[-1].ts + 30,
                              origem="mercado_atual")
        self.assertEqual(r3["decisao"], "AGUARDAR")
        self.assertIn("CANDLE_INCOMPLETO",
                      [a["codigo"] for a in r3["alertas"]])
        # Todos registrados.
        self.assertEqual(len(sistema.registry.read_all()), 3)

    def test_bloqueio_relogio_mesmo_com_estimador_treinado(self):
        candles = serie_tendencia(source="coinbase")
        agora = candles[-1].close_ts + 180
        monitor = HealthMonitor(self.cfg, clock_probe=lambda: -2.0)
        sistema = self.sistema(fonte=FonteMock(candles), monitor=monitor)
        sistema.treinar_estimador(
            [LabeledOutcome(1, "alta", True)] * 180
            + [LabeledOutcome(1, "alta", False)] * 20)
        r = sistema.analisar(now=agora, origem="mercado_atual")
        self.assertEqual(r["decisao"], "AGUARDAR")
        self.assertTrue(r["bloqueado_por_monitor"])
        self.assertTrue(any("RELOGIO_FORA_DO_LIMITE" in b
                            for b in r["blocks"]))
        # Risco não foi consumido pela decisão bloqueada.
        self.assertEqual(sistema.risk_state.decisions_today, 0)

    def test_falha_de_fonte_aguardar_registrado_com_alerta(self):
        sistema = self.sistema(fonte=FonteMock(erro="mock: API fora"))
        r = sistema.analisar(now=START, origem="mercado_atual")
        self.assertEqual(r["decisao"], "AGUARDAR")
        self.assertIn("FONTE_INDISPONIVEL",
                      [a["codigo"] for a in r["alertas"]])
        self.assertTrue(any("fonte indisponível" in b
                            for b in r["blocks"]))
        self.assertEqual(len(sistema.registry.read_all()), 1)

    def test_origem_sintetica_forcada_pelo_rotulo(self):
        fonte = SyntheticSource(seed=1, n=400)
        sistema = OrionSystem(self.cfg, source=fonte,
                              monitor=HealthMonitor(self.cfg))
        candles = fonte.fetch_candles("ETH-USD", 300)
        r = sistema.analisar(candles=candles,
                             now=candles[-1].close_ts + 180,
                             origem="mercado_atual")  # chamador erra
        self.assertEqual(r["origem"], "sintetico")  # rótulo manda

    def test_input_hash_muda_com_candle(self):
        candles = serie_tendencia()
        alterados = candles[:-1] + [Candle(
            "ETH-USD", candles[-1].ts, candles[-1].open,
            candles[-1].high, candles[-1].low, candles[-1].close * 1.01,
            10.0, "mock:serie_tendencia")]
        self.assertNotEqual(input_hash_candles(candles),
                            input_hash_candles(alterados))


if __name__ == "__main__":
    unittest.main()
