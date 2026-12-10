"""Proteções de risco do ORION (Etapa 5).

Funções puras, uma por proteção. Cada uma responde a uma pergunta:
pode operar agora? Todas devolvem True quando está seguro operar
e False quando o sistema deve ficar de fora — com exceção de
check_stop_take, que diz o que fazer com uma posição aberta.

A regra fundamental do ORION está aqui: saber quando NÃO operar.

NaN em OHLC (correção pós-auditoria do Loide, autorizada pelo
Atlas): preço NaN nunca é tratado como "sem sinal" — é erro
explícito. Comparações com NaN dão False e um stop deixaria de
disparar sem aviso; falhar alto é mais seguro que perder um stop.
"""
import math

from .sizing import stop_price_for, take_price_for


def _raise_if_nan(value, name):
    """NaN explícito: falha alta em vez de ignorar o preço."""
    if value is not None and isinstance(value, float) and math.isnan(value):
        raise ValueError(f"NaN em {name} — stop/take sem preço válido")


def check_stop_take(entry_price, current_price, stop_loss_pct,
                    take_profit_pct):
    """Saída de uma posição aberta: 'STOP', 'TAKE' ou None.

    Usa o preço atual (ex.: close do candle). Para checar a mínima
    e a máxima do candle, use check_stop_take_ohlc.
    """
    if entry_price is None or entry_price <= 0:
        return None
    _raise_if_nan(entry_price, "entry_price")
    if current_price is None:
        return None
    _raise_if_nan(current_price, "current_price")
    if current_price <= stop_price_for(entry_price, stop_loss_pct):
        return "STOP"
    if current_price >= take_price_for(entry_price, take_profit_pct):
        return "TAKE"
    return None


def check_stop_take_ohlc(entry_price, low, high, stop_loss_pct,
                         take_profit_pct, open_price=None):
    """Saída checando mínima e máxima do candle.

    Retorna ('STOP', preço_de_saída) ou ('TAKE', preço_de_saída).
    Se mínima e máxima atingirem os dois limites no mesmo candle,
    o stop tem prioridade (saída conservadora).
    Gap (correção da EXP-0): quando a abertura já está além do
    limite, o preço de saída é a abertura — o primeiro preço
    disponível no candle. Executar no preço do stop num gap seria
    otimista: aquele preço nunca existiu no candle. A mesma regra
    vale para o take (abertura acima do take → saída na abertura).
    Sem `open_price`, mantém o comportamento antigo (saída no limite).
    NaN em qualquer preço (entrada, abertura, mínima ou máxima) é
    erro explícito (ValueError) — nunca "sem saída" silencioso.
    """
    if entry_price is None or entry_price <= 0:
        return None, None
    _raise_if_nan(entry_price, "entry_price")
    _raise_if_nan(open_price, "open_price")
    _raise_if_nan(low, "low")
    _raise_if_nan(high, "high")
    stop = stop_price_for(entry_price, stop_loss_pct)
    take = take_price_for(entry_price, take_profit_pct)
    if open_price is not None:
        if open_price <= stop:
            return "STOP", open_price
        if open_price >= take:
            return "TAKE", open_price
    if low is not None and low <= stop:
        return "STOP", stop
    if high is not None and high >= take:
        return "TAKE", take
    return None, None


def check_daily_loss(daily_pnl, capital_start_of_day, max_daily_loss_pct):
    """True se a perda do dia ainda está dentro do limite.

    daily_pnl é o resultado realizado do dia (negativo = perda).
    No limite exato, bloqueia (perda >= limite).
    """
    if capital_start_of_day is None or capital_start_of_day <= 0:
        return False
    limit = float(capital_start_of_day) * float(max_daily_loss_pct)
    return float(daily_pnl) > -limit


def check_drawdown(equity, peak, max_drawdown_pct):
    """True se o drawdown atual está dentro do limite."""
    if peak is None or peak <= 0:
        return False
    if equity is None:
        return False
    drawdown = (float(peak) - float(equity)) / float(peak)
    return drawdown < float(max_drawdown_pct)


def check_exposure(current_exposure_value, new_position_value, capital,
                   max_exposure_pct):
    """True se a nova posição cabe na exposição máxima."""
    if capital is None or capital <= 0:
        return False
    total = float(current_exposure_value) + float(new_position_value)
    return total <= float(capital) * float(max_exposure_pct)


def check_open_positions(n_open, max_open_positions):
    """True se ainda cabe mais uma posição aberta."""
    return int(n_open) < int(max_open_positions)
