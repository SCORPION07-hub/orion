"""Prova de igualdade de sinais — EXP-0 (condição do Loide).

Autorização do Atlas (06/12/2026): os sinais de um candidato
(janela com warm-up) devem ser iguais aos da referência (histórico
completo), em várias posições e ativos. Sem igualdade, o warm-up
não é suficiente para a avaliação.

Procedimento: para cada ativo, a referência calcula os indicadores
no histórico completo; o candidato recalcula os indicadores só
dentro de uma janela (200 linhas de aquecimento + 100 avaliadas).
Comparam-se os sinais das 100 linhas avaliadas. Diferença zero em
todas as posições e ativos.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from data.history import load_history
from indicators.compute import compute_all
from reevaluate import ASSETS
from strategies import macd_signals, trend_rsi_signals

WARM_UP = 200
EVAL = 100


def _signals(df):
    out = {}
    for name, fn in (("TrendRSI", trend_rsi_signals), ("MACD", macd_signals)):
        d2 = df.copy()
        d2["signal"] = fn(d2)
        out[name] = d2["signal"].tolist()
    return out


class TestSignalEquality(unittest.TestCase):
    def test_signals_match_reference_all_assets(self):
        """Sinais da janela = sinais do histórico completo (0 diffs)."""
        checked = 0
        for symbol, source, tf, _tr, _te, _ppy, _prov in ASSETS:
            df, _ = load_history(source, symbol, tf)
            ref = _signals(compute_all(df))
            n = len(df)
            for frac in (0.5, 0.75, 1.0):
                end = int(n * frac)
                start = end - (WARM_UP + EVAL)
                if start < 0:
                    continue
                window = df.iloc[start:end].copy()
                cand = _signals(compute_all(window))
                for name in ("TrendRSI", "MACD"):
                    ref_slice = [ref[name][start + i]
                                 for i in range(WARM_UP, WARM_UP + EVAL)]
                    cand_slice = [cand[name][i]
                                  for i in range(WARM_UP, WARM_UP + EVAL)]
                    diffs = sum(1 for a, b in zip(ref_slice, cand_slice)
                                if a != b)
                    self.assertEqual(
                        diffs, 0,
                        f"{symbol} {tf} {name} janela@{frac}: "
                        f"{diffs} sinais divergentes")
                    checked += 1
        # 7 ativos x 2 estratégias x 2-3 posições cada.
        self.assertGreaterEqual(checked, 28)


if __name__ == "__main__":
    unittest.main()
