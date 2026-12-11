"""Testes da Wave 2c — higiene (DUP/I-06, MORTO/I-07, GOD/I-51, I-09, I-48).

Red-green: cada teste aqui prova equivalência antes/depois (mesmas
entradas -> mesmas saídas) ou a remoção comprovada de código morto.
O golden de backtest/seletor foi capturado ANTES de qualquer
refatoração (tests/golden_wave2c.json, gerado por /tmp/golden_wave2c.py
no HEAD 99e6ff2) e é comparado byte a byte (JSON canônico).

Bancos e diretórios temporários; nunca toca no banco real nem no holdout.
"""
import importlib.util
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from core.memory import Memory
from learning.selector import check_criteria_forward
from risk import RiskManager
from strategies.backtest import evaluate_strategy, run_backtest

GOLDEN = json.loads(
    (PROJECT_ROOT / "tests" / "golden_wave2c.json").read_text())

# D-X20 (M-06/I-70): custos e warm-up EXPLÍCITOS em toda chamada —
# zero declarado (o golden foi capturado com custo zero e warm_up=0;
# nada muda nos valores comparados byte a byte).
ZERO = {"fee_pct": 0.0, "slippage_bps": 0, "warm_up": 0}


def _load_script(name):
    """Carrega um script (fora de pacote) como módulo, sem executar main."""
    spec = importlib.util.spec_from_file_location(
        name, PROJECT_ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canon(obj):
    return json.loads(json.dumps(obj, default=str, sort_keys=True))


def _df_fixture(n=120, seed=7, vol_zero_rows=(), close_start=100.0):
    import random
    rng = random.Random(seed)
    closes, vols, sigs = [], [], []
    price = close_start
    for i in range(n):
        price *= 1 + rng.uniform(-0.02, 0.02)
        closes.append(round(price, 4))
        vols.append(0 if i in vol_zero_rows else 1000 + i)
        sigs.append("BUY" if i % 10 == 0
                    else ("SELL" if i % 10 == 5 else "WAIT"))
    ts = pd.date_range("2026-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({"timestamp": ts, "symbol": "BTC",
                         "source": "coinbase",
                         "open": closes, "high": [c * 1.01 for c in closes],
                         "low": [c * 0.99 for c in closes], "close": closes,
                         "volume": vols, "signal": sigs})


_FMT_CASES = [None, float("inf"), float("-inf"), 0.0, 1.23456789, -2.5, 3]
_VERDICT_CASES = [
    {"test_total_trades": 0, "test_pooled_profit_factor": None,
     "test_mean_return": 0.0, "test_profitable_windows": 0, "n_windows": 6},
    {"test_total_trades": 5, "test_pooled_profit_factor": 9.9,
     "test_mean_return": 0.05, "test_profitable_windows": 6, "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": 1.8,
     "test_mean_return": 0.01, "test_profitable_windows": 5, "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": 0.7,
     "test_mean_return": -0.01, "test_profitable_windows": 1,
     "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": 1.1,
     "test_mean_return": 0.001, "test_profitable_windows": 3,
     "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": None,
     "test_mean_return": 0.0, "test_profitable_windows": 3, "n_windows": 6},
]
_JSONABLE_CASES = [
    float("inf"), float("-inf"), float("nan"), 1.5, "x", None,
    {"a": float("inf"), "b": [1, float("nan")]},
    (1, float("-inf")),
    datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc),
]


class TestDupFormatoUnificado(unittest.TestCase):
    """I-06: _fmt/verdict/_jsonable copiados em 3 scripts -> um só lugar."""

    @classmethod
    def setUpClass(cls):
        cls.reevaluate = _load_script("reevaluate")
        cls.reevaluate_lab = _load_script("reevaluate_lab")
        cls.run_exp2 = _load_script("run_exp2")
        cls.walkforward_report = _load_script("walkforward_report")
        from reports import format as shared
        cls.shared = shared

    def test_fmt_tres_copias_concordam_e_shared_igual(self):
        for x in _FMT_CASES:
            for digits in (4, 2):
                esperado = self.reevaluate._fmt(x, digits)
                self.assertEqual(self.reevaluate_lab._fmt(x, digits),
                                 esperado, f"_fmt lab x={x}")
                self.assertEqual(self.run_exp2._fmt(x, digits),
                                 esperado, f"_fmt exp2 x={x}")
                self.assertEqual(
                    self.walkforward_report._fmt(x, digits), esperado,
                    f"_fmt wf-report x={x} digits={digits}")
                self.assertEqual(self.shared.fmt_number(x, digits),
                                 esperado, f"shared x={x}")

    def test_verdict_tres_copias_concordam_e_shared_igual(self):
        for summary in _VERDICT_CASES:
            esperado = self.reevaluate.verdict(summary)
            self.assertEqual(self.reevaluate_lab.verdict(summary), esperado)
            self.assertEqual(self.run_exp2.verdict(summary), esperado)
            self.assertEqual(
                self.shared.verdict_walkforward(summary), esperado)

    def test_jsonable_tres_copias_concordam_e_shared_igual(self):
        for obj in _JSONABLE_CASES:
            esperado = self.reevaluate._jsonable(obj)
            self.assertEqual(self.reevaluate_lab._jsonable(obj), esperado)
            self.assertEqual(self.run_exp2._jsonable(obj), esperado)
            self.assertEqual(self.shared.jsonable(obj), esperado)

    def test_reevaluate_usa_o_modulo_compartilhado(self):
        # Unificação de verdade, não só equivalência: o script
        # permitido importa o canônico em vez de definir cópia local.
        self.assertIs(self.reevaluate.verdict,
                      self.shared.verdict_walkforward)
        self.assertIs(self.reevaluate._fmt, self.shared.fmt_number)
        self.assertIs(self.reevaluate._jsonable, self.shared.jsonable)
        self.assertIs(self.walkforward_report._fmt,
                      self.shared.fmt_number)

    def test_simulated_trade_return_canonical_e_adapters(self):
        # O canônico vive em learning/adapters.py; os scripts
        # proibidos (reevaluate_lab/run_exp2) ainda têm cópia local
        # — aqui só se prova que a fórmula é a mesma.
        from learning.adapters import _simulated_trade_return as canon
        closes = [100.0, 101.0, 99.5, 105.0]
        for entry, exit_ in ((0, 1), (0, 3), (2, 3)):
            esperado = canon(closes, entry, exit_, 0.001, 5)
            self.assertAlmostEqual(
                self.reevaluate_lab._simulated_trade_return(
                    closes, entry, exit_), esperado)
            self.assertAlmostEqual(
                self.run_exp2._simulated_trade_return(
                    closes, entry, exit_), esperado)


class TestDupTempoUnificado(unittest.TestCase):
    """I-06: _now()/_now_iso() copiados em learning/core/reports."""

    @classmethod
    def setUpClass(cls):
        from core import timeutil
        cls.timeutil = timeutil

    def test_now_utc_semantica_do_engine(self):
        now = self.timeutil.now_utc()
        self.assertIsNotNone(now.tzinfo)
        self.assertEqual(now.tzinfo, timezone.utc)
        naive = datetime(2026, 12, 10, 12, 0, 0)
        self.assertEqual(self.timeutil.now_utc(naive),
                         naive.replace(tzinfo=timezone.utc))
        aware = datetime(2026, 12, 10, 12, 0, 0,
                         tzinfo=timezone.utc)
        self.assertIs(self.timeutil.now_utc(aware), aware)

    def test_now_iso_formato(self):
        text = self.timeutil.now_iso()
        self.assertTrue(text.endswith("Z"), text)
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        self.assertEqual(parsed.tzinfo, timezone.utc)

    def test_modulos_usam_o_canonico(self):
        from learning import engine as engine_mod
        from learning import lab as lab_mod
        from learning import monitor as monitor_mod
        from core import memory as memory_mod
        from reports import cycle as cycle_mod
        self.assertIs(lab_mod._now, self.timeutil.now_utc)
        self.assertIs(monitor_mod._now, self.timeutil.now_utc)
        self.assertIs(engine_mod._now, self.timeutil.now_utc)
        self.assertIs(memory_mod._now_iso, self.timeutil.now_iso)
        self.assertIs(cycle_mod._now_iso, self.timeutil.now_iso)

    def test_simulation_ainda_local_mas_com_mesma_saida(self):
        # simulation.py é arquivo proibido (outro especialista):
        # a cópia local fica, mas o comportamento é o mesmo.
        from learning import simulation as sim_mod
        got = sim_mod._now()
        self.assertIsNotNone(got.tzinfo)
        self.assertEqual(got.tzinfo, timezone.utc)


class TestMortoRemovido(unittest.TestCase):
    """I-07: código morto comprovado por grep (zero referências)."""

    def test_stooq_removido(self):
        self.assertIsNone(importlib.util.find_spec("data.stooq"))

    def test_fetch_price_empty_df_list_stored_removidos(self):
        from data import coinbase, schemas, storage
        self.assertFalse(hasattr(coinbase, "fetch_price"))
        self.assertFalse(hasattr(schemas, "empty_df"))
        self.assertFalse(hasattr(storage, "list_stored"))
        # Os vizinhos vivos continuam:
        self.assertTrue(hasattr(coinbase, "fetch_ohlcv"))
        self.assertTrue(hasattr(schemas, "standardize"))
        self.assertTrue(hasattr(storage, "load_ohlcv"))

    def test_append_integrity_report_removido_persist_interno_fica(self):
        # A via pública duplicava _persist_integrity_report (só
        # difere no force=True); o caminho usado por
        # verify_integrity() é o interno.
        self.assertFalse(hasattr(Memory, "append_integrity_report"))
        self.assertTrue(hasattr(Memory, "_persist_integrity_report"))

    def test_risk_manager_sem_acessores_mortos(self):
        self.assertFalse(hasattr(RiskManager, "stop_price"))
        self.assertFalse(hasattr(RiskManager, "take_price"))
        # As funções de sizing continuam (é de onde eles delegavam):
        from risk.sizing import stop_price_for, take_price_for
        self.assertAlmostEqual(stop_price_for(100.0, 0.02), 98.0)
        self.assertAlmostEqual(take_price_for(100.0, 0.04), 104.0)


class TestBacktestHelpers(unittest.TestCase):
    """I-51: os helpers extraídos de _run têm a mesma semântica."""

    def test_position_open_close(self):
        from strategies.backtest import _Position
        pos = _Position()
        self.assertFalse(pos.is_open)
        pos.open(10000.0, 100.0, 0.0005, 0.001, "t0", 3)
        self.assertTrue(pos.is_open)
        # exec 100,05; taxa 10; shares = 9990 / 100,05
        self.assertAlmostEqual(pos.shares, 9990 / 100.05)
        self.assertEqual(pos.entry_cash, 10000.0)
        self.assertEqual(pos.entry_idx, 3)
        trade, cash = pos.close(110.0, 0.0005, 0.001, "t1", 9)
        self.assertFalse(pos.is_open)
        self.assertEqual(trade["entry_idx"], 3)
        self.assertEqual(trade["exit_idx"], 9)
        self.assertEqual(trade["entry_time"], "t0")
        self.assertEqual(trade["exit_time"], "t1")
        self.assertAlmostEqual(trade["return"], cash / 10000.0 - 1)
        self.assertAlmostEqual(trade["return_gross"], 110.0 / 100.0 - 1)
        self.assertAlmostEqual(
            trade["fees"],
            10.0 + (9990 / 100.05 * 109.945 * 0.001), places=4)

    def test_summarize_sem_trades(self):
        from strategies.backtest import _summarize
        out = _summarize(10000.0, 0, 10000.0, [], [10000.0, 10000.0],
                         [100.0, 101.0], [False, False], 0, 0, [])
        self.assertEqual(out["n_trades"], 0)
        self.assertIsNone(out["win_rate"])
        self.assertAlmostEqual(out["total_return"], 0.0)
        self.assertAlmostEqual(out["buy_and_hold_return"], 0.01)
        self.assertEqual(out["quarantine"]["n_quarantined"], 0)
        self.assertNotIn("data_manifest", out)


class TestSelectorSplit(unittest.TestCase):
    """I-51: A1–A12 e R1–R4 extraídos sem mudar veredito/motivos."""

    def test_helpers_somam_check_criteria_forward(self):
        from learning.selector import (
            _criterios_aprovacao_forward,
            _criterios_reprovacao_forward,
        )
        base = {"n_trades": 40, "n_months": 14, "months_span": 14,
                "expectancy": 0.005, "bootstrap_ci_low": 0.001,
                "bootstrap_ci_high": 0.009, "profit_factor": 1.8,
                "max_drawdown": 0.10, "blocks_pf_gt_1": 3,
                "blocks_evaluated": 4,
                "regime_cells": [{"n_trades": 20, "expectancy": 0.004},
                                 {"n_trades": 20, "expectancy": 0.003}],
                "outperformance_diluted": 0.02, "fee_pct": 0.001,
                "r1_pvalue": 0.0001, "family_m": 15,
                "profit_factor_stress": 1.2}
        ruim = dict(base, profit_factor=0.8, expectancy=-0.002,
                    bootstrap_ci_low=-0.005, bootstrap_ci_high=-0.001)
        for cell in (base, ruim, {}):
            ca, ma = _criterios_aprovacao_forward(dict(cell), "12m")
            cr, mr = _criterios_reprovacao_forward(dict(cell))
            self.assertEqual(set(ca),
                             {f"A{i}" for i in range(1, 13)})
            self.assertEqual(set(cr), {"R1", "R2", "R3", "R4"})
            full = check_criteria_forward(dict(cell), "F3")
            self.assertEqual({**ca, **cr}, full["criterios"])
            self.assertEqual(ma + mr, full["motivos"])


class TestLabPrepare(unittest.TestCase):
    """I-51: a fase de validação (0)-(4) de run_experiment, extraída.

    Memória temporária; nunca toca no banco real nem no holdout.
    """

    def setUp(self):
        import math as _math
        import shutil
        import tempfile
        from core.contracts import StrategyVersion
        from core.governance import authorize as _authorize
        from learning.lab import register_hypothesis as _register
        self._tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(self._tmp, ignore_errors=True))
        self.memory = Memory(
            self._tmp / "mem.sqlite", project_root=self._tmp,
            manifest_path=self._tmp / "manifest.json",
            mirror_path=self._tmp / "mirror.json",
            git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        self.addCleanup(self.memory.close)
        self.memory.append_strategy_version(StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0",
            rule_text="regra sintética de teste",
            parameters={"teste": True},
            required_indicators=("ema9", "ema21"),
            signal_fn="teste.generate_signals",
            warm_up_lookback=21, git_commit="teste-commit",
            created_at=datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc),
        ))
        self.hypothesis = _register(
            self.memory, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        # I-70 (D-X20): 600 linhas para que a prova de warm-up
        # passe (warm_up 250 exige len >= 2 x warm_up + 1 = 501).
        stamps = pd.date_range(start="2026-01-01", periods=600,
                               freq="h", tz="UTC")
        close = [100.0 + 5.0 * _math.sin(i / 5.0) + 0.01 * i
                 for i in range(600)]
        self.df = pd.DataFrame({
            "timestamp": stamps, "symbol": "BTC", "source": "coinbase",
            "open": close, "high": [c * 1.01 for c in close],
            "low": [c * 0.99 for c in close], "close": close,
            "volume": [1000.0] * 600,
        })
        self.manifest = {
            "symbol": "BTC", "timeframe": "1h", "rows": 600,
            "period_start": self.df["timestamp"].iloc[0].isoformat(),
            "period_end": self.df["timestamp"].iloc[-1].isoformat(),
        }
        self._authorize = _authorize

    def _autorizar(self):
        self._authorize(
            self.memory, "experimento", "Kaua", "Atlas",
            evidence_refs=("pre-registro",),
            action_id=f"experimento:{self.hypothesis.hypothesis_id}")

    def _preparar(self, **overrides):
        from learning.lab import LabConfig, _prepare_experiment
        kwargs = {
            "memory": self.memory, "hypothesis": self.hypothesis,
            "df": self.df, "strategy_name": "trend_rsi",
            "strategy_version": "v1.0.0", "symbol": "BTC",
            "timeframe": "1h", "segment": "desenvolvimento",
            "config": LabConfig(git_commit="teste-commit"),
            "data_manifest": self.manifest,
        }
        kwargs.update(overrides)
        return _prepare_experiment(**kwargs)

    def test_prepara_valido_resolve_congelado(self):
        self._autorizar()
        prep = self._preparar()
        self.assertEqual(prep["wf_train_size"], 4320)
        self.assertEqual(prep["wf_test_size"], 2160)
        self.assertEqual(prep["method"], "backtest")
        self.assertEqual(len(prep["experiment_id"]), 36)
        self.assertEqual(
            prep["descriptor"]["hypothesis_id"],
            self.hypothesis.hypothesis_id)
        self.assertEqual(prep["manifest"]["symbol"], "BTC")

    def test_prepara_mesma_identidade_que_run_experiment(self):
        # Config pequena + override: o run é rápido e a identidade
        # calculada na preparação tem de ser a registrada.
        from learning.lab import LabConfig, run_experiment
        config = LabConfig(git_commit="teste-commit", r1_n_sims=100,
                           bootstrap_n_resamples=100,
                           wf_train_size=100, wf_test_size=50,
                           family_m=14)
        self._autorizar()
        prep = self._preparar(config=config,
                              wf_override_synthetic=True)
        self.assertEqual(prep["method"], "walk_forward_lab")
        out = run_experiment(
            self.memory, self.hypothesis, self.df,
            lambda df: ["BUY" if j % 20 == 0 else
                        ("SELL" if j % 20 == 10 else "WAIT")
                        for j in range(len(df))],
            "trend_rsi", "v1.0.0", "BTC", "1h", "desenvolvimento",
            config=config, data_manifest=self.manifest,
            wf_override_synthetic=True)
        self.assertEqual(out["experiment_id"], prep["experiment_id"])

    def test_sem_aprovacao_recusa(self):
        from learning.lab import LabConfig
        with self.assertRaises(PermissionError):
            self._preparar()

    def test_segmento_holdout_recusa(self):
        self._autorizar()
        with self.assertRaises(ValueError):
            self._preparar(segment="holdout")

    def test_wf_fora_do_congelado_recusa(self):
        from learning.lab import LabConfig
        self._autorizar()
        with self.assertRaises(ValueError):
            self._preparar(
                config=LabConfig(git_commit="teste-commit",
                                 wf_train_size=100, wf_test_size=50))

    def test_duplicata_apos_execucao(self):
        from learning.lab import (
            DuplicateExperimentError, LabConfig, run_experiment,
        )
        config = LabConfig(git_commit="teste-commit", r1_n_sims=100,
                           bootstrap_n_resamples=100,
                           wf_train_size=100, wf_test_size=50,
                           family_m=14)
        self._autorizar()
        run_experiment(
            self.memory, self.hypothesis, self.df,
            lambda df: ["BUY" if j % 20 == 0 else
                        ("SELL" if j % 20 == 10 else "WAIT")
                        for j in range(len(df))],
            "trend_rsi", "v1.0.0", "BTC", "1h", "desenvolvimento",
            config=config, data_manifest=self.manifest,
            wf_override_synthetic=True)
        self._autorizar()
        with self.assertRaises(DuplicateExperimentError):
            self._preparar(config=config, wf_override_synthetic=True)


class TestGodGoldenEquivalencia(unittest.TestCase):
    """I-51: refatorações com comportamento idêntico ao golden prévio."""

    def test_backtest_golden(self):
        df = _df_fixture()
        casos = {
            "bt_plain": run_backtest(df, 10000.0, **ZERO),
            "bt_fees_warmup": run_backtest(
                df, 10000.0, fee_pct=0.001, slippage_bps=5,
                warm_up=20, min_warm_up=10),
            "bt_quarantine": run_backtest(
                _df_fixture(vol_zero_rows=(5, 6, 50)), 10000.0,
                fee_pct=0.001, slippage_bps=5, warm_up=10),
            "bt_no_trades": run_backtest(df.assign(signal="WAIT"),
                                         10000.0, **ZERO),
            "bt_last_row_buy": run_backtest(_df_fixture(30, seed=3),
                                            10000.0, **ZERO),
            "eval_7030": evaluate_strategy(
                df, 10000.0, fee_pct=0.001, slippage_bps=5, warm_up=10),
            "bt_manifest": run_backtest(df, 10000.0, **ZERO,
                                        data_manifest={
                "symbol": "BTC", "source": "coinbase", "timeframe": "1h",
                "proventos": "n/a", "rows": len(df),
                "period_start": "2026-01-01", "period_end": "2026-01-05",
                "collected_at": "2026-01-01T00:00:00Z"}),
        }
        for nome, resultado in casos.items():
            got = _canon(resultado)
            got.pop("equity", None)
            if "full" in got:
                for parte in ("full", "in_sample", "out_sample"):
                    got[parte].pop("equity", None)
            self.assertEqual(got, GOLDEN[nome], f"golden divergiu: {nome}")

    def test_selector_golden(self):
        base = {"n_trades": 40, "n_months": 14, "months_span": 14,
                "expectancy": 0.005, "bootstrap_ci_low": 0.001,
                "bootstrap_ci_high": 0.009, "profit_factor": 1.8,
                "max_drawdown": 0.10, "blocks_pf_gt_1": 3,
                "blocks_evaluated": 4,
                "regime_cells": [{"n_trades": 20, "expectancy": 0.004},
                                 {"n_trades": 20, "expectancy": 0.003}],
                "outperformance_diluted": 0.02, "fee_pct": 0.001,
                "r1_pvalue": 0.0001, "family_m": 15,
                "profit_factor_stress": 1.2}
        casos = {
            "aprovacao_F3": (dict(base), "F3"),
            "aprovacao_F2": (dict(base), "F2"),
            "sem_amostra": (dict(base, n_trades=5), "F3"),
            "pf_baixo": (dict(base, profit_factor=0.8, expectancy=-0.002,
                             bootstrap_ci_low=-0.005,
                             bootstrap_ci_high=-0.001), "F3"),
            "dd_alto": (dict(base, max_drawdown=0.6), "F3"),
            "pf_inf_n30": (dict(base, profit_factor=float("inf"),
                                n_trades=40), "F3"),
            "pf_inf_n10": (dict(base, profit_factor=float("inf"),
                                n_trades=10), "F3"),
            "sem_r1": (dict(base, r1_pvalue=None), "F3"),
            "sem_stress": (dict(base, profit_factor_stress=None), "F3"),
            "blocos_poucos": (dict(base, blocks_evaluated=2), "F3"),
            "regime_um": (dict(base, regime_cells=[
                {"n_trades": 20, "expectancy": 0.004}]), "F3"),
            "tudo_none": ({}, "F3"),
            "r4": (dict(base, blocks_pf_gt_1=0, expectancy=-0.001,
                        bootstrap_ci_low=-0.004, bootstrap_ci_high=0.002,
                        profit_factor=0.9), "F3"),
        }
        for nome, (cell, stage) in casos.items():
            got = _canon(check_criteria_forward(cell, stage))
            self.assertEqual(got, GOLDEN["selector"][nome],
                             f"golden divergiu: {nome}")


class TestRiskDormente(unittest.TestCase):
    """I-09 (D-X8, Wave 3/4): risk/ integrado — a dormência declarada
    foi removida quando a integração pousou (plan_position como
    autoridade única + demonstração como chamador real)."""

    def test_risk_integrado_sem_flag_de_dormencia(self):
        import risk
        self.assertFalse(hasattr(risk, "DORMANT"))
        self.assertEqual(risk.STATUS, "integrado")

    def test_nenhum_modulo_de_producao_importa_risk(self):
        # core/, learning/, strategies/, reports/, data/,
        # indicators/, config/ e dashboard/ não importam risk.
        # Consumidores legítimos: scripts/risk_demo.py e testes.
        import re
        padrao = re.compile(r"^\s*(from risk|import risk)\b", re.M)
        pacotes = ["core", "learning", "strategies", "reports", "data",
                   "indicators", "config", "dashboard"]
        achados = []
        for pacote in pacotes:
            for path in sorted((PROJECT_ROOT / pacote).rglob("*.py")):
                if "__pycache__" in str(path):
                    continue
                if padrao.search(path.read_text()):
                    achados.append(str(path.relative_to(PROJECT_ROOT)))
        self.assertEqual(achados, [])


class TestLegadoMarcado(unittest.TestCase):
    """I-06 (legados vivos): walk_forward/evaluate_strategy marcados."""

    def test_legados_marcados_na_docstring(self):
        from strategies.backtest import evaluate_strategy
        from strategies.walkforward import walk_forward, walk_forward_lab
        self.assertIn("legado", evaluate_strategy.__doc__.lower())
        self.assertIn("legado", walk_forward.__doc__.lower())
        self.assertNotIn("legado", walk_forward_lab.__doc__.lower())


if __name__ == "__main__":
    unittest.main()
