"""Dimensionamento de posição do ORION (Etapa 5).

Regra: risco fixo por operação. O tamanho da posição é calculado
para que, se o stop-loss for atingido, a perda seja exatamente o
risco configurado (fração do capital). Nunca opera sem stop válido:
stop maior ou igual à entrada devolve tamanho zero — ficar de fora
é a resposta certa quando não há stop.

Exposição: o valor da posição nunca passa de max_exposure_pct do
capital, mesmo que o risco permita uma posição maior.
"""


def stop_price_for(entry_price, stop_loss_pct):
    """Preço do stop-loss a partir da entrada e do percentual."""
    if entry_price is None or entry_price <= 0:
        return 0.0
    return float(entry_price) * (1 - float(stop_loss_pct))


def take_price_for(entry_price, take_profit_pct):
    """Preço do take-profit a partir da entrada e do percentual."""
    if entry_price is None or entry_price <= 0:
        return 0.0
    return float(entry_price) * (1 + float(take_profit_pct))


def risk_amount(capital, risk_pct):
    """Valor em moeda arriscado por operação."""
    if capital is None or capital <= 0 or risk_pct is None or risk_pct <= 0:
        return 0.0
    return float(capital) * float(risk_pct)


def position_size(capital, entry_price, stop_price, risk_pct,
                  max_exposure_pct=1.0):
    """Quantidade (em unidades do ativo) para o risco configurado.

    Retorna 0,0 quando não há como operar com risco definido:
    capital, preço ou stop inválidos, ou stop >= entrada.
    """
    if capital is None or capital <= 0:
        return 0.0
    if entry_price is None or entry_price <= 0:
        return 0.0
    if stop_price is None or stop_price <= 0:
        return 0.0
    risk_per_unit = float(entry_price) - float(stop_price)
    if risk_per_unit <= 0:
        return 0.0
    size = risk_amount(capital, risk_pct) / risk_per_unit
    max_value = float(capital) * float(max_exposure_pct)
    size = min(size, max_value / float(entry_price))
    return max(0.0, size)


def position_size_by_pct(capital, entry_price, risk_pct, stop_loss_pct,
                         max_exposure_pct=1.0):
    """Mesma regra, informando o stop em percentual em vez de preço."""
    stop = stop_price_for(entry_price, stop_loss_pct)
    return position_size(capital, entry_price, stop, risk_pct,
                         max_exposure_pct)
