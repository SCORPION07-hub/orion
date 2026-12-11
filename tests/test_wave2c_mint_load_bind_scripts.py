"""Testes Wave 2c, item 3 — migração mint→load→bind dos scripts.

``scripts/run_exp2.py`` e ``scripts/reevaluate_lab.py`` liam a série
de 4 anos pelo caminho 2-tuplas (``carregar_serie_guardada``), que só
aceita sessão JÁ VINCULADA. Sessão vinculada só nasce de
``open_holdout(df)`` — que exige o DataFrame para mintar —, mas
carregar o DataFrame exige sessão: não havia chamador de produção
(bloqueio da Wave 2a). A Wave 2b redesenhou a mintagem
(``mint_holdout_session`` + ``bind_session``, commit ``7600564``):
a sessão nasce NÃO VINCULADA (autorização + identidade) e o vínculo
acontece DEPOIS do carregamento, em
``carregar_serie_guardada_com_vinculo``. Estes testes provam que os
dois scripts usam o fluxo mint→load→bind — com fixtures sintéticas
e diretório mockado, nunca o holdout real; a abertura real continua
dependendo de decisão humana (aqui a aprovação é semeada pelo teste,
como nos testes da Wave 2b).
"""
import json
import math
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.governance import authorize, mint_holdout_session  # noqa: E402
from core.memory import Memory  # noqa: E402
from data import history  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def _carregar_modulo_scripts(nome):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        nome, PROJECT_ROOT / "scripts" / f"{nome}.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
    spec.loader.exec_module(modulo)
    return modulo


def _ohlc(n, start, freq, symbol="BTC"):
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [100 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    opens = [closes[0] * 0.999] + closes[:-1]
    return pd.DataFrame({
        "timestamp": ts, "symbol": symbol,
        # I-31: high/low têm de cobrir open E close — com open =
        # close anterior, high = close*1,005 era inconsistente
        # quando a série caía (open > high); o mesmo vale para low
        # quando a série sobe (open < low).
        "open": opens,
        "high": [max(o, c) * 1.005 for o, c in zip(opens, closes)],
        "low": [min(o, c) * 0.995 for o, c in zip(opens, closes)],
        "close": closes, "volume": [1000] * n, "source": "coinbase",
    })


def _aprovar_e_mintar(mem, candidate, source="coinbase"):
    approval = authorize(
        mem, "abertura_holdout", "Kaua", "Atlas",
        evidence_refs=("avaliacao do candidato",), decided_at=NOW,
        action_id=f"abertura_holdout:{candidate}")
    return mint_holdout_session(mem, approval, candidate, source,
                                "Kaua")


class TestRunExp2MintLoadBind(unittest.TestCase):
    """``run_exp2.py`` roda com sessão NÃO VINCULADA (mint→load→bind).

    Série sintética de 4 anos em 1h (~35 mil linhas), diretório
    mockado. O ``main`` escreve o relatório em ``storage/reports/``
    do cwd — o teste roda com cwd temporário.
    """

    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")
        self.run_exp2 = _carregar_modulo_scripts("run_exp2")
        self.mem, self.tmp = make_memory(self)

    def test_main_roda_com_sessao_nao_vinculada(self):
        df = _ohlc(35064, start="2022-01-01", freq="h")
        session = _aprovar_e_mintar(self.mem, "trend_rsi:BTC:1h")
        workdir = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(workdir,
                                              ignore_errors=True))
        hist_dir = workdir / "history_4y"
        with patch.object(history, "HISTORY_4Y_DIR", hist_dir):
            history.save_history(
                df, "coinbase", "BTC", "1h",
                {"period_start": "2022-01-01",
                 "period_end": "2025-12-31", "gaps": 0},
                "n/a", period="4y")
            sess_path = workdir / "sessao.json"
            sess_path.write_text(json.dumps(
                self.sessao.serializar_sessao(session)),
                encoding="utf-8")
            # O script escreve em storage/reports/ sem criar o
            # diretório (em produção ele existe); a fixture cria.
            (workdir / "storage" / "reports").mkdir(parents=True)
            cwd = os.getcwd()
            os.chdir(workdir)
            try:
                self.run_exp2.main(["--sessao", str(sess_path)])
            finally:
                os.chdir(cwd)
        out = workdir / "storage" / "reports" / (
            f"exp2_{date.today().isoformat()}.json")
        self.assertTrue(out.exists())
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["experiment"], "EXP-2 TrendRSI-Breakout V2")
        self.assertEqual(data["sessao"]["session_id"],
                         session.session_id)
        self.assertEqual(data["sessao"]["candidate"],
                         "trend_rsi:BTC:1h")
        self.assertIn(data["verdict"],
                      ("APROVADA PARA SOLICITAR O HOLDOUT",
                       "DESCARTADA"))
        self.assertEqual(data["holdout"]["status"],
                         "FECHADO — não avaliado neste passo")
        # A sessão usada era NÃO VINCULADA na chegada: o caminho
        # antigo (carregar_serie_guardada) a recusaria — este teste
        # só passa pelo fluxo mint→load→bind.
        self.assertIsNone(session.dev_start_idx)


class TestReevaluateLabMintLoadBind(unittest.TestCase):
    """``reevaluate_lab.evaluate_one`` carrega com sessão NÃO
    VINCULADA (mint→load→bind). Série sintética de 4 anos em 1d."""

    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")
        self.reevaluate = _carregar_modulo_scripts("reevaluate_lab")
        self.mem, self.tmp = make_memory(self)

    def test_evaluate_one_roda_com_sessao_nao_vinculada(self):
        df = _ohlc(1461, start="2022-01-01", freq="D")
        session = _aprovar_e_mintar(self.mem, "trend_rsi:BTC:1d")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    df, "coinbase", "BTC", "1d",
                    {"period_start": "2022-01-01",
                     "period_end": "2025-12-31", "gaps": 0},
                    "n/a", period="4y")
                res = self.reevaluate.evaluate_one(
                    "BTC", "coinbase", "1d", 250, 125, 365, "n/a",
                    session)
        self.assertEqual(res["asset"], "BTC")
        self.assertEqual(res["timeframe"], "1d")
        self.assertEqual(res["sessao"]["session_id"],
                         session.session_id)
        self.assertEqual(res["holdout"]["status"],
                         "FECHADO — não avaliado neste passo")
        self.assertGreater(res["development"]["rows"], 0)
        self.assertEqual(set(res["strategies"]),
                         {"TrendRSI", "MACD"})
        for strat in res["strategies"].values():
            self.assertIn(strat["verdict"],
                          ("DESCARTAR — 0 trades no teste",
                           "SEM EVIDÊNCIA — amostra pequena "
                           "(< 20 trades)",
                           "EVIDÊNCIA DE VANTAGEM",
                           "DESCARTAR — PF < 1 e retorno médio negativo",
                           "INVESTIGAR — resultado misto ou inconsistente"))
        # A sessão usada era NÃO VINCULADA na chegada: o caminho
        # antigo (carregar_serie_guardada) a recusaria.
        self.assertIsNone(session.dev_start_idx)


if __name__ == "__main__":
    unittest.main()
