"""Testes das métricas estatísticas (Etapa 3)."""
import math
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.backtest import run_backtest
from strategies.base import Signal
from strategies.metrics import (
    BINOMIAL_LABEL,
    binomial_pvalue,
    compute_metrics,
    expectancy,
    expectancy_value,
    max_drawdown,
    profit_factor,
    sharpe_ratio,
    sortino_ratio,
    win_rate_ci,
)


def _trades(pnls):
    """Trades fictícios a partir de (capital_entrada, capital_saída)."""
    out = []
    cash = 10000.0
    for entry, exit_ in pnls:
        out.append({
            "entry_capital": entry, "exit_capital": exit_,
            "return": exit_ / entry - 1 if entry else 0.0,
        })
        cash = exit_
    return out


class TestSharpeSortino(unittest.TestCase):
    def test_sharpe_known_value(self):
        # Média 0,02, desvio amostral sqrt(0,0002) -> Sharpe 1,4142.
        self.assertAlmostEqual(sharpe_ratio([0.01, 0.03]), 1.4142, places=4)

    def test_sharpe_annualized(self):
        self.assertAlmostEqual(
            sharpe_ratio([0.01, 0.03], periods_per_year=252), 22.4499, places=3)

    def test_sharpe_no_variance_is_none(self):
        self.assertIsNone(sharpe_ratio([0.02, 0.02, 0.02]))
        self.assertIsNone(sharpe_ratio([0.02]))
        self.assertIsNone(sharpe_ratio([]))

    def test_sharpe_zero_mean(self):
        self.assertAlmostEqual(sharpe_ratio([0.01, -0.01, 0.01, -0.01]), 0.0)

    def test_sortino_known_value(self):
        # Média 0,0025, downside sqrt(0,000125) -> Sortino 0,2236.
        self.assertAlmostEqual(
            sortino_ratio([0.01, -0.02, 0.03, -0.01]), 0.2236, places=4)

    def test_sortino_no_downside_is_none(self):
        self.assertIsNone(sortino_ratio([0.01, 0.02, 0.03]))


class TestProfitFactorExpectancy(unittest.TestCase):
    def test_profit_factor_known_value(self):
        trades = _trades([(10000, 11000), (11000, 11550),
                          (11550, 11000), (11000, 10780)])
        # Lucros 1550, prejuízos 770 -> 2,0130.
        self.assertAlmostEqual(profit_factor(trades), 2.0130, places=4)

    def test_profit_factor_no_trades_is_none(self):
        self.assertIsNone(profit_factor([]))

    def test_profit_factor_only_wins_is_inf(self):
        trades = _trades([(10000, 11000), (11000, 12000)])
        self.assertEqual(profit_factor(trades), math.inf)

    def test_profit_factor_only_losses_is_zero(self):
        trades = _trades([(10000, 9000), (9000, 8000)])
        self.assertEqual(profit_factor(trades), 0.0)

    def test_expectancy(self):
        trades = _trades([(10000, 11000), (11000, 10450), (10450, 10972.5)])
        # Retornos 0,10, -0,05 e 0,05 -> média 0,0333.
        self.assertAlmostEqual(expectancy(trades), 0.0333, places=4)
        self.assertIsNone(expectancy([]))

    def test_expectancy_value(self):
        trades = _trades([(10000, 11000), (11000, 10450)])
        # PnL +1000 e -550 -> média +225.
        self.assertAlmostEqual(expectancy_value(trades), 225.0)
        self.assertIsNone(expectancy_value([]))


class TestDrawdownAndCI(unittest.TestCase):
    def test_max_drawdown_known_value(self):
        self.assertAlmostEqual(max_drawdown([100, 110, 99, 105]), 0.1)
        self.assertEqual(max_drawdown([]), 0.0)
        self.assertEqual(max_drawdown([100, 110, 120]), 0.0)

    def test_win_rate_ci_known_value(self):
        # Wilson 95% para 25 acertos em 100: (0,1755, 0,3431).
        low, high = win_rate_ci(25, 100)
        self.assertAlmostEqual(low, 0.1755, places=3)
        self.assertAlmostEqual(high, 0.3431, places=3)

    def test_win_rate_ci_no_wins(self):
        low, high = win_rate_ci(0, 10)
        self.assertAlmostEqual(low, 0.0, places=3)
        self.assertAlmostEqual(high, 0.2775, places=3)

    def test_win_rate_ci_no_trades_is_none(self):
        self.assertIsNone(win_rate_ci(0, 0))


class TestComputeMetrics(unittest.TestCase):
    def test_compute_metrics_from_backtest(self):
        df = pd.DataFrame({
            "timestamp": pd.date_range("2026-11-01", periods=5, freq="1h", tz="UTC"),
            "close": [100.0, 110.0, 120.0, 130.0, 140.0],
            "signal": [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT],
        })
        result = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0,
                                warm_up=0)
        m = compute_metrics(result)
        self.assertEqual(m["n_trades"], 1)
        self.assertAlmostEqual(m["total_return"], 130 / 110 - 1, places=4)
        self.assertAlmostEqual(m["profit_factor"], math.inf)
        self.assertAlmostEqual(
            m["outperformance"], m["total_return"] - m["buy_and_hold_return"])
        self.assertAlmostEqual(m["max_drawdown"], result["max_drawdown"])
        self.assertEqual(m["win_rate"], 1.0)
        low, high = m["win_rate_ci"]
        self.assertLessEqual(low, 1.0)
        self.assertEqual(high, 1.0)

    def test_compute_metrics_no_trades(self):
        df = pd.DataFrame({
            "timestamp": pd.date_range("2026-11-01", periods=3, freq="1h", tz="UTC"),
            "close": [100.0, 101.0, 102.0],
            "signal": [Signal.WAIT, Signal.WAIT, Signal.WAIT],
        })
        m = compute_metrics(run_backtest(df, 10000.0, fee_pct=0.0,
                                           slippage_bps=0, warm_up=0))
        self.assertIsNone(m["win_rate"])
        self.assertIsNone(m["win_rate_ci"])
        self.assertIsNone(m["profit_factor"])
        self.assertIsNone(m["expectancy"])
        self.assertIsNone(m["sharpe_ratio"])


class TestBinomialQuarentena(unittest.TestCase):
    """BIN-1 (P-26): quarentena do binomial."""

    def test_binomial_rotulado_complementar(self):
        """O binomial carrega o rótulo canônico e a limitação do
        nulo 50% na docstring e no resultado de `compute_metrics`."""
        self.assertEqual(
            BINOMIAL_LABEL,
            "métrica complementar — nunca critério de aprovação")
        self.assertIn(BINOMIAL_LABEL, binomial_pvalue.__doc__)
        self.assertIn("50%", binomial_pvalue.__doc__)
        df = pd.DataFrame({
            "timestamp": pd.date_range("2026-11-01", periods=3,
                                       freq="1h", tz="UTC"),
            "close": [100.0, 101.0, 102.0],
            "signal": [Signal.WAIT, Signal.WAIT, Signal.WAIT],
        })
        m = compute_metrics(run_backtest(df, 10000.0, fee_pct=0.0,
                                           slippage_bps=0, warm_up=0))
        self.assertEqual(m["win_rate_pvalue_label"], BINOMIAL_LABEL)

    def test_binomial_nunca_decisorio(self):
        """Nenhum caminho decisório lê o binomial: por inspeção de
        código, `check_criteria`, `check_criteria_forward`,
        `recommend`, `_verdict` e `_cell` não referenciam
        `binomial_pvalue` nem `win_rate_pvalue` (a única menção
        permitida no seletor/motor é a guarda de quarentena)."""
        import ast

        decisory = {
            "learning/selector.py": {
                "check_criteria", "check_criteria_forward", "recommend",
                "evidence_table"},
            "learning/engine.py": {"_verdict", "_cell"},
        }
        for rel, fnames in decisory.items():
            path = PROJECT_ROOT / rel
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if not isinstance(node, ast.FunctionDef):
                    continue
                if node.name not in fnames:
                    continue
                names = set()
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Name):
                        names.add(sub.id)
                    if isinstance(sub, ast.Attribute):
                        names.add(sub.attr)
                    if isinstance(sub, ast.Constant) \
                            and isinstance(sub.value, str):
                        names.add(sub.value)
                self.assertNotIn("binomial_pvalue", names, rel)
                self.assertNotIn("win_rate_pvalue", names, rel)


if __name__ == "__main__":
    unittest.main()
