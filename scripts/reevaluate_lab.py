"""Reavaliação lab da EXP-1 no histórico de 4 anos (passo 5 do plano).

Uso: .venv/bin/python scripts/reevaluate_lab.py --sessoes <sessoes.json>
Lê storage/history_4y/ e aplica a metodologia corrigida (plano §2)
SOMENTE na parte de desenvolvimento. Salva o resultado em
storage/reports/reevaluation_lab_4y_<data>.json e imprime o relatório.

HOLDOUT FECHADO (ordem do Atlas, 06/12/2026): o segmento de
validação (últimos 12 meses do histórico) NÃO é consultado nem
avaliado neste passo. A divisão do experimento é 24 meses de
desenvolvimento e 12 meses de holdout, com 250 candles de
aquecimento — não 60/40 das linhas avaliadas. Este script trunca a
série no início do holdout ANTES de qualquer cálculo, de modo que
nenhum dado do holdout entra na avaliação. O walk-forward, o R1 e
o bootstrap rodam sobre os trades do desenvolvimento. Apresentar
os resultados e aguardar nova autorização antes de qualquer uso
do holdout. Não alterar estratégias por iniciativa própria.

CAMINHO GUARDADO (H1/P-38, Wave 2a; fluxo mint→load→bind, Wave 2c,
item 3): cada uma das 7 séries só é lida com a sua HoldoutSession
(``--sessoes``: JSON ``{"SIMBOLO/TIMEFRAME": sessão}``, mintadas por
``core.governance.mint_holdout_session`` na cerimônia
``scripts/sessao_holdout.py mint``). As sessões chegam NÃO VINCULADAS
e são carregadas + vinculadas por
``carregar_serie_guardada_com_vinculo`` (o caminho 2-tuplas só aceita
sessão já vinculada). Sem as 7 sessões, o script recusa-se a rodar.
Os índices de desenvolvimento vêm DAS SESSÕES VINCULADAS; a
comprovação de warm-up roda SÓ sobre o desenvolvimento (I-71).
Sem abertura autorizada, não há execução (P-38, opção A).

Metodologia aplicada ao desenvolvimento: holdout limpo com
aquecimento (indicadores recalculados por segmento), warm-up de
250 candles (acima do mínimo de 200 do modo lab), B&H diluído,
valores-p corrigidos por Bonferroni com o fator único 2m
(família m=14 histórica — P-15/P-16: R1 e binomial corrigidos por
×28, F-R1-2; o binomial é métrica complementar, nunca critério —
BIN-1/P-26), R1 e bootstrap em blocos com as regras corrigidas e
documentadas. O Holm secundário cobre os 2m=28 valores-p da
janela (14 binomiais + 14 R1 — F-R1-3).

Custos de exemplo (fee 0,1% por lado + slippage 5 bps — não é taxa
universal). Estratégias v1 e parâmetros intactos. Sem operações
reais.

Veredito (sobre o walk-forward, amostra do teste):
- 0 trades no teste -> DESCARTAR
- < 20 trades -> SEM EVIDÊNCIA (amostra pequena, PF alto não prova nada)
- >= 20 trades, PF > 1,2, retorno médio > 0 e maioria das janelas
  lucrativas -> EVIDÊNCIA DE VANTAGEM
- >= 20 trades, PF < 1 e retorno médio < 0 -> DESCARTAR
- demais casos -> INVESTIGAR

Regra de evidência (Atlas): além do veredito, evidência exige
expectância líquida positiva, bootstrap em blocos favorável
(limite inferior > 0), superioridade sobre entradas aleatórias R1,
PF e Calmar dentro dos critérios, e correção de múltiplas
tentativas. O valor-p binomial é métrica complementar.
"""
import argparse
import json
import statistics
import sys
from datetime import date
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

from indicators.compute import compute_all
from indicators.warmup import verify_warmup
from learning.adapters import (
    _simulated_trade_return as _simulated_trade_return_canonico,
)
from reports.format import (
    fmt_number as _fmt,
    jsonable as _jsonable,
    verdict_walkforward as verdict,
)
from sessao_holdout import (
    carregar_sessoes,
    carregar_serie_guardada_com_vinculo,
)
from strategies import (
    block_bootstrap_expectancy,
    bonferroni_adjust,
    bonferroni_confidence,
    compute_metrics,
    generate_random_entries,
    holm_adjust,
    macd_signals,
    prepare_segment,
    r1_pvalue,
    run_backtest,
    trend_rsi_signals,
    walk_forward_lab,
)
from strategies.r1 import r1_pvalue_corrigido

FEE = 0.001
SLIP_BPS = 5
WARM_UP = 250
DEV_MONTHS = 24
HOLDOUT_MONTHS = 12
N_R1_SIMS = 1000
N_BOOTSTRAP = 10000
R1_SEED_BASE = 42
BOOTSTRAP_SEED = 7
# Família histórica da EXP-1 (P-15): m=14 nos registros históricos.
# Fator único 2m = 28 para R1 e binomial (P-16, F-R1-2).
FAMILY_SIZE = 14
FAMILY_FACTOR = 2 * FAMILY_SIZE


def _binomial_corrigido(p_bruto):
    """Binomial corrigido por ×2m = ×28 (F-R1-2). Complementar."""
    return bonferroni_adjust(p_bruto, FAMILY_FACTOR)


def _r1_corrigido(p_bruto):
    """R1 corrigido Bonferroni: min(1, p·2·m), m=14 (F-R1-1)."""
    return r1_pvalue_corrigido(p_bruto, FAMILY_SIZE)


def _nivel_ic_sensibilidade():
    """Nível do IC de sensibilidade: 1 − 0,05/28 (F-R1-2)."""
    return bonferroni_confidence(FAMILY_FACTOR)


def _holm_familia():
    """Tamanho da família do Holm secundário: 2m = 28 (F-R1-3)."""
    return FAMILY_FACTOR


# (símbolo, fonte, timeframe, treino WF, teste WF, períodos/ano, proventos)
ASSETS = [
    ("BTC", "coinbase", "1h", 4320, 2160, 8760, "n/a"),
    ("BTC", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("ETH", "coinbase", "1d", 250, 125, 365, "n/a"),
    ("PETR4", "brapi", "1d", 250, 125, 252, "price_only (bruto)"),
    ("VALE3", "brapi", "1d", 250, 125, 252, "price_only (bruto)"),
    ("HGLG11", "yahoo", "1d", 250, 125, 252, "adjusted (retorno total)"),
    ("MXRF11", "yahoo", "1d", 250, 125, 252, "adjusted (retorno total)"),
]


# I-06 (Wave 2c, leftover): ``verdict``/``_fmt``/``_jsonable``/
# ``_simulated_trade_return`` eram cópias locais byte-idênticas dos
# canônicos — agora importados de ``reports/format.py`` e de
# ``learning/adapters.py`` (mesmo padrão de ``scripts/reevaluate.py``).
# O canônico ``_simulated_trade_return`` não tem defaults: os defaults
# do script (FEE/SLIP_BPS) são ligados via ``partial``, então as
# chamadas existentes de 3 args continuam válidas e a fórmula vive
# só em ``learning/adapters.py``.
_simulated_trade_return = partial(
    _simulated_trade_return_canonico, fee=FEE, slip_bps=SLIP_BPS)


def evaluate_one(symbol, source, timeframe, train, test, ppy, proventos,
                 session):
    # Fluxo mint→load→bind (Wave 2c, item 3): a sessão chega NÃO
    # VINCULADA; o carregamento + vínculo devolve a sessão vinculada,
    # de onde vêm os índices de desenvolvimento.
    df, manifest, session = carregar_serie_guardada_com_vinculo(
        source, symbol, timeframe, session)
    # Índices de desenvolvimento vindos DA SESSÃO (nunca divididos
    # aqui). A série é truncada no início do holdout ANTES de
    # qualquer cálculo — nenhum dado do holdout entra na avaliação.
    dev_start_idx = session.dev_start_idx
    dev_end_idx = session.dev_end_idx
    # I-71: a comprovação de warm-up roda SÓ sobre o desenvolvimento.
    warmup_proof = verify_warmup(df.iloc[:dev_end_idx], WARM_UP,
                                 evaluated_rows=200, tol=1e-6)
    n = len(df)
    out = {"asset": symbol, "timeframe": timeframe, "source": source,
           "proventos": proventos, "rows": n,
           "period": [manifest["quality"]["period_start"],
                      manifest["quality"]["period_end"]],
           "pandas_version": pd.__version__,
           "python_version": sys.version.split()[0],
           "warm_up": WARM_UP,
           "warmup_proof": warmup_proof,
           "development": {
               "start": df["timestamp"].iloc[dev_start_idx].isoformat(),
               "end": df["timestamp"].iloc[dev_end_idx - 1].isoformat(),
               "rows": dev_end_idx - dev_start_idx},
           "holdout": {"status": "FECHADO — não avaliado neste passo",
                       "start": df["timestamp"].iloc[dev_end_idx].isoformat(),
                       "rows": n - dev_end_idx},
           "family_size": FAMILY_SIZE,
           "family_factor": FAMILY_FACTOR,
           "sessao": {"session_id": session.session_id,
                      "approval_id": session.approval_id,
                      "candidate": session.candidate},
           "costs": {"fee_pct": FEE, "slippage_bps": SLIP_BPS},
           "strategies": {}}
    # Série do walk-forward: só o desenvolvimento, com seu aquecimento.
    wf_df = prepare_segment(df, dev_start_idx, dev_end_idx, WARM_UP)
    for s_idx, (name, fn) in enumerate(
            (("TrendRSI", trend_rsi_signals), ("MACD", macd_signals))):
        # Desenvolvimento: indicadores só sobre o segmento dev.
        dev_seg = prepare_segment(df, dev_start_idx, dev_end_idx, WARM_UP)
        dev_seg = compute_all(dev_seg)
        dev_seg["signal"] = fn(dev_seg)
        dev_res = run_backtest(dev_seg, 10000.0, fee_pct=FEE,
                               slippage_bps=SLIP_BPS, warm_up=WARM_UP)
        dev = compute_metrics(dev_res, ppy)
        # Walk-forward lab sobre o desenvolvimento.
        wf = walk_forward_lab(wf_df, fn, train_size=train, test_size=test,
                              initial_capital=10000.0, fee_pct=FEE,
                              slippage_bps=SLIP_BPS, periods_per_year=ppy,
                              warm_up=WARM_UP)
        # R1 sobre os trades do desenvolvimento.
        r1 = None
        trades = dev_res["trades"]
        if trades:
            closes_eval = dev_seg["close"].iloc[WARM_UP:].tolist()
            durations = [t["exit_idx"] - t["entry_idx"] for t in trades]
            observed = statistics.mean(t["return"] for t in trades)
            simulated = []
            for i in range(N_R1_SIMS):
                entries = generate_random_entries(
                    len(closes_eval), durations,
                    R1_SEED_BASE + s_idx * N_R1_SIMS + i)
                simulated.append(statistics.mean(
                    [_simulated_trade_return(closes_eval, e, x)
                     for e, x in entries]))
            r1 = {"observed_expectancy": observed,
                  "n_sims": N_R1_SIMS,
                  "seed_base": R1_SEED_BASE + s_idx * N_R1_SIMS,
                  "pvalue": r1_pvalue(observed, simulated)}
            # F-R1-1: o bruto nunca decide — registra-se o corrigido.
            r1["pvalue_corrigido"] = _r1_corrigido(r1["pvalue"])
        # Bootstrap em blocos sobre os trades do desenvolvimento.
        boot = None
        if trades:
            try:
                boot = block_bootstrap_expectancy(
                    [t["return"] for t in trades],
                    [t["entry_time"].strftime("%Y-%m") for t in trades],
                    n_resamples=N_BOOTSTRAP, seed=BOOTSTRAP_SEED, ci=0.90)
            except ValueError as exc:
                boot = {"insufficient": str(exc)}
        # Correção de múltiplas tentativas (valor-p binomial):
        # fator único 2m = 28 (F-R1-2). Complementar — nunca critério.
        p_raw = dev.get("win_rate_pvalue")
        out["strategies"][name] = {
            "development": dev,
            "walk_forward": wf,
            "r1": r1,
            "bootstrap": boot,
            "pvalue_raw": p_raw,
            "pvalue_binomial_corrigido": _binomial_corrigido(p_raw),
            "pvalue_binomial_fator": FAMILY_FACTOR,
            "verdict": verdict(wf["summary"]),
        }
    return out


def _print_strategy(asset, tf, name, res):
    dev, wf = res["development"], res["walk_forward"]
    s = wf["summary"]
    print(f"\n{asset} {tf} {name} — veredito: {res['verdict']}")
    print(f"  desenvolvimento ({dev['n_trades']} trades): "
          f"retorno {_fmt(dev['total_return'])} | PF "
          f"{_fmt(dev['profit_factor'], 2)} | expectância "
          f"{_fmt(dev['expectancy'], 4)} | DD {_fmt(dev['max_drawdown'], 4)} "
          f"| vs B&H diluído {_fmt(dev['outperformance_diluted'])} | "
          f"tempo investido {_fmt(dev['time_in_market'], 2)} | "
          f"valor-p binomial {_fmt(res['pvalue_raw'])} -> corrigido ×28 "
          f"{_fmt(res['pvalue_binomial_corrigido'])} (complementar)")
    r1 = res["r1"]
    if r1:
        print(f"  R1: expectância observada {_fmt(r1['observed_expectancy'], 4)} "
              f"| valor-p bruto {_fmt(r1['pvalue'], 4)} -> corrigido "
              f"{_fmt(r1['pvalue_corrigido'], 4)} (×28, m=14) "
              f"({r1['n_sims']} simulações)")
    else:
        print("  R1: sem trades no desenvolvimento — não executado")
    boot = res["bootstrap"]
    if boot and "insufficient" in boot:
        print(f"  bootstrap: insuficiente — {boot['insufficient']}")
    elif boot:
        print(f"  bootstrap: expectância {_fmt(boot['observed_expectancy'], 4)} "
              f"| IC 90% [{_fmt(boot['ci_low'], 4)}, "
              f"{_fmt(boot['ci_high'], 4)}] | {boot['n_months']} meses")
    else:
        print("  bootstrap: sem trades no desenvolvimento — não executado")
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


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Reavaliação lab da EXP-1 (caminho guardado do "
                    "holdout, H1/P-38).")
    parser.add_argument(
        "--sessoes", required=True,
        help="arquivo JSON {'SIMBOLO/TIMEFRAME': HoldoutSession} com "
             "as 7 sessões mintadas por mint_holdout_session (sem "
             "elas, o script recusa-se a rodar)")
    args = parser.parse_args(argv)
    sessoes = carregar_sessoes(args.sessoes)
    results = []
    for symbol, source, tf, train, test, ppy, prov in ASSETS:
        chave = (symbol, tf)
        if chave not in sessoes:
            raise ValueError(
                f"sessão faltando para {symbol}/{tf} no arquivo "
                "--sessoes (H1/P-38: uma sessão por série)")
        print(f"\n===== {symbol} {tf} — fonte {source}, proventos {prov} =====",
              flush=True)
        res = evaluate_one(symbol, source, tf, train, test, ppy, prov,
                           sessoes[chave])
        print(f"  warm-up 250: comprovado "
              f"{res['warmup_proof']['ok']} "
              f"(erro máx {res['warmup_proof']['max_error']:.2e}, tol 1e-6) | "
              f"desenvolvimento {res['development']['start'][:10]} a "
              f"{res['development']['end'][:10]} "
              f"({res['development']['rows']} linhas) | holdout "
              f"{res['holdout']['status']}")
        results.append(res)
        for name, strat in res["strategies"].items():
            _print_strategy(symbol, tf, name, strat)
    # Holm-Bonferroni (secundário) sobre os 2m=28 valores-p brutos da
    # janela: 14 binomiais + 14 R1 (F-R1-3). Nenhum decide nada.
    raw_ps = []
    for res in results:
        for name in ("TrendRSI", "MACD"):
            raw_ps.append(res["strategies"][name]["pvalue_raw"])
            r1 = res["strategies"][name]["r1"]
            raw_ps.append(r1["pvalue"] if r1 else None)
    holm_ps = holm_adjust([p if p is not None else 1.0 for p in raw_ps])
    i = 0
    for res in results:
        for name in ("TrendRSI", "MACD"):
            res["strategies"][name]["pvalue_holm_binomial"] = holm_ps[i]
            res["strategies"][name]["pvalue_holm_r1"] = holm_ps[i + 1]
            i += 2
    out_dir = Path("storage/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"reevaluation_lab_4y_{date.today().isoformat()}.json"
    out_path.write_text(json.dumps(_jsonable(results), indent=2),
                        encoding="utf-8")
    print(f"\nResultado salvo em {out_path}")
    print(f"IC da taxa de acerto com nível corrigido: "
          f"{_nivel_ic_sensibilidade():.6f} (1 - 0,05/{FAMILY_FACTOR})")
    print("Holdout: FECHADO — não avaliado neste passo.")


if __name__ == "__main__":
    main()
