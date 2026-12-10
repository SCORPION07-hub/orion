"""Limites de risco do ORION (Etapa 5).

Todos os limites são configuráveis — os valores abaixo são padrões
iniciais conservadores, não regras universais. Ajuste conforme o
perfil de risco definido pelo Atlas.

- max_risk_per_trade: fração do capital arriscada por operação
  (perda máxima se o stop-loss for atingido). Padrão 1%.
- max_daily_loss: perda realizada máxima no dia, em fração do
  capital do início do dia. Atingiu, o dia fecha. Padrão 2%.
- stop_loss_pct: queda do preço de entrada que dispara a saída.
  Padrão 2%.
- take_profit_pct: alta do preço de entrada que realiza o lucro.
  Padrão 4%.
- max_exposure: fração máxima do capital em posições abertas ao
  mesmo tempo. Padrão 100% (todo o capital pode estar exposto,
  dividido entre as posições).
- max_drawdown: queda máxima da equity em relação ao pico, em
  fração. Atingiu, novas operações são bloqueadas até recuperar.
  Padrão 10%.
- max_open_positions: número máximo de posições abertas ao mesmo
  tempo. Padrão 3.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class RiskLimits:
    max_risk_per_trade: float = 0.01
    max_daily_loss: float = 0.02
    stop_loss_pct: float = 0.02
    take_profit_pct: float = 0.04
    max_exposure: float = 1.0
    max_drawdown: float = 0.10
    max_open_positions: int = 3

    def __post_init__(self):
        fractions = {
            "max_risk_per_trade": self.max_risk_per_trade,
            "max_daily_loss": self.max_daily_loss,
            "stop_loss_pct": self.stop_loss_pct,
            "take_profit_pct": self.take_profit_pct,
            "max_exposure": self.max_exposure,
            "max_drawdown": self.max_drawdown,
        }
        for name, value in fractions.items():
            if not isinstance(value, (int, float)) or not 0 < value <= 1:
                raise ValueError(f"{name} deve estar entre 0 (excluso) e 1")
        if not isinstance(self.max_open_positions, int) \
                or self.max_open_positions < 1:
            raise ValueError("max_open_positions deve ser inteiro >= 1")
