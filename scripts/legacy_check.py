"""Modo legacy — reprodução do snapshot histórico (EXP-0).

Uso: .venv/bin/python scripts/legacy_check.py
Re-executa a reavaliação no histórico de 2 anos (TrendRSI v1 e MACD
v1) com os mesmos dados, parâmetros, custos e convenções do snapshot
registrado em storage/reports/reevaluation_2026-12-06.json e compara
os resultados. Não altera nenhum arquivo original. Resultados legacy
não se misturam com resultados do modo lab.

Tolerâncias definidas ANTES da execução (registradas aqui e no
relatório da EXP-0):
- n_trades e janelas lucrativas: exatos.
- total_return, total_return_gross, total_fees, max_drawdown,
  profit_factor, win_rate, expectancy: |diferença| <= 1e-9.
- final_capital: diferença relativa <= 1e-9 (apertada de 0,01% após
  a auditoria do Loide, por sugestão dele e com autorização do
  Atlas para a reconciliação a 1e-9; verificado 14/14).
- Walk-forward (resumo): test_total_trades exato; test_mean_return,
  test_median_return, test_pooled_win_rate: |dif| <= 1e-9;
  test_pooled_profit_factor: |dif| <= 1e-9 (ou ambos "inf").
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from reevaluate import ASSETS, evaluate_one  # noqa: E402

REFERENCE = Path("storage/reports/reevaluation_2026-12-06.json")
ABS_TOL = 1e-9
REL_TOL_CAPITAL = 1e-9


def _num(value):
    """Converte o JSON ('inf' vira string) para número comparável."""
    if value == "inf":
        return float("inf")
    if value == "-inf":
        return float("-inf")
    return value


def _close(a, b, tol=ABS_TOL):
    a, b = _num(a), _num(b)
    if a is None or b is None:
        return a is b
    if isinstance(a, float) and math.isinf(a):
        return isinstance(b, float) and math.isinf(b) and (a > 0) == (b > 0)
    if isinstance(b, float) and math.isinf(b):
        return False
    return abs(a - b) <= tol


def compare_all():
    """Re-executa a reavaliação e compara com o snapshot. Devolve lista."""
    reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
    ref_by_key = {(r["asset"], r["timeframe"]): r for r in reference}
    results = []
    for symbol, source, tf, train, test, ppy, prov in ASSETS:
        current = evaluate_one(symbol, source, tf, train, test, ppy, prov)
        ref = ref_by_key[(symbol, tf)]
        for name in ("TrendRSI", "MACD"):
            cur = current["strategies"][name]
            old = ref["strategies"][name]
            checks = []
            for key in ("total_return", "total_return_gross",
                        "total_fees", "max_drawdown", "profit_factor",
                        "win_rate", "expectancy"):
                checks.append((f"full.{key}",
                               _close(cur["full"][key], old["full"][key])))
            checks.append(("full.n_trades",
                           cur["full"]["n_trades"] == old["full"]["n_trades"]))
            cap_rel = abs(cur["full"]["final_capital"]
                          - old["full"]["final_capital"]) \
                / old["full"]["final_capital"]
            checks.append(("full.final_capital_rel", cap_rel <= REL_TOL_CAPITAL))
            cur_wf = cur["walk_forward"]["summary"]
            old_wf = old["walk_forward"]["summary"]
            checks.append(("wf.test_total_trades",
                           cur_wf["test_total_trades"]
                           == old_wf["test_total_trades"]))
            for key in ("test_mean_return", "test_median_return",
                        "test_pooled_win_rate"):
                checks.append((f"wf.{key}",
                               _close(cur_wf[key], old_wf[key])))
            checks.append(("wf.test_pooled_profit_factor",
                           _close(cur_wf["test_pooled_profit_factor"],
                                  old_wf["test_pooled_profit_factor"])))
            checks.append(("wf.test_profitable_windows",
                           cur_wf["test_profitable_windows"]
                           == old_wf["test_profitable_windows"]))
            failed = [name for name, ok in checks if not ok]
            results.append({
                "asset": symbol, "timeframe": tf, "strategy": name,
                "n_checks": len(checks), "failed": failed,
                "passed": not failed,
            })
    return results


def main():
    results = compare_all()
    n_pass = sum(1 for r in results if r["passed"])
    for r in results:
        status = "OK " if r["passed"] else "FALHOU"
        extra = "" if r["passed"] else f" — falhas: {r['failed']}"
        print(f"{status} {r['asset']} {r['timeframe']} {r['strategy']} "
              f"({r['n_checks']} checagens){extra}")
    print(f"\nLegacy: {n_pass}/{len(results)} reproduções dentro da "
          f"tolerância.")
    return 0 if n_pass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
