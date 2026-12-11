"""Gerenciamento de risco do ORION — Etapa 5.

STATUS: INTEGRADO (I-09, Wave 3/4, D-X8).

O módulo é a autoridade única de dimensionamento com gate de
risco: ``RiskManager.plan_position`` decide tamanho E bloqueio num
só chamado, e ``position_size`` devolve 0,0 enquanto o circuito
estiver acionado (I-35). O chamador real é ``scripts/risk_demo.py``
(simulação com o RiskManager — a demonstração prova que o bloqueio
por drawdown bloqueia de fato: com o pico persistido entre dias, o
DD fica no limite + a perda máxima de uma operação em aberto).

A causa raiz do I-35 era dupla — e as duas foram corrigidas:
1. ``position_size()`` não consultava o bloqueio (devolvia tamanho
   > 0 com o circuito acionado). Corrigido: 0,0 quando bloqueado.
2. A demonstração chamava ``reset_day(capital=equity)`` TODOS os
   dias, o que reiniciava o pico na equity corrente e liberava o
   bloqueio por drawdown diariamente — o limite de 10% só valia
   intraday, onde o stop de 2% o tornava inalcançável, e o DD
   acumulou 58,43% entre dias. Corrigido: a demo chama
   ``reset_day()`` sem capital (só zera a perda diária); o pico
   persiste e o bloqueio por drawdown engaja. ``reset_day(capital)``
   continua existindo com a semântica documentada (aceitar a perda
   e reiniciar a base) — é decisão explícita do chamador, nunca
   rotina diária.

Semântica do limite (explícita, não afrouxada): o bloqueio veta
NOVAS entradas; a posição já aberta continua gerida por stop/take.
O DD realizado pode exceder o limite nominal pela perda limitada
da operação em aberto (risco 1%/trade) — o limite é um portão de
entrada, não um teto rígido sobre a curva de equity.

Fronteira honesta: o caminho do motor (``learning/simulation.py``)
ainda NÃO consulta o risk/ — fiar o seletor/lab no RiskManager é
decisão de desenho (muda o comportamento do motor) fora do escopo
de correção de defeito, e ``learning/simulation.py`` não é arquivo
desta onda. A integração pousada aqui é manager + chamador real
(demo) + testes; o motor segue decidindo sem risk até decisão do
Atlas/coordenador. Não finja que o motor usa o risk.
"""
from .guards import (
    check_daily_loss,
    check_drawdown,
    check_exposure,
    check_open_positions,
    check_stop_take,
    check_stop_take_ohlc,
)
from .limits import RiskLimits
from .manager import RiskManager
from .sizing import (
    position_size,
    position_size_by_pct,
    risk_amount,
    stop_price_for,
    take_price_for,
)

# I-09 (D-X8): integrado — o flag de dormência foi removido quando a
# integração pousou. Não há ativação automática em produção.
STATUS = "integrado"

__all__ = [
    "STATUS",
    "RiskLimits", "RiskManager",
    "position_size", "position_size_by_pct", "risk_amount",
    "stop_price_for", "take_price_for",
    "check_stop_take", "check_stop_take_ohlc", "check_daily_loss",
    "check_drawdown", "check_exposure", "check_open_positions",
]
