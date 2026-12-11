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
storage/memory/orion_memory.sqlite. Nenhum teste aqui lê o holdout
(H1/P-38): a regressão EXP-1/EXP-2 usa a fixture sintética
``tests/fixture_sintetica.py``; os valores reais ficam congelados
com hash em ``docs/FASE3_ETAPA1_H1_ANALISE.md`` §8.
"""
import json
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
sys.path.insert(0, str(Path(__file__).resolve().parent))  # fixture_sintetica

from core.contracts import (  # noqa: E402
    Costs,
    ExperimentRecord,
    FrozenDict,
    HypothesisRecord,
    HypothesisState,
    StrategyVersion,
    canonical_json,
)
from core.memory import Memory  # noqa: E402
from core.governance import authorize  # noqa: E402
from data.history import manifest_fingerprint  # noqa: E402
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


def authorize_experiment(memory, hypothesis_id):
    """Aprovação vinculada exigida pelo gate G1 (P-11).

    Sem ela, ``run_experiment`` recusa com ``PermissionError``
    antes de qualquer cálculo ou escrita — ver
    ``test_run_experiment_sem_aprovacao_recusado``.
    """
    authorize(memory, "experimento", "Kaua", "Atlas",
              evidence_refs=("pre-registro",),
              action_id=f"experimento:{hypothesis_id}")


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


def make_df(n=600, start="2026-01-01"):
    """Série sintética OHLCV horária, com oscilação (gera trades).

    I-70 (D-X20): 600 linhas para que a prova de warm-up passe
    (warm_up 250 exige len >= 2 x warm_up + 1 = 501) — a série
    é sintética e o alongamento não muda nenhum valor esperado
    (as asserções são relativas, não contagens absolutas).
    """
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
        # Gate G1 (P-11): a hipótese precisa da aprovação vinculada
        # antes de qualquer experimento — sem ela, PermissionError.
        authorize_experiment(kwargs["memory"],
                             kwargs["hypothesis"].hypothesis_id)
        return run_experiment(**kwargs)

    def counts(self):
        return (self.memory.count("experiments"),
                self.memory.count("evaluations"),
                self.memory.count("trades"))


class TestRecusas(LabTestBase):
    """Recusas antes de qualquer escrita (§9 3.2)."""

    def test_run_experiment_sem_aprovacao_recusado(self):
        """G1/I-25 (P-11): sem aprovação vinculada à hipótese, o
        experimento é recusado fail-closed — nada é calculado nem
        escrito, e a tentativa negada fica registrada."""
        with self.assertRaises(PermissionError) as ctx:
            run_experiment(
                self.memory, self.hypothesis, self.df,
                alternating_signals, "trend_rsi", "v1.0.0",
                "BTC", "1h", "desenvolvimento", config=self.config,
                data_manifest=self.manifest)
        self.assertIn("experimento", str(ctx.exception))
        self.assertEqual(self.counts(), (0, 0, 0))
        denials = [row for row in self.memory.fetch_all("approvals")
                   if row["scope"] == "experimento"
                   and row["decision"] == "rejeitado"]
        self.assertEqual(len(denials), 1)
        self.assertEqual(denials[0]["decided_by"], "governanca")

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
        self.assertEqual(ev["method"], "backtest")  # WF não cabe em 600 linhas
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
        # Gate G1 (P-11): a aprovação vinculada precisa existir
        # antes das threads — as duas conexões leem o mesmo banco.
        authorize_experiment(self.memory,
                             self.hypothesis.hypothesis_id)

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
        # E1: o descritor inclui os parâmetros metodológicos com os
        # defaults do LabConfig (r1_n_sims=100000, r1_seed_base=42,
        # bootstrap 10000/seed 7, WF efetivo 4320/2160 — o par
        # congelado de 1h — family_m=None) e, com o E2, os pares
        # congelados de WF por timeframe (wf_1h_*/wf_1d_*).
        descriptor = {
            "hypothesis_id": self.hypothesis.hypothesis_id,
            "segment": "desenvolvimento",
            "method": "backtest",
            "fee_pct": 0.001,
            "slippage_bps": 5.0,
            "warm_up": 250,
            "git_commit": GIT_COMMIT,
            "data_manifest": self.manifest,
            "r1_n_sims": 100000,
            "r1_seed_base": 42,
            "bootstrap_n_resamples": 10000,
            "bootstrap_seed": 7,
            "wf_train_size": 4320,
            "wf_test_size": 2160,
            "family_m": None,
            "wf_1h_train_size": 4320,
            "wf_1h_test_size": 2160,
            "wf_1d_train_size": 250,
            "wf_1d_test_size": 125,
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
        authorize_experiment(mem2, self.hypothesis.hypothesis_id)
        out2 = run_experiment(
            mem2, self.hypothesis, self.df, alternating_signals,
            "trend_rsi", "v1.0.0", "BTC", "1h", "desenvolvimento",
            config=self.config, data_manifest=self.manifest)
        self.assertEqual(out2["experiment_id"], expected)


def hashlib_sha256(text):
    """sha256 hex (espelho de experiment_identity, sem importar o lab)."""
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestIdentidadeE1(LabTestBase):
    """E1 (Fase 3 Etapa 1, P-21): o descritor cobre os parâmetros
    metodológicos — reexecutar com N, m, WF ou seed novos é um
    experimento NOVO, não uma duplicata; registros antigos (id do
    descritor de 8 chaves) continuam verificáveis."""

    def test_novo_r1_n_sims_recebe_novo_id(self):
        first = self.run_lab()
        config = LabConfig(git_commit=GIT_COMMIT, r1_n_sims=10000)
        out = self.run_lab(config=config)
        self.assertNotEqual(out["experiment_id"],
                            first["experiment_id"])
        self.assertEqual(self.counts()[0], 2)

    def test_novo_family_m_recebe_novo_id(self):
        first = self.run_lab()
        config = LabConfig(git_commit=GIT_COMMIT, family_m=15)
        out = self.run_lab(config=config)
        self.assertNotEqual(out["experiment_id"],
                            first["experiment_id"])
        self.assertEqual(self.counts()[0], 2)

    def test_novo_wf_recebe_novo_id(self):
        first = self.run_lab()
        config = LabConfig(git_commit=GIT_COMMIT,
                           wf_train_size=250, wf_test_size=125)
        # E2/D-X6 (Wave 2b): (250, 125) não é o par congelado de
        # 1h — sem override o lab RECUSA (fail-closed). O teste
        # da identidade passa pelo override EXPLÍCITO (o caminho
        # lícito para tamanhos não-congelados); a asserção é a
        # mesma: WF diferente → experimento novo, nunca UPDATE.
        out = self.run_lab(config=config,
                           wf_override_synthetic=True)
        self.assertNotEqual(out["experiment_id"],
                            first["experiment_id"])
        self.assertEqual(self.counts()[0], 2)

    def test_novo_bootstrap_recebe_novo_id(self):
        first = self.run_lab()
        config = LabConfig(git_commit=GIT_COMMIT,
                           bootstrap_n_resamples=20000,
                           bootstrap_seed=8)
        out = self.run_lab(config=config)
        self.assertNotEqual(out["experiment_id"],
                            first["experiment_id"])
        self.assertEqual(self.counts()[0], 2)

    def test_novo_r1_seed_base_recebe_novo_id(self):
        first = self.run_lab()
        config = LabConfig(git_commit=GIT_COMMIT, r1_seed_base=43)
        out = self.run_lab(config=config)
        self.assertNotEqual(out["experiment_id"],
                            first["experiment_id"])
        self.assertEqual(self.counts()[0], 2)

    def test_identidade_sensivel_a_cada_campo_novo(self):
        base = {
            "hypothesis_id": self.hypothesis.hypothesis_id,
            "segment": "desenvolvimento",
            "method": "backtest",
            "fee_pct": 0.001,
            "slippage_bps": 5.0,
            "warm_up": 250,
            "git_commit": GIT_COMMIT,
            "data_manifest": self.manifest,
            "r1_n_sims": 1000,
            "r1_seed_base": 42,
            "bootstrap_n_resamples": 10000,
            "bootstrap_seed": 7,
            "wf_train_size": 4320,
            "wf_test_size": 2160,
            "family_m": None,
            "wf_1h_train_size": 4320,
            "wf_1h_test_size": 2160,
            "wf_1d_train_size": 250,
            "wf_1d_test_size": 125,
        }
        ref = experiment_identity(base)
        for campo, valor in (
                ("r1_n_sims", 10000), ("r1_seed_base", 43),
                ("bootstrap_n_resamples", 20000),
                ("bootstrap_seed", 8), ("wf_train_size", 250),
                ("wf_test_size", 125), ("family_m", 15),
                ("wf_1h_train_size", 4000), ("wf_1h_test_size", 2000),
                ("wf_1d_train_size", 300), ("wf_1d_test_size", 150)):
            self.assertNotEqual(
                ref, experiment_identity(dict(base, **{campo: valor})),
                f"identidade insensível a {campo}")

    def test_registro_antigo_continua_verificavel(self):
        # Id legado: descritor de 8 chaves (antes do E1), como os
        # 15 experimentos pinados no commit 4439311. O registro
        # antigo é um fato: o id fica gravado, nunca é recalculado
        # a partir das linhas (o manifesto não é persistido — T1),
        # e a verificação de integridade é sobre a cadeia de hashes.
        legado = {
            "hypothesis_id": self.hypothesis.hypothesis_id,
            "segment": "desenvolvimento",
            "method": "backtest",
            "fee_pct": 0.001,
            "slippage_bps": 5.0,
            "warm_up": 250,
            "git_commit": GIT_COMMIT,
            "data_manifest": self.manifest,
        }
        legado_id = str(uuid.uuid5(LEARNING_NAMESPACE,
                                   canonical_json(legado)))
        self.memory.append_experiment(ExperimentRecord(
            experiment_id=legado_id,
            hypothesis_id=self.hypothesis.hypothesis_id,
            method="backtest",
            segment="desenvolvimento",
            costs=Costs(fee_pct=0.001, slippage_bps=5.0),
            family_m=14,
            git_commit=GIT_COMMIT,
            status="executado",
            result_summary=FrozenDict({"n_trades": 1}),
            created_at=NOW,
        ))
        row = self.memory.get_row("experiments", "experiment_id",
                                  legado_id)
        self.assertIsNotNone(row)
        self.assertEqual(row["family_m"], 14)
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        # Uma execução nova (descritor estendido) NÃO colide com o
        # id legado: é um experimento novo, não uma duplicata do
        # registro antigo.
        out = self.run_lab()
        self.assertNotEqual(out["experiment_id"], legado_id)
        self.assertEqual(self.counts()[0], 2)
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")


class TestForwardVocabularioE2(LabTestBase):
    """P-08 (forward como vocabulário) e E2 (P-22: WF congelado
    por timeframe no descritor e no result_summary)."""

    def test_forward_e_vocabulario_aceito(self):
        from learning.lab import _validate_segment
        _validate_segment("forward")
        _validate_segment("desenvolvimento")
        _validate_segment("validacao")
        with self.assertRaises(ValueError):
            _validate_segment("holdout")
        with self.assertRaises(ValueError):
            _validate_segment("invalido")

    def test_wf_1d_resolve_par_congelado(self):
        # Timeframe 1d, sem tamanhos explícitos: o efetivo é o par
        # congelado de 1d (250, 125); os dois pares congelados vão
        # para o result_summary.
        config = LabConfig(git_commit=GIT_COMMIT, r1_n_sims=100,
                           family_m=14)
        out = self.run_lab(timeframe="1d", config=config)
        self.assertEqual(out["wf_train_size"], 250)
        self.assertEqual(out["wf_test_size"], 125)
        self.assertEqual(out["wf_1h_train_size"], 4320)
        self.assertEqual(out["wf_1h_test_size"], 2160)
        self.assertEqual(out["wf_1d_train_size"], 250)
        self.assertEqual(out["wf_1d_test_size"], 125)

    def test_wf_1h_resolve_par_congelado(self):
        config = LabConfig(git_commit=GIT_COMMIT, r1_n_sims=100,
                           family_m=14)
        out = self.run_lab(config=config)
        self.assertEqual(out["wf_train_size"], 4320)
        self.assertEqual(out["wf_test_size"], 2160)


class TestAdaptadores(unittest.TestCase):
    """Adaptadores: períodos/ano, R1 e bootstrap sem dados."""

    def test_periods_per_year_for(self):
        self.assertEqual(periods_per_year_for("BTC", "1h"), 8760)
        self.assertEqual(periods_per_year_for("BTC", "1d"), 365)
        self.assertEqual(periods_per_year_for("ETH", "1d"), 365)
        for symbol in ("PETR4", "VALE3", "HGLG11", "MXRF11"):
            self.assertEqual(periods_per_year_for(symbol, "1d"), 252)
        # I-05 (Wave 3/4): períodos derivados do timeframe, não de
        # lista de símbolos — ETH 1h e 15m passam a ser aceitos.
        self.assertEqual(periods_per_year_for("ETH", "1h"), 8760)
        self.assertEqual(periods_per_year_for("BTC", "15m"), 35040)
        # Intraday B3 segue sem calendário definido (falha fechada).
        with self.assertRaises(ValueError):
            periods_per_year_for("PETR4", "1h")
        with self.assertRaises(ValueError):
            periods_per_year_for("BTC", "3h")

    def test_r1_sem_trades_devolve_none(self):
        self.assertIsNone(r1_eval([], 1000, 42))

    def test_bootstrap_poucos_meses_devolve_none(self):
        returns = [0.01, -0.02, 0.03] * 4
        months = ["2026-01", "2026-02", "2026-03"] * 4
        self.assertIsNone(bootstrap_eval(returns, months))
        self.assertIsNone(bootstrap_eval([], []))


class TestRegressaoExp1Exp2(unittest.TestCase):
    """Regressão EXP-1/EXP-2 sobre fixture sintética (H1/P-38).

    Re-executa BTC 1h TrendRSI, BTC 1h MACD (EXP-1) e BTC 1h V2
    (EXP-2) no segmento de desenvolvimento (24 meses) da série
    sintética determinística (``tests/fixture_sintetica.py``) e
    compara n_trades e total_return com os valores da fixture —
    tolerância relativa 1e-9. Qualquer divergência é falha, não
    ajuste. Os valores REAIS sobre os dados de 4 anos não são mais
    verificados por teste vivo (a suíte não lê o holdout): ficam
    congelados com hash em ``docs/FASE3_ETAPA1_H1_ANALISE.md`` §8.
    """

    EXPECTED = {
        # Valores da fixture sintética (determinística, seed 7).
        ("trend_rsi", "v1.0.0"): (280, 86.84754685228452),
        ("macd", "v1.0.0"): (49, 4.559789620860655),
        ("trend_rsi_breakout", "v2.0.0"): (146, 1.972151927928325),
    }

    def test_regressao_exp1_exp2(self):
        from fixture_sintetica import serie_sintetica_btc_1h  # noqa: E402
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
        df = serie_sintetica_btc_1h()
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        df_dev = prepare_segment(df, dev_start, dev_end, 250)
        data_manifest = {
            "symbol": "BTC",
            "timeframe": "1h",
            "rows": len(df_dev),
            "period_start": str(df_dev["timestamp"].iloc[0]),
            "period_end": str(df_dev["timestamp"].iloc[-1]),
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
            authorize_experiment(memory, hypothesis.hypothesis_id)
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


class TestCongelamentoWFE2(LabTestBase):
    """E2/D-X6 (Wave 2b): o congelamento de WF é IMPOSTO por
    recusa fail-closed em ``run_experiment`` — não só registrado.

    Pares congelados: 1h (4320, 2160), 1d (250, 125). Tamanho
    não-congelado sem override explícito é recusado antes de
    qualquer cálculo ou escrita; o override sintético
    (``wf_override_synthetic=True``) passa e fica registrado no
    descritor (via identidade distinta) e no result_summary.
    """

    def _small_config(self, **overrides):
        kwargs = {"git_commit": GIT_COMMIT, "r1_n_sims": 100,
                  "bootstrap_n_resamples": 200, "family_m": 14}
        kwargs.update(overrides)
        return LabConfig(**kwargs)

    def test_recusa_tamanho_nao_congelado(self):
        config = self._small_config(wf_train_size=100,
                                    wf_test_size=50)
        with self.assertRaises(ValueError) as ctx:
            self.run_lab(config=config)
        self.assertIn("congelado", str(ctx.exception))
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_recusa_tamanho_nao_congelado_1d(self):
        config = self._small_config(wf_train_size=100,
                                    wf_test_size=50)
        with self.assertRaises(ValueError):
            self.run_lab(timeframe="1d", config=config)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_override_sintetico_registrado(self):
        config = self._small_config(wf_train_size=100,
                                    wf_test_size=50)
        out = self.run_lab(config=config,
                           wf_override_synthetic=True)
        self.assertTrue(out["wf_override_synthetic"])
        self.assertEqual(out["wf_train_size"], 100)
        self.assertEqual(out["wf_test_size"], 50)
        row = self.memory.get_row("experiments", "experiment_id",
                                  out["experiment_id"])
        summary = json.loads(row["result_summary_json"])
        self.assertIs(summary["wf_override_synthetic"], True)
        # O override muda a identidade: não colide com o
        # experimento congelado da mesma hipótese.
        frozen = self.run_lab(config=self._small_config())
        self.assertNotEqual(out["experiment_id"],
                            frozen["experiment_id"])
        frozen_row = self.memory.get_row(
            "experiments", "experiment_id",
            frozen["experiment_id"])
        frozen_summary = json.loads(
            frozen_row["result_summary_json"])
        self.assertIs(frozen_summary["wf_override_synthetic"],
                      False)

    def test_pares_congelados_passam_sem_override(self):
        out_1h = self.run_lab(config=self._small_config())
        self.assertEqual((out_1h["wf_train_size"],
                          out_1h["wf_test_size"]), (4320, 2160))
        self.assertFalse(out_1h["wf_override_synthetic"])
        out_1d = self.run_lab(timeframe="1d",
                              config=self._small_config())
        self.assertEqual((out_1d["wf_train_size"],
                          out_1d["wf_test_size"]), (250, 125))
        self.assertFalse(out_1d["wf_override_synthetic"])


class TestVinculoManifestoT1(LabTestBase):
    """T1 (Wave 2b): o lab registra o vínculo manifesto→banco —
    o result_summary do experimento carrega o ``manifest_sha256``
    e os campos de comparabilidade que o backtest ecoa. Nenhuma
    coluna nova: o vínculo vive no descritor JSON (o manifesto
    já estava nele) e no result_summary JSON."""

    def test_summary_carrega_manifest_sha256(self):
        manifest = {
            "symbol": "BTC",
            "source": "coinbase",
            "timeframe": "1h",
            "proventos": "n/a",
            "rows": len(self.df),
            "period_start": self.df["timestamp"].iloc[0].isoformat(),
            "period_end": self.df["timestamp"].iloc[-1].isoformat(),
        }
        config = LabConfig(git_commit=GIT_COMMIT, r1_n_sims=100,
                           bootstrap_n_resamples=200, family_m=14)
        out = self.run_lab(config=config, data_manifest=manifest)
        self.assertEqual(out["manifest_sha256"],
                         manifest_fingerprint(manifest))
        self.assertEqual(out["data_manifest"]["manifest_sha256"],
                         manifest_fingerprint(manifest))
        row = self.memory.get_row("experiments", "experiment_id",
                                  out["experiment_id"])
        summary = json.loads(row["result_summary_json"])
        self.assertEqual(summary["manifest_sha256"],
                         manifest_fingerprint(manifest))
        self.assertEqual(summary["manifest_symbol"], "BTC")
        self.assertEqual(summary["manifest_source"], "coinbase")
        self.assertEqual(summary["manifest_timeframe"], "1h")
        self.assertEqual(summary["manifest_proventos"], "n/a")
        self.assertEqual(summary["manifest_rows"], len(self.df))


if __name__ == "__main__":
    unittest.main()
