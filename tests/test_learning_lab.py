"""Testes do laboratório de validação (Fase 3, sub-etapa 3.2).

Cobertura (§10 da proposta técnica):
- recusa do segmento holdout; recusa sem pré-registro; recusa
  com pré-registro no futuro; recusa de warm-up insuficiente;
- registro atômico (experimento + avaliação + trades juntos);
- falha simulada entre gravações (rollback total, cadeia íntegra);
- duplicata (segunda reexecução idêntica recusada);
- concorrência (duas threads, mesmo experimento -> um registro);
- determinismo da identidade;
- regressão EXP-1/EXP-2 (só desenvolvimento, valores exatos).

Bancos temporários (tempfile). NUNCA toca em
storage/memory/orion_memory.sqlite. Os dados históricos em
storage/history_4y/ são LIDOS só no teste de regressão, como
segmento de desenvolvimento — nunca como validação.
"""
import math
import shutil
import sys
import tempfile
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    HypothesisRecord,
    HypothesisState,
    StrategyVersion,
    canonical_json,
)
from core.memory import Memory  # noqa: E402
from learning.adapters import (  # noqa: E402
    bootstrap_eval,
    periods_per_year_for,
    r1_eval,
)
from learning.lab import (  # noqa: E402
    LEARNING_NAMESPACE,
    DuplicateExperimentError,
    LabConfig,
    experiment_identity,
    register_hypothesis,
    run_experiment,
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
GIT_COMMIT = "teste-commit-fixo-3.2"


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def seed_version(memory, name="trend_rsi", version="v1.0.0"):
    """Registra uma versão de estratégia (só a versão, sem estado)."""
    memory.append_strategy_version(StrategyVersion(
        strategy_name=name, version=version,
        rule_text="regra sintética de teste",
        parameters={"teste": True},
        required_indicators=("ema9", "ema21"),
        signal_fn="teste.generate_signals",
        warm_up_lookback=21,
        git_commit=GIT_COMMIT,
        created_at=NOW,
    ))


def make_df(n=400, start="2026-01-01"):
    """Série sintética OHLCV horária, com oscilação (gera trades)."""
    stamps = pd.date_range(start=start, periods=n, freq="h", tz="UTC")
    close = [100.0 + 5.0 * math.sin(i / 5.0) + 0.01 * i
             for i in range(n)]
    return pd.DataFrame({
        "timestamp": stamps,
        "symbol": "BTC",
        "source": "coinbase",
        "open": close,
        "high": [c * 1.01 for c in close],
        "low": [c * 0.99 for c in close],
        "close": close,
        "volume": [1000.0] * n,
    })


def alternating_signals(df):
    """Sinal sintético determinístico: BUY a cada 20 linhas, SELL
    10 linhas depois. Garante trades no trecho avaliado."""
    out = []
    for j in range(len(df)):
        if j % 20 == 0:
            out.append("BUY")
        elif j % 20 == 10:
            out.append("SELL")
        else:
            out.append("WAIT")
    return out


def make_manifest(df):
    """Manifesto mínimo da série sintética (como o de load_history)."""
    return {
        "symbol": "BTC",
        "timeframe": "1h",
        "rows": len(df),
        "period_start": df["timestamp"].iloc[0].isoformat(),
        "period_end": df["timestamp"].iloc[-1].isoformat(),
    }


class LabTestBase(unittest.TestCase):
    """Base: memória temporária + hipótese + versão registradas."""

    def setUp(self):
        self.memory, self.tmp = make_memory(self)
        seed_version(self.memory)
        self.hypothesis = register_hypothesis(
            self.memory, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        self.df = make_df()
        self.manifest = make_manifest(self.df)
        self.config = LabConfig(git_commit=GIT_COMMIT)

    def run_lab(self, **overrides):
        kwargs = {
            "memory": self.memory,
            "hypothesis": self.hypothesis,
            "df": self.df,
            "signal_fn": alternating_signals,
            "strategy_name": "trend_rsi",
            "strategy_version": "v1.0.0",
            "symbol": "BTC",
            "timeframe": "1h",
            "segment": "desenvolvimento",
            "config": self.config,
            "data_manifest": self.manifest,
        }
        kwargs.update(overrides)
        return run_experiment(**kwargs)

    def counts(self):
        return (self.memory.count("experiments"),
                self.memory.count("evaluations"),
                self.memory.count("trades"))


class TestRecusas(LabTestBase):
    """Recusas antes de qualquer escrita (§9 3.2)."""

    def test_recusa_holdout(self):
        with self.assertRaises(ValueError) as ctx:
            self.run_lab(segment="holdout")
        self.assertIn("holdout recusado", str(ctx.exception))
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_segmento_invalido(self):
        with self.assertRaises(ValueError):
            self.run_lab(segment="treino")
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_sem_preregistro(self):
        fantasma = HypothesisRecord(
            hypothesis_id=str(uuid.uuid4()), title="Fantasma",
            statement="Nunca registrada.",
            origin="humano", preregistered_at=NOW,
            approval_criteria=("x",), experiment_ids=())
        with self.assertRaises(ValueError) as ctx:
            self.run_lab(hypothesis=fantasma)
        self.assertIn("não pré-registrada", str(ctx.exception))
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_preregistro_futuro(self):
        futura = HypothesisRecord(
            hypothesis_id=str(uuid.uuid4()), title="Futura",
            statement="Pré-registro no futuro.",
            origin="humano",
            preregistered_at=datetime.now(timezone.utc)
            + timedelta(hours=1),
            approval_criteria=("x",), experiment_ids=())
        self.memory.append_hypothesis(futura)
        self.memory.append_hypothesis_state(HypothesisState(
            state_id=0, hypothesis_id=futura.hypothesis_id,
            old_state=None, new_state="proposta", approval_id=None,
            decided_at=NOW, created_at=NOW))
        with self.assertRaises(ValueError) as ctx:
            self.run_lab(hypothesis=futura)
        self.assertIn("não pré-registrada", str(ctx.exception))
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_warmup_abaixo_do_minimo(self):
        config = LabConfig(git_commit=GIT_COMMIT, warm_up=100)
        with self.assertRaises(ValueError):
            self.run_lab(config=config)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_serie_curta_para_warmup(self):
        curto = make_df(n=200)
        with self.assertRaises(ValueError):
            self.run_lab(df=curto, data_manifest=make_manifest(curto))
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_versao_nao_registrada(self):
        with self.assertRaises(ValueError):
            self.run_lab(strategy_version="v9.9.9")
        self.assertEqual(self.counts(), (0, 0, 0))


class TestRegistroAtomico(LabTestBase):
    """Registro atômico + falha simulada + duplicata."""

    def test_registro_atomico(self):
        out = self.run_lab()
        n_exp, n_ev, n_tr = self.counts()
        self.assertEqual(n_exp, 1)
        self.assertEqual(n_ev, 1)
        self.assertEqual(n_tr, out["n_trades"])
        self.assertGreater(out["n_trades"], 0)
        # Avaliação e experimento conferem com o retorno.
        ev = self.memory.get_row("evaluations", "evaluation_id",
                                 out["evaluation_id"])
        self.assertIsNotNone(ev)
        self.assertEqual(ev["experiment_id"], out["experiment_id"])
        self.assertEqual(ev["method"], "backtest")  # WF não cabe em 400 linhas
        self.assertEqual(ev["n_trades"], out["n_trades"])
        self.assertEqual(ev["segment"], "desenvolvimento")
        exp = self.memory.get_row("experiments", "experiment_id",
                                  out["experiment_id"])
        self.assertIsNotNone(exp)
        self.assertEqual(exp["status"], "executado")
        self.assertEqual(exp["hypothesis_id"],
                         self.hypothesis.hypothesis_id)
        # Todos os trades pertencem ao experimento.
        for row in self.memory.fetch_all("trades"):
            self.assertEqual(row["experiment_id"], out["experiment_id"])
            self.assertEqual(row["origin"], "simulada")
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")

    def test_falha_simulada_entre_gravacoes(self):
        original = self.memory.append_evaluation

        def _falhar(ev):
            raise RuntimeError("falha simulada entre appends")

        self.memory.append_evaluation = _falhar
        try:
            with self.assertRaises(RuntimeError):
                self.run_lab()
        finally:
            self.memory.append_evaluation = original
        # Rollback total: zero linhas novas nas três tabelas.
        self.assertEqual(self.counts(), (0, 0, 0))
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)

    def test_duplicata_recusada(self):
        first = self.run_lab()
        self.assertEqual(self.counts()[0], 1)
        with self.assertRaises(DuplicateExperimentError):
            self.run_lab()
        # Nada novo foi gravado.
        self.assertEqual(self.counts(),
                         (1, 1, first["n_trades"]))
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")

    def test_duplicata_muda_com_descritor(self):
        self.run_lab()
        # Outra hipótese -> outro descritor -> outro experimento.
        outra = register_hypothesis(
            self.memory, "H sintética 2",
            "Segunda hipótese sobre a mesma série.",
            ("expectância > 0",))
        out = self.run_lab(hypothesis=outra)
        self.assertEqual(self.counts()[0], 2)
        self.assertNotEqual(out["experiment_id"],
                            self.memory.fetch_all("experiments")[0]
                            ["experiment_id"])


class TestConcorrencia(LabTestBase):
    """Duas threads, mesmo experimento -> exatamente um registro."""

    def test_execucao_concorrente(self):
        db_path = self.tmp / "mem.sqlite"
        errors = []
        results = []

        def _rodar():
            mem = Memory(db_path, project_root=self.tmp,
                         manifest_path=self.tmp / "manifest.json",
                         mirror_path=self.tmp / "mirror.json",
                         git_commit_fn=lambda r, m, c: "commit-" + c[:8])
            try:
                out = run_experiment(
                    mem, self.hypothesis, self.df, alternating_signals,
                    "trend_rsi", "v1.0.0", "BTC", "1h",
                    "desenvolvimento", config=self.config,
                    data_manifest=self.manifest)
                results.append(out)
            except DuplicateExperimentError as exc:
                errors.append(exc)
            except Exception as exc:  # noqa: BLE001 - falha inesperada
                errors.append(exc)
            finally:
                mem.close()

        threads = [threading.Thread(target=_rodar) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=120)
        self.assertEqual(len(results), 1, f"resultados: {results}")
        self.assertEqual(len(errors), 1, f"erros: {errors}")
        self.assertIsInstance(errors[0], DuplicateExperimentError)
        self.assertEqual(self.memory.count("experiments"), 1)
        self.assertEqual(self.memory.count("evaluations"), 1)
        self.assertEqual(self.memory.count("trades"),
                         results[0]["n_trades"])
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")


class TestDeterminismo(LabTestBase):
    """Identidade determinística (proposta §6)."""

    def test_experiment_identity_estavel(self):
        descriptor = {
            "hypothesis_id": self.hypothesis.hypothesis_id,
            "segment": "desenvolvimento",
            "method": "backtest",
            "fee_pct": 0.001,
            "slippage_bps": 5.0,
            "warm_up": 250,
            "git_commit": GIT_COMMIT,
            "data_manifest": self.manifest,
        }
        first = experiment_identity(descriptor)
        self.assertEqual(first, experiment_identity(descriptor))
        self.assertEqual(first, experiment_identity(dict(descriptor)))
        self.assertEqual(
            first,
            hashlib_sha256(canonical_json(descriptor)))
        outro = dict(descriptor, warm_up=251)
        self.assertNotEqual(first, experiment_identity(outro))
        outro2 = dict(descriptor, segment="validacao")
        self.assertNotEqual(first, experiment_identity(outro2))

    def test_experiment_id_estavel_entre_execucoes(self):
        out = self.run_lab()
        descriptor = {
            "hypothesis_id": self.hypothesis.hypothesis_id,
            "segment": "desenvolvimento",
            "method": "backtest",
            "fee_pct": 0.001,
            "slippage_bps": 5.0,
            "warm_up": 250,
            "git_commit": GIT_COMMIT,
            "data_manifest": self.manifest,
        }
        expected = str(uuid.uuid5(LEARNING_NAMESPACE,
                                  canonical_json(descriptor)))
        self.assertEqual(out["experiment_id"], expected)
        # Segunda execução (memória nova, mesmo descritor) dá o
        # mesmo id — a identidade não depende do banco.
        mem2, tmp2 = make_memory(self)
        seed_version(mem2)
        mem2.append_hypothesis(self.hypothesis)
        mem2.append_hypothesis_state(HypothesisState(
            state_id=0, hypothesis_id=self.hypothesis.hypothesis_id,
            old_state=None, new_state="proposta", approval_id=None,
            decided_at=NOW, created_at=NOW))
        out2 = run_experiment(
            mem2, self.hypothesis, self.df, alternating_signals,
            "trend_rsi", "v1.0.0", "BTC", "1h", "desenvolvimento",
            config=self.config, data_manifest=self.manifest)
        self.assertEqual(out2["experiment_id"], expected)


def hashlib_sha256(text):
    """sha256 hex (espelho de experiment_identity, sem importar o lab)."""
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestAdaptadores(unittest.TestCase):
    """Adaptadores: períodos/ano, R1 e bootstrap sem dados."""

    def test_periods_per_year_for(self):
        self.assertEqual(periods_per_year_for("BTC", "1h"), 8760)
        self.assertEqual(periods_per_year_for("BTC", "1d"), 365)
        self.assertEqual(periods_per_year_for("ETH", "1d"), 365)
        for symbol in ("PETR4", "VALE3", "HGLG11", "MXRF11"):
            self.assertEqual(periods_per_year_for(symbol, "1d"), 252)
        with self.assertRaises(ValueError):
            periods_per_year_for("ETH", "1h")
        with self.assertRaises(ValueError):
            periods_per_year_for("BTC", "15m")

    def test_r1_sem_trades_devolve_none(self):
        self.assertIsNone(r1_eval([], 1000, 42))

    def test_bootstrap_poucos_meses_devolve_none(self):
        returns = [0.01, -0.02, 0.03] * 4
        months = ["2026-01", "2026-02", "2026-03"] * 4
        self.assertIsNone(bootstrap_eval(returns, months))
        self.assertIsNone(bootstrap_eval([], []))


class TestRegressaoExp1Exp2(unittest.TestCase):
    """Regressão EXP-1/EXP-2 (só desenvolvimento, valores exatos).

    Re-executa BTC 1h TrendRSI, BTC 1h MACD (EXP-1) e BTC 1h V2
    (EXP-2) no segmento de desenvolvimento (24 meses) e compara
    n_trades e total_return com os relatórios — tolerância
    relativa 1e-9. Qualquer divergência é falha, não ajuste.
    """

    EXPECTED = {
        # storage/reports/reevaluation_lab_4y_2026-12-06.json (BTC 1h)
        ("trend_rsi", "v1.0.0"): (379, -0.5364370248059922),
        ("macd", "v1.0.0"): (72, 0.4827148154098846),
        # storage/reports/exp2_2026-12-06.json (BTC 1h)
        ("trend_rsi_breakout", "v2.0.0"): (224, -0.443137359167767),
    }

    def test_regressao_exp1_exp2(self):
        from data.history import load_history  # noqa: E402
        from strategies import (  # noqa: E402
            macd_signals,
            prepare_segment,
            split_development,
            trend_rsi_signals,
        )
        from strategies.trend_rsi_breakout import (  # noqa: E402
            generate_signals as v2_signals,
        )

        memory, _tmp = make_memory(self)
        for name, version in self.EXPECTED:
            seed_version(memory, name, version)
        df, manifest = load_history("coinbase", "BTC", "1h",
                                    period="4y")
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        df_dev = prepare_segment(df, dev_start, dev_end, 250)
        data_manifest = {
            "symbol": manifest["symbol"],
            "timeframe": manifest["timeframe"],
            "rows": manifest["rows"],
            "period_start": manifest["period_start"],
            "period_end": manifest["period_end"],
        }
        cases = [
            ("trend_rsi", "v1.0.0", trend_rsi_signals, 14, 0),
            ("macd", "v1.0.0", macd_signals, 14, 1),
            ("trend_rsi_breakout", "v2.0.0", v2_signals, 1, 1),
        ]
        for name, version, fn, family_m, seed_offset in cases:
            hypothesis = register_hypothesis(
                memory, f"Regressão {name} {version}",
                f"Re-execução {name} {version} no desenvolvimento "
                "(BTC 1h, 24 meses).",
                ("reproduzir EXP-1/EXP-2",))
            out = run_experiment(
                memory, hypothesis, df_dev, fn, name, version,
                "BTC", "1h", "desenvolvimento",
                config=LabConfig(git_commit=GIT_COMMIT,
                                 family_m=family_m),
                data_manifest=data_manifest,
                r1_seed_offset=seed_offset)
            exp_trades, exp_return = self.EXPECTED[(name, version)]
            self.assertEqual(out["n_trades"], exp_trades,
                             f"{name} {version}: n_trades")
            self.assertTrue(
                math.isclose(out["total_return"], exp_return,
                             rel_tol=1e-9, abs_tol=0.0),
                f"{name} {version}: total_return {out['total_return']} "
                f"!= esperado {exp_return}")
            self.assertEqual(out["wf_windows"], 6,
                             f"{name} {version}: janelas WF")
        report = memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")


if __name__ == "__main__":
    unittest.main()
