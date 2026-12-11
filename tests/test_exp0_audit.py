"""Auditoria de evaluate_one e ASSETS — EXP-0 (condição do Loide).

Autorização do Atlas (06/12/2026): conferir evaluate_one e ASSETS
em scripts/reevaluate.py.

O que esta auditoria verifica, com números:
1. A tabela ASSETS: fontes, timeframes, tamanhos de treino/teste,
   períodos/ano (cripto diário 365, B3/FIIs 252, BTC 1h 8760) e
   tratamento de proventos por ativo.
2. As linhas do histórico por ativo batem com o snapshot.
3. evaluate_one calcula os indicadores no histórico COMPLETO antes
   de qualquer fatiamento: o resultado dele é idêntico a um pipeline
   manual (compute_all no histórico completo -> sinais -> 70/30 e
   walk-forward na série já com sinais). Sem partida a frio.
4. O snapshot registra as versões do pandas e do Python.
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from data.history import load_history
from indicators.compute import compute_all
from reevaluate import ASSETS, evaluate_one
from strategies import (
    compute_metrics,
    evaluate_strategy,
    macd_signals,
    trend_rsi_signals,
    walk_forward,
)

EXPECTED = {
    ("BTC", "1h"): {"source": "coinbase", "train": 4320, "test": 2160,
                    "ppy": 8760, "proventos": "n/a", "rows": 17519},
    ("BTC", "1d"): {"source": "coinbase", "train": 250, "test": 125,
                    "ppy": 365, "proventos": "n/a", "rows": 729},
    ("ETH", "1d"): {"source": "coinbase", "train": 250, "test": 125,
                    "ppy": 365, "proventos": "n/a", "rows": 729},
    ("PETR4", "1d"): {"source": "brapi", "train": 180, "test": 90,
                      "ppy": 252, "proventos": "price_only (bruto)",
                      "rows": 496},
    ("VALE3", "1d"): {"source": "brapi", "train": 180, "test": 90,
                      "ppy": 252, "proventos": "price_only (bruto)",
                      "rows": 496},
    ("HGLG11", "1d"): {"source": "yahoo", "train": 180, "test": 90,
                       "ppy": 252, "proventos": "adjusted (retorno total)",
                       "rows": 498},
    ("MXRF11", "1d"): {"source": "yahoo", "train": 180, "test": 90,
                       "ppy": 252, "proventos": "adjusted (retorno total)",
                       "rows": 498},
}


class TestAssetsTable(unittest.TestCase):
    def test_assets_match_expected(self):
        self.assertEqual(len(ASSETS), 7)
        for symbol, source, tf, train, test, ppy, prov in ASSETS:
            exp = EXPECTED[(symbol, tf)]
            self.assertEqual(source, exp["source"])
            self.assertEqual(train, exp["train"])
            self.assertEqual(test, exp["test"])
            self.assertEqual(ppy, exp["ppy"])
            self.assertEqual(prov, exp["proventos"])

    def test_history_row_counts(self):
        for (symbol, tf), exp in EXPECTED.items():
            df, _ = load_history(exp["source"], symbol, tf)
            self.assertEqual(len(df), exp["rows"],
                             f"{symbol} {tf}: {len(df)} != {exp['rows']}")


class TestEvaluateOne(unittest.TestCase):
    def test_evaluate_one_uses_full_history(self):
        """evaluate_one = pipeline manual no histórico completo."""
        symbol, source, tf, train, test, ppy, prov = ASSETS[3]  # PETR4
        res = evaluate_one(symbol, source, tf, train, test, ppy, prov)
        # Pipeline manual: mesmos dados, mesmos parâmetros.
        df, _ = load_history(source, symbol, tf)
        df = compute_all(df)
        for name, fn in (("TrendRSI", trend_rsi_signals),
                         ("MACD", macd_signals)):
            d2 = df.copy()
            d2["signal"] = fn(d2)
            ev = evaluate_strategy(d2, 10000.0, fee_pct=0.001,
                                   slippage_bps=5, warm_up=0)
            full = compute_metrics(ev["full"], ppy)
            wf = walk_forward(d2, train_size=train, test_size=test,
                              initial_capital=10000.0, fee_pct=0.001,
                              slippage_bps=5, periods_per_year=ppy,
                              warm_up=0)
            got = res["strategies"][name]
            self.assertEqual(got["full"]["total_return"],
                             full["total_return"])
            self.assertEqual(got["full"]["n_trades"], full["n_trades"])
            self.assertEqual(got["walk_forward"]["summary"],
                             wf["summary"])

    def test_snapshot_records_versions(self):
        symbol, source, tf, train, test, ppy, prov = ASSETS[3]  # PETR4
        res = evaluate_one(symbol, source, tf, train, test, ppy, prov)
        self.assertEqual(res["pandas_version"], pd.__version__)
        self.assertTrue(res["python_version"])
        self.assertEqual(res["rows"], 496)


if __name__ == "__main__":
    unittest.main()
