"""Gerenciador de risco do ORION (Etapa 5).

Mantém o estado das proteções e decide quando operar. Não executa
operações reais: só autoriza, dimensiona e registra. O circuito
(bloqueio) tem dois motivos:

- Perda diária: bloqueia o resto do dia; `reset_day()` libera.
- Drawdown: bloqueia quando a equity cai além do limite em relação
  ao pico. Libera de duas formas: a equity recupera para dentro do
  limite, ou `reset_day(capital=nova_base)` aceita a perda e
  reinicia o pico a partir da nova base (o limite passa a valer
  sobre a nova base). Sem nova base, o bloqueio persiste — o
  sistema não volta a operar no prejuízo sem uma decisão explícita.

Enquanto bloqueado, `allow_new_trade` devolve False com o motivo.
Ficar de fora é o comportamento esperado, não um erro.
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
from .sizing import position_size_by_pct


class RiskManager:
    """Estado e decisão de risco para uma carteira (só análise)."""

    def __init__(self, limits=None, capital=10000.0):
        self.limits = limits or RiskLimits()
        if capital is None or float(capital) <= 0:
            raise ValueError("Capital inicial deve ser maior que zero")
        self.capital_start = float(capital)
        self.peak_equity = float(capital)
        self.daily_pnl = 0.0
        self.open_positions = 0
        self.exposure_value = 0.0
        self._blocked_daily = False
        self._blocked_drawdown = False

    @property
    def blocked_reason(self):
        """Motivo do bloqueio, ou None se liberado."""
        if self._blocked_drawdown:
            return "drawdown"
        if self._blocked_daily:
            return "daily_loss"
        return None

    @property
    def blocked(self):
        return self.blocked_reason is not None

    def allow_new_trade(self, position_value):
        """Pode abrir uma nova posição deste valor? (bool, motivo)."""
        if self.blocked_reason:
            return False, f"bloqueado: {self.blocked_reason}"
        if not check_open_positions(self.open_positions,
                                    self.limits.max_open_positions):
            return False, "limite de posições abertas"
        if not check_exposure(self.exposure_value, position_value,
                              self.capital_start, self.limits.max_exposure):
            return False, "limite de exposição"
        return True, ""

    def open_position(self, position_value):
        """Registra uma posição aberta. Devolve (True, '') ou (False, motivo)."""
        allowed, reason = self.allow_new_trade(position_value)
        if not allowed:
            return False, reason
        self.open_positions += 1
        self.exposure_value += float(position_value)
        return True, ""

    def close_position(self, position_value, pnl):
        """Registra o fechamento: libera exposição e soma o resultado do dia."""
        self.open_positions = max(0, self.open_positions - 1)
        self.exposure_value = max(0.0, self.exposure_value - float(position_value))
        self.daily_pnl += float(pnl)
        if not check_daily_loss(self.daily_pnl, self.capital_start,
                                self.limits.max_daily_loss):
            self._blocked_daily = True
        return self.blocked_reason

    def update_equity(self, equity):
        """Atualiza o pico e o bloqueio por drawdown. Devolve o motivo atual."""
        if equity is None:
            return self.blocked_reason
        self.peak_equity = max(self.peak_equity, float(equity))
        if check_drawdown(equity, self.peak_equity, self.limits.max_drawdown):
            self._blocked_drawdown = False
        else:
            self._blocked_drawdown = True
        return self.blocked_reason

    def reset_day(self, capital=None):
        """Novo dia: zera a perda diária e libera o bloqueio diário.

        Se `capital` for informado, ele vira a nova base: o pico é
        reiniciado para esse valor e o bloqueio por drawdown é
        liberado (a perda é aceita e o limite passa a valer sobre a
        nova base). Sem `capital`, o bloqueio por drawdown persiste
        até a equity recuperar.
        """
        self.daily_pnl = 0.0
        self._blocked_daily = False
        if capital is not None and float(capital) > 0:
            self.capital_start = float(capital)
            self.peak_equity = float(capital)
            self._blocked_drawdown = False

    def should_exit(self, entry_price, current_price):
        """'STOP', 'TAKE' ou None para uma posição aberta."""
        return check_stop_take(entry_price, current_price,
                               self.limits.stop_loss_pct,
                               self.limits.take_profit_pct)

    def should_exit_ohlc(self, entry_price, low, high, open_price=None):
        """('STOP'|'TAKE'|None, preço de saída) pela mínima/máxima.

        Com `open_price`, gap além do limite executa na abertura
        (correção da EXP-0).
        """
        return check_stop_take_ohlc(entry_price, low, high,
                                    self.limits.stop_loss_pct,
                                    self.limits.take_profit_pct,
                                    open_price=open_price)

    def position_size(self, capital, entry_price):
        """Tamanho da posição pelo risco por operação e pelo stop.

        I-35: com o circuito acionado (drawdown ou perda diária),
        devolve 0,0 — dimensionar enquanto bloqueado seria operar
        por uma porta lateral; ficar de fora é a resposta certa.
        """
        if self.blocked:
            return 0.0
        return position_size_by_pct(
            capital, entry_price, self.limits.max_risk_per_trade,
            self.limits.stop_loss_pct, self.limits.max_exposure)

    def plan_position(self, capital, entry_price):
        """Autoridade única de dimensionamento (I-09/I-35, D-X8).

        Um só chamado decide tamanho E bloqueio — é por aqui que
        todo chamador dimensiona uma nova posição (a demonstração
        usa este método; o caminho do motor ainda não o usa, ver
        ``risk/__init__.py``). Devolve dict com ``size`` (0,0
        quando vetado), ``value``, ``allowed`` e ``reason``:

        - bloqueado (drawdown/perda diária) -> vetado, com o motivo
          do circuito (``"bloqueado: drawdown"`` / ``"bloqueado:
          daily_loss"``);
        - sem stop/risco válido (size 0) -> vetado, motivo
          ``"sem_stop_ou_risco"``;
        - limite de exposição/posições (``allow_new_trade``) ->
          vetado, com o motivo do limite;
        - liberado -> ``allowed=True``, ``reason=""``.

        Este método NÃO registra a posição: quem abre chama
        ``open_position(value)`` depois (que re-confere o gate).
        """
        if self.blocked:
            return {"size": 0.0, "value": 0.0, "allowed": False,
                    "reason": f"bloqueado: {self.blocked_reason}"}
        size = self.position_size(capital, entry_price)
        if size <= 0:
            return {"size": 0.0, "value": 0.0, "allowed": False,
                    "reason": "sem_stop_ou_risco"}
        value = float(size) * float(entry_price)
        allowed, reason = self.allow_new_trade(value)
        if not allowed:
            return {"size": 0.0, "value": 0.0, "allowed": False,
                    "reason": reason}
        return {"size": size, "value": value, "allowed": True,
                "reason": ""}

    def status(self):
        """Resumo do estado atual (para relatório)."""
        return {
            "blocked": self.blocked,
            "blocked_reason": self.blocked_reason,
            "daily_pnl": self.daily_pnl,
            "peak_equity": self.peak_equity,
            "open_positions": self.open_positions,
            "exposure_value": self.exposure_value,
        }
