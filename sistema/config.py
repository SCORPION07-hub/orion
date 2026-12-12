"""Configuração do sistema integrado ORION (Fase 6, frente 1).

Somente simulação: nenhum campo aqui autoriza dinheiro real, ordens ou
corretora. Os valores padrão reproduzem as hipóteses já registradas
(ETH-USD, payout de cenário 0,80, expiração de 15 min, grade de 5 min,
assentamento de 180 s aprendido na Fase 5) — são hipóteses a validar,
não verdades estabelecidas nem promessa de rentabilidade.

Semântica dos limites de tempo (importante):
- ``settle_seconds``: idade mínima do FECHAMENTO do último candle para
  ele ser considerado assentado (a Coinbase serve candles jovens
  incompletos via CDN; lição da Fase 5). Só se aplica à origem
  ``mercado_atual``.
- ``stale_limit_seconds``: atraso tolerado ALÉM do assentamento. O
  último candle assentado tem, por construção, idade >= settle; dados
  são "atrasados" quando ``agora - fechamento > settle + stale_limit``.
- O instante da decisão (``decision_ts``) é o fechamento do último
  candle da janela, como na Etapa B da Fase 5; o assentamento é atraso
  de disponibilidade do dado, não desloca o instante da decisão.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _numero(nome, valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) \
            or not math.isfinite(float(valor)):
        raise ValueError(f"{nome} deve ser número finito: {valor!r}")
    return float(valor)


def _inteiro(nome, valor, minimo, maximo):
    _numero(nome, valor)
    if int(valor) != valor or not minimo <= valor <= maximo:
        raise ValueError(f"{nome} fora de [{minimo}, {maximo}]: {valor!r}")
    return int(valor)


@dataclass(frozen=True)
class SystemConfig:
    """Configuração imutável do sistema; inválida falha na construção."""

    symbol: str = "ETH-USD"
    payout: float = 0.80          # cenário hipotético, não cotação real
    expiry_minutes: int = 15      # hipótese inicial, a validar
    grade_minutes: int = 5
    settle_seconds: int = 180
    # Ancorado na raiz do repo: CLI e painel leem o MESMO registry
    # independentemente do diretório de execução (auditoria 11/12/2026).
    data_dir: Path = REPO_ROOT / "storage" / "sistema"
    trailing_candles: int = 300
    clock_limit_seconds: float = 1.0
    stale_limit_seconds: int = 180
    # Custo hipotético por operação simulada, em unidades da aposta
    # (ex.: 0.01 = 1% da unidade). Zero = cenário sem custos, declarado.
    custo_por_operacao: float = 0.0

    def __post_init__(self):
        simbolo = str(self.symbol or "").strip().upper()
        if not simbolo:
            raise ValueError("symbol não pode ser vazio")
        object.__setattr__(self, "symbol", simbolo)
        if not 0.0 < _numero("payout", self.payout) <= 2.0:
            raise ValueError(f"payout fora de (0, 2]: {self.payout!r}")
        object.__setattr__(self, "expiry_minutes", _inteiro(
            "expiry_minutes", self.expiry_minutes, 1, 1440))
        object.__setattr__(self, "grade_minutes", _inteiro(
            "grade_minutes", self.grade_minutes, 1, 1440))
        object.__setattr__(self, "settle_seconds", _inteiro(
            "settle_seconds", self.settle_seconds, 0, 86400))
        object.__setattr__(self, "stale_limit_seconds", _inteiro(
            "stale_limit_seconds", self.stale_limit_seconds, 0, 86400))
        # Warmup mínimo do motor é 60; janela menor nunca decidiria.
        object.__setattr__(self, "trailing_candles", _inteiro(
            "trailing_candles", self.trailing_candles, 60, 100000))
        if not 0.0 < _numero("clock_limit_seconds",
                              self.clock_limit_seconds) <= 3600.0:
            raise ValueError("clock_limit_seconds fora de (0, 3600]: "
                             f"{self.clock_limit_seconds!r}")
        if not 0.0 <= _numero("custo_por_operacao",
                               self.custo_por_operacao) < 1.0:
            raise ValueError("custo_por_operacao fora de [0, 1): "
                             f"{self.custo_por_operacao!r}")
        data_dir = Path(self.data_dir)
        if not data_dir.is_absolute():
            # Relativo também ancora na raiz do repo, nunca no CWD.
            data_dir = REPO_ROOT / data_dir
        object.__setattr__(self, "data_dir", data_dir)

    @classmethod
    def from_env(cls, env=None) -> "SystemConfig":
        """Lê variáveis ORION_* (sem segredos: nenhuma chave é aceita).

        Variáveis reconhecidas: ORION_SYMBOL, ORION_PAYOUT,
        ORION_EXPIRY_MINUTES, ORION_GRADE_MINUTES, ORION_SETTLE_SECONDS,
        ORION_DATA_DIR, ORION_TRAILING_CANDLES,
        ORION_CLOCK_LIMIT_SECONDS, ORION_STALE_LIMIT_SECONDS,
        ORION_CUSTO_POR_OPERACAO. Valor ilegível levanta ValueError
        nomeando a variável — nunca cai para o padrão em silêncio.
        """
        env = os.environ if env is None else env
        campos = {}

        def texto(var, campo):
            if var in env and str(env[var]).strip() != "":
                campos[campo] = str(env[var]).strip()

        def numero(var, campo, tipo):
            if var in env and str(env[var]).strip() != "":
                try:
                    campos[campo] = tipo(str(env[var]).strip())
                except ValueError as exc:
                    raise ValueError(
                        f"{var} ilegível: {env[var]!r}") from exc

        texto("ORION_SYMBOL", "symbol")
        texto("ORION_DATA_DIR", "data_dir")
        numero("ORION_PAYOUT", "payout", float)
        numero("ORION_CLOCK_LIMIT_SECONDS", "clock_limit_seconds", float)
        numero("ORION_CUSTO_POR_OPERACAO", "custo_por_operacao", float)
        for var, campo in (
                ("ORION_EXPIRY_MINUTES", "expiry_minutes"),
                ("ORION_GRADE_MINUTES", "grade_minutes"),
                ("ORION_SETTLE_SECONDS", "settle_seconds"),
                ("ORION_TRAILING_CANDLES", "trailing_candles"),
                ("ORION_STALE_LIMIT_SECONDS", "stale_limit_seconds")):
            numero(var, campo, int)
        return cls(**campos)

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "payout": self.payout,
            "expiry_minutes": self.expiry_minutes,
            "grade_minutes": self.grade_minutes,
            "settle_seconds": self.settle_seconds,
            "data_dir": str(self.data_dir),
            "trailing_candles": self.trailing_candles,
            "clock_limit_seconds": self.clock_limit_seconds,
            "stale_limit_seconds": self.stale_limit_seconds,
            "custo_por_operacao": self.custo_por_operacao,
        }
