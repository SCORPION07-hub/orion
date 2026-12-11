"""Testes Wave 2b — redesenho da mintagem do holdout (W2-F, item 1).

Bloqueio encontrado pela Wave 2a (docs/FASE3_ETAPA1_H1_ANALISE.md §8.2,
adendo): ``open_holdout`` exige o DataFrame para mintar a sessão, mas
carregar o DataFrame exige sessão — não há chamador de produção; os
scripts ficam guardados-fechados.

Redesenho (causa raiz): a sessão é mintada a partir da AUTORIZAÇÃO +
da IDENTIDADE da série (símbolo/timeframe/fonte), sem o DataFrame —
``mint_holdout_session`` emite uma sessão NÃO VINCULADA (índices None);
o loader (``load_history(period="4y", session=...)``) aceita a sessão
não vinculada (identidade) e o vínculo acontece depois, em
``bind_session`` (``strategies/holdout.py``), que valida a série
carregada contra a sessão (símbolo/timeframe/fonte + cobertura) e
recusa divergência. A CERIMÔNIA DE USO (autorizar uma abertura real)
continua dependendo de decisão humana (Kauã/Atlas) — aqui só o
MECANISMO é testado, com fixtures sintéticas, nunca o holdout real.
"""
import json
import math
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402

from core.governance import (  # noqa: E402
    HoldoutSession,
    authorize,
    mint_holdout_session,
    open_holdout,
    session_is_bound,
)
from core.memory import Memory  # noqa: E402
from data import history  # noqa: E402
from strategies.holdout import bind_session, split_development  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
CANDIDATE = "trend_rsi:BTC:1h"


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def _ohlc(n, start="2022-01-01", freq="D", symbol="BTC"):
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [100 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    return pd.DataFrame({
        "timestamp": ts, "symbol": symbol,
        "open": [closes[0] * 0.999] + closes[:-1],
        "high": [c * 1.005 for c in closes],
        "low": [c * 0.995 for c in closes],
        "close": closes, "volume": [1000] * n, "source": "coinbase",
    })


def _approve_holdout(mem, candidate=CANDIDATE, decision="aprovado"):
    return authorize(mem, "abertura_holdout", "Kaua", "Atlas",
                     evidence_refs=("avaliacao do candidato",),
                     decided_at=NOW, decision=decision,
                     action_id=f"abertura_holdout:{candidate}")


def _carregar_modulo_scripts(nome):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        nome, PROJECT_ROOT / "scripts" / f"{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
    spec.loader.exec_module(modulo)
    return modulo


class TestMintHoldoutSession(unittest.TestCase):
    """A mintagem não precisa do DataFrame: só autorização + identidade."""

    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_mint_sem_dataframe_emite_sessao_nao_vinculada(self):
        approval = _approve_holdout(self.mem)
        session = mint_holdout_session(
            self.mem, approval, CANDIDATE, "coinbase", "Kaua")
        self.assertEqual(session.candidate, CANDIDATE)
        self.assertEqual(session.symbol, "BTC")
        self.assertEqual(session.timeframe, "1h")
        self.assertEqual(session.source, "coinbase")
        self.assertEqual(session.approval_id, approval)
        # Não vinculada: sem índices até o bind.
        self.assertIsNone(session.dev_start_idx)
        self.assertIsNone(session.dev_end_idx)
        self.assertIsNone(session.n_rows)
        self.assertFalse(session_is_bound(session))
        # Parâmetros da divisão declarados na mintagem.
        self.assertEqual(session.warm_up, 250)
        self.assertEqual(session.dev_months, 24)
        self.assertEqual(session.holdout_months, 12)
        # A aprovação foi consumida (uso único), como em open_holdout.
        self.assertTrue(self.mem.is_approval_consumed(approval))
        self.assertEqual(self.mem.count("approval_consumptions"), 1)

    def test_mint_registra_parametros_declarados(self):
        approval = _approve_holdout(self.mem)
        session = mint_holdout_session(
            self.mem, approval, CANDIDATE, "coinbase", "Kaua",
            warm_up=100, dev_months=12, holdout_months=6)
        self.assertEqual(
            (session.warm_up, session.dev_months,
             session.holdout_months), (100, 12, 6))

    def test_mint_uso_unico(self):
        approval = _approve_holdout(self.mem)
        mint_holdout_session(self.mem, approval, CANDIDATE,
                             "coinbase", "Kaua")
        with self.assertRaises(ValueError) as ctx:
            mint_holdout_session(self.mem, approval, CANDIDATE,
                                 "coinbase", "Kaua")
        self.assertIn("já foi consumido", str(ctx.exception))
        self.assertEqual(self.mem.count("approval_consumptions"), 1)

    def test_mint_recusa_sem_aprovacao_vinculada(self):
        generica = authorize(self.mem, "abertura_holdout", "Kaua",
                             "Atlas", evidence_refs=("doc",),
                             decided_at=NOW)
        with self.assertRaises(ValueError):
            mint_holdout_session(self.mem, generica, CANDIDATE,
                                 "coinbase", "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(generica))

    def test_mint_recusa_aprovacao_rejeitada_e_escopo_errado(self):
        rejeitada = _approve_holdout(self.mem, decision="rejeitado")
        with self.assertRaises(ValueError):
            mint_holdout_session(self.mem, rejeitada, CANDIDATE,
                                 "coinbase", "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(rejeitada))
        errada = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                           evidence_refs=("doc",), decided_at=NOW,
                           action_id=f"abertura_holdout:{CANDIDATE}")
        with self.assertRaises(ValueError):
            mint_holdout_session(self.mem, errada, CANDIDATE,
                                 "coinbase", "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(errada))

    def test_mint_recusa_candidato_fonte_e_parametros_invalidos(self):
        approval = _approve_holdout(self.mem)
        for bad in ("BTC", "a:b:c:d", "", "trend_rsi::1h"):
            with self.subTest(candidate=bad):
                with self.assertRaises(ValueError):
                    mint_holdout_session(self.mem, approval, bad,
                                         "coinbase", "Kaua")
        for bad_source in ("", "   ", None, 123):
            with self.subTest(source=bad_source):
                with self.assertRaises(ValueError):
                    mint_holdout_session(self.mem, approval, CANDIDATE,
                                         bad_source, "Kaua")
        for kwargs in ({"warm_up": -1}, {"dev_months": 0},
                       {"holdout_months": 0}):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    mint_holdout_session(self.mem, approval, CANDIDATE,
                                         "coinbase", "Kaua", **kwargs)
        # Nada foi consumido: a aprovação segue válida.
        self.assertFalse(self.mem.is_approval_consumed(approval))

    def test_mint_normaliza_fonte(self):
        approval = _approve_holdout(self.mem)
        session = mint_holdout_session(self.mem, approval, CANDIDATE,
                                       "Coinbase", "Kaua")
        self.assertEqual(session.source, "coinbase")


class TestBindSession(unittest.TestCase):
    """O vínculo valida a série carregada contra a sessão e recusa
    divergência — o loader nunca confia na série sem checar."""

    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.df = _ohlc(1461)  # 4 anos diários
        approval = _approve_holdout(self.mem)
        self.session = mint_holdout_session(
            self.mem, approval, CANDIDATE, "coinbase", "Kaua")

    def _manifest(self, **overrides):
        manifest = {"symbol": "BTC", "timeframe": "1h",
                    "source": "coinbase", "rows": len(self.df)}
        manifest.update(overrides)
        return manifest

    def test_bind_vincula_indices_do_split(self):
        bound = bind_session(self.df, self.session,
                             manifest=self._manifest())
        self.assertTrue(session_is_bound(bound))
        start, end = split_development(self.df)
        self.assertEqual(
            (bound.dev_start_idx, bound.dev_end_idx, bound.n_rows),
            (start, end, len(self.df)))
        # A sessão original não muda (frozen); o bind devolve outra.
        self.assertFalse(session_is_bound(self.session))
        self.assertEqual(bound.session_id, self.session.session_id)
        self.assertEqual(bound.approval_id, self.session.approval_id)

    def test_bind_usa_parametros_declarados_na_mintagem(self):
        approval = _approve_holdout(
            self.mem, candidate="macd:BTC:1h")
        sess = mint_holdout_session(
            self.mem, approval, "macd:BTC:1h", "coinbase", "Kaua",
            warm_up=100, dev_months=12, holdout_months=6)
        bound = bind_session(self.df, sess, manifest=self._manifest())
        start, end = split_development(self.df, warm_up=100,
                                       dev_months=12, holdout_months=6)
        self.assertEqual((bound.dev_start_idx, bound.dev_end_idx),
                         (start, end))

    def test_bind_recusa_fonte_divergente(self):
        with self.assertRaises(ValueError) as ctx:
            bind_session(self.df, self.session,
                         manifest=self._manifest(source="brapi"))
        self.assertIn("fonte", str(ctx.exception))

    def test_bind_recusa_simbolo_e_timeframe_divergentes(self):
        with self.assertRaises(ValueError):
            bind_session(self.df, self.session,
                         manifest=self._manifest(symbol="ETH"))
        with self.assertRaises(ValueError):
            bind_session(self.df, self.session,
                         manifest=self._manifest(timeframe="1d"))

    def test_bind_recusa_n_rows_divergente_do_manifesto(self):
        with self.assertRaises(ValueError):
            bind_session(self.df, self.session,
                         manifest=self._manifest(rows=999))

    def test_bind_recusa_serie_curta(self):
        short = _ohlc(100, start="2025-01-01", freq="D")
        with self.assertRaises(ValueError):
            bind_session(short, self.session,
                         manifest=self._manifest(rows=len(short)))

    def test_bind_recusa_sessao_ja_vinculada(self):
        bound = bind_session(self.df, self.session,
                             manifest=self._manifest())
        with self.assertRaises(ValueError) as ctx:
            bind_session(self.df, bound, manifest=self._manifest())
        self.assertIn("já vinculada", str(ctx.exception))

    def test_bind_recusa_sessao_parcialmente_vinculada(self):
        parcial = HoldoutSession(
            session_id="s", approval_id="a", candidate=CANDIDATE,
            strategy_name="trend_rsi", symbol="BTC", timeframe="1h",
            source="coinbase", dev_start_idx=250, dev_end_idx=None,
            n_rows=None, opened_at=NOW, requested_by="teste")
        with self.assertRaises(ValueError):
            bind_session(self.df, parcial, manifest=self._manifest())

    def test_bind_recusa_objeto_que_nao_e_sessao(self):
        with self.assertRaises(ValueError):
            bind_session(self.df, {"symbol": "BTC"},
                         manifest=self._manifest())

    def test_segmento_recusa_sessao_nao_vinculada(self):
        from strategies.holdout import dev_segment_from_session
        with self.assertRaises(ValueError):
            dev_segment_from_session(self.df, self.session)


class TestCaminhoGuardadoMintLoadBind(unittest.TestCase):
    """Fim a fim com diretório mockado e dados sintéticos: mint →
    load (sessão não vinculada) → bind → segmento. Nunca o holdout."""

    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")
        self.mem, self.tmp = make_memory(self)
        self.df = _ohlc(1461)

    def _mintar(self, candidate=CANDIDATE, source="coinbase"):
        approval = _approve_holdout(self.mem, candidate=candidate)
        return mint_holdout_session(self.mem, approval, candidate,
                                    source, "Kaua")

    def test_fluxo_completo_mint_load_bind(self):
        from unittest.mock import patch
        session = self._mintar()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    self.df, "coinbase", "BTC", "1h",
                    {"period_start": "2022-01-01",
                     "period_end": "2025-12-31", "gaps": 0},
                    "n/a", period="4y")
                # A sessão não vinculada viaja em arquivo (--sessao).
                sess_path = Path(tmp) / "sessao.json"
                sess_path.write_text(json.dumps(
                    self.sessao.serializar_sessao(session)),
                    encoding="utf-8")
                carregada = self.sessao.carregar_sessao(sess_path)
                self.assertEqual(carregada, session)
                self.assertFalse(session_is_bound(carregada))
                df2, manifest, bound = \
                    self.sessao.carregar_serie_guardada_com_vinculo(
                        "coinbase", "BTC", "1h", carregada)
                self.assertEqual(len(df2), len(self.df))
                self.assertTrue(session_is_bound(bound))
                start, end = split_development(df2)
                self.assertEqual((bound.dev_start_idx, bound.dev_end_idx),
                                 (start, end))
                # O segmento de desenvolvimento vem da sessão vinculada.
                from strategies.holdout import dev_segment_from_session
                seg = dev_segment_from_session(df2, bound)
                self.assertEqual(len(seg), end - start + 250)

    def test_load_recusa_sessao_nao_vinculada_de_outra_serie(self):
        from unittest.mock import patch
        session = self._mintar(candidate="trend_rsi:ETH:1d")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    self.df, "coinbase", "BTC", "1h",
                    {"period_start": "2022-01-01",
                     "period_end": "2025-12-31", "gaps": 0},
                    "n/a", period="4y")
                with self.assertRaises(ValueError):
                    self.sessao.carregar_serie_guardada_com_vinculo(
                        "coinbase", "BTC", "1h", session)

    def test_load_recusa_fonte_divergente_no_manifesto(self):
        from unittest.mock import patch
        session = self._mintar(source="brapi")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    self.df, "coinbase", "BTC", "1h",
                    {"period_start": "2022-01-01",
                     "period_end": "2025-12-31", "gaps": 0},
                    "n/a", period="4y")
                with self.assertRaises(ValueError):
                    self.sessao.carregar_serie_guardada_com_vinculo(
                        "coinbase", "BTC", "1h", session)

    def test_carregar_serie_guardada_exige_sessao_vinculada(self):
        """O caminho 2-tuplas (run_exp2/reevaluate_lab) só aceita
        sessão vinculada — sessão não vinculada pede o caminho com
        vínculo, em vez de perder os índices em silêncio."""
        session = self._mintar()
        with self.assertRaises(ValueError) as ctx:
            self.sessao.carregar_serie_guardada(
                "coinbase", "BTC", "1h", session)
        self.assertIn("carregar_serie_guardada_com_vinculo",
                      str(ctx.exception))

    def test_caminho_antigo_open_holdout_continua_funcionando(self):
        """Compatibilidade: open_holdout(df) ainda minta + vincula,
        e a sessão vinculada resultante passa no caminho guardado."""
        from unittest.mock import patch
        approval = _approve_holdout(self.mem)
        session = open_holdout(self.mem, approval, CANDIDATE,
                               self.df, "Kaua")
        self.assertTrue(session_is_bound(session))
        self.assertEqual(session.source, "coinbase")  # inferida do df
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    self.df, "coinbase", "BTC", "1h",
                    {"period_start": "2022-01-01",
                     "period_end": "2025-12-31", "gaps": 0},
                    "n/a", period="4y")
                df2, _ = self.sessao.carregar_serie_guardada(
                    "coinbase", "BTC", "1h", session)
                self.assertEqual(len(df2), len(self.df))

    def test_open_holdout_com_df_curto_nao_consome(self):
        approval = _approve_holdout(self.mem)
        short = _ohlc(100, start="2025-01-01", freq="D")
        with self.assertRaises(ValueError):
            open_holdout(self.mem, approval, CANDIDATE, short, "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(approval))


class TestSerializacaoSessaoNaoVinculada(unittest.TestCase):
    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")
        self.mem, self.tmp = make_memory(self)

    def _mintar(self):
        approval = _approve_holdout(self.mem)
        return mint_holdout_session(self.mem, approval, CANDIDATE,
                                    "coinbase", "Kaua")

    def test_round_trip_sessao_nao_vinculada(self):
        session = self._mintar()
        d = self.sessao.serializar_sessao(session)
        json.dumps(d)  # JSON puro
        restaurada = self.sessao.desserializar_sessao(d)
        self.assertEqual(restaurada, session)
        self.assertFalse(session_is_bound(restaurada))

    def test_desserializar_json_antigo_sem_campos_novos(self):
        """Sessão vinculada antiga (sem source/parâmetros) continua
        legível: fonte ausente, parâmetros com os defaults históricos."""
        d = {"session_id": "s", "approval_id": "a",
             "candidate": CANDIDATE, "strategy_name": "trend_rsi",
             "symbol": "BTC", "timeframe": "1h",
             "dev_start_idx": 250, "dev_end_idx": 1000, "n_rows": 2000,
             "opened_at": NOW.isoformat(), "requested_by": "teste"}
        sess = self.sessao.desserializar_sessao(d)
        self.assertTrue(session_is_bound(sess))
        self.assertIsNone(sess.source)
        self.assertEqual(
            (sess.warm_up, sess.dev_months, sess.holdout_months),
            (250, 24, 12))

    def test_desserializar_recusa_indices_mistos(self):
        d = self.sessao.serializar_sessao(self._mintar())
        d["dev_start_idx"] = 250  # só um índice preenchido
        with self.assertRaises(ValueError):
            self.sessao.desserializar_sessao(d)

    def test_validar_aceita_nao_vinculada_e_recusa_sem_fonte(self):
        session = self._mintar()
        self.assertIs(
            self.sessao.validar_sessao_para_serie(session, "BTC", "1h"),
            session)
        sem_fonte = HoldoutSession(
            session_id="s", approval_id="a", candidate=CANDIDATE,
            strategy_name="trend_rsi", symbol="BTC", timeframe="1h",
            source=None, dev_start_idx=None, dev_end_idx=None,
            n_rows=None, opened_at=NOW, requested_by="teste")
        with self.assertRaises(ValueError):
            self.sessao.validar_sessao_para_serie(sem_fonte, "BTC", "1h")


class TestMintCLI(unittest.TestCase):
    """A CLI de mint é a porta de entrada executável da cerimônia:
    só roda com uma aprovação já registrada por decisão humana."""

    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")
        self.mem, self.tmp = make_memory(self)

    def test_mint_cli_escreve_arquivo_de_sessao(self):
        approval = _approve_holdout(self.mem)
        out = self.tmp / "sessao.json"
        code = self.sessao.main([
            "mint", "--db", str(self.tmp / "mem.sqlite"),
            "--approval-id", approval, "--candidate", CANDIDATE,
            "--source", "coinbase", "--requested-by", "Kaua",
            "--out", str(out)])
        self.assertEqual(code, 0)
        dados = json.loads(out.read_text(encoding="utf-8"))
        sess = self.sessao.desserializar_sessao(dados)
        self.assertEqual(sess.approval_id, approval)
        self.assertFalse(session_is_bound(sess))
        self.assertTrue(self.mem.is_approval_consumed(approval))

    def test_mint_cli_recusa_sem_aprovacao(self):
        out = self.tmp / "sessao.json"
        code = self.sessao.main([
            "mint", "--db", str(self.tmp / "mem.sqlite"),
            "--approval-id", "inexistente", "--candidate", CANDIDATE,
            "--source", "coinbase", "--requested-by", "Kaua",
            "--out", str(out)])
        self.assertNotEqual(code, 0)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
