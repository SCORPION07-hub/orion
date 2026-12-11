"""Testes do backtest (Etapa 4)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.backtest import evaluate_strategy, run_backtest
from strategies.base import Signal

# D-X20 (M-06/I-70): custos e warm-up EXPLÍCITOS em toda chamada —
# zero declarado onde o teste isola comportamento alheio a custos
# (o defeito era o default silencioso, não o zero declarado). Os
# valores esperados abaixo foram calculados com custo zero e
# warm_up=0; nada muda neles.
ZERO = {"fee_pct": 0.0, "slippage_bps": 0, "warm_up": 0}


def _df(closes, signals):
    n = len(closes)
    return pd.DataFrame({
        "timestamp": pd.date_range("2026-11-01", periods=n, freq="1h", tz="UTC"),
        "close": closes,
        "signal": signals,
    })


class TestBacktest(unittest.TestCase):
    def test_buy_low_sell_high_profit(self):
        # BUY no índice 0 -> executa a 110; SELL no índice 2 -> executa a 130.
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(r["n_trades"], 1)
        self.assertAlmostEqual(r["final_capital"], 10000 * 130 / 110, places=2)
        self.assertAlmostEqual(r["win_rate"], 1.0)

    def test_no_trades_keeps_capital(self):
        df = _df([100.0, 101.0, 102.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(r["n_trades"], 0)
        self.assertEqual(r["final_capital"], 10000.0)
        # Sem trades, taxa de acerto é None (0,0% seria enganoso).
        self.assertIsNone(r["win_rate"])

    def test_nan_close_raises(self):
        df = _df([100.0, float("nan"), 110.0],
                 [Signal.BUY, Signal.WAIT, Signal.WAIT])
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_zero_or_negative_close_raises(self):
        for bad in (0.0, -5.0):
            df = _df([100.0, bad, 110.0],
                     [Signal.BUY, Signal.WAIT, Signal.WAIT])
            with self.assertRaises(ValueError):
                run_backtest(df, **ZERO)

    def test_invalid_signal_raises(self):
        df = _df([100.0, 110.0, 120.0], ["BUY", "HOLD", "WAIT"])
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_string_signals_work(self):
        # Sinais como strings simples também são aceitos.
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 ["BUY", "WAIT", "SELL", "WAIT", "WAIT"])
        r = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(r["n_trades"], 1)
        self.assertAlmostEqual(r["final_capital"], 10000 * 130 / 110, places=2)

    def test_unsorted_timestamps_raise(self):
        df = _df([100.0, 110.0, 120.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        df.loc[1, "timestamp"], df.loc[2, "timestamp"] = \
            df.loc[2, "timestamp"], df.loc[1, "timestamp"]
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_duplicated_timestamps_raise(self):
        df = _df([100.0, 110.0, 120.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        df.loc[1, "timestamp"] = df.loc[0, "timestamp"]
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_mixed_symbols_raise(self):
        df = _df([100.0, 110.0, 120.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        df["symbol"] = ["BTC", "BTC", "ETH"]
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_mixed_sources_raise(self):
        df = _df([100.0, 110.0, 120.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        df["source"] = ["coinbase", "yahoo", "yahoo"]
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)

    def test_invalid_capital_raises(self):
        df = _df([100.0, 110.0, 120.0],
                 [Signal.WAIT, Signal.WAIT, Signal.WAIT])
        for bad in (0.0, -100.0):
            with self.assertRaises(ValueError):
                run_backtest(df, bad, **ZERO)

    def test_invalid_split_raises(self):
        closes = [100.0 + i for i in range(20)]
        df = _df(closes, [Signal.WAIT] * 20)
        for bad in (0.0, 1.0, 1.5):
            with self.assertRaises(ValueError):
                evaluate_strategy(df, 10000.0, split=bad, **ZERO)

    def test_split_too_small_raises(self):
        # 12 linhas com split 0,7 deixaria o out-of-sample com 4 linhas.
        closes = [100.0 + i for i in range(12)]
        df = _df(closes, [Signal.WAIT] * 12)
        with self.assertRaises(ValueError):
            evaluate_strategy(df, 10000.0, split=0.7, **ZERO)

    def test_equity_matches_final_capital(self):
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, **ZERO)
        self.assertAlmostEqual(r["equity"][-1], r["final_capital"], places=2)
        self.assertEqual(len(r["equity"]), 5)

    def test_fee_applied_both_sides(self):
        # Entrada a 110 com taxa 1%: taxa 100, 90 ações.
        # Saída a 130: bruto 11700, taxa 117, líquido 11583.
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, fee_pct=0.01, slippage_bps=0, warm_up=0)
        self.assertAlmostEqual(r["final_capital"], 11583.0, places=2)
        self.assertAlmostEqual(r["total_fees"], 217.0, places=2)
        self.assertAlmostEqual(r["total_return_gross"], 130 / 110 - 1, places=4)
        self.assertLess(r["total_return"], r["total_return_gross"])
        self.assertAlmostEqual(r["trades"][0]["return_gross"], 130 / 110 - 1, places=4)

    def test_slippage_worsens_execution(self):
        # Slippage 100 bps (1%): compra a 111,10, venda a 128,70.
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=100, warm_up=0)
        self.assertAlmostEqual(r["trades"][0]["entry_price"], 111.1, places=2)
        self.assertAlmostEqual(r["trades"][0]["exit_price"], 128.7, places=2)
        self.assertAlmostEqual(r["final_capital"], (10000 / 111.1) * 128.7, places=2)
        self.assertAlmostEqual(r["total_fees"], 0.0)
        self.assertAlmostEqual(r["total_return_gross"], 130 / 110 - 1, places=4)

    def test_fee_and_slippage_combined(self):
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, fee_pct=0.01, slippage_bps=100, warm_up=0)
        gross_exit = (9900 / 111.1) * 128.7
        expected = gross_exit - gross_exit * 0.01
        self.assertAlmostEqual(r["final_capital"], expected, places=2)
        self.assertGreater(r["total_fees"], 0.0)
        self.assertLess(r["total_return"], r["total_return_gross"])

    def test_zero_costs_gross_equals_net(self):
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, **ZERO)
        self.assertAlmostEqual(r["total_return"], r["total_return_gross"], places=6)
        self.assertEqual(r["total_fees"], 0.0)

    def test_liquidation_pays_costs(self):
        # Sem SELL: liquida a 120, pagando taxa na entrada e na saída.
        df = _df([100.0, 110.0, 120.0],
                 [Signal.BUY, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 10000.0, fee_pct=0.01, slippage_bps=0, warm_up=0)
        self.assertAlmostEqual(r["final_capital"], 10800 - 108, places=2)
        self.assertAlmostEqual(r["total_fees"], 208.0, places=2)

    def test_net_win_uses_costs(self):
        # Bruto +0,9% (110 -> 111), mas líquido negativo com taxa de 1%.
        df = _df([100.0, 110.0, 111.0, 111.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT])
        r = run_backtest(df, 10000.0, fee_pct=0.01, slippage_bps=0, warm_up=0)
        self.assertGreater(r["trades"][0]["return_gross"], 0.0)
        self.assertLess(r["trades"][0]["return"], 0.0)
        self.assertEqual(r["win_rate"], 0.0)

    def test_invalid_costs_raise(self):
        df = _df([100.0, 110.0, 120.0, 130.0, 140.0],
                 [Signal.BUY, Signal.WAIT, Signal.SELL, Signal.WAIT, Signal.WAIT])
        for kwargs in ({"fee_pct": -0.001}, {"fee_pct": 1.0},
                       {"slippage_bps": -5}, {"slippage_bps": 10000}):
            with self.assertRaises(ValueError):
                run_backtest(df, 10000.0, **{**ZERO, **kwargs})

    def test_evaluate_passes_costs(self):
        closes = [100.0 + i for i in range(20)]
        signals = [Signal.BUY] + [Signal.WAIT] * 18 + [Signal.SELL]
        df = _df(closes, signals)
        ev = evaluate_strategy(df, 10000.0, split=0.7,
                               fee_pct=0.01, slippage_bps=10, warm_up=0)
        for part in ("full", "in_sample", "out_sample"):
            self.assertIn("total_return_gross", ev[part])
            self.assertIn("total_fees", ev[part])
            self.assertLessEqual(ev[part]["total_return"],
                                 ev[part]["total_return_gross"])

    def test_no_lookahead_executes_next_close(self):
        # Sinal BUY na linha 0 não pode executar a 100, só a 110.
        df = _df([100.0, 110.0, 110.0],
                 [Signal.BUY, Signal.WAIT, Signal.WAIT])
        r = run_backtest(df, 1000.0, **ZERO)
        # Compra 1000/110 shares, liquida a 110 -> capital final 1000.
        self.assertAlmostEqual(r["final_capital"], 1000.0, places=2)

    def test_evaluate_split(self):
        closes = [100.0 + i for i in range(20)]
        signals = [Signal.BUY] + [Signal.WAIT] * 18 + [Signal.SELL]
        df = _df(closes, signals)
        ev = evaluate_strategy(df, 10000.0, split=0.7, **ZERO)
        self.assertIn("full", ev)
        self.assertIn("in_sample", ev)
        self.assertIn("out_sample", ev)
        self.assertGreaterEqual(ev["full"]["max_drawdown"], 0.0)
        self.assertLessEqual(ev["full"]["max_drawdown"], 1.0)

    def test_missing_columns_raises(self):
        df = pd.DataFrame({"close": [100.0]})
        with self.assertRaises(ValueError):
            run_backtest(df, **ZERO)


# ---------------------------------------------------------------------------
# Wave 2a — Q1/I-20 (P-39): o backtest põe em quarentena as linhas sem
# volume válido (zero ou NaN): nenhum sinal executa sobre elas, a equity
# não é marcada a preço sem descoberta, e o resultado registra a
# quarentena. T1/I-21: o resultado carrega o eco do manifesto dos dados.
# Testes escritos ANTES da correção (red-green).
# ---------------------------------------------------------------------------

def _df_vol(closes, signals, volumes):
    n = len(closes)
    return pd.DataFrame({
        "timestamp": pd.date_range("2026-11-01", periods=n, freq="1h",
                                   tz="UTC"),
        "close": closes,
        "signal": signals,
        "volume": volumes,
    })


class TestBacktestZeroVolumeQuarantine(unittest.TestCase):
    def test_buy_execution_on_zero_volume_row_does_not_open(self):
        # BUY na linha 0 executaria no close da linha 1 — volume 0 lá:
        # nenhum trade abre; capital intacto; quarentena registrada.
        df = _df_vol([100, 101, 102, 103, 104, 105],
                     ["BUY", "WAIT", "WAIT", "SELL", "WAIT", "WAIT"],
                     [10.0, 0.0, 10.0, 10.0, 10.0, 10.0])
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["n_trades"], 0)
        self.assertEqual(res["final_capital"], 10000.0)
        self.assertEqual(res["quarantine"]["n_zero_volume"], 1)
        self.assertEqual(res["quarantine"]["rows"],
                         ["2026-11-01T01:00:00+00:00"])

    def test_signal_on_zero_volume_row_is_ignored(self):
        # BUY gerado na linha 0 (volume 0): ignorado mesmo com a linha
        # de execução válida. B&H parte do primeiro close válido.
        df = _df_vol([100, 101, 102, 103, 104, 105],
                     ["BUY", "WAIT", "WAIT", "SELL", "WAIT", "WAIT"],
                     [0.0, 10.0, 10.0, 10.0, 10.0, 10.0])
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["n_trades"], 0)
        self.assertAlmostEqual(res["buy_and_hold_return"], 105 / 101 - 1)

    def test_sell_execution_on_zero_volume_row_does_not_close(self):
        # Posição aberta na linha 1; SELL executaria na linha 3 (vol 0):
        # não fecha; liquidação no último close válido (linha 5, 105).
        df = _df_vol([100, 101, 102, 103, 104, 105],
                     ["BUY", "WAIT", "SELL", "WAIT", "WAIT", "WAIT"],
                     [10.0, 10.0, 10.0, 0.0, 10.0, 10.0])
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["n_trades"], 1)
        self.assertEqual(res["trades"][0]["exit_price"], 105.0)
        self.assertEqual(res["trades"][0]["exit_idx"], 5)
        self.assertEqual(res["quarantine"]["n_zero_volume"], 1)

    def test_equity_not_marked_on_zero_volume_row(self):
        # Posição aberta; linha 2 tem volume 0: a equity carrega o valor
        # anterior, não é marcada ao close sem descoberta (102).
        df = _df_vol([100, 101, 102, 103, 104, 105],
                     ["BUY", "WAIT", "WAIT", "WAIT", "SELL", "WAIT"],
                     [10.0, 10.0, 0.0, 10.0, 10.0, 10.0])
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["equity"][2], res["equity"][1])
        self.assertEqual(res["trades"][0]["exit_price"], 105.0)

    def test_negative_volume_raises(self):
        df = _df_vol([100, 101, 102],
                     ["BUY", "WAIT", "WAIT"],
                     [10.0, -5.0, 10.0])
        with self.assertRaisesRegex(ValueError, "volume"):
            run_backtest(df, 10000.0, **ZERO)

    def test_no_volume_column_unchanged(self):
        df = _df([100, 110, 120], ["BUY", "WAIT", "SELL"])
        res = run_backtest(df, 10000.0, **ZERO)
        self.assertEqual(res["quarantine"]["n_zero_volume"], 0)
        self.assertEqual(res["quarantine"]["n_missing_volume"], 0)
        self.assertEqual(res["n_trades"], 1)


class TestBacktestManifestEcho(unittest.TestCase):
    def test_run_backtest_echoes_data_manifest(self):
        from data.history import manifest_fingerprint
        manifest = {"symbol": "BTC", "source": "coinbase",
                    "timeframe": "1h", "proventos": "n/a", "rows": 17519,
                    "collected_at": "2026-12-06T18:08:04+00:00"}
        df = _df([100, 110, 120], ["BUY", "WAIT", "SELL"])
        res = run_backtest(df, 10000.0, data_manifest=manifest, **ZERO)
        echo = res["data_manifest"]
        self.assertEqual(echo["symbol"], "BTC")
        self.assertEqual(echo["source"], "coinbase")
        self.assertEqual(echo["timeframe"], "1h")
        self.assertEqual(echo["proventos"], "n/a")
        self.assertEqual(echo["rows"], 17519)
        self.assertEqual(echo["manifest_sha256"],
                         manifest_fingerprint(manifest))

    def test_evaluate_strategy_passes_manifest_through(self):
        manifest = {"symbol": "BTC", "source": "coinbase",
                    "timeframe": "1h", "proventos": "n/a", "rows": 20}
        df = _df(list(range(100, 120)),
                 ["BUY"] + ["WAIT"] * 18 + ["SELL"])
        ev = evaluate_strategy(df, 10000.0, data_manifest=manifest, **ZERO)
        self.assertEqual(ev["full"]["data_manifest"]["symbol"], "BTC")
        self.assertEqual(ev["in_sample"]["data_manifest"]["symbol"], "BTC")
        self.assertEqual(ev["out_sample"]["data_manifest"]["symbol"], "BTC")


if __name__ == "__main__":
    unittest.main()
