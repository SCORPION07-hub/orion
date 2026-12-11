"""Testes Wave 3/4 — BankOps (I-33, I-36, I-37).

Cobre as guardas de go-ahead (D-X11) dos três scripts novos, a
recusa fail-closed do I-33 (sem dados forward; gate E11/B3), a
mecânica do ciclo com dados sintéticos, as transições I-36 numa
cópia (com idempotência) e a execução só-leitura do monitor I-37.

Tudo em cópias /tmp do banco real ou em bancos sintéticos; NUNCA
toca no banco real (o sha256 dele é conferido antes e depois).
Nunca acessa o holdout.
"""
import hashlib
import io
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from core.contracts import StrategyVersion  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
import aplicar_transicoes_hipoteses_i36 as i36  # noqa: E402
import executar_run_cycle_banco_real as i33  # noqa: E402
import rodar_monitor_banco_real as i37  # noqa: E402

REAL_DB = PROJECT_ROOT / "storage" / "memory" / "orion_memory.sqlite"
REAL_SHA = ("fca3a37414980cc8e2aa578100a1b2a2e13d608983689b988c1b96132"
            "7144f12")
NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def sha256_hex(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def copiar_para(tmp: Path, nome: str = "db.sqlite") -> Path:
    """Cópia fresca da cópia-mestra (fonte mode=ro, via backup)."""
    destino = tmp / nome
    i33.copiar_banco(TestBankOpsBase.FIXTURE, destino)
    return destino


def go_ahead_file(tmp: Path, item: str) -> Path:
    caminho = tmp / f"go-ahead-{item}.txt"
    caminho.write_text(
        f"item: {item}\nautorizado-por: coordenador\n"
        "data: 2026-12-11\n"
        "escopo: teste automatizado em copia /tmp\n",
        encoding="utf-8")
    return caminho


def abrir_memoria(caminho: Path, workdir: Path) -> Memory:
    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    return Memory(caminho, project_root=workdir,
                  manifest_path=workdir / "manifest.json",
                  mirror_path=workdir / "mirror.json",
                  git_commit_fn=fake_git)


class TestBankOpsBase(unittest.TestCase):
    """Cópia-mestra do banco real (só leitura) + guarda do sha."""
    FIXTURE: Path = None  # type: ignore

    @classmethod
    def setUpClass(cls):
        assert sha256_hex(REAL_DB) == REAL_SHA, "banco real mudou!"
        # Atribuir na base (não em cls): as subclasses herdam o
        # setUpClass e `cls` seria a subclasse — o FIXTURE tem de
        # viver na base para `copiar_para` o encontrar.
        TestBankOpsBase._tmp = Path(
            tempfile.mkdtemp(prefix="bankops-test-"))
        TestBankOpsBase.FIXTURE = TestBankOpsBase._tmp / "fixture.sqlite"
        i33.copiar_banco(REAL_DB, TestBankOpsBase.FIXTURE)

    @classmethod
    def tearDownClass(cls):
        assert sha256_hex(REAL_DB) == REAL_SHA, \
            "banco real foi alterado durante os testes!"
        shutil.rmtree(cls._tmp, ignore_errors=True)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bankops-t-"))
        self.addCleanup(lambda: shutil.rmtree(
            self.tmp, ignore_errors=True))


class TestI33Guarda(TestBankOpsBase):
    def test_verificar_go_ahead(self):
        ok, _ = i33.verificar_go_ahead(self.tmp / "inexistente.txt")
        self.assertFalse(ok)
        ruim = self.tmp / "ruim.txt"
        ruim.write_text("item: I-99\nautorizado-por: coordenador\n",
                        encoding="utf-8")
        self.assertFalse(i33.verificar_go_ahead(ruim)[0])
        sem_autor = self.tmp / "sem-autor.txt"
        sem_autor.write_text("item: I-33\n", encoding="utf-8")
        self.assertFalse(i33.verificar_go_ahead(sem_autor)[0])
        bom = go_ahead_file(self.tmp, "I-33")
        self.assertTrue(i33.verificar_go_ahead(bom)[0])

    def test_main_sem_flag_recusa(self):
        """Sem a flag, exit 2 e nenhuma cópia é feita."""
        destino = self.tmp / "prova"
        self.assertEqual(
            i33.main(["--copia-tmp-dir", str(destino)]), 2)
        self.assertFalse((destino / "orion_memory_copia.sqlite")
                         .exists())

    def test_main_com_go_ahead_sem_forward_recusa(self):
        """Com go-ahead, em cópia: recusa por falta de forward."""
        copia = copiar_para(self.tmp)
        sha_antes = sha256_hex(copia)
        ga = go_ahead_file(self.tmp, "I-33")
        codigo = i33.main([
            "--go-ahead-coordenador", "--go-ahead-file", str(ga),
            "--db", str(copia),
            "--copia-tmp-dir", str(self.tmp / "prova"),
            "--relatorio-dir", str(self.tmp / "reports")])
        self.assertEqual(codigo, 2)
        self.assertEqual(sha256_hex(copia), sha_antes)
        self.assertEqual(sha256_hex(REAL_DB), REAL_SHA)

    def test_b4_resolvido(self):
        """B4 resolvido (D-X27): run_cycle aceita o segmento forward."""
        self.assertIs(i33.B4_RESOLVIDO, True)

    def test_montar_jobs_forward_sem_dados(self):
        """Hoje não há nenhum job forward montável (B1)."""
        copia = copiar_para(self.tmp)
        mem = abrir_memoria(copia, self.tmp)
        try:
            jobs, bloqueios = i33.montar_jobs_forward(
                mem, PROJECT_ROOT / "storage" / "history")
        finally:
            mem.close()
        self.assertEqual(jobs, [])
        self.assertEqual(len(bloqueios), 7)
        self.assertTrue(all("BTC 1h" in b or "1d" in b
                            for b in bloqueios))

    def test_pre_checar_e11_detecta_btc1h(self):
        """B3: o gate E11 recusa o conjunto armazenado de BTC 1h."""
        copia = copiar_para(self.tmp)
        mem = abrir_memoria(copia, self.tmp)
        try:
            falhas_1h = i33.pre_checar_e11(mem, [("BTC", "1h")])
            falhas_1d = i33.pre_checar_e11(mem, [("BTC", "1d")])
        finally:
            mem.close()
        self.assertEqual(len(falhas_1h), 1)
        self.assertIn("family_m", falhas_1h[0])
        self.assertEqual(falhas_1d, [])


def _df_sintetico(n=500, seed=11):
    rng = np.random.default_rng(seed)
    close = 100.0 * np.exp(np.cumsum(rng.normal(0.002, 0.02, size=n)))
    ts = pd.date_range("2024-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "sintetico",
        "open": close * (1 + rng.normal(0, 0.001, size=n)),
        "high": close * 1.005, "low": close * 0.995, "close": close,
        "volume": rng.uniform(90, 110, size=n)})


def _sinal_fn(df):
    out = np.where(df["ema9"] > df["ema21"], "BUY", "SELL")
    return pd.Series(out, index=df.index)


def _config_pequena():
    # warm_up 200 (não 50): a prova de warm-up (I-70/D-X20) exige
    # que os indicadores tenham convergido — com warm_up 50 o EMA21
    # ainda não convergiu (erro ~2e-2 > tol 1e-6) e a prova reprova
    # a série sintética. 200 passa (erro ~5e-9). É escolha do
    # fixture sintético, não mudança de critério de produção
    # (o LabConfig padrão segue com warm_up 250).
    return lab_mod.LabConfig(
        warm_up=200, min_warm_up=10, wf_train_size=100,
        wf_test_size=50, r1_n_sims=50, bootstrap_n_resamples=100,
        family_m=1, git_commit="abc")


class TestI33CicloSintetico(TestBankOpsBase):
    def test_rodar_ciclo_sintetico(self):
        """_rodar_ciclo executa o mecanismo (livro-razão + ciclo).

        Dados sintéticos, segmento desenvolvimento (o forward é
        B4 — bloqueado em produção; aqui prova-se o mecanismo).
        """
        workdir = self.tmp
        mem = abrir_memoria(workdir / "mem.sqlite", workdir)
        mem.append_strategy_version(StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
            parameters={"ema_fast": 9}, required_indicators=("ema9",),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=NOW))
        try:
            df = _df_sintetico()
            job = {
                "symbol": "BTC", "timeframe": "1h",
                "source": "sintetico", "df": df,
                "signal_fn": _sinal_fn,
                "strategy_name": "trend_rsi",
                "strategy_version": "v1.0.0",
                "segment": "desenvolvimento", "train": 100,
                "test": 50, "family_m": 1, "r1_seed_offset": 0,
                "wf_override_synthetic": True,
                "data_manifest": {
                    "symbol": "BTC", "timeframe": "1h",
                    "source": "sintetico",
                    "segment": "desenvolvimento", "rows": len(df),
                    "period_start": str(df["timestamp"].iloc[0]),
                    "period_end": str(df["timestamp"].iloc[-1])},
                "title": "I-33 teste sintetico",
                "statement": "Job sintetico para o teste do ciclo.",
            }
            resumo = i33._rodar_ciclo(
                mem, [job], workdir / "reports",
                lab_config=_config_pequena(),
                window_id="teste-sintetico")
        finally:
            mem.close()
        self.assertEqual(len(resumo["experimentos"]), 1)
        self.assertFalse(resumo["experimentos"][0]["ja_existia"])
        self.assertEqual(resumo["delta"].get("family_ledger"), 1)
        self.assertGreater(resumo["delta"].get("hypotheses", 0), 0)
        mem2 = abrir_memoria(workdir / "mem.sqlite", workdir)
        try:
            ver = mem2.verify_integrity(persist=False)
        finally:
            mem2.close()
        self.assertEqual(ver.verdict, "ok")


class TestI36(TestBankOpsBase):
    def test_somente_listar(self):
        """--somente-listar: 15 -> confirmada, 2 permanecem."""
        copia = copiar_para(self.tmp)
        sha_antes = sha256_hex(copia)
        buf = io.StringIO()
        with redirect_stdout(buf):
            codigo = i36.main(["--somente-listar",
                               "--db", str(copia)])
        self.assertEqual(codigo, 0)
        plano = json.loads(buf.getvalue())
        self.assertEqual(len(plano["replicacao"]), 15)
        for detalhe in plano["replicacao"]:
            self.assertEqual(detalhe["transicao"],
                             "proposta -> confirmada")
            self.assertTrue(all(detalhe["criterios"].values()),
                            detalhe)
        self.assertEqual(len(plano["motoras"]), 2)
        for detalhe in plano["motoras"]:
            self.assertEqual(detalhe["transicao"],
                             "permanece proposta")
            self.assertEqual(detalhe["avaliacoes_validacao"], 0)
        self.assertEqual(sha256_hex(copia), sha_antes)

    def test_main_sem_go_ahead_recusa(self):
        self.assertEqual(i36.main([]), 2)

    def test_verificar_motora_bloqueia(self):
        copia = copiar_para(self.tmp)
        mem = abrir_memoria(copia, self.tmp)
        try:
            pode, detalhe = i36.verificar_motora(mem, i36.MOTORAS[0])
        finally:
            mem.close()
        self.assertFalse(pode)
        self.assertEqual(detalhe["avaliacoes_validacao"], 0)

    def test_executar_em_copia_e_idempotencia(self):
        """Banco real já com as 15 transições (execução 11/12/2026,
        D-X28): 1ª vez pula as 15 (idempotência); 2ª vez idem.
        O caminho "aplica 15" foi provado pelo dry-run na cópia
        pré-execução (BANKOPS) e pela execução real em si."""
        copia = copiar_para(self.tmp)
        workdir = self.tmp / "work"
        workdir.mkdir()
        resultado = i36.executar(copia, workdir)
        self.assertEqual(resultado["aplicadas"], [])
        self.assertEqual(len(resultado["puladas_ja_confirmadas"]),
                         15)
        self.assertEqual(
            len(resultado["motoras_permanecem_proposta"]), 2)
        self.assertEqual(resultado["bloqueadas"], [])
        mem = abrir_memoria(copia, workdir)
        try:
            self.assertEqual(mem.count("hypothesis_states"), 32)
            self.assertEqual(mem.count("approvals"), 18)
            for hid, *_ in i36.MOTORAS:
                self.assertEqual(i36.estado_atual(mem, hid),
                                 "proposta")
            ver = mem.verify_integrity(persist=False)
        finally:
            mem.close()
        self.assertEqual(ver.verdict, "ok")
        self.assertFalse(ver.mismatches)
        # Idempotência: segunda execução não duplica nada.
        resultado2 = i36.executar(copia, workdir)
        self.assertEqual(resultado2["aplicadas"], [])
        self.assertEqual(len(resultado2["puladas_ja_confirmadas"]),
                         15)
        mem = abrir_memoria(copia, workdir)
        try:
            self.assertEqual(mem.count("hypothesis_states"), 32)
            self.assertEqual(mem.count("approvals"), 18)
        finally:
            mem.close()
        self.assertEqual(sha256_hex(REAL_DB), REAL_SHA)


class TestI37(TestBankOpsBase):
    def test_executar_em_copia(self):
        """Monitor só-leitura: relatório com 15 combinações."""
        copia = copiar_para(self.tmp)
        sha_antes = sha256_hex(copia)
        rel_dir = self.tmp / "reports"
        resumo = i37.executar(copia, rel_dir,
                              copia_dir=self.tmp / "copia")
        self.assertEqual(resumo["combinacoes"], 15)
        self.assertEqual(resumo["snapshots"], 15)
        self.assertEqual(resumo["integridade"]["verdict"], "ok")
        self.assertEqual(sha256_hex(copia), sha_antes)
        caminho = Path(resumo["relatorio"])
        self.assertTrue(caminho.exists())
        rel = json.loads(caminho.read_text(encoding="utf-8"))
        self.assertEqual(len(rel["sections"]["combinacoes"]), 15)
        for combo in rel["sections"]["combinacoes"]:
            self.assertFalse(combo["degradation"]["degraded"])
            self.assertEqual(combo["degradation"]["severity"],
                             "nenhuma")
            self.assertEqual(combo["degradation"]["reasons"],
                             ["amostra insuficiente para comparar"])
        self.assertEqual(sha256_hex(REAL_DB), REAL_SHA)

    def test_copiar_banco_preserva_conteudo(self):
        """Backup API: a cópia tem as mesmas contagens da fonte."""
        destino = self.tmp / "copia.sqlite"
        i37.copiar_banco(REAL_DB, destino)
        src = sqlite3.connect(f"file:{REAL_DB}?mode=ro", uri=True)
        dst = sqlite3.connect(f"file:{destino}?mode=ro", uri=True)
        try:
            tabs = [r[0] for r in src.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")]
            for tab in tabs:
                n_src = src.execute(
                    f'SELECT COUNT(*) FROM "{tab}"').fetchone()[0]
                n_dst = dst.execute(
                    f'SELECT COUNT(*) FROM "{tab}"').fetchone()[0]
                self.assertEqual(n_dst, n_src, tab)
        finally:
            src.close()
            dst.close()


if __name__ == "__main__":
    unittest.main()
