"""Testes da metodologia da EXP-1 — passo 4 do plano (§2).

- B&H diluído e tempo investido (§2.3).
- Valor-p binomial, Bonferroni, Holm e IC corrigido (§2.4).
- Warm-up dinâmico por estratégia (§2.1a).
- Holdout limpo com aquecimento (§2.1).
- Walk-forward do modo lab, com recálculo por janela (§2.1).
- Loader de histórico para o período de 4 anos (§2.2).
"""
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# D-X20 (M-06/I-70): custos e warm-up EXPLÍCITOS em toda chamada —
# zero declarado onde o teste isola comportamento alheio a custos
# (o defeito era o default silencioso, não o zero declarado). Os
# valores esperados abaixo foram calculados com custo zero; nada
# muda neles. Custos realistas (cripto 0,1%/lado + 5 bps) são os do
# modo lab (LabConfig) e não os destes testes de identidade.
ZERO = {"fee_pct": 0.0, "slippage_bps": 0, "warm_up": 0}
import data.history as history
from indicators.compute import compute_all
from indicators.warmup import (
    required_warm_up,
    required_warm_up_for,
)
from strategies import (
    binomial_pvalue,
    bonferroni_adjust,
    bonferroni_confidence,
    diluted_buy_and_hold,
    holdout_split,
    holm_adjust,
    prepare_segment,
    run_backtest,
    split_development,
    time_in_market,
    trend_rsi_signals,
    walk_forward,
    walk_forward_lab,
)


def _ohlc(n, start="2025-01-01", freq="h"):
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [100 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    opens = [closes[0] * 0.999] + closes[:-1]
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC",
        # I-31: high/low cobrem open E close (open = close anterior;
        # high = close*1,005 era inconsistente quando a série caía).
        "open": opens,
        "high": [max(o, c) * 1.005 for o, c in zip(opens, closes)],
        "low": [min(o, c) * 0.995 for o, c in zip(opens, closes)],
        "close": closes, "volume": [1000] * n, "source": "coinbase",
    })


def _with_signals(df):
    out = compute_all(df)
    out["signal"] = trend_rsi_signals(out)
    return out


class TestDilutedBuyAndHold(unittest.TestCase):
    def test_no_trades_is_zero(self):
        self.assertEqual(diluted_buy_and_hold([]), 0.0)

    def test_single_trade_is_gross_return(self):
        trades = [{"return_gross": 0.10}]
        self.assertAlmostEqual(diluted_buy_and_hold(trades), 0.10)

    def test_multiple_trades_compound(self):
        trades = [{"return_gross": 0.10}, {"return_gross": -0.05}]
        self.assertAlmostEqual(diluted_buy_and_hold(trades),
                               1.10 * 0.95 - 1)

    def test_always_invested_equals_integral(self):
        # Um trade do início ao fim: R_dil = R_int. Sinal BUY na
        # linha 1 executa no close da linha 2; SELL na penúltima
        # executa no último close.
        df = compute_all(_ohlc(300))
        df["signal"] = "WAIT"
        df.loc[df.index[1], "signal"] = "BUY"
        df.loc[df.index[-2], "signal"] = "SELL"
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["n_trades"], 1)
        r_int = df["close"].iloc[-1] / df["close"].iloc[2] - 1
        self.assertAlmostEqual(diluted_buy_and_hold(res["trades"]),
                               r_int, places=9)

    def test_diluted_matches_invested_rows(self):
        # R_dil = produto dos retornos do ativo nas linhas investidas.
        df = _with_signals(_ohlc(400))
        res = run_backtest(df, 10000.0, **ZERO)
        closes = df["close"].tolist()
        factor = 1.0
        for t in res["trades"]:
            for r in range(t["entry_idx"], t["exit_idx"]):
                factor *= closes[r + 1] / closes[r]
        self.assertAlmostEqual(diluted_buy_and_hold(res["trades"]),
                               factor - 1, places=9)

    def test_never_invested_is_zero(self):
        df = _with_signals(_ohlc(300))
        df["signal"] = "WAIT"
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["n_trades"], 0)
        self.assertEqual(diluted_buy_and_hold(res["trades"]), 0.0)


class TestTimeInMarket(unittest.TestCase):
    def test_no_trades_is_zero(self):
        self.assertEqual(time_in_market([], 100), 0.0)

    def test_half_invested(self):
        trades = [{"entry_idx": 0, "exit_idx": 50}]
        self.assertAlmostEqual(time_in_market(trades, 100), 0.5)

    def test_no_indices_is_none(self):
        trades = [{"return_gross": 0.10}]
        self.assertIsNone(time_in_market(trades, 100))

    def test_no_evaluated_rows_is_none(self):
        trades = [{"entry_idx": 0, "exit_idx": 50}]
        self.assertIsNone(time_in_market(trades, 0))


class TestMultipleComparisons(unittest.TestCase):
    def test_binomial_pvalue(self):
        self.assertAlmostEqual(binomial_pvalue(10, 10), 0.5 ** 10)
        self.assertAlmostEqual(binomial_pvalue(0, 10), 1.0)
        self.assertAlmostEqual(binomial_pvalue(5, 10), 638 / 1024)
        self.assertIsNone(binomial_pvalue(0, 0))

    def test_bonferroni_adjust(self):
        self.assertAlmostEqual(bonferroni_adjust(0.01, 14), 0.14)
        self.assertEqual(bonferroni_adjust(0.10, 14), 1.0)
        self.assertIsNone(bonferroni_adjust(None, 14))

    def test_holm_adjust(self):
        self.assertEqual(holm_adjust([0.01, 0.04, 0.03]),
                         [0.03, 0.06, 0.06])
        self.assertEqual(holm_adjust([]), [])

    def test_bonferroni_confidence(self):
        self.assertAlmostEqual(bonferroni_confidence(1), 0.95)
        self.assertAlmostEqual(bonferroni_confidence(14), 1 - 0.05 / 14)


class TestDynamicWarmUp(unittest.TestCase):
    def test_floor_is_35(self):
        self.assertEqual(required_warm_up(), 35)
        self.assertEqual(required_warm_up(21), 35)
        self.assertEqual(required_warm_up(26), 35)

    def test_sma200_gives_200(self):
        self.assertEqual(required_warm_up(200), 200)
        self.assertEqual(required_warm_up(21, 200), 200)

    def test_by_strategy(self):
        self.assertEqual(required_warm_up_for("TrendRSI"), 35)
        self.assertEqual(required_warm_up_for("MACD"), 35)
        with self.assertRaises(ValueError):
            required_warm_up_for("Inexistente")


class TestHoldout(unittest.TestCase):
    def test_split_sizes(self):
        df = _ohlc(500)
        dev, holdout, cut = holdout_split(df, warm_up=200, holdout_frac=0.4)
        self.assertEqual(cut, 300)
        self.assertEqual(len(dev), 300)
        # Holdout: 200 de aquecimento + 200 avaliadas.
        self.assertEqual(len(holdout), 400)

    def test_prepare_segment(self):
        df = _ohlc(500)
        seg = prepare_segment(df, start=300, end=500, warm_up=200)
        self.assertEqual(len(seg), 400)
        self.assertEqual(seg["timestamp"].iloc[0],
                         df["timestamp"].iloc[100])
        with self.assertRaises(ValueError):
            prepare_segment(df, start=100, end=500, warm_up=200)

    def test_dev_change_outside_warmup_does_not_affect_holdout(self):
        # Verificação do plano §2.1: mudar um dado do treino fora da
        # janela de aquecimento não muda nenhum resultado do teste.
        df = _ohlc(500)
        dev, holdout, cut = holdout_split(df, warm_up=200,
                                          holdout_frac=0.4)
        sig = _with_signals(holdout)
        res_a = run_backtest(sig, 10000.0, fee_pct=0.0, slippage_bps=0,
                               warm_up=200)

        df2 = df.copy()
        df2.loc[df2.index[50], "close"] = df2["close"].iloc[50] * 1.5
        _, holdout2, _ = holdout_split(df2, warm_up=200,
                                       holdout_frac=0.4)
        pd.testing.assert_frame_equal(holdout, holdout2)
        sig2 = _with_signals(holdout2)
        res_b = run_backtest(sig2, 10000.0, fee_pct=0.0, slippage_bps=0,
                               warm_up=200)
        self.assertEqual(res_a["total_return"], res_b["total_return"])
        self.assertEqual(res_a["n_trades"], res_b["n_trades"])

    def test_warmup_rows_not_evaluated(self):
        df = _ohlc(500)
        _, holdout, _ = holdout_split(df, warm_up=200, holdout_frac=0.4)
        sig = _with_signals(holdout)
        res = run_backtest(sig, 10000.0, fee_pct=0.0, slippage_bps=0,
                               warm_up=200)
        self.assertEqual(len(res["equity"]), 200)


class TestSplitDevelopment(unittest.TestCase):
    def test_calendar_split(self):
        # 4 anos diários: 12 meses de reservatório + 24 dev + 12 holdout.
        df = _ohlc(1466, start="2022-12-01", freq="D")
        start_idx, end_idx = split_development(df, warm_up=250,
                                               dev_months=24,
                                               holdout_months=12)
        self.assertGreaterEqual(start_idx, 250)
        self.assertEqual(
            df["timestamp"].iloc[start_idx].strftime("%Y-%m-%d"),
            "2023-12-05")
        self.assertEqual(
            df["timestamp"].iloc[end_idx].strftime("%Y-%m-%d"),
            "2025-12-05")
        # Holdout = últimos 12 meses (366 linhas, 2025-12-05 a 2026-12-05).
        self.assertEqual(len(df) - end_idx, 366)

    def test_short_series_raises(self):
        df = _ohlc(300, start="2022-12-01", freq="D")
        with self.assertRaises(ValueError):
            split_development(df, warm_up=250, dev_months=24,
                              holdout_months=12)


class TestWalkForwardLab(unittest.TestCase):
    def test_runs_and_evaluates_only_test(self):
        df = _ohlc(600)
        res = walk_forward_lab(df, trend_rsi_signals, train_size=100,
                               test_size=50, warm_up=200,
                               fee_pct=0.0, slippage_bps=0)
        self.assertGreater(res["summary"]["n_windows"], 0)
        self.assertEqual(res["warm_up"], 200)
        for w in res["windows"]:
            self.assertIsNone(w["train"])
            self.assertIn("test", w)

    def test_lab_minimum_enforced_by_default(self):
        df = _ohlc(600)
        with self.assertRaises(ValueError):
            walk_forward_lab(df, trend_rsi_signals, train_size=100,
                             test_size=50, warm_up=100,
                             fee_pct=0.0, slippage_bps=0)

    def test_lab_matches_legacy_on_synthetic(self):
        # Sinais idênticos (prova de sinais) => mesmo resumo.
        df = _ohlc(600)
        lab = walk_forward_lab(df, trend_rsi_signals, train_size=100,
                               test_size=50, warm_up=200,
                               fee_pct=0.0, slippage_bps=0)
        legacy = walk_forward(_with_signals(df), train_size=100,
                              test_size=50, warm_up=200,
                              fee_pct=0.0, slippage_bps=0)
        self.assertEqual(lab["summary"]["test_total_trades"],
                         legacy["summary"]["test_total_trades"])
        self.assertAlmostEqual(lab["summary"]["test_mean_return"],
                               legacy["summary"]["test_mean_return"],
                               places=9)


class TestHistory4YLoader(unittest.TestCase):
    def test_save_load_roundtrip_4y(self):
        df = _ohlc(10)
        quality = {"period_start": "2025-01-01", "period_end": "2025-01-02",
                   "gaps": 0}
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(df, "coinbase", "TEST", "1d",
                                     quality, "n/a", period="4y")
                loaded, manifest = history.load_history(
                    "coinbase", "TEST", "1d", period="4y")
                self.assertEqual(len(loaded), 10)
                self.assertEqual(manifest["rows"], 10)
                self.assertEqual(manifest["symbol"], "TEST")

    def test_4y_missing_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                with self.assertRaises(FileNotFoundError):
                    history.load_history("coinbase", "BTC", "1h",
                                         period="4y")

    def test_invalid_period_raises(self):
        with self.assertRaises(ValueError):
            history.load_history("coinbase", "BTC", "1h", period="3y")


if __name__ == "__main__":
    unittest.main()
