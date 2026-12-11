"""PF-3/PF-inf — semântica única de Profit Factor (Fase 3, Etapa 1, W1-B2).

Definição canônica (P-19; `docs/DECISOES_FASE3_EXECUCAO.md`):

- sem trades: PF é ``None`` (indefinido);
- só lucros e nenhuma perda: PF é ``inf`` (sem perdas observadas);
- com lucros e perdas: PF = soma dos lucros / soma dos prejuízos,
  em moeda (PnL), igual em ``metrics.profit_factor``,
  ``engine._cell`` e ``selector._regime_stats``.

PF ``inf`` NÃO passa sozinho no critério 2 do seletor: sem perdas
observadas não é evidência (mesmo tratamento do PF-None) — exige
amostra (n >= 30) e registro explícito de "sem perdas observadas"
(ver `tests/test_learning_selector.py`).
"""
import math
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from learning import engine as engine_mod  # noqa: E402
from learning.selector import _regime_stats  # noqa: E402
from strategies.metrics import profit_factor  # noqa: E402

ONLY_WINS = [{"return": 0.01}, {"return": 0.02}, {"return": 0.03}]


def _regime_trades(returns, context_id="ctx-t"):
    """Trades no formato que `_regime_stats` lê (return_net)."""
    return [{
        "strategy_name": "trend_rsi", "strategy_version": "v1.0.0",
        "symbol": "BTC", "timeframe": "1h",
        "return_net": r, "context_id": context_id,
    } for r in returns]


class TestPfSemanticaUnica(unittest.TestCase):
    def test_pf_sem_perdas_unico(self):
        """Mesmos trades sem perdas -> mesmo PF (inf) nas três funções."""
        got_metrics = profit_factor(ONLY_WINS)
        got_engine = engine_mod._cell(
            [t["return"] for t in ONLY_WINS])["profit_factor"]
        stats = _regime_stats(
            _regime_trades([t["return"] for t in ONLY_WINS]),
            {"ctx-t": {"regime": "tendencia"}},
            ("trend_rsi", "v1.0.0", "BTC", "1h"))
        got_selector = stats["tendencia"]["profit_factor"]
        self.assertEqual(got_metrics, math.inf)
        self.assertEqual(got_engine, math.inf)
        self.assertEqual(got_selector, math.inf)

    def test_pf_sem_trades_none_em_todas(self):
        """Sem trades, as três devolvem None."""
        self.assertIsNone(profit_factor([]))
        self.assertIsNone(engine_mod._cell([])["profit_factor"])
        stats = _regime_stats(
            [], {"ctx-t": {"regime": "tendencia"}},
            ("trend_rsi", "v1.0.0", "BTC", "1h"))
        self.assertIsNone(stats["tendencia"]["profit_factor"])

    def test_pf_com_perdas_igual_nas_tres(self):
        """Com lucros e perdas, as três concordam no valor."""
        trades = [{"return": 0.03}, {"return": -0.01}]
        got_metrics = profit_factor(trades)
        got_engine = engine_mod._cell(
            [t["return"] for t in trades])["profit_factor"]
        stats = _regime_stats(
            _regime_trades([t["return"] for t in trades]),
            {"ctx-t": {"regime": "tendencia"}},
            ("trend_rsi", "v1.0.0", "BTC", "1h"))
        self.assertAlmostEqual(got_metrics, 3.0)
        self.assertAlmostEqual(got_engine, 3.0)
        self.assertAlmostEqual(stats["tendencia"]["profit_factor"], 3.0)

    def test_docstring_cell_nao_mente(self):
        """A docstring de `_cell` aponta a definição canônica, sem
        afirmar uma igualdade falsa com `metrics.profit_factor`."""
        doc = engine_mod._cell.__doc__ or ""
        self.assertIn("metrics.profit_factor", doc)
        self.assertNotIn("convenção do contrato", doc)


if __name__ == "__main__":
    unittest.main()
