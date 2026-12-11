"""Execução da EXP-2 — TrendRSI-Breakout V2 (hipótese pré-registrada).

Uso: .venv/bin/python scripts/run_exp2.py --sessao <sessao.json>
Hipótese, regra, custos e critérios em
docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md (aprovada pelo Atlas
em 06/12/2026). Executa SOMENTE no BTC 1h, SOMENTE nos dados de
desenvolvimento (24 meses, dez/2023–dez/2025). HOLDOUT FECHADO:
a série é truncada no início do holdout antes de qualquer
cálculo. Estratégias v1 intactas (o v1 é recalculado aqui só
para comparação direta, com os mesmos parâmetros). Parâmetros
fixos (Donchian 20). Sem outras variantes, sem ajuste de
parâmetros. Salva storage/reports/exp2_<data>.json e imprime
o relatório. Ao terminar, apresentar os resultados e aguardar
nova autorização — um positivo no desenvolvimento só
justificaria pedir o holdout, nunca aprovar a variante.

CAMINHO GUARDADO (H1/P-38, Wave 2a; fluxo mint→load→bind, Wave 2c,
item 3): a série de 4 anos só é lida com uma HoldoutSession válida
(``--sessao``, JSON mintado por ``core.governance.mint_holdout_session``
na cerimônia ``scripts/sessao_holdout.py mint``, a partir de aprovação
de escopo ``abertura_holdout`` vinculada ao candidato). A sessão
chega NÃO VINCULADA e é carregada + vinculada por
``carregar_serie_guardada_com_vinculo`` (o caminho 2-tuplas só aceita
sessão já vinculada — ver ``scripts/sessao_holdout.py``). Sem sessão,
o script recusa-se a rodar. Os índices de desenvolvimento vêm DA
SESSÃO VINCULADA; a comprovação de warm-up roda SÓ sobre o
desenvolvimento (nunca sobre as últimas linhas da série inteira —
I-71). Sem abertura autorizada, não há execução: a repetição das
cargas passadas é proibida (P-38, opção A).

Critérios de aprovação (§5 da proposta, com as correções F-R1-1 /
F-R1-2 e BIN-1/P-26) — a variante só avança se cumprir TODOS os
decisivos: (1) expectância líquida positiva no desenvolvimento;
(2) WF com ≥ 20 trades no teste, PF > 1,2, retorno médio > 0 e
maioria das janelas lucrativas; (3) bootstrap IC 90% com limite
inferior > 0 (≥ 12 meses); (4) R1 valor-p CORRIGIDO < 0,05
(``min(1, p·2·m)``, m=15 decisivo — F-R1-1: o bruto nunca decide);
(5) valores-p binomiais corrigidos — MÉTRICA COMPLEMENTAR, nunca
critério (BIN-1/P-26: removido do caminho decisório; exibido com
correção ×30 para contexto); (6) Calmar positivo; (7) superação
do v1 (retorno líquido e PF maiores). Qualquer falha num decisivo
→ DESCARTAR (ou SEM EVIDÊNCIA, se a amostra for insuficiente).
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
    carregar_sessao,
    carregar_serie_guardada_com_vinculo,
)
from strategies import (
    block_bootstrap_expectancy,
    bonferroni_adjust,
    compute_metrics,
    generate_random_entries,
    prepare_segment,
    r1_pvalue,
    run_backtest,
    trend_rsi_signals,
    walk_forward_lab,
)
from strategies.r1 import r1_pvalue_corrigido
from strategies.trend_rsi_breakout import generate_signals as v2_signals

FEE = 0.001
SLIP_BPS = 5
WARM_UP = 250
DEV_MONTHS = 24
HOLDOUT_MONTHS = 12
TRAIN = 4320
TEST = 2160
PPY = 8760
N_R1_SIMS = 1000
N_BOOTSTRAP = 10000
R1_SEED_BASE = 42
BOOTSTRAP_SEED = 7
# Família decisiva (P-15/P-16, revisão §3.8): m=15 para decisões
# futuras e para a janela histórica como um todo (14 da EXP-1 +
# esta variante); fator Bonferroni 2m = 30. O m=1 do pré-registro
# original da V2 é mantido só como sensibilidade (não-decisiva).
FAMILY_M_DECISIVO = 15
FAMILY_M_PRE_REGISTRO = 1
R1_ALPHA = 0.05


def _r1_corrigido(p_bruto):
    """R1 corrigido Bonferroni: min(1, p·2·m), m=15 decisivo (F-R1-1)."""
    return r1_pvalue_corrigido(p_bruto, FAMILY_M_DECISIVO)


def _r1_corrigido_m1(p_bruto):
    """R1 corrigido com m=1 — sensibilidade ao pré-registro original."""
    return r1_pvalue_corrigido(p_bruto, FAMILY_M_PRE_REGISTRO)


def _binomial_corrigido(p_bruto):
    """Binomial corrigido por ×2m = ×30 (F-R1-2). Complementar."""
    return bonferroni_adjust(
        p_bruto, 2 * FAMILY_M_DECISIVO)


def _binomial_corrigido_m1(p_bruto):
    """Binomial corrigido por ×2 com m=1 — sensibilidade."""
    return bonferroni_adjust(p_bruto, 2 * FAMILY_M_PRE_REGISTRO)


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


def evaluate_strategy(name, fn, df, dev_start_idx, dev_end_idx,
                      wf_df, seed_offset):
    dev_seg = prepare_segment(df, dev_start_idx, dev_end_idx, WARM_UP)
    dev_seg = compute_all(dev_seg)
    dev_seg["signal"] = fn(dev_seg)
    dev_res = run_backtest(dev_seg, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS, warm_up=WARM_UP)
    dev = compute_metrics(dev_res, PPY)
    wf = walk_forward_lab(wf_df, fn, train_size=TRAIN, test_size=TEST,
                          initial_capital=10000.0, fee_pct=FEE,
                          slippage_bps=SLIP_BPS, periods_per_year=PPY,
                          warm_up=WARM_UP)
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
                R1_SEED_BASE + seed_offset * N_R1_SIMS + i)
            simulated.append(statistics.mean(
                [_simulated_trade_return(closes_eval, e, x)
                 for e, x in entries]))
        r1 = {"observed_expectancy": observed,
              "n_sims": N_R1_SIMS,
              "seed_base": R1_SEED_BASE + seed_offset * N_R1_SIMS,
              "pvalue": r1_pvalue(observed, simulated)}
        # F-R1-1: o bruto nunca decide — o corrigido (×30, m=15) é
        # o valor decisório; o corrigido com m=1 é sensibilidade.
        r1["pvalue_corrigido"] = _r1_corrigido(r1["pvalue"])
        r1["pvalue_corrigido_m1"] = _r1_corrigido_m1(r1["pvalue"])
    boot = None
    if trades:
        try:
            boot = block_bootstrap_expectancy(
                [t["return"] for t in trades],
                [t["entry_time"].strftime("%Y-%m") for t in trades],
                n_resamples=N_BOOTSTRAP, seed=BOOTSTRAP_SEED, ci=0.90)
        except ValueError as exc:
            boot = {"insufficient": str(exc)}
    p_raw = dev.get("win_rate_pvalue")
    return {
        "development": dev,
        "walk_forward": wf,
        "r1": r1,
        "bootstrap": boot,
        "pvalue_raw": p_raw,
        # F-R1-2: binomial corrigido por ×2m (×30 decisivo da janela;
        # ×2 sensibilidade m=1). Complementar — nunca critério (BIN-1).
        "pvalue_binomial_corrigido": _binomial_corrigido(p_raw),
        "pvalue_binomial_corrigido_m1": _binomial_corrigido_m1(p_raw),
        "verdict": verdict(wf["summary"]),
    }


def check_criteria(v2, v1):
    """Checa os critérios do §5 da proposta.

    Devolve a lista de (critério, passou, detalhe, decisivo).
    O binomial (5) é informativo (decisivo=False) — BIN-1/P-26.
    """
    dev, wf = v2["development"], v2["walk_forward"]
    s = wf["summary"]
    boot = v2["bootstrap"]
    r1 = v2["r1"]
    checks = []
    checks.append(("1. expectância líquida positiva no desenvolvimento",
                   dev["expectancy"] is not None
                   and dev["expectancy"] > 0,
                   _fmt(dev["expectancy"], 4), True))
    checks.append(("2. WF: ≥ 20 trades no teste, PF > 1,2, retorno "
                   "médio > 0, maioria das janelas lucrativas",
                   s["test_total_trades"] >= 20
                   and s["test_pooled_profit_factor"] is not None
                   and s["test_pooled_profit_factor"] > 1.2
                   and s["test_mean_return"] > 0
                   and s["test_profitable_windows"] * 2 > s["n_windows"],
                   f"{s['test_total_trades']} trades, PF "
                   f"{_fmt(s['test_pooled_profit_factor'], 2)}, média "
                   f"{_fmt(s['test_mean_return'])}, "
                   f"{s['test_profitable_windows']}/{s['n_windows']} janelas",
                   True))
    boot_ok = (boot is not None and "insufficient" not in boot
               and boot["ci_low"] > 0)
    checks.append(("3. bootstrap IC 90% com limite inferior > 0",
                   boot_ok,
                   f"IC [{_fmt(boot['ci_low'], 4)}, "
                   f"{_fmt(boot['ci_high'], 4)}]"
                   if boot and "insufficient" not in boot
                   else (boot.get("insufficient", "sem trades")
                         if boot else "sem trades"), True))
    # F-R1-1: critério 4 usa o R1 CORRIGIDO (×30, m=15), nunca o bruto.
    r1_corr = r1["pvalue_corrigido"] if r1 else None
    checks.append(("4. R1 valor-p corrigido (×30, m=15) < 0,05",
                   r1_corr is not None and r1_corr < R1_ALPHA,
                   f"{_fmt(r1_corr, 4)} (corrigido ×30, m=15)"
                   if r1_corr is not None else "sem trades", True))
    # (5) Binomial: complementar (BIN-1/P-26) — exibido, nunca decide.
    bin_corr = v2["pvalue_binomial_corrigido"]
    checks.append(("5. valores-p binomiais corrigidos (×30, m=15)",
                   bin_corr is not None and bin_corr < R1_ALPHA,
                   f"{_fmt(bin_corr, 4)} (BIN-1: métrica complementar, "
                   "não-decisória)", False))
    checks.append(("6. Calmar positivo",
                   dev["calmar_ratio"] is not None
                   and dev["calmar_ratio"] > 0,
                   _fmt(dev["calmar_ratio"], 4), True))
    checks.append(("7. superação do v1 (retorno líquido e PF maiores)",
                   dev["total_return"] > v1["development"]["total_return"]
                   and (dev["profit_factor"] is not None
                        and v1["development"]["profit_factor"] is not None
                        and dev["profit_factor"]
                        > v1["development"]["profit_factor"]),
                   f"V2 retorno {_fmt(dev['total_return'])} PF "
                   f"{_fmt(dev['profit_factor'], 2)} vs v1 retorno "
                   f"{_fmt(v1['development']['total_return'])} PF "
                   f"{_fmt(v1['development']['profit_factor'], 2)}",
                   True))
    return checks


def _print_strategy(name, res):
    dev, wf = res["development"], res["walk_forward"]
    s = wf["summary"]
    print(f"\n{name} — veredito: {res['verdict']}")
    print(f"  desenvolvimento ({dev['n_trades']} trades): "
          f"retorno {_fmt(dev['total_return'])} | PF "
          f"{_fmt(dev['profit_factor'], 2)} | expectância "
          f"{_fmt(dev['expectancy'], 4)} | DD {_fmt(dev['max_drawdown'], 4)} "
          f"| Calmar {_fmt(dev['calmar_ratio'], 2)} | vs B&H diluído "
          f"{_fmt(dev['outperformance_diluted'])} | tempo investido "
          f"{_fmt(dev['time_in_market'], 2)} | valor-p binomial "
          f"{_fmt(res['pvalue_raw'])} -> corrigido ×30 "
          f"{_fmt(res['pvalue_binomial_corrigido'])} (complementar)")
    r1 = res["r1"]
    if r1:
        print(f"  R1: expectância observada {_fmt(r1['observed_expectancy'], 4)} "
              f"| valor-p bruto {_fmt(r1['pvalue'], 4)} -> corrigido "
              f"{_fmt(r1['pvalue_corrigido'], 4)} (×30, m=15, decisivo) | "
              f"m=1 {_fmt(r1['pvalue_corrigido_m1'], 4)} "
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


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Execução da EXP-2 — TrendRSI-Breakout V2 "
                    "(caminho guardado do holdout, H1/P-38).")
    parser.add_argument(
        "--sessao", required=True,
        help="arquivo JSON com a HoldoutSession mintada por "
             "mint_holdout_session para trend_rsi:BTC:1h (sem ela, o "
             "script recusa-se a rodar)")
    args = parser.parse_args(argv)
    session = carregar_sessao(args.sessao)
    # Fluxo mint→load→bind (Wave 2c, item 3): a sessão chega NÃO
    # VINCULADA; o carregamento + vínculo devolve a sessão vinculada,
    # de onde vêm os índices de desenvolvimento.
    df, manifest, session = carregar_serie_guardada_com_vinculo(
        "coinbase", "BTC", "1h", session)
    # Índices de desenvolvimento vindos DA SESSÃO (nunca divididos
    # aqui — o chamador não divide a série por conta própria).
    dev_start_idx = session.dev_start_idx
    dev_end_idx = session.dev_end_idx
    # I-71: a comprovação de warm-up roda SÓ sobre o desenvolvimento
    # (as últimas 200 linhas avaliadas são do desenvolvimento, não
    # do holdout).
    warmup_proof = verify_warmup(df.iloc[:dev_end_idx], WARM_UP,
                                 evaluated_rows=200, tol=1e-6)
    print(f"warm-up 250: comprovado {warmup_proof['ok']} "
          f"(erro máx {warmup_proof['max_error']:.2e}, tol 1e-6)")
    print(f"desenvolvimento "
          f"{df['timestamp'].iloc[dev_start_idx].date()} a "
          f"{df['timestamp'].iloc[dev_end_idx - 1].date()} "
          f"({dev_end_idx - dev_start_idx} linhas)")
    print("holdout: FECHADO — não avaliado neste passo")
    wf_df = prepare_segment(df, dev_start_idx, dev_end_idx, WARM_UP)
    v1 = evaluate_strategy("TrendRSI v1", trend_rsi_signals, df,
                           dev_start_idx, dev_end_idx, wf_df, 0)
    v2 = evaluate_strategy("TrendRSI-Breakout V2", v2_signals, df,
                           dev_start_idx, dev_end_idx, wf_df, 1)
    _print_strategy("TrendRSI v1 (linha de base)", v1)
    _print_strategy("TrendRSI-Breakout V2", v2)
    print("\n===== Critérios de aprovação (§5 da proposta) =====")
    checks = check_criteria(v2, v1)
    all_pass = True
    for label, passed, detail, decisivo in checks:
        marca = ("OK" if passed else "FALHOU") if decisivo else "INFO"
        print(f"  [{marca}] {label}: {detail}")
        if decisivo:
            all_pass = all_pass and passed
    overall = ("APROVADA PARA SOLICITAR O HOLDOUT"
               if all_pass else "DESCARTADA")
    print(f"\nVeredito da EXP-2: {overall} "
          f"(veredito do walk-forward: {v2['verdict']})")
    out = {"experiment": "EXP-2 TrendRSI-Breakout V2",
           "hypothesis_doc": "docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md",
           "asset": "BTC", "timeframe": "1h", "source": "coinbase",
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
                       "rows": len(df) - dev_end_idx},
           "sessao": {"session_id": session.session_id,
                      "approval_id": session.approval_id,
                      "candidate": session.candidate},
           "familia": {"m_decisivo": FAMILY_M_DECISIVO,
                       "m_pre_registro": FAMILY_M_PRE_REGISTRO,
                       "fator_decisivo": 2 * FAMILY_M_DECISIVO,
                       "regra": "R1 corrigido min(1, p·2·m); binomial "
                                "complementar ×2m (BIN-1/P-26)"},
           "costs": {"fee_pct": FEE, "slippage_bps": SLIP_BPS},
           "strategies": {"TrendRSI v1": v1, "TrendRSI-Breakout V2": v2},
           "criteria": [{"criterion": label, "passed": passed,
                         "detail": detail, "decisivo": decisivo}
                        for label, passed, detail, decisivo in checks],
           "verdict": overall}
    out_path = Path("storage/reports") / (
        f"exp2_{date.today().isoformat()}.json")
    out_path.write_text(json.dumps(_jsonable(out), indent=2),
                        encoding="utf-8")
    print(f"\nResultado salvo em {out_path}")
    print("Holdout: FECHADO — não avaliado neste passo.")


if __name__ == "__main__":
    main()
