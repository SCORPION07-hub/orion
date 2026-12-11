"""Testes Wave 3/4 — agente W34-DATA (dados/monitor/risk).

Itens: I14 (acessor mediado), I-09/I-35 (integração do risk +
bloqueio por drawdown), I-05 (períodos por ano), I-23 (hash do
manifesto na carga), I-32 (volume zero fora da SMA), I-67 (ordem
de fontes B3), I-69 (cobertura do bootstrap).

Red-green: escritos ANTES das correções — falham no HEAD
``fdddea4``/``6c8b04c`` e passam depois. Bancos temporários e
diretórios temporários; nunca o banco real, nunca o holdout.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    BootstrapResult,
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    FrozenDict,
    Metrics,
    StrategyVersion,
    TradeRecord,
)
from core.memory import Memory  # noqa: E402
from data.errors import InvalidSymbol, SourceUnavailable  # noqa: E402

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


def _experiment(mem, experiment_id):
    """Experimento mínimo (a FK evaluations.experiment_id exige)."""
    mem.append_experiment(ExperimentRecord(
        experiment_id=experiment_id, hypothesis_id=None,
        method="backtest", segment="desenvolvimento", costs=COSTS,
        family_m=None, git_commit="abc", status="executado",
        result_summary=FrozenDict({"n_trades": 0}), created_at=NOW))


def _evaluation(evaluation_id, created_at=NOW, experiment_id=None,
                bootstrap=None, **metric_overrides):
    return EvaluationRecord(
        evaluation_id=evaluation_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        segment="desenvolvimento", method="backtest", warm_up=250,
        min_warm_up=200, costs=COSTS, periods_per_year=8760,
        metrics=_metrics(**metric_overrides), r1_pvalue=0.2,
        r1_n_sims=1000, r1_seed=42, bootstrap=bootstrap, family_m=None,
        experiment_id=experiment_id, git_commit="abc",
        pandas_version="2.0", python_version="3.12",
        created_at=created_at)


def _trade(trade_id, entry_time, experiment_id, return_net=0.01):
    return TradeRecord(
        trade_id=trade_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        entry_time=entry_time, exit_time=entry_time,
        entry_price=100.0, exit_price=100.0 * (1 + return_net),
        entry_idx=0, exit_idx=10, return_net=return_net,
        return_gross=return_net + 0.002, fees=2.0,
        entry_capital=10000.0,
        exit_capital=10000.0 * (1 + return_net), origin="simulada",
        costs=COSTS, context_id=None, experiment_id=experiment_id,
        git_commit="abc", created_at=NOW)


def _month_trades(mem, experiment_id, months, per_month=2):
    """Grava trades em ``months`` meses distintos (``YYYY-MM``)."""
    n = 0
    for month in months:
        year, mon = month.split("-")
        for _ in range(per_month):
            n += 1
            mem.append_trade(_trade(
                f"tr-{experiment_id}-{n}",
                datetime(int(year), int(mon), 15, tzinfo=timezone.utc),
                experiment_id))
    return n


# ---------------------------------------------------------------------------
# I14 — acessor mediado bootstrap_status (P-32, opção (c), revisão §5).
# ---------------------------------------------------------------------------

class TestBootstrapStatus(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_ok_devolve_ic_identico_ao_gravado(self):
        boot = BootstrapResult(
            observed_expectancy=0.02, ci_low=0.005, ci_high=0.03,
            ci=0.90, n_months=24, n_resamples=10000, seed=7)
        _experiment(self.mem, "exp-ok")
        self.mem.append_evaluation(_evaluation(
            "ev-ok", experiment_id="exp-ok", bootstrap=boot))
        from learning.adapters import bootstrap_status
        status = bootstrap_status(self.mem, "ev-ok")
        self.assertIsInstance(status, FrozenDict)
        self.assertEqual(status["evaluation_id"], "ev-ok")
        self.assertEqual(status["status"], "ok")
        self.assertAlmostEqual(status["ci_low"], 0.005)
        self.assertAlmostEqual(status["ci_high"], 0.03)
        self.assertEqual(status["n_months"], 24)
        self.assertEqual(status["n_resamples"], 10000)
        self.assertEqual(status["seed"], 7)
        self.assertIsNone(status["reason"])
        with self.assertRaises(TypeError):
            status["ci_low"] = 0.0

    def test_poucos_meses_recomposto_via_trades(self):
        _experiment(self.mem, "exp-4m")
        self.mem.append_evaluation(_evaluation(
            "ev-4m", experiment_id="exp-4m", bootstrap=None))
        _month_trades(self.mem, "exp-4m",
                      ["2025-01", "2025-02", "2025-03", "2025-04"])
        from learning.adapters import bootstrap_status
        status = bootstrap_status(self.mem, "ev-4m")
        self.assertEqual(status["status"], "ausente")
        self.assertEqual(status["reason"], "poucos_meses")
        self.assertEqual(status["n_months"], 4)
        self.assertIsNone(status["ci_low"])
        self.assertIsNone(status["ci_high"])

    def test_sem_trades(self):
        _experiment(self.mem, "exp-0t")
        self.mem.append_evaluation(_evaluation(
            "ev-0t", experiment_id="exp-0t", bootstrap=None))
        from learning.adapters import bootstrap_status
        status = bootstrap_status(self.mem, "ev-0t")
        self.assertEqual(status["status"], "ausente")
        self.assertEqual(status["reason"], "sem_trades")
        self.assertEqual(status["n_months"], 0)

    def test_motivo_nao_registrado_com_12_meses_ou_mais(self):
        # NULL histórico com >= 12 meses: a causa (I13) é
        # irrecuperável — não inventar motivo.
        _experiment(self.mem, "exp-12m")
        self.mem.append_evaluation(_evaluation(
            "ev-12m", experiment_id="exp-12m", bootstrap=None))
        months = [f"2025-{m:02d}" for m in range(1, 13)]
        _month_trades(self.mem, "exp-12m", months)
        from learning.adapters import bootstrap_status
        status = bootstrap_status(self.mem, "ev-12m")
        self.assertEqual(status["status"], "ausente")
        self.assertEqual(status["reason"], "motivo_nao_registrado")
        self.assertEqual(status["n_months"], 12)

    def test_avaliacao_inexistente_falha_fechada(self):
        from learning.adapters import bootstrap_status
        with self.assertRaises(ValueError):
            bootstrap_status(self.mem, "ev-que-nao-existe")


class TestMonitorExplicaBootstrap(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_relatorio_explica_bootstrap_null(self):
        # Avaliação com bootstrap NULL (4 meses) + snapshot: o
        # relatório tem de trazer o motivo por combinação.
        from learning.monitor import (
            snapshot_performance,
            write_monitoring_report,
        )
        _experiment(self.mem, "exp-4m")
        self.mem.append_evaluation(_evaluation(
            "ev-4m", experiment_id="exp-4m", bootstrap=None))
        _month_trades(self.mem, "exp-4m",
                      ["2025-01", "2025-02", "2025-03", "2025-04"])
        snapshot_performance(self.mem, "trend_rsi", "v1.0.0", "BTC",
                             "1h", "desenvolvimento")
        out_dir = self.tmp / "reports"
        json_path = write_monitoring_report(self.mem, output_dir=out_dir)
        text = Path(json_path).read_text(encoding="utf-8")
        self.assertGreater(text.lower().count("bootstrap"), 0)
        self.assertIn("poucos_meses", text)
        data = json.loads(text)
        entries = data["sections"]["combinacoes"]
        self.assertEqual(len(entries), 1)
        boot = entries[0]["bootstrap"]
        self.assertEqual(boot["status"], "ausente")
        self.assertEqual(boot["reason"], "poucos_meses")
        self.assertEqual(boot["n_months"], 4)

    def test_monitor_nao_le_bootstrap_json_direto(self):
        # Guarda da mediação (§5.10): o conhecimento do esquema de
        # evaluations.bootstrap_json vive só em adapters.py.
        source = (PROJECT_ROOT / "learning" / "monitor.py").read_text(
            encoding="utf-8")
        self.assertNotIn("bootstrap_json", source)


# ---------------------------------------------------------------------------
# I-09/I-35 — risk/ integrado: position_size consulta o bloqueio;
# autoridade única de dimensionamento; demo dentro do limite.
# ---------------------------------------------------------------------------

class TestRiskDrawdownBlock(unittest.TestCase):
    def test_position_size_zero_quando_bloqueado_por_drawdown(self):
        from risk.limits import RiskLimits
        from risk.manager import RiskManager
        mgr = RiskManager(RiskLimits(max_drawdown=0.10),
                          capital=10000.0)
        mgr.update_equity(9000.0)
        self.assertEqual(mgr.blocked_reason, "drawdown")
        self.assertEqual(mgr.position_size(10000.0, 100.0), 0.0)

    def test_position_size_zero_quando_bloqueado_por_perda_diaria(self):
        from risk.limits import RiskLimits
        from risk.manager import RiskManager
        mgr = RiskManager(RiskLimits(max_daily_loss=0.02),
                          capital=10000.0)
        mgr.open_position(1000.0)
        mgr.close_position(1000.0, -250.0)
        self.assertEqual(mgr.blocked_reason, "daily_loss")
        self.assertEqual(mgr.position_size(10000.0, 100.0), 0.0)

    def test_position_size_normal_quando_livre(self):
        from risk.manager import RiskManager
        mgr = RiskManager(capital=10000.0)
        self.assertAlmostEqual(mgr.position_size(10000.0, 100.0), 50.0)

    def test_plan_position_eh_autoridade_unica_com_gate(self):
        # Um só chamado decide tamanho E bloqueio: bloqueado ->
        # size 0 + motivo; livre -> size > 0; limite de exposição
        # também veta (sem abrir posição nenhuma).
        from risk.limits import RiskLimits
        from risk.manager import RiskManager
        mgr = RiskManager(RiskLimits(max_drawdown=0.10),
                          capital=10000.0)
        mgr.update_equity(8500.0)
        plan = mgr.plan_position(10000.0, 100.0)
        self.assertFalse(plan["allowed"])
        self.assertEqual(plan["size"], 0.0)
        self.assertIn("drawdown", plan["reason"])
        mgr2 = RiskManager(capital=10000.0)
        plan2 = mgr2.plan_position(10000.0, 100.0)
        self.assertTrue(plan2["allowed"])
        self.assertAlmostEqual(plan2["size"], 50.0)
        self.assertGreater(plan2["value"], 0.0)
        self.assertEqual(plan2["reason"], "")

    def test_risk_nao_esta_mais_dormente(self):
        import risk
        self.assertFalse(hasattr(risk, "DORMANT"))
        self.assertEqual(risk.STATUS, "integrado")


class TestRiskDemoDrawdown(unittest.TestCase):
    def test_demo_bloqueia_por_drawdown_e_dd_fica_no_limite(self):
        # Série sintética em queda constante (-0,5%/h) com sinal BUY
        # sempre: sem o bloqueio por drawdown o DD acumularia muito
        # além dos 10%; com ele, o DD fica no limite + a perda
        # máxima de UMA operação em aberto (risco 1%/trade).
        from scripts.risk_demo import simulate_with_risk
        n = 500
        closes = [100.0 * (0.995 ** i) for i in range(n)]
        stamps = pd.date_range("2026-01-01", periods=n, freq="1h",
                               tz="UTC")
        df = pd.DataFrame({
            "timestamp": stamps,
            "open": closes,
            "high": [c * 1.001 for c in closes],
            "low": [c * 0.999 for c in closes],
            "close": closes,
            "signal": ["BUY"] * n,
        })
        stats = simulate_with_risk(df, capital=10000.0)
        self.assertIn("bloqueado: drawdown", stats["blocked"])
        self.assertGreater(stats["blocked"]["bloqueado: drawdown"], 0)
        # Limite 10% + 1% (uma operação em aberto, stop limitado).
        self.assertLessEqual(stats["max_drawdown"], 0.10 + 0.01)


# ---------------------------------------------------------------------------
# I-05 — períodos por ano derivados do timeframe (não de lista de símbolos).
# ---------------------------------------------------------------------------

class TestPeriodsPerYear(unittest.TestCase):
    def test_pares_existentes_preservados(self):
        from learning.adapters import periods_per_year_for
        self.assertEqual(periods_per_year_for("BTC", "1h"), 8760)
        self.assertEqual(periods_per_year_for("BTC", "1d"), 365)
        self.assertEqual(periods_per_year_for("ETH", "1d"), 365)
        for symbol in ("PETR4", "VALE3", "HGLG11", "MXRF11"):
            self.assertEqual(periods_per_year_for(symbol, "1d"), 252)

    def test_eth_1h_e_m1_aceitos(self):
        from learning.adapters import periods_per_year_for
        self.assertEqual(periods_per_year_for("ETH", "1h"), 8760)
        self.assertEqual(periods_per_year_for("BTC", "1m"), 525600)
        self.assertEqual(periods_per_year_for("BTC", "M1"), 525600)
        self.assertEqual(periods_per_year_for("ETH", "15m"), 35040)

    def test_simbolo_novo_generaliza_sem_lista(self):
        # Qualquer ticker B3 (4 letras + dígito) -> 252/dia;
        # qualquer cripto -> 365/dia. Nada hardcoded por símbolo.
        from learning.adapters import periods_per_year_for
        self.assertEqual(periods_per_year_for("ITUB4", "1d"), 252)
        self.assertEqual(periods_per_year_for("BBAS3", "1d"), 252)
        self.assertEqual(periods_per_year_for("SOL", "1d"), 365)
        self.assertEqual(periods_per_year_for("SOL", "1h"), 8760)

    def test_intraday_b3_sem_calendario_e_timeframe_invalido(self):
        # B3 intraday não tem calendário definido no sistema:
        # falha fechada, não número inventado. Timeframe
        # desconhecido também falha.
        from learning.adapters import periods_per_year_for
        with self.assertRaises(ValueError):
            periods_per_year_for("PETR4", "1h")
        with self.assertRaises(ValueError):
            periods_per_year_for("BTC", "3h")


# ---------------------------------------------------------------------------
# I-23 — load_history verifica o hash do manifesto (falha fechada).
# ---------------------------------------------------------------------------

class TestLoadHistoryHash(unittest.TestCase):
    def _candles(self, n=5):
        ts = pd.date_range("2026-12-01", periods=n, freq="D", tz="UTC")
        return pd.DataFrame({
            "timestamp": list(ts), "symbol": ["PETR4"] * n,
            "open": [10.0] * n, "high": [11.0] * n, "low": [9.5] * n,
            "close": [10.5] * n, "volume": [100.0] * n,
            "source": ["brapi"] * n,
        })

    def _saved(self, tmp):
        from data import history
        with patch.object(history, "HISTORY_DIR", Path(tmp)):
            df = self._candles()
            quality = history.validate_history(df, 86400, market="stock")
            csv_path, manifest_path = history.save_history(
                df, "brapi", "PETR4", "1d", quality,
                history.PROVENTOS_PRICE_ONLY, granularity_seconds=86400)
        return Path(tmp), csv_path, manifest_path

    def test_roundtrip_com_hash_ok(self):
        from data import history
        tmp, _, _ = self._saved(tempfile.mkdtemp())
        try:
            with patch.object(history, "HISTORY_DIR", tmp):
                df, manifest = history.load_history(
                    "brapi", "PETR4", "1d")
            self.assertEqual(len(df), 5)
            self.assertIn("data_sha256", manifest)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_csv_adulterado_recusado(self):
        from data import history
        tmp, csv_path, _ = self._saved(tempfile.mkdtemp())
        try:
            # Adultera o CSV depois da escrita (hash não confere).
            with open(csv_path, "a", encoding="utf-8") as fh:
                fh.write("2026-12-06T00:00:00+00:00,PETR4,10,11,9.5,"
                         "99.9,100,brapi\n")
            with patch.object(history, "HISTORY_DIR", tmp):
                with self.assertRaisesRegex(ValueError, "sha256|hash"):
                    history.load_history("brapi", "PETR4", "1d")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_manifesto_sem_hash_recusado(self):
        from data import history
        tmp, _, manifest_path = self._saved(tempfile.mkdtemp())
        try:
            manifest = json.loads(manifest_path.read_text())
            del manifest["data_sha256"]
            manifest_path.write_text(json.dumps(manifest))
            with patch.object(history, "HISTORY_DIR", tmp):
                with self.assertRaisesRegex(ValueError, "sha256|hash"):
                    history.load_history("brapi", "PETR4", "1d")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_sem_manifesto_carrega_como_antes(self):
        # Compatibilidade legada: sem arquivo de manifesto não há
        # hash a verificar — a carga segue como antes, com {}.
        from data import history
        tmp, _, manifest_path = self._saved(tempfile.mkdtemp())
        try:
            manifest_path.unlink()
            with patch.object(history, "HISTORY_DIR", tmp):
                df, manifest = history.load_history(
                    "brapi", "PETR4", "1d")
            self.assertEqual(len(df), 5)
            self.assertEqual(manifest, {})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------------------
# I-32 — volume_sma exclui os volumes zero do cálculo.
# ---------------------------------------------------------------------------

class TestVolumeSmaExcluiZero(unittest.TestCase):
    def test_zero_excluido_da_media(self):
        from indicators.volume import volume_sma
        # 19 volumes 100 + 1 zero na janela de 20: a média é 100
        # (só os não-zero), não 95 (com o zero dentro).
        v = pd.Series([100.0] * 19 + [0.0] + [100.0])
        out = volume_sma(v, 20)
        self.assertAlmostEqual(out.iloc[19], 100.0)

    def test_ratio_zero_com_sma_valida_e_zero(self):
        from indicators.volume import volume_ratio, volume_sma
        v = pd.Series([100.0] * 19 + [0.0] + [100.0])
        self.assertAlmostEqual(volume_sma(v, 20).iloc[19], 100.0)
        self.assertEqual(volume_ratio(v, 20).iloc[19], 0.0)

    def test_tudo_zero_indefinido(self):
        from indicators.volume import volume_ratio, volume_sma
        v = pd.Series([0.0] * 25)
        self.assertTrue(volume_sma(v, 20).isna().all())
        self.assertTrue(volume_ratio(v, 20).isna().all())

    def test_serie_limpa_identica_a_formula_antiga(self):
        # Sem zeros, o resultado NÃO muda (regressão: goldens I-49
        # e o teste de conformidade do contexto dependem disso).
        import numpy as np
        from indicators.volume import volume_ratio, volume_sma
        rng = np.random.default_rng(7)
        v = pd.Series(rng.uniform(50.0, 150.0, size=60))
        esperado_sma = v.rolling(window=20).mean()
        pd.testing.assert_series_equal(volume_sma(v, 20), esperado_sma)
        esperado_ratio = v / esperado_sma
        pd.testing.assert_series_equal(volume_ratio(v, 20),
                                       esperado_ratio)

    def test_warm_up_preservado_primeiras_19_linhas_nan(self):
        from indicators.volume import volume_sma
        v = pd.Series([100.0] * 30)
        out = volume_sma(v, 20)
        self.assertTrue(out.iloc[:19].isna().all())
        self.assertAlmostEqual(out.iloc[19], 100.0)


# ---------------------------------------------------------------------------
# I-67 — ordem de fontes B3: Brapi primeiro nos dois caminhos (D-X24).
# ---------------------------------------------------------------------------

def _df_b3(source):
    return pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-12-06T10:00:00Z"]),
        "symbol": ["PETR4"], "open": [10.0], "high": [11.0], "low": [9.5],
        "close": [10.5], "volume": [100.0], "source": [source],
    })


class TestCollectorBrapiPrimeiro(unittest.TestCase):
    def setUp(self):
        import data.cache as cache_mod
        import data.storage as storage_mod
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cache = cache_mod.CACHE_DIR
        self.orig_raw = storage_mod.RAW_DIR
        cache_mod.CACHE_DIR = Path(self.tmp.name) / "cache"
        storage_mod.RAW_DIR = Path(self.tmp.name) / "raw"

    def tearDown(self):
        import data.cache as cache_mod
        import data.storage as storage_mod
        cache_mod.CACHE_DIR = self.orig_cache
        storage_mod.RAW_DIR = self.orig_raw
        self.tmp.cleanup()

    @patch("data.collector.brapi.fetch_ohlcv",
           return_value=_df_b3("brapi"))
    @patch("data.collector.yahoo.fetch_ohlcv")
    def test_1d_brapi_primeiro_yahoo_nem_chamado(
            self, mock_yahoo, mock_brapi):
        from data import collector
        df, source, cached = collector.collect(
            "PETR4", "stock", use_cache=False, timeframe="1d")
        self.assertEqual(source, "brapi")
        mock_brapi.assert_called_once()
        self.assertEqual(mock_brapi.call_args.kwargs.get("interval"),
                         "1d")
        mock_yahoo.assert_not_called()

    @patch("data.collector.brapi.fetch_ohlcv",
           side_effect=SourceUnavailable("brapi fora"))
    @patch("data.collector.yahoo.fetch_ohlcv",
           return_value=_df_b3("yahoo"))
    def test_1d_brapi_falha_yahoo_fallback_mesmo_timeframe(
            self, mock_yahoo, mock_brapi):
        from data import collector
        df, source, cached = collector.collect(
            "PETR4", "stock", use_cache=False, timeframe="1d")
        self.assertEqual(source, "yahoo")
        # A Brapi foi tentada PRIMEIRO e falhou; o Yahoo é fallback.
        mock_brapi.assert_called_once()
        self.assertEqual(mock_brapi.call_args.kwargs.get("interval"),
                         "1d")
        self.assertEqual(mock_yahoo.call_args.kwargs.get("interval"),
                         "1d")
        self.assertFalse(df.attrs["orion"]["timeframe_fallback"])

    @patch("data.collector.brapi.fetch_ohlcv",
           side_effect=InvalidSymbol("símbolo inválido"))
    @patch("data.collector.yahoo.fetch_ohlcv")
    def test_1d_simbolo_invalido_nao_cai_no_fallback(
            self, mock_yahoo, mock_brapi):
        from data import collector
        with self.assertRaises(InvalidSymbol):
            collector.collect("XXXX", "stock", use_cache=False,
                              timeframe="1d")
        mock_yahoo.assert_not_called()

    @patch("data.collector.yahoo.fetch_ohlcv",
           return_value=_df_b3("yahoo"))
    @patch("data.collector.brapi.fetch_ohlcv")
    def test_1h_yahoo_direto_brapi_nao_serve_intraday(
            self, mock_brapi, mock_yahoo):
        # Brapi só serve 1d: pedido 1h vai direto ao Yahoo, sem
        # chamar a Brapi com um timeframe que ela não serve.
        from data import collector
        df, source, cached = collector.collect(
            "PETR4", "stock", use_cache=False, timeframe="1h")
        self.assertEqual(source, "yahoo")
        mock_brapi.assert_not_called()
        self.assertEqual(mock_yahoo.call_args.kwargs.get("interval"),
                         "1h")

    @patch("data.collector.yahoo.fetch_ohlcv",
           side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv",
           return_value=_df_b3("brapi"))
    def test_1h_yahoo_falha_recusa_sem_fallback_explicito(
            self, mock_brapi, mock_yahoo):
        # Sem pedido explícito, trocar 1h -> 1d é recusado (Q2).
        from data import collector
        from data.errors import TimeframeMismatch
        with self.assertRaises(TimeframeMismatch):
            collector.collect("PETR4", "stock", use_cache=False,
                              timeframe="1h")
        mock_brapi.assert_not_called()

    @patch("data.collector.yahoo.fetch_ohlcv",
           side_effect=SourceUnavailable("yahoo fora"))
    @patch("data.collector.brapi.fetch_ohlcv",
           return_value=_df_b3("brapi"))
    def test_1h_fallback_explicito_para_1d_registrado(
            self, mock_brapi, mock_yahoo):
        from data import collector
        df, source, cached = collector.collect(
            "PETR4", "stock", use_cache=False, timeframe="1h",
            allow_timeframe_fallback=True)
        self.assertEqual(source, "brapi")
        meta = df.attrs["orion"]
        self.assertEqual(meta["requested_timeframe"], "1h")
        self.assertEqual(meta["timeframe"], "1d")
        self.assertTrue(meta["timeframe_fallback"])


class TestFetchB3HistoryOrdem(unittest.TestCase):
    @patch("data.history.brapi.fetch_ohlcv",
           return_value=_df_b3("brapi"))
    @patch("data.history.yahoo.fetch_ohlcv")
    def test_brapi_primeiro(self, mock_yahoo, mock_brapi):
        from data import history
        df, source, proventos = history.fetch_b3_history("PETR4")
        self.assertEqual(source, "brapi")
        self.assertEqual(proventos, history.PROVENTOS_PRICE_ONLY)
        mock_yahoo.assert_not_called()

    @patch("data.history.brapi.fetch_ohlcv",
           side_effect=SourceUnavailable("brapi fora"))
    @patch("data.history.yahoo.fetch_ohlcv",
           return_value=_df_b3("yahoo"))
    def test_brapi_falha_yahoo_fallback_ajustado(
            self, mock_yahoo, mock_brapi):
        from data import history
        df, source, proventos = history.fetch_b3_history("HGLG11")
        self.assertEqual(source, "yahoo")
        self.assertEqual(proventos, history.PROVENTOS_ADJUSTED)
        self.assertEqual(mock_yahoo.call_args.args[0], "HGLG11.SA")
        self.assertTrue(mock_yahoo.call_args.kwargs.get("adjusted"))


# ---------------------------------------------------------------------------
# I-69 — estudo de cobertura do bootstrap (D-X19).
# ---------------------------------------------------------------------------

class TestEstudoCoberturaBootstrap(unittest.TestCase):
    def test_estudo_pequeno_deterministico_e_estruturado(self):
        from scripts.estudo_cobertura_bootstrap import (
            run_coverage_study,
        )
        result = run_coverage_study(
            n_reps=5, n_resamples=100, seed=123,
            scenarios=["normal_positiva"])
        self.assertEqual(result["n_reps"], 5)
        self.assertEqual(result["n_resamples"], 100)
        self.assertEqual(len(result["scenarios"]), 1)
        row = result["scenarios"][0]
        self.assertEqual(row["name"], "normal_positiva")
        self.assertGreaterEqual(row["coverage"], 0.0)
        self.assertLessEqual(row["coverage"], 1.0)
        self.assertEqual(row["n"], 5)
        again = run_coverage_study(
            n_reps=5, n_resamples=100, seed=123,
            scenarios=["normal_positiva"])
        self.assertEqual(result, again)

    def test_cenario_desconhecido_falha_fechada(self):
        from scripts.estudo_cobertura_bootstrap import (
            run_coverage_study,
        )
        with self.assertRaises(ValueError):
            run_coverage_study(n_reps=2, n_resamples=50, seed=1,
                               scenarios=["nao_existe"])


if __name__ == "__main__":
    unittest.main()
