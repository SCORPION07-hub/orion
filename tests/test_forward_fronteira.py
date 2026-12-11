"""Testes de borda de congelamento/corte — BORDA (I-19).

A fronteira warm-up/corte é o risco técnico nº 2 da Fase 4
(off-by-one = lookahead silencioso). Estes testes usam SÓ dados
sintéticos — nunca o holdout (proibido) nem o banco real.

O que é guardado aqui (``strategies/holdout.py``):
- ``split_development``: o holdout começa no primeiro candle com
  ``timestamp >= T`` (``searchsorted`` à esquerda), onde
  ``T = último timestamp − 12 meses``; nenhum candle anterior a T
  entra na janela avaliada;
- ``prepare_segment`` / ``holdout_split``: os ``warm_up`` candles
  antes do corte são aquecimento — entram no segmento para cálculo
  de indicadores, mas NUNCA são avaliados (nenhum trade, retorno
  ou métrica conta eles).
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.holdout import (  # noqa: E402
    holdout_split,
    prepare_segment,
    split_development,
)


def _serie_diaria(inicio="2022-01-01", n=1461, pular=()):
    """Série diária sintética (OHLCV) com 4 anos de candles.

    ``pular``: índices de dias a remover (para criar um intervalo
    sem candle ao redor do congelamento).
    """
    idx = pd.date_range(inicio, periods=n, freq="D", tz="UTC")
    idx = [t for i, t in enumerate(idx) if i not in set(pular)]
    df = pd.DataFrame({
        "timestamp": idx,
        "open": 100.0,
        "high": 101.0,
        "low": 99.0,
        "close": 100.5,
        "volume": 10.0,
    })
    return df.reset_index(drop=True)


class TestFronteiraCongelamento(unittest.TestCase):
    def test_nenhum_candle_congelado_na_janela(self):
        df = _serie_diaria()
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        congelamento = df["timestamp"].iloc[-1] - pd.DateOffset(months=12)
        # O primeiro avaliado é o primeiro candle com timestamp
        # >= T (searchsorted à esquerda); tudo antes de T fica fora.
        primeiro_avaliado = pd.to_datetime(
            df["timestamp"].iloc[dev_end], utc=True)
        self.assertGreaterEqual(primeiro_avaliado, congelamento)
        anteriores = pd.to_datetime(df["timestamp"].iloc[:dev_end],
                                    utc=True)
        self.assertTrue((anteriores < congelamento).all())
        avaliados = pd.to_datetime(df["timestamp"].iloc[dev_end:],
                                   utc=True)
        self.assertTrue((avaliados >= congelamento).all())
        # A janela de desenvolvimento também não toca no congelamento.
        dev = pd.to_datetime(
            df["timestamp"].iloc[dev_start:dev_end], utc=True)
        self.assertTrue((dev < congelamento).all())
        self.assertGreater(dev_end, dev_start)

    def test_congelamento_em_intervalo_sem_candle_e_estrito(self):
        # Com um intervalo sem candles ao redor de T, nenhum candle
        # cai exatamente sobre T: o primeiro avaliado tem
        # timestamp ESTRITAMENTE maior que T.
        df = _serie_diaria()
        _, dev_end_cheio = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        # Remove 5 dias ao redor do corte para abrir o intervalo.
        df_falha = _serie_diaria(
            pular=range(dev_end_cheio - 2, dev_end_cheio + 3))
        dev_start, dev_end = split_development(
            df_falha, warm_up=250, dev_months=24, holdout_months=12)
        congelamento = df_falha["timestamp"].iloc[-1] - pd.DateOffset(
            months=12)
        primeiro = pd.to_datetime(
            df_falha["timestamp"].iloc[dev_end], utc=True)
        self.assertGreater(primeiro, congelamento)
        anteriores = pd.to_datetime(
            df_falha["timestamp"].iloc[:dev_end], utc=True)
        self.assertTrue((anteriores <= congelamento).all())
        self.assertGreater(dev_end, dev_start)

    def test_corte_de_um_candle_muda_a_fronteira(self):
        # Sensibilidade da fronteira: remover o último candle move
        # T e o corte — a fronteira depende dos dados, não é fixa.
        df = _serie_diaria()
        _, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        _, dev_end_curto = split_development(
            df.iloc[:-1], warm_up=250, dev_months=24, holdout_months=12)
        self.assertNotEqual(dev_end, dev_end_curto)


class TestWarmupNaoPontuado(unittest.TestCase):
    def test_warmup_nao_entra_na_avaliacao(self):
        df = _serie_diaria(n=1000)
        start, end, warm_up = 300, 600, 250
        segmento = prepare_segment(df, start, end, warm_up)
        # O segmento traz o aquecimento + a janela avaliada.
        self.assertEqual(len(segmento), (end - start) + warm_up)
        # Os 250 primeiros são o aquecimento (nunca avaliados);
        # a parte avaliada começa exatamente em `start`.
        aquecimento = segmento.iloc[:warm_up]
        avaliados = segmento.iloc[warm_up:]
        self.assertTrue(
            aquecimento["timestamp"].tolist()
            == df["timestamp"].iloc[start - warm_up:start].tolist())
        self.assertTrue(
            avaliados["timestamp"].tolist()
            == df["timestamp"].iloc[start:end].tolist())
        self.assertEqual(avaliados.iloc[0]["timestamp"],
                         df["timestamp"].iloc[start])

    def test_holdout_split_warmup_nao_avaliado(self):
        df = _serie_diaria(n=1000)
        dev, holdout, cut = holdout_split(df, warm_up=250,
                                          holdout_frac=0.4)
        # O holdout carrega 250 candles de aquecimento antes do
        # corte; a parte avaliada começa exatamente no corte.
        self.assertEqual(len(holdout), len(df) - cut + 250)
        avaliados = holdout.iloc[250:]
        self.assertEqual(avaliados.iloc[0]["timestamp"],
                         df["timestamp"].iloc[cut])
        self.assertTrue(
            avaliados["timestamp"].tolist()
            == df["timestamp"].iloc[cut:].tolist())
        self.assertEqual(len(dev), cut)


if __name__ == "__main__":
    unittest.main()
