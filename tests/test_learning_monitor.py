"""Testes do monitoramento (Fase 3, sub-etapa 3.5).

Bancos temporários (tempfile) e diretórios temporários para os
relatórios. NUNCA toca em ``storage/memory/orion_memory.sqlite``
nem escreve em ``storage/reports/``.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    Costs,
    EvaluationRecord,
    Metrics,
    PerformanceSnapshot,
    StrategyVersion,
)
from core.memory import Memory  # noqa: E402
from learning.monitor import (  # noqa: E402
    check_degradation,
    detect_degradation,
    snapshot_performance,
    write_monitoring_report,
)
from reports.cycle import write_cycle_report  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))

    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=fake_git)
    testcase.addCleanup(mem.close)
    mem.append_strategy_version(StrategyVersion(
        strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW))
    return mem, tmp


def _metrics(**overrides):
    values = {
        "total_return": 0.10, "total_return_gross": 0.12,
        "total_fees": 0.02, "n_trades": 40, "win_rate": 0.55,
        "win_rate_ci": (0.4, 0.7), "win_rate_pvalue": 0.3,
        "sharpe_ratio": 0.8, "sortino_ratio": 1.1,
        "profit_factor": 1.5, "expectancy": 0.02,
        "expectancy_value": 20.0, "max_drawdown": 0.10,
        "calmar_ratio": 1.0, "buy_and_hold_return": 0.05,
        "buy_and_hold_diluted": 0.05, "time_in_market": 0.8,
        "outperformance": 0.05, "outperformance_diluted": 0.05,
    }
    values.update(overrides)
    return Metrics(**values)


def _evaluation(evaluation_id, created_at, **metric_overrides):
    return EvaluationRecord(
        evaluation_id=evaluation_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        segment="desenvolvimento", method="backtest", warm_up=250,
        min_warm_up=200, costs=COSTS, periods_per_year=8760,
        metrics=_metrics(**metric_overrides), r1_pvalue=0.2,
        r1_n_sims=1000, r1_seed=42, bootstrap=None, family_m=None,
        experiment_id=None, git_commit="abc", pandas_version="2.0",
        python_version="3.12", created_at=created_at)


def _snapshot(**overrides):
    values = {
        "snapshot_id": "snap-1", "strategy_name": "trend_rsi",
        "strategy_version": "v1.0.0", "symbol": "BTC", "timeframe": "1h",
        "segment": "desenvolvimento", "n_trades": 40,
        "total_return": 0.10, "profit_factor": 1.5, "expectancy": 0.02,
        "max_drawdown": 0.10, "calmar": 1.0, "as_of": NOW,
        "created_at": NOW,
    }
    values.update(overrides)
    return PerformanceSnapshot(**values)


class TestSnapshotPerformance(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_com_avaliacao_usa_numeros_da_avaliacao(self):
        self.mem.append_evaluation(_evaluation(
            "ev-1", NOW, total_return=0.10, profit_factor=1.5,
            expectancy=0.02, max_drawdown=0.10, n_trades=40,
            calmar_ratio=1.0))
        snap = snapshot_performance(
            self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
            "desenvolvimento")
        self.assertEqual(snap.n_trades, 40)
        self.assertEqual(snap.total_return, 0.10)
        self.assertEqual(snap.profit_factor, 1.5)
        self.assertEqual(snap.expectancy, 0.02)
        self.assertEqual(snap.max_drawdown, 0.10)
        self.assertEqual(snap.calmar, 1.0)
        # O `created_at` da linha é gerado pela memória no append
        # (core/memory.py::_append) — o `as_of` do snapshot é esse
        # instante, não o `created_at` do EvaluationRecord.
        stored = self.mem.get_row("evaluations", "evaluation_id", "ev-1")
        from datetime import datetime as _dt
        self.assertEqual(
            snap.as_of,
            _dt.fromisoformat(stored["created_at"].replace("Z", "+00:00")))

    def test_usa_a_avaliacao_mais_recente(self):
        old = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self.mem.append_evaluation(_evaluation(
            "ev-1", old, expectancy=0.02, n_trades=40))
        self.mem.append_evaluation(_evaluation(
            "ev-2", NOW, expectancy=-0.01, n_trades=55))
        snap = snapshot_performance(
            self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
            "desenvolvimento")
        self.assertEqual(snap.expectancy, -0.01)
        self.assertEqual(snap.n_trades, 55)

    def test_sem_avaliacao_recusa_sem_inventar_drawdown(self):
        # I-03 / MON-1: sem avaliação registrada não há drawdown
        # medido — inventar max_drawdown=0.0 é fabricar dado. A
        # gravação é recusada (fail-closed) e nada é escrito.
        with self.assertRaises(ValueError) as ctx:
            snapshot_performance(
                self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
                "desenvolvimento")
        self.assertIn("sem avaliação", str(ctx.exception))
        self.assertIn("max_drawdown", str(ctx.exception))
        self.assertEqual(self.mem.count("performance"), 0)

    def test_sem_avaliacao_outra_combinacao_tambem_recusa(self):
        # A recusa vale por combinação: avaliação de BTC não
        # autoriza snapshot de ETH.
        self.mem.append_evaluation(_evaluation(
            "ev-1", NOW, expectancy=0.02))
        with self.assertRaises(ValueError):
            snapshot_performance(
                self.mem, "trend_rsi", "v1.0.0", "ETH", "1h",
                "desenvolvimento")
        self.assertEqual(self.mem.count("performance"), 0)

    def test_snapshot_gravado_e_integridade_ok(self):
        self.mem.append_evaluation(_evaluation("ev-1", NOW))
        snapshot_performance(self.mem, "trend_rsi", "v1.0.0", "BTC",
                             "1h", "desenvolvimento")
        self.assertEqual(self.mem.count("performance"), 1)
        row = self.mem.get_row("performance", "snapshot_id",
                               self.mem.fetch_all("performance")[0]
                               ["snapshot_id"])
        self.assertIsNotNone(row)
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)

    def test_outra_combinacao_nao_contamina(self):
        self.mem.append_evaluation(_evaluation(
            "ev-1", NOW, expectancy=0.02))
        # Sem avaliação de ETH, o snapshot de ETH é recusado
        # (I-03) em vez de herdar/inventar os números de BTC.
        with self.assertRaises(ValueError):
            snapshot_performance(
                self.mem, "trend_rsi", "v1.0.0", "ETH", "1h",
                "desenvolvimento")
        self.assertEqual(self.mem.count("performance"), 0)


class TestDetectDegradation(unittest.TestCase):
    def test_expectancia_negativa_e_critica(self):
        result = detect_degradation(
            _snapshot(expectancy=0.02),
            _snapshot(expectancy=-0.01))
        self.assertTrue(result["degraded"])
        self.assertEqual(result["severity"], "critica")
        self.assertTrue(result["reasons"])

    def test_drawdown_mais_15pp_e_critica(self):
        result = detect_degradation(
            _snapshot(max_drawdown=0.10),
            _snapshot(max_drawdown=0.25))
        self.assertTrue(result["degraded"])
        self.assertEqual(result["severity"], "critica")

    def test_drawdown_ate_10pp_nao_e_critica(self):
        result = detect_degradation(
            _snapshot(max_drawdown=0.10),
            _snapshot(max_drawdown=0.20))
        self.assertEqual(result["severity"], "nenhuma")
        self.assertFalse(result["degraded"])

    def test_profit_factor_abaixo_de_1_e_atencao(self):
        result = detect_degradation(
            _snapshot(profit_factor=1.5),
            _snapshot(profit_factor=0.9))
        self.assertTrue(result["degraded"])
        self.assertEqual(result["severity"], "atencao")

    def test_profit_factor_abaixo_de_1_sem_baseline_alta_nao_alerta(self):
        result = detect_degradation(
            _snapshot(profit_factor=1.1),
            _snapshot(profit_factor=0.9))
        self.assertEqual(result["severity"], "nenhuma")

    def test_expectancia_cai_60_porcento_e_atencao(self):
        result = detect_degradation(
            _snapshot(expectancy=0.02),
            _snapshot(expectancy=0.008))
        self.assertTrue(result["degraded"])
        self.assertEqual(result["severity"], "atencao")

    def test_expectancia_cai_ate_50_porcento_nao_alerta(self):
        result = detect_degradation(
            _snapshot(expectancy=0.02),
            _snapshot(expectancy=0.01))
        self.assertEqual(result["severity"], "nenhuma")

    def test_tudo_estavel_e_nenhuma(self):
        result = detect_degradation(_snapshot(), _snapshot())
        self.assertFalse(result["degraded"])
        self.assertEqual(result["severity"], "nenhuma")
        self.assertEqual(result["reasons"], [])

    def test_valores_none_nao_geram_alerta(self):
        result = detect_degradation(
            _snapshot(expectancy=0.02, profit_factor=1.5),
            _snapshot(expectancy=None, profit_factor=None))
        self.assertEqual(result["severity"], "nenhuma")
        self.assertFalse(result["degraded"])

    def test_baseline_none_nao_gera_alerta(self):
        result = detect_degradation(
            _snapshot(expectancy=None, profit_factor=None),
            _snapshot(expectancy=-0.01, profit_factor=0.9))
        self.assertEqual(result["severity"], "nenhuma")

    def test_drawdown_none_nao_gera_alerta(self):
        # I-03: drawdown ausente (None) é "sem informação" — nunca
        # alerta sozinho e nunca é lido como 0.0.
        result = detect_degradation(
            _snapshot(max_drawdown=0.10),
            _snapshot(max_drawdown=None))
        self.assertEqual(result["severity"], "nenhuma")
        self.assertFalse(result["degraded"])
        result = detect_degradation(
            _snapshot(max_drawdown=None),
            _snapshot(max_drawdown=0.25))
        self.assertEqual(result["severity"], "nenhuma")


class TestCheckDegradation(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def _append_snapshot(self, snapshot_id, created_at, **overrides):
        snap = _snapshot(snapshot_id=snapshot_id, created_at=created_at,
                         **overrides)
        self.mem.append_performance_snapshot(snap)
        return snap

    def test_um_snapshot_amostra_insuficiente(self):
        self._append_snapshot("s-1", NOW)
        result = check_degradation(self.mem, "trend_rsi", "v1.0.0",
                                   "BTC", "1h")
        self.assertFalse(result["degraded"])
        self.assertEqual(result["severity"], "nenhuma")
        self.assertEqual(result["reasons"],
                         ["amostra insuficiente para comparar"])

    def test_zero_snapshots_amostra_insuficiente(self):
        result = check_degradation(self.mem, "trend_rsi", "v1.0.0",
                                   "BTC", "1h")
        self.assertEqual(result["reasons"],
                         ["amostra insuficiente para comparar"])

    def test_dois_snapshots_aplica_as_regras(self):
        t1 = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self._append_snapshot("s-1", t1, expectancy=0.02)
        self._append_snapshot("s-2", NOW, expectancy=-0.01)
        result = check_degradation(self.mem, "trend_rsi", "v1.0.0",
                                   "BTC", "1h")
        self.assertTrue(result["degraded"])
        self.assertEqual(result["severity"], "critica")

    def test_dois_snapshots_estaveis_sem_alerta(self):
        t1 = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self._append_snapshot("s-1", t1)
        self._append_snapshot("s-2", NOW)
        result = check_degradation(self.mem, "trend_rsi", "v1.0.0",
                                   "BTC", "1h")
        self.assertFalse(result["degraded"])
        self.assertEqual(result["severity"], "nenhuma")

    def test_usa_os_dois_mais_recentes(self):
        t1 = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
        t2 = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self._append_snapshot("s-1", t1, expectancy=-0.05)
        self._append_snapshot("s-2", t2, expectancy=0.02)
        self._append_snapshot("s-3", NOW, expectancy=0.02)
        result = check_degradation(self.mem, "trend_rsi", "v1.0.0",
                                   "BTC", "1h")
        # Os dois mais recentes são estáveis: o snapshot antigo
        # degradado não contamina a comparação.
        self.assertEqual(result["severity"], "nenhuma")


class TestWriteMonitoringReport(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.reports_dir = self.tmp / "reports"

    def test_gera_json_valido_e_txt_legivel(self):
        self.mem.append_evaluation(_evaluation("ev-1", NOW))
        snapshot_performance(self.mem, "trend_rsi", "v1.0.0", "BTC",
                             "1h", "desenvolvimento")
        json_path = write_monitoring_report(self.mem,
                                            output_dir=self.reports_dir)
        self.assertTrue(Path(json_path).is_file())
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        self.assertEqual(data["title"], "ORION — Relatório de monitoramento")
        self.assertIn("generated_at", data)
        self.assertIn("combinacoes", data["sections"])
        self.assertEqual(len(data["sections"]["combinacoes"]), 1)
        combo = data["sections"]["combinacoes"][0]
        self.assertEqual(combo["strategy_name"], "trend_rsi")
        self.assertEqual(combo["snapshot"]["n_trades"], 40)
        self.assertEqual(combo["degradation"]["severity"], "nenhuma")

        txt_path = Path(json_path).with_suffix(".txt")
        self.assertTrue(txt_path.is_file())
        txt = txt_path.read_text(encoding="utf-8")
        self.assertIn("ORION — Relatório de monitoramento", txt)
        self.assertIn("trend_rsi", txt)

    def test_contem_contagens_e_veredicto_de_integridade(self):
        self.mem.append_evaluation(_evaluation("ev-1", NOW))
        snapshot_performance(self.mem, "trend_rsi", "v1.0.0", "BTC",
                             "1h", "desenvolvimento")
        json_path = write_monitoring_report(self.mem,
                                            output_dir=self.reports_dir)
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        counts = data["sections"]["tabelas"]
        self.assertEqual(counts["evaluations"], 1)
        self.assertEqual(counts["performance"], 1)
        self.assertEqual(counts["strategy_versions"], 1)
        # 16 tabelas append-only: as 15 originais + family_ledger
        # (U17, Fase 3 Etapa 2).
        self.assertEqual(len(counts), 16)
        self.assertEqual(counts["family_ledger"], 0)
        integrity = data["sections"]["integridade"]
        self.assertEqual(integrity["verdict"], "ok")
        self.assertTrue(integrity["chain_ok"])
        self.assertGreaterEqual(integrity["rows_checked"], 2)

    def test_limiares_marcados_como_provisorios(self):
        # P-45: os limiares de §4.6.2 são provisórios e saem
        # declarados como tais no relatório.
        self.mem.append_evaluation(_evaluation("ev-1", NOW))
        snapshot_performance(self.mem, "trend_rsi", "v1.0.0", "BTC",
                             "1h", "desenvolvimento")
        json_path = write_monitoring_report(self.mem,
                                            output_dir=self.reports_dir)
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        limiares = data["sections"]["limiares"]
        self.assertTrue(limiares["provisorios"])
        self.assertIn("P-45", limiares["origem"])
        self.assertEqual(limiares["critica_drawdown_pp"], 0.10)
        self.assertEqual(limiares["atencao_queda_expectancia"], 0.50)

    def test_segunda_chamada_no_mesmo_segundo_nao_sobrescreve(self):
        json_path_1 = write_monitoring_report(
            self.mem, output_dir=self.reports_dir)
        json_path_2 = write_monitoring_report(
            self.mem, output_dir=self.reports_dir)
        self.assertNotEqual(json_path_1, json_path_2)
        self.assertTrue(Path(json_path_1).is_file())
        self.assertTrue(Path(json_path_2).is_file())
        self.assertIn("_2", Path(json_path_2).name)
        self.assertTrue(Path(json_path_2).with_suffix(".txt").is_file())

    def test_sem_snapshots_relatorio_vazio_mas_valido(self):
        json_path = write_monitoring_report(self.mem,
                                            output_dir=self.reports_dir)
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        self.assertEqual(data["sections"]["combinacoes"], [])
        self.assertEqual(data["sections"]["integridade"]["verdict"], "ok")

    def test_diretorio_padrao_e_storage_reports(self):
        # Só verifica o caminho construído, sem escrever no real:
        # o default do parâmetro é "storage/reports".
        import inspect
        sig = inspect.signature(write_monitoring_report)
        self.assertEqual(sig.parameters["output_dir"].default,
                         "storage/reports")


class TestWriteCycleReport(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def test_json_e_txt_escritos(self):
        out = self.tmp / "rel" / "ciclo"
        json_path = write_cycle_report(
            out, "Título", {"a": "texto", "b": {"x": 1}, "c": [1, 2]})
        self.assertEqual(json_path, str(out) + ".json")
        data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        self.assertEqual(data["title"], "Título")
        self.assertIn("generated_at", data)
        self.assertEqual(data["sections"]["a"], "texto")
        self.assertEqual(data["sections"]["b"], {"x": 1})
        txt = Path(json_path).with_suffix(".txt").read_text(
            encoding="utf-8")
        self.assertIn("Título", txt)
        self.assertIn("== a ==", txt)
        self.assertIn("texto", txt)

    def test_aceita_str_e_path_e_cria_diretorio_pai(self):
        json_path = write_cycle_report(
            str(self.tmp / "novo" / "sub" / "r"), "T", {"s": "v"})
        self.assertTrue(Path(json_path).is_file())
        self.assertTrue(Path(json_path).with_suffix(".txt").is_file())

    def test_versionamento_de_nome(self):
        out = self.tmp / "relatorio"
        first = write_cycle_report(out, "T", {"s": "1"})
        second = write_cycle_report(out, "T", {"s": "2"})
        third = write_cycle_report(out, "T", {"s": "3"})
        self.assertEqual(first, str(out) + ".json")
        self.assertEqual(second, str(out) + "_2.json")
        self.assertEqual(third, str(out) + "_3.json")
        self.assertEqual(
            json.loads(Path(second).read_text(encoding="utf-8"))
            ["sections"]["s"], "2")
        self.assertTrue(Path(second).with_suffix(".txt").is_file())

    def test_extensao_json_no_caminho_e_respeitada(self):
        out = self.tmp / "relatorio.json"
        json_path = write_cycle_report(out, "T", {"s": "v"})
        self.assertEqual(json_path, str(out))
        self.assertTrue(Path(json_path).with_suffix(".txt").is_file())


if __name__ == "__main__":
    unittest.main()
