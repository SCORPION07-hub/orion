"""Testes da Wave 2a (Fase 3) — H1 (migração dos scripts), F-R1-1/F-R1-2,
âncora (I-22) e dependências pinadas (DEP/I-47).

Regras que estes testes guardam (decisões P-38, P-15, P-16, P-26, P-43):
- Nenhum script vivo chama ``load_history(period="4y")`` sem sessão:
  a leitura do holdout só acontece no caminho guardado
  (``scripts/sessao_holdout.py``), com ``HoldoutSession`` validada.
- Os 4 scripts históricos vivem em ``scripts/arquivo/`` com README e
  nunca são executados a partir de ``scripts/``.
- R1 bruto nunca decide (F-R1-1): só o corrigido ``min(1, p·2·m)``.
- Binomial corrigido por ×2m, nunca por ×m (F-R1-2), e nunca é
  critério decisório (BIN-1/P-26).
- A atestação da âncora reflete o checkpoint atual real (I-22).
- ``requirements.txt`` tem pin exato (==) em todas as dependências
  ativas (DEP/I-47, NOVO-3).

Nenhum teste aqui lê ``storage/history_4y/``: o caminho guardado é
exercitado em diretório mockado com dados sintéticos e sessão
mintada pela cerimônia real (``open_holdout``) sobre banco temporário.
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.governance import HoldoutSession, authorize, open_holdout  # noqa: E402
from core.memory import Memory  # noqa: E402
from data import history  # noqa: E402

SCRIPTS_DIR = PROJECT_ROOT / "scripts"
ARQUIVO_DIR = SCRIPTS_DIR / "arquivo"

ARQUIVADOS = (
    "collect_history_4y.py",
    "diagnose_regime.py",
    "diagnose_macd_1h.py",
    "primeira_carga_fase3.py",
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def _carregar_modulo_scripts(nome):
    """Carrega um módulo de scripts/ por caminho (scripts não é pacote)."""
    path = SCRIPTS_DIR / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ohlc(n=10):
    ts = pd.date_range("2025-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "coinbase",
        "open": [100.0] * n, "high": [101.0] * n, "low": [99.0] * n,
        "close": [100.0] * n, "volume": [1000.0] * n,
    })


def _ohlc_diario(n=1461):
    """Série sintética de 4 anos diários (24 dev + 12 holdout)."""
    ts = pd.date_range("2022-12-06", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "coinbase",
        "open": [100.0] * n, "high": [101.0] * n, "low": [99.0] * n,
        "close": [100.0 + (i % 10) for i in range(n)],
        "volume": [1000.0] * n,
    })


def _memoria_temporaria(test):
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    mem = Memory(Path(tmp.name) / "mem.sqlite",
                 project_root=PROJECT_ROOT,
                 manifest_path=Path(tmp.name) / "manifest.json",
                 mirror_path=Path(tmp.name) / "mirror.json")
    test.addCleanup(mem.close)
    return mem


class TestH1NenhumaChamadaNaoGuardada(unittest.TestCase):
    def test_scripts_vivos_sem_load_history_sem_sessao(self):
        """Gate H1: toda chamada ``load_history(..., period="4y")`` em
        scripts/ (exceto arquivo/) passa ``session=`` — nenhuma
        chamada não-guardada ao holdout restante. Chamadas sem
        ``period`` usam o default "2y" (não é o holdout) e não
        precisam de sessão. A varredura usa AST (só chamadas reais,
        nunca menções em docstrings)."""
        import ast
        chamadas = []
        for path in sorted(SCRIPTS_DIR.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"),
                             filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                nome = getattr(func, "attr", None) or getattr(
                    func, "id", None)
                if nome != "load_history":
                    continue
                kws = {kw.arg: kw.value for kw in node.keywords}
                period = kws.get("period")
                if (isinstance(period, ast.Constant)
                        and period.value == "4y"):
                    chamadas.append((path.name,
                                     "session" in kws))
        self.assertTrue(
            chamadas,
            "esperava ao menos a chamada guardada em sessao_holdout.py")
        for nome, com_sessao in chamadas:
            self.assertTrue(
                com_sessao,
                f"{nome}: chamada de load_history(period='4y') sem "
                "session=")

    def test_period_4y_so_no_caminho_guardado(self):
        """``period="4y"`` em scripts/ só existe em sessao_holdout.py
        (o caminho guardado) — nenhum outro script vivo o menciona."""
        fora = []
        for path in sorted(SCRIPTS_DIR.glob("*.py")):
            if path.name == "sessao_holdout.py":
                continue
            if 'period="4y"' in path.read_text(encoding="utf-8"):
                fora.append(path.name)
        self.assertEqual(fora, [])

    def test_scripts_arquivados_fora_de_scripts(self):
        """Os 4 históricos saíram de scripts/ e vivem em arquivo/."""
        for nome in ARQUIVADOS:
            self.assertFalse((SCRIPTS_DIR / nome).exists(), nome)
            self.assertTrue((ARQUIVO_DIR / nome).exists(), nome)
        readme = ARQUIVO_DIR / "README.md"
        self.assertTrue(readme.exists())
        texto = readme.read_text(encoding="utf-8")
        for nome in ARQUIVADOS:
            self.assertIn(nome, texto)
        self.assertIn("NÃO", texto)  # "não devem ser executados"


class TestSessaoHoldout(unittest.TestCase):
    def setUp(self):
        self.sessao = _carregar_modulo_scripts("sessao_holdout")

    def _sessao_valida(self, symbol="BTC", timeframe="1h"):
        return HoldoutSession(
            session_id="sessao-teste-wave2a",
            approval_id="aprovacao-teste-wave2a",
            candidate=f"trend_rsi:{symbol}:{timeframe}",
            strategy_name="trend_rsi", symbol=symbol,
            timeframe=timeframe, dev_start_idx=250, dev_end_idx=1000,
            n_rows=2000, opened_at=NOW, requested_by="teste")

    def test_serializar_desserializar_round_trip(self):
        original = self._sessao_valida()
        d = self.sessao.serializar_sessao(original)
        restaurada = self.sessao.desserializar_sessao(d)
        self.assertEqual(restaurada, original)
        # JSON puro (o arquivo --sessao é JSON).
        json.dumps(d)

    def test_desserializar_recusa_campos_faltando(self):
        d = self.sessao.serializar_sessao(self._sessao_valida())
        del d["dev_end_idx"]
        with self.assertRaises(ValueError):
            self.sessao.desserializar_sessao(d)

    def test_desserializar_recusa_tipo_errado(self):
        with self.assertRaises(ValueError):
            self.sessao.desserializar_sessao({"session_id": "x"})

    def test_validar_recusa_outra_serie(self):
        sess = self._sessao_valida(symbol="ETH", timeframe="1d")
        with self.assertRaises(ValueError):
            self.sessao.validar_sessao_para_serie(sess, "BTC", "1h")

    def test_validar_recusa_indices_incoerentes(self):
        sess = self._sessao_valida()
        ruim = HoldoutSession(
            session_id="s", approval_id="a", candidate="trend_rsi:BTC:1h",
            strategy_name="trend_rsi", symbol="BTC", timeframe="1h",
            dev_start_idx=1500, dev_end_idx=1000, n_rows=2000,
            opened_at=NOW, requested_by="teste")
        with self.assertRaises(ValueError):
            self.sessao.validar_sessao_para_serie(ruim, "BTC", "1h")
        self.assertIs(
            self.sessao.validar_sessao_para_serie(sess, "BTC", "1h"), sess)

    def test_carregar_serie_guardada_recusa_sem_sessao(self):
        """Sem sessão, a leitura do holdout continua recusada."""
        with self.assertRaises(ValueError):
            history.load_history("coinbase", "BTC", "1h", period="4y")

    def test_caminho_guardado_fim_a_fim_dir_mockado(self):
        """Cerimônia real (open_holdout) + caminho guardado, em
        diretório mockado com dados sintéticos — nunca o holdout."""
        from core.governance import session_covers  # noqa
        from strategies.holdout import split_development
        mem = _memoria_temporaria(self)
        df = _ohlc_diario()
        approval = authorize(
            mem, "abertura_holdout", "Kaua", "Atlas",
            evidence_refs=("teste wave2a",), decided_at=NOW,
            action_id="abertura_holdout:trend_rsi:BTC:1h")
        session = open_holdout(mem, approval, "trend_rsi:BTC:1h", df,
                               "teste")
        self.assertTrue(session_covers(session, "BTC", "1h"))
        with tempfile.TemporaryDirectory() as tmp:
            from unittest.mock import patch
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    df, "coinbase", "BTC", "1h",
                    {"period_start": "2022-12-06",
                     "period_end": "2026-12-05", "gaps": 0},
                    "n/a", period="4y")
                # A sessão serializada (--sessao) reabre o caminho.
                sess_path = Path(tmp) / "sessao.json"
                sess_path.write_text(json.dumps(
                    self.sessao.serializar_sessao(session)),
                    encoding="utf-8")
                carregada = self.sessao.carregar_sessao(sess_path)
                self.assertEqual(carregada, session)
                df2, _ = self.sessao.carregar_serie_guardada(
                    "coinbase", "BTC", "1h", carregada)
                self.assertEqual(len(df2), len(df))
                # Sessão de outra série não abre esta série.
                outra = HoldoutSession(
                    session_id="s2", approval_id="a2",
                    candidate="trend_rsi:ETH:1d",
                    strategy_name="trend_rsi", symbol="ETH",
                    timeframe="1d", dev_start_idx=250, dev_end_idx=1000,
                    n_rows=2000, opened_at=NOW, requested_by="teste")
                with self.assertRaises(ValueError):
                    self.sessao.carregar_serie_guardada(
                        "coinbase", "BTC", "1h", outra)
                # n_rows divergente da série é recusado (falha fechada).
                divergente = HoldoutSession(
                    session_id="s3", approval_id="a3",
                    candidate="trend_rsi:BTC:1h",
                    strategy_name="trend_rsi", symbol="BTC",
                    timeframe="1h", dev_start_idx=250, dev_end_idx=1000,
                    n_rows=999, opened_at=NOW, requested_by="teste")
                with self.assertRaises(ValueError):
                    self.sessao.carregar_serie_guardada(
                        "coinbase", "BTC", "1h", divergente)
                # split_development sobre o df carregado casa com a sessão.
                start, end = split_development(df2)
                self.assertEqual((start, end),
                                 (session.dev_start_idx,
                                  session.dev_end_idx))


class TestScriptsRecusamSemSessao(unittest.TestCase):
    def test_run_exp2_exige_sessao(self):
        run_exp2 = _carregar_modulo_scripts("run_exp2")
        with self.assertRaises(SystemExit) as ctx:
            run_exp2.main([])
        self.assertNotEqual(ctx.exception.code, 0)

    def test_reevaluate_lab_exige_sessoes(self):
        reevaluate_lab = _carregar_modulo_scripts("reevaluate_lab")
        with self.assertRaises(SystemExit) as ctx:
            reevaluate_lab.main([])
        self.assertNotEqual(ctx.exception.code, 0)


def _v2_fabricado(r1_bruto, r1_corrigido, binomial_corrigido=1.0):
    return {
        "development": {
            "expectancy": 0.01, "total_return": 0.5,
            "profit_factor": 2.0, "calmar_ratio": 1.0},
        "walk_forward": {"summary": {
            "test_total_trades": 30,
            "test_pooled_profit_factor": 2.0,
            "test_mean_return": 0.01,
            "test_profitable_windows": 4, "n_windows": 6}},
        "r1": {"pvalue": r1_bruto, "pvalue_corrigido": r1_corrigido},
        "bootstrap": {"ci_low": 0.01, "ci_high": 0.05},
        "pvalue_raw": 0.4,
        "pvalue_binomial_corrigido": binomial_corrigido,
    }


def _v1_fabricado():
    return {"development": {"total_return": 0.1, "profit_factor": 1.1}}


class TestFR1RunExp2(unittest.TestCase):
    def setUp(self):
        self.run_exp2 = _carregar_modulo_scripts("run_exp2")

    def test_r1_corrigido_fator_2m15(self):
        """F-R1-1: correção decisiva min(1, p·2·m), m=15 (×30)."""
        self.assertEqual(self.run_exp2._r1_corrigido(0.04), 1.0)
        self.assertAlmostEqual(self.run_exp2._r1_corrigido(0.001), 0.03)
        self.assertIsNone(self.run_exp2._r1_corrigido(None))

    def test_binomial_corrigido_fator_2m15(self):
        """F-R1-2: binomial corrigido por ×30 (2m), não ×15."""
        self.assertAlmostEqual(
            self.run_exp2._binomial_corrigido(0.04), 1.0)
        self.assertAlmostEqual(
            self.run_exp2._binomial_corrigido(0.01), 0.30)

    def test_criterio_r1_usa_corrigido_nunca_bruto(self):
        """F-R1-1: bruto 0,04 (que passaria sozinho) reprova corrigido."""
        v2 = _v2_fabricado(r1_bruto=0.04, r1_corrigido=1.0)
        checks = self.run_exp2.check_criteria(v2, _v1_fabricado())
        r1 = [c for c in checks if c[0].startswith("4. R1")][0]
        self.assertFalse(r1[1])  # reprovado pelo corrigido
        self.assertIn("corrigido", r1[2])

    def test_criterio_r1_corrigido_passando(self):
        v2 = _v2_fabricado(r1_bruto=0.001, r1_corrigido=0.03)
        checks = self.run_exp2.check_criteria(v2, _v1_fabricado())
        r1 = [c for c in checks if c[0].startswith("4. R1")][0]
        self.assertTrue(r1[1])

    def test_binomial_fora_do_caminho_decisorio(self):
        """BIN-1/P-26: o binomial é exibido como complementar e nunca
        decide — nem um binomial corrigido reprovado barra a variante,
        nem um aprovado a aprova."""
        mod = self.run_exp2
        # Binomial reprovado (1,0), todo o resto passando.
        v2 = _v2_fabricado(r1_bruto=0.001, r1_corrigido=0.03,
                           binomial_corrigido=1.0)
        checks = mod.check_criteria(v2, _v1_fabricado())
        decisivos = [c for c in checks if c[3]]
        self.assertTrue(all(c[1] for c in decisivos))
        self.assertFalse(any("inom" in c[0] and c[3] for c in checks))
        # O item binomial existe no relatório, marcado não-decisório.
        binom = [c for c in checks if "inom" in c[0]]
        self.assertEqual(len(binom), 1)
        self.assertFalse(binom[0][3])
        self.assertIn("complementar", binom[0][2])


class TestFR1ReevaluateLab(unittest.TestCase):
    def setUp(self):
        self.lab = _carregar_modulo_scripts("reevaluate_lab")

    def test_binomial_corrigido_fator_2m14(self):
        """F-R1-2: binomial corrigido por ×28 (2m, m=14 histórico)."""
        self.assertEqual(self.lab.FAMILY_SIZE, 14)
        self.assertAlmostEqual(self.lab._binomial_corrigido(0.3125), 1.0)
        self.assertAlmostEqual(self.lab._binomial_corrigido(0.01), 0.28)

    def test_r1_corrigido_fator_2m14(self):
        self.assertAlmostEqual(self.lab._r1_corrigido(0.04), 1.0)
        self.assertAlmostEqual(self.lab._r1_corrigido(0.001), 0.028)
        self.assertIsNone(self.lab._r1_corrigido(None))

    def test_ic_sensibilidade_fator_2m(self):
        """F-R1-2: o IC de sensibilidade é 1 − 0,05/28, não /14."""
        self.assertAlmostEqual(
            self.lab._nivel_ic_sensibilidade(), 1 - 0.05 / 28)

    def test_holm_cobre_2m_valores(self):
        """F-R1-3: o Holm secundário cobre os 2m=28 valores-p da
        janela (14 binomiais + 14 R1), não só os 14 binomiais."""
        from strategies import holm_adjust
        raws = [0.5] * 28
        ajustados = holm_adjust(raws)
        self.assertEqual(len(ajustados), 28)
        self.assertEqual(self.lab._holm_familia(), 28)


class TestAncoraAtualizada(unittest.TestCase):
    def test_atestacao_reflete_checkpoint_atual(self):
        """I-22: a atestação cita os hashes correntes do manifesto e
        do espelho e os 4 checkpoints (inclui o 67a164b8, 08/12)."""
        import hashlib
        doc = (PROJECT_ROOT / "docs" / "PROVA_ANCORA_EXTERNA.md"
               ).read_text(encoding="utf-8")
        manifesto = PROJECT_ROOT / "docs" / "memory_checkpoints.json"
        espelho = Path.home() / ".orion-anchors" / "memory_checkpoints.json"
        if not espelho.exists():
            self.skipTest("espelho local ausente nesta máquina")
        h_man = hashlib.sha256(manifesto.read_bytes()).hexdigest()
        h_esp = hashlib.sha256(espelho.read_bytes()).hexdigest()
        self.assertIn(h_man, doc)
        self.assertIn(h_esp, doc)
        dados = json.loads(manifesto.read_text(encoding="utf-8"))
        cps = sorted({e["checkpoint_id"]
                      for e in dados.get("entries", [])})
        for cp in cps:
            self.assertIn(cp, doc)
        self.assertIn("67a164b8-38a1-45bb-8b3c-1407e0c0214d", doc)
        # O recibo OTS existe e o doc registra o sha256 dele.
        ots = PROJECT_ROOT / "docs" / "memory_checkpoints.json.ots"
        self.assertTrue(ots.exists())
        h_ots = hashlib.sha256(ots.read_bytes()).hexdigest()
        self.assertIn(h_ots, doc)


class TestRequirementsPinados(unittest.TestCase):
    def test_todas_dependencias_com_pin_exato(self):
        """DEP/I-47: nenhuma dependência ativa sem pin (==)."""
        texto = (PROJECT_ROOT / "requirements.txt").read_text()
        ativas = [l.strip() for l in texto.splitlines()
                  if l.strip() and not l.strip().startswith("#")]
        self.assertTrue(ativas)
        for linha in ativas:
            self.assertIn("==", linha, linha)
            self.assertNotIn(">=", linha, linha)

    def test_versoes_reais_novo3(self):
        """NOVO-3: as versões reais são numpy 1.26.4 / pandas 2.1.4."""
        texto = (PROJECT_ROOT / "requirements.txt").read_text().lower()
        self.assertIn("numpy==1.26.4", texto)
        self.assertIn("pandas==2.1.4", texto)

    def test_sem_dependencias_proibidas(self):
        # Só linhas ativas contam (comentários citam yfinance como
        # "não instalar" — igual ao test_structure).
        texto = (PROJECT_ROOT / "requirements.txt").read_text().lower()
        ativas = [l.strip() for l in texto.splitlines()
                  if l.strip() and not l.strip().startswith("#")]
        joined = "\n".join(ativas)
        for proibida in ("binance", "ccxt", "yfinance"):
            self.assertNotIn(proibida, joined)


if __name__ == "__main__":
    unittest.main()
