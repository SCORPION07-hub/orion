"""Sensibilidade a custos — COST-1/U03 (Fase 3, Etapa 1, W1-B2).

Roda o lab (`learning.lab.run_experiment`, sem modificá-lo) com
três cenários de custo e compara os vereditos por avaliação:

- ``base`` — custos da versão vigente, por mercado (P-20);
- ``estresse_x1_5`` — A6: custos ×1,5 (P-19);
- ``zero`` — custos congelados em zero (referência sem custos).

Regras (P-19/P-20, com as correções E5 da revisão):

- **E5 — A6 por mercado:** o ×1,5 é aplicado separadamente a
  ``fee_pct`` e a ``slippage_bps`` da versão de custos vigente de
  cada mercado — nunca os números literais de cripto (0,15%/lado +
  7,5 bps) aplicados a B3/FIIs. Base cripto: 0,1%/lado + 5 bps;
  base B3/FIIs: 0,05%/lado + 10 bps (emolumentos ~0,03% + margem);
  estresse B3/FIIs: 0,075%/lado + 15 bps.
- **Identidade preservada:** cada cenário é um experimento distinto
  (identidade determinística cobre os custos); a rodada NUNCA muta
  o experimento base — o cenário ``base`` mantém o mesmo
  ``experiment_id`` de uma execução isolada com a mesma
  configuração.
- **Slippage 10 bps é hipótese documentada, não número medido**
  (P-20, decisão 9 contestada-parcial): o passo de medição do
  spread médio observado nas séries está registrado como
  pendência pré-congelamento (`SPREAD_MEASUREMENT_PENDING`).

O módulo também oferece o recomputo de PF a partir de trades
gravados (`pf_from_gross_returns`), usado para medir a
dependência de veredito nas 15 avaliações históricas sem
reexecutar o lab sobre elas (os manifestos de dados não são
persistidos — T1 — e a reexecução exata não é reconstruível a
partir do banco). O recomputo é uma aproximação linear declarada:
cada trade perde ``2 × (fee + slippage)`` por ida-e-volta sobre o
capital de entrada, a partir do retorno bruto gravado.
"""
from dataclasses import replace as _replace_config

from core.contracts import Costs
from core.governance import authorize
from learning.lab import LabConfig, run_experiment
from learning.selector import pf_passes
from strategies.metrics import profit_factor_stressed

__all__ = [
    "STRESS_MULTIPLIER",
    "SPREAD_MEASUREMENT_PENDING",
    "BASE_COSTS",
    "base_costs_for",
    "stressed_costs",
    "zero_costs",
    "a6_verdict",
    "verdict_depends_on_costs",
    "pf_from_gross_returns",
    "run_cost_sensitivity",
]

# Multiplicador A6 (P-19): robustez a custos.
STRESS_MULTIPLIER = 1.5

# PENDÊNCIA PRÉ-CONGELAMENTO (P-20): o slippage de 10 bps para
# B3/FIIs é hipótese de trabalho documentada — "conservador" sem
# número medido. Antes do congelamento, medir o spread médio
# observado nas séries (sem fonte, não há como afirmar que 10 bps
# é conservador). Nenhum veredito desta rodada depende dessa
# medição: a sensibilidade varia os custos, não os valida.
SPREAD_MEASUREMENT_PENDING = (
    "medir o spread médio observado nas séries antes do "
    "congelamento (P-20); slippage 10 bps é hipótese, não medição")

# Custos-base por mercado (P-20). Cripto: 0,1%/lado + 5 bps (custo
# histórico do lab). B3/FIIs: 0,05%/lado + 10 bps (emolumentos
# ~0,03% verificados com a tabela B3 + margem; slippage 10 bps
# como hipótese — ver SPREAD_MEASUREMENT_PENDING).
BASE_COSTS = {
    "cripto": Costs(fee_pct=0.001, slippage_bps=5.0),
    "b3": Costs(fee_pct=0.0005, slippage_bps=10.0),
    "fii": Costs(fee_pct=0.0005, slippage_bps=10.0),
}

_MARKET_ALIASES = {
    "btc": "cripto", "eth": "cripto", "cripto": "cripto",
    "crypto": "cripto", "petr4": "b3", "vale3": "b3", "b3": "b3",
    "hglg11": "fii", "mxrf11": "fii", "fii": "fii", "fiis": "fii",
}


def base_costs_for(market):
    """Custos-base da versão vigente para o mercado/símbolo."""
    key = _MARKET_ALIASES.get(str(market).strip().lower())
    if key is None:
        raise ValueError(f"mercado desconhecido para custos: {market!r}")
    return BASE_COSTS[key]


def stressed_costs(costs, multiplier=STRESS_MULTIPLIER):
    """Custos ×multiplicador (A6), por mercado (E5): taxa e
    slippage multiplicados separadamente, nunca números literais
    de outro mercado."""
    return Costs(fee_pct=costs.fee_pct * multiplier,
                 slippage_bps=costs.slippage_bps * multiplier)


def zero_costs():
    """Custos congelados em zero (cenário de referência)."""
    return Costs(fee_pct=0.0, slippage_bps=0.0)


def a6_verdict(pf_stress, n_trades):
    """A6: PF > 1 com custos ×1,5.

    Regra única de PF (P-19, `learning.selector.pf_passes`): PF
    finito ``> 1``; PF ``inf`` (sem perdas observadas) não passa
    sozinho — exige n >= 30; PF ``None`` (sem trades) nunca passa
    (fail-closed).
    """
    return pf_passes(pf_stress, n_trades, 1.0)


def _criterion2_passes(pf, n_trades):
    """Critério 2 do seletor (PF > 1,2), com a regra PF-inf (P-19):
    ``inf`` só passa com n >= 30 e registro explícito de 'sem
    perdas observadas' (o registro vive nos motivos do seletor)."""
    return pf_passes(pf, n_trades, 1.2)


def verdict_depends_on_costs(pf_by_scenario, n_trades):
    """O veredito (leitura por PF) depende do cenário de custos?

    Compara a leitura base (critério 2: PF > 1,2) com a leitura
    sob estresse (A6: PF > 1 com ×1,5). ``True`` quando discordam
    — a aprovação dependeria da hipótese exata de custos.
    """
    base = _criterion2_passes(pf_by_scenario.get("base"), n_trades)
    stress = a6_verdict(pf_by_scenario.get("estresse_x1_5"), n_trades)
    return base != stress


def pf_from_gross_returns(trades, fee_pct, slippage_bps):
    """PF recomputado a partir dos retornos brutos gravados.

    Delega para a definição canônica
    (``strategies/metrics.profit_factor_stressed``): aproximação
    linear declarada — cada trade tem retorno líquido
    ``return_gross - 2*fee - 2*slip`` e PnL ``entry_capital *
    retorno líquido`` (sem capital, peso 1). Semântica canônica
    de PF (PF-3): ``None`` sem trades, ``inf`` sem perdas. Nunca
    lê o banco — só os trades passados.
    """
    return profit_factor_stressed(trades, fee_pct, slippage_bps)


def run_cost_sensitivity(memory, hypothesis, df, signal_fn,
                        strategy_name, strategy_version, symbol,
                        timeframe, segment, base_config=None,
                        data_manifest=None, market="cripto",
                        r1_seed_offset=0, wf_override_synthetic=False):
    """Roda o lab nos três cenários de custo e compara vereditos.

    ``base_config`` é a configuração do cenário base (se None, o
    ``LabConfig`` padrão com os custos-base do mercado). Cada
    cenário roda `run_experiment` com sua própria configuração —
    três experimentos distintos, três ids; o base mantém o id de
    uma execução isolada. Grava na ``memory`` passada (o chamador
    usa cópia /tmp para medições; testes usam memória temporária).

    Governança (D-X7, Wave 2b): antes do primeiro cenário, a
    rodada autoriza a hipótese que executa (escopo
    ``experimento``, ``action_id="experimento:<hypothesis_id>"``)
    — uma aprovação cobre os três cenários (mesma hipótese). Sem
    atalho, sem aprovação genérica; o gate do laboratório
    continua imposto. Proveniência (Wave 2c, item 1): a decisão é
    do coordenador sob a D-X7 (autorização geral do Kauã de
    10/12/2026, 19:09) — ``decided_by`` registra a D-X7, nunca o
    Kauã como decisor direto de cada execução. ``wf_override_synthetic`` (E2/D-X6) é o
    override explícito para tamanhos fora do par congelado,
    repassado aos três cenários.

    Devolve ``{"cenarios": {nome: resultado do lab}, "a6": bool,
    "depende": bool, "base": resultado do cenário base}``.
    """
    # D-X7: autorizar a hipótese executada, antes de qualquer
    # cálculo ou escrita do laboratório. Proveniência (Wave 2c,
    # item 1): a decisão é do COORDENADOR sob a D-X7 (autorização
    # geral do Kauã de 10/12/2026, 19:09) — ``decided_by`` registra
    # a D-X7, nunca o Kauã como decisor direto de cada execução.
    authorize(
        memory, "experimento", "sensibilidade_custos",
        "coordenador (D-X7)",
        evidence_refs=("docs/DECISOES_FASE3_EXECUCAO.md (D-X7)",),
        action_id=f"experimento:{hypothesis.hypothesis_id}")
    base_costs = base_costs_for(market)
    cfg = base_config or LabConfig(
        fee_pct=base_costs.fee_pct,
        slippage_bps=base_costs.slippage_bps)
    scenarios = {
        "base": Costs(fee_pct=cfg.fee_pct,
                      slippage_bps=cfg.slippage_bps),
        "estresse_x1_5": stressed_costs(Costs(
            fee_pct=cfg.fee_pct, slippage_bps=cfg.slippage_bps)),
        "zero": zero_costs(),
    }
    results = {}
    for name, costs in scenarios.items():
        scenario_cfg = _replace_config(
            cfg, fee_pct=costs.fee_pct,
            slippage_bps=costs.slippage_bps)
        results[name] = run_experiment(
            memory=memory, hypothesis=hypothesis, df=df,
            signal_fn=signal_fn, strategy_name=strategy_name,
            strategy_version=strategy_version, symbol=symbol,
            timeframe=timeframe, segment=segment,
            config=scenario_cfg, data_manifest=data_manifest,
            r1_seed_offset=r1_seed_offset,
            wf_override_synthetic=bool(wf_override_synthetic))
    pf_by_scenario = {name: res["profit_factor"]
                      for name, res in results.items()}
    n_trades = results["base"]["n_trades"]
    return {
        "cenarios": results,
        "a6": a6_verdict(pf_by_scenario["estresse_x1_5"], n_trades),
        "depende": verdict_depends_on_costs(pf_by_scenario, n_trades),
        "base": results["base"],
    }
