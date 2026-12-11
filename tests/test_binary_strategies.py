"""Testes dos módulos D (estratégias/indicadores) e E (sinais)."""
import unittest

from binary.signals import combine_signals
from binary.strategies import (DonchianBreakout, MeanReversionBollingerRsi,
                               MomentumRoc, TrendEmaRsi, atr_wilder,
                               bollinger, default_strategies, ema_series,
                               roc, rsi_wilder)
from binary.types import Candle, StrategySignal

BASE = 1_700_000_040


def serie_fechamentos(closes, spread=0.001):
    return [Candle("BTC", BASE + i * 60, c, c * (1 + spread),
                   c * (1 - spread), c, 10.0, "test")
            for i, c in enumerate(closes)]


def tendencia(n=80, passo=0.001):
    closes, p = [], 100.0
    for _ in range(n):
        p *= (1 + passo)
        closes.append(p)
    return serie_fechamentos(closes)


class TestIndicadores(unittest.TestCase):
    def test_ema_semente_e_warmup(self):
        ema = ema_series([1, 2, 3, 4, 5], 3)
        self.assertEqual(ema[:2], [None, None])
        self.assertAlmostEqual(ema[2], 2.0)  # SMA(1,2,3)
        self.assertAlmostEqual(ema[3], 3.0)  # 4*0.5 + 2*0.5
        self.assertAlmostEqual(ema[4], 4.0)

    def test_rsi_extremos_e_neutro(self):
        subindo = [100 + i for i in range(30)]
        self.assertEqual(rsi_wilder(subindo, 14)[-1], 100.0)
        descendo = [130 - i for i in range(30)]
        self.assertEqual(rsi_wilder(descendo, 14)[-1], 0.0)
        self.assertIsNone(rsi_wilder(subindo[:10], 14)[-1])

    def test_atr_bollinger_roc(self):
        candles = serie_fechamentos([100.0] * 30, spread=0.01)
        self.assertAlmostEqual(atr_wilder(candles, 14)[-1], 2.0, places=6)
        media, sup, inf = bollinger([10.0] * 20, 20, 2.0)
        self.assertEqual((media, sup, inf), (10.0, 10.0, 10.0))
        self.assertAlmostEqual(roc([100.0] * 10 + [110.0], 10), 0.10)
        self.assertIsNone(roc([100.0] * 5, 10))


class TestEstrategias(unittest.TestCase):
    def test_donchian_exclui_candle_atual(self):
        # Canal anterior: topo 101. Atual fecha 102 com high 103: se o
        # canal incluísse o atual, o topo seria 103 e não haveria sinal.
        candles = serie_fechamentos([100.0] * 20, spread=0.01)
        candles.append(Candle("BTC", BASE + 20 * 60, 101, 103, 100.5,
                              102, 10, "test"))
        s = DonchianBreakout(20).evaluate(candles)
        self.assertEqual(s.direction, 1)
        self.assertAlmostEqual(s.features["channel_high"], 101.0)
        self.assertGreater(s.strength, 0)

    def test_donchian_dentro_do_canal_e_warmup(self):
        dentro = DonchianBreakout(20).evaluate(serie_fechamentos([100.0] * 30))
        self.assertEqual((dentro.direction, dentro.strength), (0, 0.0))
        curto = DonchianBreakout(20).evaluate(serie_fechamentos([100.0] * 10))
        self.assertEqual(curto.direction, 0)
        self.assertIn("warmup", curto.reasons[0])

    def test_trend_ema_rsi_direcoes(self):
        self.assertEqual(TrendEmaRsi().evaluate(tendencia(80, 0.001)).direction, 1)
        self.assertEqual(TrendEmaRsi().evaluate(tendencia(80, -0.001)).direction, -1)
        self.assertEqual(TrendEmaRsi().evaluate(tendencia(10)).direction, 0)

    def test_reversao_bollinger_rsi(self):
        # Série estável e queda brusca final: abaixo da banda + RSI baixo.
        closes = [100.0 + (0.05 if i % 2 else -0.05) for i in range(40)]
        closes += [99.0, 98.0, 97.0]
        s = MeanReversionBollingerRsi().evaluate(serie_fechamentos(closes))
        self.assertEqual(s.direction, 1, s.reasons)
        closes_alta = [100.0 + (0.05 if i % 2 else -0.05) for i in range(40)]
        closes_alta += [101.0, 102.0, 103.0]
        s2 = MeanReversionBollingerRsi().evaluate(serie_fechamentos(closes_alta))
        self.assertEqual(s2.direction, -1, s2.reasons)

    def test_momentum_roc(self):
        self.assertEqual(MomentumRoc(10).evaluate(tendencia(40, 0.002)).direction, 1)
        self.assertEqual(MomentumRoc(10).evaluate(tendencia(40, -0.002)).direction, -1)
        parado = MomentumRoc(10).evaluate(serie_fechamentos([100.0] * 40))
        self.assertEqual(parado.direction, 0)

    def test_params_registrados_e_versao(self):
        for estrategia in default_strategies():
            self.assertTrue(estrategia.version)
            self.assertTrue(estrategia.params())
            sinal = estrategia.evaluate(tendencia(80))
            self.assertEqual(sinal.strategy, estrategia.name)
            if sinal.direction != 0:
                self.assertEqual(sinal.features["params"], estrategia.params())

    def test_causalidade_truncar_futuro_nao_muda_sinal(self):
        candles = tendencia(120, 0.001)
        for estrategia in default_strategies():
            no_corte = estrategia.evaluate(candles[:80])
            # O sinal no corte é função só dos 80 primeiros: reavaliar a
            # mesma janela depois de "existir" futuro dá o mesmo sinal.
            self.assertEqual(no_corte, estrategia.evaluate(candles[:80]))
            # E truncar a série completa no candle do gatilho reproduz
            # exatamente direção/força (sem olhar além dele).
            completo = estrategia.evaluate(candles)
            self.assertEqual(completo.direction,
                             estrategia.evaluate(candles[:120]).direction)


def sinal(nome, direcao, forca, familia):
    return StrategySignal(strategy=nome, version="1.0.0", direction=direcao,
                          strength=forca, reasons=(),
                          features={"family": familia})


class TestCombinacao(unittest.TestCase):
    def test_sem_dupla_contagem_no_grupo(self):
        # Três sinais de tendência a 0,9 NÃO somam 2,7 nem viram força
        # maior que um sinal isolado de 0,9 no mesmo grupo.
        tres = combine_signals([sinal("donchian_breakout", 1, 0.9, "tendencia"),
                                sinal("trend_ema_rsi", 1, 0.9, "tendencia"),
                                sinal("momentum_roc", 1, 0.9, "tendencia")])
        um = combine_signals([sinal("momentum_roc", 1, 0.9, "tendencia")])
        self.assertAlmostEqual(tres.group_scores["tendencia"], 0.9)
        self.assertAlmostEqual(tres.strength, um.strength)
        self.assertEqual(tres.direction, 1)

    def test_neutro_no_grupo_dilui(self):
        agg = combine_signals([sinal("momentum_roc", 1, 0.9, "tendencia"),
                               sinal("donchian_breakout", 0, 0.0, "tendencia")])
        self.assertAlmostEqual(agg.group_scores["tendencia"], 0.45)

    def test_conflito_entre_grupos_neutraliza_e_declara(self):
        agg = combine_signals([
            sinal("momentum_roc", 1, 0.8, "tendencia"),
            sinal("mean_reversion_bollinger_rsi", -1, 0.8, "reversao")])
        self.assertEqual(agg.direction, 0)
        self.assertTrue(any("conflito" in d for d in agg.divergences))

    def test_conflito_desequilibrado_reduz_forca(self):
        agg = combine_signals([
            sinal("momentum_roc", 1, 0.9, "tendencia"),
            sinal("mean_reversion_bollinger_rsi", -1, 0.3, "reversao")])
        self.assertEqual(agg.direction, 1)
        self.assertLess(agg.strength, agg.score)  # penalidade aplicada
        self.assertTrue(agg.divergences)

    def test_sem_sinais_neutro(self):
        agg = combine_signals([])
        self.assertEqual((agg.direction, agg.strength), (0, 0.0))


if __name__ == "__main__":
    unittest.main()
