"""Testes de integridade G0 — EXP-0.

Cada teste cobre um item da especificação G0 do Atlas (06/12/2026).
Todos devem passar antes de qualquer resultado ser interpretado;
qualquer falha bloqueia a EXP-1 até correção e reexecução.

Dois itens são GAPS CONHECIDOS documentados, não regressões:
- G0.8 (warm-up não pontuado): o motor ainda não exclui candles de
  aquecimento da avaliação. A correção está prevista para depois da
  EXP-0 (plano §7, passo 4). O teste falha de propósito e registra o
  gap.
- G0.7 (marcação a mercado): a equity registra o valor de mercado,
  mas o capital final assume liquidação com custos. A convenção está
  documentada no teste; a diferença é medida, não escondida.
"""
import math
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data.history import detect_incomplete_candles, validate_history
from indicators.compute import compute_all
from indicators.validation import validate as validate_indicators
from risk import check_stop_take_ohlc
from strategies import run_backtest, trend_rsi_signals, walk_forward

FEE = 0.001
SLIP_BPS = 5


def _ohlc(n, start="2025-01-01", freq="h", close0=100.0, zero_volume_at=None):
    """Série sintética determinística: tendência + oscilação."""
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [close0 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    opens = [closes[0] * 0.999] + closes[:-1]
    df = pd.DataFrame({
        "timestamp": ts,
        "symbol": "BTC",
        # I-31: high/low cobrem open E close (open = close anterior;
        # high = close*1,005 era inconsistente quando a série caía).
        "open": opens,
        "high": [max(o, c) * 1.005 for o, c in zip(opens, closes)],
        "low": [min(o, c) * 0.995 for o, c in zip(opens, closes)],
        "close": closes,
        "volume": [0 if i == zero_volume_at else 1000 for i in range(n)],
        "source": "coinbase",
    })
    return df


def _with_signals(df, fn=trend_rsi_signals):
    out = compute_all(df)
    out["signal"] = fn(out)
    return out


class TestG0NoLookahead(unittest.TestCase):
    def test_truncation_does_not_change_signals(self):
        """G0: truncar a série não altera sinais já calculados."""
        full = _with_signals(_ohlc(200))
        trunc = _with_signals(_ohlc(200).iloc[:120])
        self.assertEqual(
            list(full["signal"].iloc[:120]), list(trunc["signal"]))

    def test_last_row_change_does_not_change_earlier_signals(self):
        """G0: mudar o último close não altera sinais anteriores."""
        base = _with_signals(_ohlc(200))
        changed = _ohlc(200)
        changed.loc[199, "close"] = changed.loc[199, "close"] * 1.5
        changed.loc[199, "high"] = changed.loc[199, "close"] * 1.005
        changed = _with_signals(changed)
        self.assertEqual(
            list(base["signal"].iloc[:199]), list(changed["signal"].iloc[:199]))


class TestG0Reproducibility(unittest.TestCase):
    def test_backtest_twice_identical(self):
        """G0: mesma entrada e configuração -> resultados idênticos."""
        df = _with_signals(_ohlc(200))
        a = run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=0)
        b = run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=0)
        self.assertEqual(a, b)

    def test_walkforward_twice_identical(self):
        """G0: walk-forward reproduzível (sem aleatoriedade)."""
        df = _with_signals(_ohlc(200))
        a = walk_forward(df, train_size=80, test_size=40,
                         fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        b = walk_forward(df, train_size=80, test_size=40,
                         fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        self.assertEqual(a, b)


class TestG0Reconciliation(unittest.TestCase):
    def test_trade_book_matches_equity(self):
        """G0: livro de operações e curva de capital coincidem (1e-9)."""
        df = _with_signals(_ohlc(500))
        res = run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=0)
        capital = 10000.0
        for t in res["trades"]:
            capital *= (1 + t["return"])
        rel = abs(capital - res["final_capital"]) / res["final_capital"]
        self.assertLessEqual(rel, 1e-9)
        self.assertEqual(res["equity"][0], 10000.0)
        self.assertTrue(all(e >= 0 for e in res["equity"]))


class TestG0CostsManual(unittest.TestCase):
    def test_roundtrip_by_hand(self):
        """G0 custos: conferência manual de uma operação (entrada+saída).

        Capital 10000, fee 0,1%, slippage 5 bps.
        BUY no close 110 (exec 110,055; taxa 10; ações 9990/110,055).
        SELL no close 120 (exec 119,94; taxa sobre o bruto).
        Valores calculados aqui com aritmética independente, não com
        o código do backtest.
        """
        closes = [100.0, 110.0, 120.0, 130.0]
        df = pd.DataFrame({
            "timestamp": pd.date_range("2025-01-01", periods=4, freq="h",
                                       tz="UTC"),
            "close": closes, "signal": ["BUY", "SELL", "WAIT", "WAIT"],
            "symbol": "BTC", "source": "coinbase",
        })
        res = run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=0)
        entry_exec = 110.0 * 1.0005
        entry_fee = 10000.0 * 0.001
        shares = (10000.0 - entry_fee) / entry_exec
        exit_exec = 120.0 * 0.9995
        gross = shares * exit_exec
        exit_fee = gross * 0.001
        cash = gross - exit_fee
        self.assertEqual(res["n_trades"], 1)
        self.assertAlmostEqual(res["trades"][0]["entry_price"], entry_exec)
        self.assertAlmostEqual(res["trades"][0]["exit_price"], exit_exec)
        self.assertAlmostEqual(res["final_capital"], cash, places=6)
        self.assertAlmostEqual(res["total_fees"], entry_fee + exit_fee,
                               places=6)
        self.assertAlmostEqual(res["trades"][0]["return"], cash / 10000 - 1,
                               places=9)
        self.assertAlmostEqual(res["trades"][0]["return_gross"],
                               120.0 / 110.0 - 1, places=9)

    def test_final_liquidation_by_hand(self):
        """G0 custos: liquidação final também paga taxa e slippage."""
        closes = [100.0, 110.0, 120.0, 130.0]
        df = pd.DataFrame({
            "timestamp": pd.date_range("2025-01-01", periods=4, freq="h",
                                       tz="UTC"),
            "close": closes, "signal": ["BUY", "WAIT", "WAIT", "WAIT"],
            "symbol": "BTC", "source": "coinbase",
        })
        res = run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=0)
        entry_exec = 110.0 * 1.0005
        shares = (10000.0 - 10.0) / entry_exec
        exit_exec = 130.0 * 0.9995
        gross = shares * exit_exec
        cash = gross - gross * 0.001
        self.assertEqual(res["n_trades"], 1)
        self.assertAlmostEqual(res["trades"][0]["exit_price"], exit_exec)
        self.assertAlmostEqual(res["final_capital"], cash, places=6)
        self.assertAlmostEqual(res["trades"][0]["return_gross"],
                               130.0 / 110.0 - 1, places=9)

    def test_zero_costs_net_equals_gross(self):
        """G0 custos: sem custos, líquido é igual ao bruto."""
        df = _with_signals(_ohlc(200))
        res = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0.0,
                         warm_up=0)
        self.assertAlmostEqual(res["total_return"], res["total_return_gross"])
        self.assertEqual(res["total_fees"], 0.0)


class TestG0Stops(unittest.TestCase):
    def test_intraday_stop(self):
        """G0 stops: mínima do candle abaixo do stop dispara a saída."""
        kind, price = check_stop_take_ohlc(100.0, 97.0, 103.0, 0.02, 0.04)
        self.assertEqual((kind, price), ("STOP", 98.0))

    def test_gap_below_stop(self):
        """G0 stops: gap abaixo do stop executa no preço de abertura.

        Correção da EXP-0: a abertura é o primeiro preço disponível
        no candle. Executar no preço do stop seria otimista — aquele
        preço nunca existiu no candle.
        """
        kind, price = check_stop_take_ohlc(100.0, 90.0, 96.0, 0.02, 0.04,
                                           open_price=95.0)
        self.assertEqual((kind, price), ("STOP", 95.0))

    def test_gap_above_take_executes_at_open(self):
        """G0 stops: gap acima do take também executa na abertura."""
        kind, price = check_stop_take_ohlc(100.0, 103.0, 108.0, 0.02, 0.04,
                                           open_price=106.0)
        self.assertEqual((kind, price), ("TAKE", 106.0))

    def test_intraday_stop_still_at_stop_price(self):
        """G0 stops: sem gap, a saída intradiária é no preço do stop."""
        kind, price = check_stop_take_ohlc(100.0, 97.0, 103.0, 0.02, 0.04,
                                           open_price=100.0)
        self.assertEqual((kind, price), ("STOP", 98.0))

    def test_stop_on_first_candle_after_entry(self):
        """G0 stops: a checagem vale desde o primeiro candle após a entrada.

        A mínima do candle de entrada não é checada: a posição só
        existe a partir do close de entrada, e a mínima daquele
        candle ocorreu antes da entrada.
        """
        kind, _ = check_stop_take_ohlc(100.0, 97.5, 101.0, 0.02, 0.04)
        self.assertEqual(kind, "STOP")

    def test_same_candle_conflict_stop_prevails(self):
        """G0: conflito no mesmo candle — prevalece o stop."""
        kind, price = check_stop_take_ohlc(100.0, 97.0, 105.0, 0.02, 0.04)
        self.assertEqual((kind, price), ("STOP", 98.0))


class TestG0Position(unittest.TestCase):
    def _df(self, closes, signals):
        return pd.DataFrame({
            "timestamp": pd.date_range("2025-01-01", periods=len(closes),
                                       freq="h", tz="UTC"),
            "close": closes, "signal": signals,
            "symbol": "BTC", "source": "coinbase",
        })

    def test_no_overlap(self):
        """G0 posição: BUY com posição aberta é ignorado (sem sobreposição)."""
        res = run_backtest(
            self._df([100.0, 110.0, 120.0, 130.0, 140.0],
                     ["BUY", "BUY", "SELL", "WAIT", "WAIT"]),
            10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        self.assertEqual(res["n_trades"], 1)

    def test_no_entry_on_signal_candle(self):
        """G0 posição: sinal no último candle não executa (sem próximo close)."""
        res = run_backtest(
            self._df([100.0, 110.0, 120.0], ["WAIT", "WAIT", "BUY"]),
            10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        self.assertEqual(res["n_trades"], 0)

    def test_open_position_marked_to_market(self):
        """G0 posição: posição aberta no fim é marcada a mercado.

        Correção da EXP-0: o resultado apresenta separadamente o
        capital a mercado (`final_capital_mark_to_market` = último
        ponto da equity) e o capital após liquidação (`final_capital`),
        com o custo de saída (`liquidation_cost`).
        """
        res = run_backtest(
            self._df([100.0, 110.0, 120.0, 130.0],
                     ["BUY", "WAIT", "WAIT", "WAIT"]),
            10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        shares = (10000.0 - 10.0) / (110.0 * 1.0005)
        self.assertAlmostEqual(res["equity"][-1], shares * 130.0, places=6)
        self.assertAlmostEqual(res["final_capital_mark_to_market"],
                               shares * 130.0, places=6)
        self.assertLess(res["final_capital"],
                        res["final_capital_mark_to_market"])
        self.assertAlmostEqual(
            res["liquidation_cost"],
            res["final_capital_mark_to_market"] - res["final_capital"],
            places=6)
        self.assertGreater(res["liquidation_cost"], 0.0)
        self.assertLess(res["liquidation_cost"], 50.0)

    def test_flat_at_end_mtm_equals_final(self):
        """G0 posição: sem posição aberta, MTM = capital final."""
        res = run_backtest(
            self._df([100.0, 110.0, 120.0, 130.0],
                     ["BUY", "SELL", "WAIT", "WAIT"]),
            10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS, warm_up=0)
        self.assertEqual(res["n_trades"], 1)
        self.assertAlmostEqual(res["final_capital_mark_to_market"],
                               res["final_capital"], places=9)
        self.assertEqual(res["liquidation_cost"], 0.0)


class TestG0Warmup(unittest.TestCase):
    def test_warmup_indicators_defined(self):
        """G0 warm-up: com 35 linhas de aquecimento, indicadores definidos."""
        full = compute_all(_ohlc(200))
        self.assertFalse(full["ema9"].iloc[35:].isna().any())
        self.assertFalse(full["rsi14"].iloc[35:].isna().any())
        self.assertFalse(full["macd"].iloc[35:].isna().any())

    def test_warmup_convergence_measured(self):
        """G0 warm-up: mede a convergência com e sem aquecimento.

        Referência: indicadores calculados com 400 linhas de histórico
        antes da linha avaliada. Erro medido como fração da amplitude
        do indicador nas linhas avaliadas. Com 35 linhas, o erro
        máximo é 13,5% (MACD), 3,0% (RSI), < 0,3% (EMAs); com 200
        linhas, cai abaixo de 1e-6 em todos. Conclusão: warm-up =
        maior período garante indicadores definidos, não idênticos.
        O plano será corrigido com essa tolerância (1e-6 exige
        ~200 linhas).
        """
        ref = compute_all(_ohlc(600))
        no_warm = compute_all(_ohlc(600).iloc[400:])
        warm35 = compute_all(_ohlc(600).iloc[365:])
        warm200 = compute_all(_ohlc(600).iloc[200:])
        for col in ("ema9", "ema21", "rsi14", "macd"):
            ref_vals = ref[col].iloc[400:].to_numpy()
            scale = max(1.0, max(abs(a) for a in ref_vals
                                 if math.isfinite(a)))

            def max_rel_err(vals):
                errs = [abs(a - b) / scale
                        for a, b in zip(ref_vals, vals)
                        if math.isfinite(a) and math.isfinite(b)]
                return max(errs) if errs else float("nan")

            e0 = max_rel_err(no_warm[col].to_numpy())
            e35 = max_rel_err(warm35[col].iloc[35:].to_numpy())
            e200 = max_rel_err(warm200[col].iloc[200:].to_numpy())
            # Sem aquecimento, o RSI nem existe nas 14 primeiras linhas
            # (min_periods=14); as EMAs e o MACD existem, mas nascem do
            # início truncado (daí o erro).
            if col == "rsi14":
                self.assertTrue(no_warm[col].iloc[:35].isna().any())
            self.assertLess(e35, 0.15)
            self.assertLess(e200, 1e-6)
            self.assertLess(e200, e35)
            self.assertLess(e35, e0)

    def test_warmup_excluded_from_evaluation(self):
        """G0 warm-up: candles de aquecimento não são pontuados.

        Correção da EXP-0: `run_backtest` aceita `warm_up` — os
        sinais das linhas de aquecimento não executam, a equity
        começa na primeira linha avaliada e o B&H vai do close de
        `warm_up` ao último.
        """
        closes = [100.0 + i for i in range(50)]
        signals = ["BUY"] + ["WAIT"] * 49
        df = pd.DataFrame({
            "timestamp": pd.date_range("2025-01-01", periods=50, freq="h",
                                       tz="UTC"),
            "close": closes, "signal": signals,
            "symbol": "BTC", "source": "coinbase",
        })
        res = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0,
                         warm_up=35)
        self.assertEqual(res["n_trades"], 0)
        self.assertEqual(len(res["equity"]), 15)
        self.assertEqual(res["equity"][0], 10000.0)
        self.assertAlmostEqual(res["buy_and_hold_return"],
                               closes[-1] / closes[35] - 1)
        self.assertEqual(res["warm_up"], 35)

    def test_warmup_invalid_raises(self):
        """G0 warm-up: warm-up negativo ou maior que os dados é erro."""
        df = _with_signals(_ohlc(100))
        with self.assertRaises(ValueError):
            run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=-1)
        with self.assertRaises(ValueError):
            run_backtest(df, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                         warm_up=100)


class TestG0Data(unittest.TestCase):
    def test_duplicates_rejected(self):
        """G0 dados: timestamps duplicados são rejeitados."""
        df = _ohlc(40)
        df.loc[20, "timestamp"] = df.loc[19, "timestamp"]
        result = validate_indicators(df)
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicad" in e for e in result["errors"]))

    def test_gap_detected(self):
        """G0 dados: falha de candle é detectada como gap."""
        df = _ohlc(100).drop(index=[50]).reset_index(drop=True)
        quality = validate_history(df, 3600, market="crypto")
        self.assertGreaterEqual(quality["n_gaps"], 1)

    def test_incomplete_candle_discarded(self):
        """G0 dados: candle em formação é descartado."""
        df = _ohlc(100)
        now = pd.Timestamp("2025-01-05 00:30:00", tz="UTC")
        complete, dropped = detect_incomplete_candles(df, 3600, now=now)
        self.assertEqual(dropped, 1)
        self.assertEqual(len(complete), 99)

    def test_zero_volume_flagged(self):
        """G0 dados: volume zero é sinalizado, não tratado como válido."""
        out = compute_all(_ohlc(40, zero_volume_at=10))
        self.assertTrue(any("volume_zero" in w
                            for w in out.attrs["warnings"]))
        self.assertTrue(out["volume_zero"].iloc[10])


if __name__ == "__main__":
    unittest.main()
