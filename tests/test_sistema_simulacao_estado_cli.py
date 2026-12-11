"""Fase 6 frente 1: simulação causal, snapshot de estado e CLI."""
import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path

from binary import Candle
from binary.probability import LabeledOutcome, ProbabilityEstimator
from sistema import cli
from sistema.config import SystemConfig
from sistema.estado import snapshot_estado
from sistema.fontes import SyntheticSource
from sistema.pipeline import OrionSystem
from sistema.registro import RegistryError, SystemRegistry
from sistema.simulacao import run_simulation


def candles_sinteticos(n=2000, seed=7):
    return SyntheticSource(seed=seed, n=n).fetch_candles("ETH-USD", n)


class TestSimulacao(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.cfg = SystemConfig(data_dir=self.base / "dados")

    def tearDown(self):
        self.tmp.cleanup()

    def test_ponta_a_ponta_metricas_e_registro(self):
        rel = run_simulation(candles_sinteticos(), config=self.cfg,
                             registry_dir=self.base / "sim",
                             origem="sintetico")
        self.assertEqual(rel["origem"], "sintetico")
        self.assertGreater(rel["n_decisoes"], 100)
        # Sem estimador calibrado: tudo AGUARDAR, zero sinais.
        self.assertEqual(rel["distribuicao"]["AGUARDAR"],
                         rel["n_decisoes"])
        self.assertEqual(rel["n_sinais"], 0)
        self.assertEqual(rel["n_eff"], 0)
        self.assertIsNone(rel["win_rate_decisiva"])
        self.assertAlmostEqual(rel["breakeven"], 1 / 1.8)
        self.assertEqual(set(rel["por_estrategia"]),
                         {"donchian_breakout", "trend_ema_rsi",
                          "mean_reversion_bollinger_rsi", "momentum_roc"})
        self.assertTrue(all(v["hipotetico"]
                            for v in rel["por_estrategia"].values()))
        self.assertTrue(rel["por_regime"])
        reg = SystemRegistry(self.base / "sim")
        self.assertTrue(reg.verify()["ok"])
        tipos = [r["type"] for r in reg.read_all()]
        self.assertEqual(tipos.count("decisao"), rel["n_decisoes"])
        self.assertEqual(tipos[-1], "simulacao_resumo")

    def test_deterministica_e_reproduzivel(self):
        candles = candles_sinteticos()
        a = run_simulation(candles, config=self.cfg,
                           registry_dir=self.base / "a", origem="sintetico")
        b = run_simulation(candles, config=self.cfg,
                           registry_dir=self.base / "b", origem="sintetico")
        for rel in (a, b):
            rel.pop("executado_em")
            rel.pop("registry_dir")
            rel["config"].pop("data_dir")
        self.assertEqual(a, b)

    def test_sem_lookahead_mutacao_futura(self):
        candles = candles_sinteticos(3000)
        corte = 2000  # mutação só depois deste índice
        mutados = list(candles)
        for i in range(corte, len(mutados)):
            c = mutados[i]
            mutados[i] = Candle(c.symbol, c.ts, c.open * 2, c.high * 2,
                                c.low * 2, c.close * 2, c.volume, c.source)
        a = run_simulation(candles, config=self.cfg,
                           registry_dir=self.base / "a", origem="sintetico")
        b = run_simulation(mutados, config=self.cfg,
                           registry_dir=self.base / "b", origem="sintetico")
        limite_ts = candles[corte].ts
        decisoes_a = [d for d in a["decisoes"]
                      if d["decision_ts"] + 15 * 60 <= limite_ts]
        decisoes_b = [d for d in b["decisoes"]
                      if d["decision_ts"] + 15 * 60 <= limite_ts]
        self.assertGreater(len(decisoes_a), 50)
        self.assertEqual(decisoes_a, decisoes_b)

    def test_com_estimador_treinado_gera_sinais_e_desfechos(self):
        estimador = ProbabilityEstimator()
        estimador.fit([LabeledOutcome(1, "alta", True)] * 180
                      + [LabeledOutcome(1, "alta", False)] * 20
                      + [LabeledOutcome(-1, "alta", True)] * 180
                      + [LabeledOutcome(-1, "alta", False)] * 20)
        rel = run_simulation(candles_sinteticos(5000, seed=11),
                             config=self.cfg,
                             registry_dir=self.base / "sim",
                             origem="sintetico", estimator=estimador)
        self.assertGreater(rel["n_sinais"], 0)
        self.assertGreater(rel["n_eff"], 0)
        self.assertLessEqual(rel["n_eff"], rel["n_sinais"])
        self.assertIsNotNone(rel["win_rate_decisiva"])
        self.assertGreaterEqual(rel["drawdown_maximo"], 0)
        reg = SystemRegistry(self.base / "sim")
        desfechos = [r for r in reg.read_all() if r["type"] == "desfecho"]
        self.assertEqual(len(desfechos), rel["n_sinais"])
        # Corretora desconhecida continua None, nunca = referência.
        self.assertTrue(all(
            d["payload"]["preco_entrada_corretora"] is None
            for d in desfechos))

    def test_recusa_diretorio_protegido(self):
        for protegido in ("storage/fase5/sim", "storage/history_4y/sim"):
            with self.assertRaises(RegistryError, msg=protegido):
                run_simulation(candles_sinteticos(400), config=self.cfg,
                               registry_dir=self.base / protegido,
                               origem="sintetico")


class TestEstadoEcli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.cfg = SystemConfig(data_dir=self.base / "dados")

    def tearDown(self):
        self.tmp.cleanup()

    def test_snapshot_vazio_sem_numeros_inventados(self):
        snap = snapshot_estado(self.cfg, fase5_dir=self.base / "nada")
        self.assertEqual(snap["modo"], "simulacao")
        self.assertIn("NÃO comprovada", snap["aviso_rentabilidade"])
        self.assertIsNone(snap["decisao_atual"])
        self.assertIsNone(snap["mercado"]["preco_referencia"])
        self.assertEqual(snap["mercado"]["candles_recentes"], [])
        self.assertIsNone(snap["desempenho"]["acerto"])
        self.assertIsNone(snap["fase5"]["veredito"])
        # Somente leitura: snapshot não cria o diretório de dados.
        self.assertFalse(self.cfg.data_dir.exists())

    def test_snapshot_com_decisao_e_simulacao(self):
        fonte = SyntheticSource(seed=5, n=2000)
        sistema = OrionSystem(self.cfg, source=fonte)
        candles = fonte.fetch_candles("ETH-USD", 300)
        sistema.analisar(candles=candles,
                         now=candles[-1].close_ts + 180,
                         origem="sintetico")
        run_simulation(fonte.fetch_candles("ETH-USD", 2000),
                       config=self.cfg,
                       registry_dir=self.cfg.data_dir / "simulacao",
                       origem="sintetico")
        snap = snapshot_estado(self.cfg, fase5_dir=self.base / "nada")
        self.assertEqual(snap["visao_geral"]["estado"], "ok")
        self.assertEqual(snap["decisao_atual"]["decisao"], "AGUARDAR")
        self.assertEqual(snap["mercado"]["fonte"], "sintetico:seed=5")
        self.assertEqual(len(snap["mercado"]["candles_recentes"]), 60)
        self.assertEqual(len(snap["desempenho"]["simulacoes"]), 1)
        self.assertEqual(snap["desempenho"]["n"], 0)
        self.assertTrue(snap["visao_geral"]["integridade"]["ok"])
        json.dumps(snap)  # serializável p/ o painel

    def _cli(self, argv):
        saida, erro = io.StringIO(), io.StringIO()
        with redirect_stdout(saida), redirect_stderr(erro):
            codigo = cli.main(argv)
        return codigo, saida.getvalue(), erro.getvalue()

    def test_cli_status_analisar_simular_verificar(self):
        dados = str(self.base / "dados")
        codigo, saida, _ = self._cli(["status", "--data-dir", dados])
        self.assertEqual(codigo, 0)
        self.assertEqual(json.loads(saida)["modo"], "simulacao")

        codigo, saida, _ = self._cli(
            ["analisar", "--data-dir", dados, "--fonte", "sintetico",
             "--n", "1000"])
        self.assertEqual(codigo, 0)
        decisao = json.loads(saida)
        self.assertEqual(decisao["decisao"], "AGUARDAR")
        self.assertEqual(decisao["origem"], "sintetico")

        saida_sim = str(self.base / "sim")
        codigo, saida, _ = self._cli(
            ["simular", "--data-dir", dados, "--fonte", "sintetico",
             "--n", "2000", "--saida", saida_sim])
        self.assertEqual(codigo, 0)
        rel = json.loads(saida)
        self.assertGreater(rel["n_decisoes"], 0)
        self.assertTrue((Path(saida_sim)
                         / "relatorio_simulacao.json").exists())

        codigo, saida, _ = self._cli(["verificar", "--data-dir", dados])
        self.assertEqual(codigo, 0)
        self.assertTrue(json.loads(saida)["registry"]["ok"])

    def test_cli_fixture_backup_restaurar_e_erro(self):
        fixture = self.base / "candles.csv"
        with fixture.open("w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["ts", "open", "high", "low", "close", "volume"])
            preco = 100.0
            for i in range(2000):
                preco *= 1.0001
                w.writerow([1700000100 + i * 60, preco, preco * 1.001,
                            preco * 0.999, preco, 10])
        dados = str(self.base / "dados")
        codigo, saida, _ = self._cli(
            ["analisar", "--data-dir", dados, "--fonte", "fixture",
             str(fixture)])
        self.assertEqual(codigo, 0)
        self.assertEqual(json.loads(saida)["origem"], "fixture")

        backup = str(self.base / "backup")
        codigo, _, _ = self._cli(["backup", backup, "--data-dir", dados])
        self.assertEqual(codigo, 0)
        dados2 = str(self.base / "dados2")
        codigo, saida, _ = self._cli(
            ["restaurar", backup, "--data-dir", dados2])
        self.assertEqual(codigo, 0)
        self.assertTrue(json.loads(saida)["verify"]["ok"])

        codigo, _, erro = self._cli(
            ["analisar", "--data-dir", dados, "--fonte", "fixture",
             str(self.base / "inexistente.csv")])
        self.assertEqual(codigo, 1)
        self.assertIn("erro", json.loads(erro))


if __name__ == "__main__":
    unittest.main()
