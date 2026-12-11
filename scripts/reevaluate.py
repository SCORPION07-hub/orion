"""Reavaliação das estratégias no histórico ampliado (2 anos).

Uso: .venv/bin/python scripts/reevaluate.py
Lê storage/history/, calcula indicadores, roda backtest completo
(70/30) + walk-forward, com custos de exemplo (fee 0,1% por lado +
slippage 5 bps — não é taxa universal). Salva o resultado em
storage/reports/reevaluation_2026-12-11.json (o relatório de
2026-12-06 é preservado intacto) e imprime o relatório.

Regras: parâmetros fixos (sem otimização), timeframes separados,
preços brutos vs ajustados identificados por ativo.

Veredito (sobre o walk-forward, amostra do teste):
- 0 trades no teste -> DESCARTAR
- < 20 trades -> SEM EVIDÊNCIA (amostra pequena, PF alto não prova nada)
- >= 20 trades, PF > 1,2, retorno médio > 0 e maioria das janelas
  lucrativas -> EVIDÊNCIA DE VANTAGEM
- >= 20 trades, PF < 1 e retorno médio < 0 -> DESCARTAR
- demais casos -> INVESTIGAR

Reconciliação com o relatório do lab (I-27, Wave 4, 11/12/2026):
experimento controlado, mesmos dados 2y (MACD BTC 1h):
- legado (warm_up=0): 6 janelas, 59 trades, média -5,05%,
  PF 0,722, acerto 33,9% -> DESCARTAR (reproduz este relatório);
- lab (warm_up=250): 5 janelas, 51 trades, média -3,87%,
  PF 0,787 -> ainda DESCARTAR;
- lab (warm_up=0): IDÊNTICO ao legado.
Conclusão: no mesmo período os dois métodos CONCORDAM
(DESCARTAR). A divergência vs o relatório do lab 4y (INVESTIGAR,
PF 1,70, média +8,07%, 53 trades) é o PERÍODO, não o método:
o lab avaliou o desenvolvimento 2023-12-06 a 2025-12-06
(17.544 linhas); este relatório avalia 2024-12-06 a 2026-12-06
(17.519 linhas). O caminho legado NÃO é arquivado: ele é o
pipeline pinado por test_exp0_audit (condição do Atlas) e os
números acima provam que ele não diverge do lab no mesmo
período. O warm_up=0 aqui é EXPLÍCITO (D-X20) e registrado —
não default silencioso.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from data.history import load_history
from indicators.compute import compute_all
from strategies import (
    compute_metrics,
    evaluate_strategy,
    macd_signals,
    trend_rsi_signals,
    walk_forward,
)

FEE = 0.001
SLIP_BPS = 5

# Reconciliação legada x lab (I-27, experimento controlado de
# 11/12/2026, MACD BTC 1h, dados 2y). Ver a docstring do módulo.
RECONCILIACAO_LAB = {
    "conclusao": ("no mesmo período os dois métodos concordam "
                  "(DESCARTAR); a divergência vs o relatório do lab "
                  "4y é o PERÍODO, não o método"),
    "periodo_legado": "2024-12-06 a 2026-12-06 (17.519 linhas)",
    "periodo_lab_4y": "2023-12-06 a 2025-12-06 (17.544 linhas)",
    "legado_warm_up_0": {
        "janelas": 6, "trades": 59, "retorno_medio": -0.0505,
        "profit_factor": 0.722, "acerto": 0.339,
        "veredito": "DESCARTAR"},
    "lab_warm_up_250": {
        "janelas": 5, "trades": 51, "retorno_medio": -0.0387,
        "profit_factor": 0.787, "veredito": "DESCARTAR"},
    "lab_warm_up_0": "idêntico ao legado",
    "lab_4y": {
        "trades": 53, "retorno_medio": 0.0807,
        "profit_factor": 1.70, "veredito": "INVESTIGAR"},
    "legado_full": {"total_return": -0.127, "trades": 74},
}

# A saída desta reavaliação (11/12/2026). O relatório antigo
# (reevaluation_2026-12-06.json) é PRESERVADO intacto — é a
# referência de scripts/legacy_check.py.
OUT_PATH = Path("storage/reports/reevaluation_2026-12-11.json")

# (símbolo, fonte, timeframe, treino, teste, períodos/ano, proventos)
# Períodos/ano: cripto 1h = 8760; cripto diário = 365 (calendário
# contínuo — correção pós-auditoria do Loide, autorizada pelo
# Atlas; antes usava 252, o que subestimava CAGR/Sharpe/Sortino);
# B3 e FIIs diários = 252 (pregões).
ASSETS = [
    ("BTC", "coinbase", "1h", 4320, 2160, 8760, "n/a"),
    ("BTC", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("ETH", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("PETR4", "brapi", "1d", 180, 90, 252, "price_only (bruto)"),
    ("VALE3", "brapi", "1d", 180, 90, 252, "price_only (bruto)"),
    ("HGLG11", "yahoo", "1d", 180, 90, 252, "adjusted (retorno total)"),
    ("MXRF11", "yahoo", "1d", 180, 90, 252, "adjusted (retorno total)"),
]


from reports.format import (
    fmt_number as _fmt,
    jsonable as _jsonable,
    verdict_walkforward as verdict,
)


def evaluate_one(symbol, source, timeframe, train, test, ppy, proventos):
    df, manifest = load_history(source, symbol, timeframe)
    # Indicadores calculados no histórico COMPLETO antes de qualquer
    # fatiamento (70/30 e walk-forward fatiam a série já com sinais).
    # Auditoria do Loide: confirmado em reevaluate.py — sem partida
    # a frio nas janelas.
    df = compute_all(df)
    out = {"asset": symbol, "timeframe": timeframe, "source": source,
           "proventos": proventos, "rows": len(df),
           "period": [manifest["quality"]["period_start"],
                      manifest["quality"]["period_end"]],
           "pandas_version": pd.__version__,
           "python_version": sys.version.split()[0],
           "strategies": {}}
    for name, fn in (("TrendRSI", trend_rsi_signals), ("MACD", macd_signals)):
        d2 = df.copy()
        d2["signal"] = fn(d2)
        # I-27/D-X20: warm_up=0 EXPLÍCITO (o legado sempre foi
        # warm_up=0; o valor é declarado, não default silencioso)
        # e data_manifest (I-31: a verificação de continuidade
        # passa a vetar gaps — B3 1d passa no limiar de 7 dias,
        # cripto tem 0 gaps; os números são idênticos).
        ev = evaluate_strategy(d2, 10000.0, fee_pct=FEE, slippage_bps=SLIP_BPS,
                               warm_up=0, data_manifest=manifest)
        full = compute_metrics(ev["full"], ppy)
        out_sample = compute_metrics(ev["out_sample"], ppy)
        wf = walk_forward(d2, train_size=train, test_size=test,
                          initial_capital=10000.0, fee_pct=FEE,
                          slippage_bps=SLIP_BPS, periods_per_year=ppy,
                          warm_up=0, data_manifest=manifest)
        out["strategies"][name] = {
            "full": full,
            "out_sample": out_sample,
            "walk_forward": wf,
            "verdict": verdict(wf["summary"]),
        }
    return out


def _print_strategy(asset, tf, name, res):
    full, out_s, wf = res["full"], res["out_sample"], res["walk_forward"]
    s = wf["summary"]
    print(f"\n{asset} {tf} {name} — veredito: {res['verdict']}")
    print(f"  full 2 anos: retorno {_fmt(full['total_return'])} "
          f"(bruto {_fmt(full['total_return_gross'])}) | "
          f"trades {full['n_trades']} | acerto {_fmt(full['win_rate'], 2)} "
          f"IC {_fmt(full['win_rate_ci'][0], 2) if full['win_rate_ci'] else 'None'}-"
          f"{_fmt(full['win_rate_ci'][1], 2) if full['win_rate_ci'] else 'None'} | "
          f"Sharpe {_fmt(full['sharpe_ratio'], 2)} | "
          f"Sortino {_fmt(full['sortino_ratio'], 2)} | "
          f"PF {_fmt(full['profit_factor'], 2)} | "
          f"expectância {_fmt(full['expectancy'], 4)} | "
          f"DD {_fmt(full['max_drawdown'], 4)} | "
          f"vs B&H {_fmt(full['outperformance'])}")
    print(f"  out-of-sample 70/30: retorno {_fmt(out_s['total_return'])} | "
          f"trades {out_s['n_trades']} | acerto "
          f"{_fmt(out_s['win_rate'], 2)} | PF {_fmt(out_s['profit_factor'], 2)}")
    for w in wf["windows"]:
        t = w["test"]
        print(f"  janela {w['window']} ({w['test_start'].date()} a "
              f"{w['test_end'].date()}): retorno {_fmt(t['total_return'])} | "
              f"trades {t['n_trades']} | acerto {_fmt(t['win_rate'], 2)} | "
              f"Sharpe {_fmt(t['sharpe_ratio'], 2)} | "
              f"PF {_fmt(t['profit_factor'], 2)} | "
              f"DD {_fmt(t['max_drawdown'], 4)} | vs B&H {_fmt(t['outperformance'])}")
    print(f"  RESUMO WF: {s['n_windows']} janelas, "
          f"{s['test_total_trades']} trades no teste, "
          f"retorno médio {_fmt(s['test_mean_return'])}, "
          f"mediana {_fmt(s['test_median_return'])}, "
          f"lucrativas {s['test_profitable_windows']}/{s['n_windows']}, "
          f"Sharpe médio {_fmt(s['test_mean_sharpe'], 2)}, "
          f"acerto agregado {_fmt(s['test_pooled_win_rate'], 2)}, "
          f"PF agregado {_fmt(s['test_pooled_profit_factor'], 2)}")
    if s["test_total_trades"] < 20 and s["test_pooled_profit_factor"] \
            and s["test_pooled_profit_factor"] > 2:
        print("  AVISO: PF alto com poucos trades — não é prova de vantagem.")


def main():
    results = []
    for symbol, source, tf, train, test, ppy, prov in ASSETS:
        print(f"\n===== {symbol} {tf} — fonte {source}, proventos {prov} =====",
              flush=True)
        res = evaluate_one(symbol, source, tf, train, test, ppy, prov)
        results.append(res)
        for name, strat in res["strategies"].items():
            _print_strategy(symbol, tf, name, strat)
    out_dir = Path("storage/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = OUT_PATH
    out_path.write_text(json.dumps(
        _jsonable({"reconciliacao_lab": RECONCILIACAO_LAB,
                   "results": results}), indent=2), encoding="utf-8")
    print(f"\nResultado salvo em {out_path}")


if __name__ == "__main__":
    main()
