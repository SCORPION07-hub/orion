"""Métricas estatísticas do ORION (Etapa 3 — walk-forward).

Só matemática, sem dados e sem execução. Todas as funções são puras
e determinísticas, para resultados reproduzíveis.

- Sharpe: retorno médio por período dividido pelo desvio-padrão
  amostral dos retornos por período. Anualiza só quando
  `periods_per_year` é informado (ex.: 252 para diário, 8760 para
  horário). Sem ele, o valor é por período.
- Sortino: igual ao Sharpe, mas o denominador é o desvio dos
  retornos negativos (downside deviation) em relação ao alvo.
- Profit Factor: soma dos lucros em moeda dividida pela soma dos
  prejuízos em moeda (valor absoluto). Sem trades, None. Só lucros
  e nenhum prejuízo, infinito. Esta é a definição CANÔNICA de PF
  (PF-3, P-19) — a mesma usada por ``learning/engine._cell`` e
  ``learning/selector._regime_stats``. PF ``inf`` (sem perdas
  observadas) NÃO passa sozinho no critério 2 do seletor: sem
  perdas observadas não é evidência (ver ``pf_passes``).
- Expectância: retorno médio por trade. `expectancy_value` é o
  lucro/prejuízo médio por trade em moeda.
- Drawdown máximo: maior queda do pico ao vale da equity.
- Intervalo de confiança da taxa de acerto: intervalo de Wilson
  (adequado para amostras pequenas). Sem trades, None.
- CAGR e Calmar (EXP-0): CAGR anualizado a partir do retorno
  total e do número de períodos; Calmar = CAGR / |drawdown máximo|,
  ambos em MTM (M-27, D-X9: o numerador usa o retorno marcado a
  mercado, não o pós-liquidação). Drawdown zero é indefinido
  (None), nunca infinito.
- B&H diluído (EXP-1, plano §2.3): retorno do ativo só nos períodos
  em que a estratégia estava investida, sem custos; e tempo investido.
- Correção de múltiplas tentativas (EXP-1, plano §2.4): valor-p
  binomial unilateral, Bonferroni, Holm-Bonferroni e nível de IC
  corrigido. O valor-p binomial é métrica complementar — nunca
  critério de aprovação (BIN-1, P-26; ver ``BINOMIAL_LABEL``).
- `compute_metrics` junta tudo a partir de um resultado de
  `run_backtest`, incluindo a comparação com buy-and-hold.
"""
import math
import statistics

_Z_95 = 1.96

# Rótulo canônico da quarentena BIN-1 (P-26): o binomial é métrica
# complementar — nunca critério de aprovação. Nenhum caminho
# decisório pode lê-lo (guarda em `learning/selector.py`).
BINOMIAL_LABEL = "métrica complementar — nunca critério de aprovação"


def period_returns(equity):
    """Retornos por período a partir da curva de equity."""
    if not equity or len(equity) < 2:
        return []
    out = []
    for prev, cur in zip(equity, equity[1:]):
        if prev and prev > 0:
            out.append(cur / prev - 1)
    return out


def sharpe_ratio(returns, risk_free_rate=0.0, periods_per_year=None):
    """Sharpe dos retornos por período. None sem variância ou dados."""
    excess = [r - risk_free_rate for r in returns]
    if len(excess) < 2:
        return None
    vol = statistics.stdev(excess)
    if vol == 0:
        return None
    sharpe = statistics.mean(excess) / vol
    if periods_per_year:
        sharpe *= math.sqrt(periods_per_year)
    return sharpe


def sortino_ratio(returns, target=0.0, periods_per_year=None):
    """Sortino: média acima do alvo / desvio dos retornos negativos."""
    if len(returns) < 2:
        return None
    downside = math.sqrt(
        sum(min(0.0, r - target) ** 2 for r in returns) / len(returns)
    )
    if downside == 0:
        return None
    sortino = (statistics.mean(returns) - target) / downside
    if periods_per_year:
        sortino *= math.sqrt(periods_per_year)
    return sortino


def _trade_pnls(trades):
    """Lucro/prejuízo em moeda por trade (usa capital de entrada/saída)."""
    pnls = []
    for t in trades:
        if "entry_capital" in t and "exit_capital" in t:
            pnls.append(t["exit_capital"] - t["entry_capital"])
        else:
            pnls.append(t["return"])
    return pnls


def profit_factor_from_pnls(pnls):
    """PF canônico a partir de uma lista de PnLs em moeda (SEL-PF).

    ÚNICA definição de PF por regime/célula (P-19/PF-3): soma dos
    PnLs positivos / soma dos módulos dos negativos. ``None`` sem
    trades (lista vazia ou só zeros); ``inf`` sem prejuízos e com
    ganhos. Usada por ``profit_factor`` (aqui), por
    ``learning/engine._cell`` e por ``learning/selector._regime_stats``
    — as três camadas concordam sobre o mesmo número; somar
    ``return_net`` (percentual) em vez de PnL em moeda era a causa
    da divergência 1,28 vs 1,12 (SEL-PF).
    """
    pnls = list(pnls)
    if not pnls:
        return None
    gains = sum(p for p in pnls if p > 0)
    losses = sum(-p for p in pnls if p < 0)
    if losses == 0:
        return float("inf") if gains > 0 else None
    return gains / losses


def profit_factor(trades):
    """Lucros / prejuízos em moeda. None sem trades; inf sem prejuízos."""
    if not trades:
        return None
    return profit_factor_from_pnls(_trade_pnls(trades))


def profit_factor_stressed(trades, fee_pct, slippage_bps):
    """PF recomputado com custos (A6, COST-1/U03).

    Aproximação linear declarada (a mesma de
    ``learning/sensitivity.pf_from_gross_returns``, que delega para
    cá): cada trade tem retorno líquido ``return_gross - 2*fee -
    2*slip`` e PnL ``entry_capital * retorno líquido`` (sem capital,
    peso 1). Semântica canônica de PF (PF-3): ``None`` sem trades,
    ``inf`` sem perdas. Nunca lê o banco — só os trades passados.
    """
    trades = list(trades)
    if not trades:
        return None
    slip = float(slippage_bps) / 10000.0
    round_trip = 2.0 * (float(fee_pct) + slip)
    pnls = []
    for trade in trades:
        gross = trade["return_gross"]
        capital = trade.get("entry_capital") or 1.0
        pnls.append(capital * (gross - round_trip))
    return profit_factor_from_pnls(pnls)


def expectancy(trades):
    """Retorno médio por trade. None sem trades."""
    if not trades:
        return None
    return statistics.mean([t["return"] for t in trades])


def expectancy_value(trades):
    """Lucro/prejuízo médio por trade em moeda. None sem trades."""
    if not trades:
        return None
    return statistics.mean(_trade_pnls(trades))


def max_drawdown(equity):
    """Maior queda do pico ao vale da equity (fração, ex.: 0,10 = 10%)."""
    if not equity:
        return 0.0
    peak = equity[0]
    max_dd = 0.0
    for value in equity:
        peak = max(peak, value)
        if peak > 0:
            max_dd = max(max_dd, (peak - value) / peak)
    return max_dd


def win_rate_ci(wins, n_trades, confidence=0.95):
    """Intervalo de Wilson (lower, upper) para a taxa de acerto."""
    if not n_trades:
        return None
    if not 0 < confidence < 1:
        raise ValueError("confidence deve estar entre 0 e 1")
    z = statistics.NormalDist().inv_cdf((1 + confidence) / 2)
    n = float(n_trades)
    p = wins / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cagr(total_return, n_periods, periods_per_year):
    """CAGR a partir do retorno total. None sem períodos ou com ruína.

    Convenção (correção pós-auditoria do Loide, autorizada pelo
    Atlas): cada intervalo entre dois pontos da equity é um período;
    com N pontos há N-1 intervalos, então anos =
    (n_periods - 1) / periods_per_year. Capital zerado ou negativo
    não tem CAGR definido.
    """
    if not n_periods or not periods_per_year:
        return None
    if n_periods <= 1 or periods_per_year <= 0:
        return None
    years = (n_periods - 1) / float(periods_per_year)
    if years <= 0:
        return None
    base = 1.0 + float(total_return)
    if base <= 0:
        return None
    return base ** (1.0 / years) - 1.0


def calmar_ratio(result, periods_per_year):
    """Calmar = CAGR / |drawdown máximo| — base MTM consistente.

    Drawdown zero é indefinido (None), nunca infinito. Sem
    periods_per_year, sem CAGR — também None.

    Base (M-27, D-X9): numerador E denominador em MTM — Calmar
    padrão. O numerador é o CAGR do retorno marcado a mercado
    (``final_capital_mark_to_market / initial_capital - 1``, o
    último ponto da curva de equity) e o denominador é o drawdown
    máximo da MESMA curva de equity. A mistura anterior (numerador
    pós-liquidação, denominador MTM) media, no cenário de teste
    com posição aberta no fim, 0,25 em vez de 0,50 — o efeito é
    o custo de liquidação entrando só no numerador.

    Dicts legados sem os campos MTM (``final_capital_mark_to_market``
    / ``initial_capital``) usam o ``total_return`` como fallback
    documentado — sem eles não há como expressar o retorno MTM.
    O caminho de produção (``run_backtest`` → ``compute_metrics``)
    sempre carrega os campos MTM.
    """
    dd = result.get("max_drawdown")
    if dd is None or dd == 0:
        return None
    equity = result.get("equity") or []
    if ("final_capital_mark_to_market" in result
            and result.get("initial_capital")):
        mtm_return = (result["final_capital_mark_to_market"]
                      / result["initial_capital"] - 1)
    else:
        mtm_return = result.get("total_return", 0.0)
    c = cagr(mtm_return, len(equity), periods_per_year)
    if c is None:
        return None
    return c / abs(dd)


def diluted_buy_and_hold(trades):
    """B&H diluído (plano §2.3): R_dil = ∏(1 + return_gross_k) − 1.

    É o retorno de manter o ativo só nos períodos em que a estratégia
    estava investida, sem custos. Os preços são os closes brutos das
    linhas de execução (return_gross de cada trade); períodos fora do
    mercado contribuem com fator 1. Sem trades, 0.0 (nunca investido).
    """
    if not trades:
        return 0.0
    factor = 1.0
    for t in trades:
        factor *= (1 + t["return_gross"])
    return factor - 1.0


def time_in_market(trades, n_evaluated):
    """Tempo investido T = linhas com posição aberta / linhas avaliadas.

    Linhas investidas por trade = exit_idx − entry_idx. Sem trades,
    0.0. Sem índices nos trades ou sem linhas avaliadas, None.
    """
    if not n_evaluated:
        return None
    if not trades:
        return 0.0
    if any("entry_idx" not in t or "exit_idx" not in t for t in trades):
        return None
    invested = sum(t["exit_idx"] - t["entry_idx"] for t in trades)
    return invested / float(n_evaluated)


def binomial_pvalue(wins, n_trades, p0=0.5):
    """Valor-p binomial unilateral: P(X >= wins) sob Binomial(n, p0).

    H0: p <= p0 (padrão 0,5). None sem trades.

    Rótulo canônico (BIN-1, P-26):
    métrica complementar — nunca critério de aprovação.
    Limitação do nulo 50%: win rate e expectância se
    desacoplam com payoff assimétrico (60 vitórias de +1% e 40
    derrotas de −3% dão expectância −0,6%/trade com p = 0,0284) e
    drift de alta infla win rate de longs aleatórios. Nenhuma
    hipótese nula alternativa foi proposta ou validada — o gap
    permanece aberto e documentado; não se inventa um nulo aqui.
    Nenhum caminho decisório lê este valor (guarda de leitura em
    `learning/selector.py`).
    """
    if not n_trades:
        return None
    if wins < 0 or wins > n_trades:
        raise ValueError("wins deve estar entre 0 e n_trades")
    if not 0 < p0 < 1:
        raise ValueError("p0 deve estar entre 0 e 1")
    total = 0.0
    for k in range(wins, n_trades + 1):
        total += (math.comb(n_trades, k) * (p0 ** k)
                  * ((1 - p0) ** (n_trades - k)))
    return min(1.0, total)


def bonferroni_adjust(p, m):
    """Bonferroni: p_adj = min(1, p · m). None sem valor-p."""
    if p is None:
        return None
    if m is None or int(m) < 1:
        raise ValueError("m (tamanho da família) deve ser ao menos 1")
    return min(1.0, p * int(m))


def holm_adjust(p_values):
    """Holm-Bonferroni (verificação secundária).

    Ordena os valores-p, ajusta p_(i) por (m − i + 1), impõe
    monotonicidade e devolve na ordem original.
    """
    m = len(p_values)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, p_values[idx] * (m - rank))
        running_max = max(running_max, adj)
        adjusted[idx] = running_max
    return adjusted


def bonferroni_confidence(m, alpha=0.05):
    """Nível do IC corrigido por Bonferroni: 1 − alpha/m."""
    if m is None or int(m) < 1:
        raise ValueError("m (tamanho da família) deve ser ao menos 1")
    if not 0 < alpha < 1:
        raise ValueError("alpha deve estar entre 0 e 1")
    return 1 - alpha / int(m)


def compute_metrics(result, periods_per_year=None, risk_free_rate=0.0):
    """Todas as métricas a partir de um resultado de `run_backtest`."""
    equity = result.get("equity") or []
    returns = period_returns(equity)
    trades = result.get("trades") or []
    n_trades = result.get("n_trades", len(trades))
    wins = sum(1 for t in trades if t["return"] > 0)
    win_rate = result.get("win_rate")
    buy_hold = result.get("buy_and_hold_return", 0.0)
    buy_hold_diluted = diluted_buy_and_hold(trades)
    return {
        "initial_capital": result.get("initial_capital"),
        "final_capital": result.get("final_capital"),
        "total_return": result.get("total_return"),
        "total_return_gross": result.get("total_return_gross"),
        "total_fees": result.get("total_fees"),
        "n_trades": n_trades,
        "win_rate": win_rate,
        "win_rate_ci": win_rate_ci(wins, n_trades),
        "win_rate_pvalue": binomial_pvalue(wins, n_trades),
        # Rótulo da quarentena BIN-1 (P-26): o valor-p binomial é
        # métrica complementar — nunca critério de aprovação.
        "win_rate_pvalue_label": BINOMIAL_LABEL,
        "sharpe_ratio": sharpe_ratio(returns, risk_free_rate, periods_per_year),
        "sortino_ratio": sortino_ratio(returns, risk_free_rate, periods_per_year),
        "profit_factor": profit_factor(trades),
        "expectancy": expectancy(trades),
        "expectancy_value": expectancy_value(trades),
        "max_drawdown": max_drawdown(equity),
        "calmar_ratio": calmar_ratio(result, periods_per_year),
        "final_capital_mark_to_market": result.get(
            "final_capital_mark_to_market"),
        "liquidation_cost": result.get("liquidation_cost"),
        "warm_up": result.get("warm_up", 0),
        "buy_and_hold_return": buy_hold,
        "buy_and_hold_diluted": buy_hold_diluted,
        "time_in_market": time_in_market(trades, len(equity)),
        "outperformance": (result.get("total_return") or 0.0) - buy_hold,
        "outperformance_diluted": (result.get("total_return") or 0.0)
        - buy_hold_diluted,
    }
