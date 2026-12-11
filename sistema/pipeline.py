"""Pipeline de análise do sistema integrado (Fase 6).

Fluxo de ``analisar`` (sem atalhos):
fonte -> qualidade/assentamento/atraso -> monitor de saúde -> motor
binário (``binary.BinaryEngine``, reusado como está) -> registro no
``SystemRegistry`` ANTES de qualquer desfecho -> dict serializável.

Regras que não se negociam:
- estado ``inseguro`` do monitor (relógio fora do limite/desconhecido,
  dado atrasado/incompleto/jovem, fonte fora, registry corrompido)
  força AGUARDAR com o bloqueio registrado — nunca decisão válida;
- falha de fonte vira AGUARDAR registrado com alerta, nunca exceção
  silenciosa nem sinal fabricado;
- sem estimador calibrado, o motor aguarda (probabilidade nominal não
  é vantagem); calibração só via ``treinar_estimador`` explícito, com
  outcomes rotulados do passado;
- risco do motor é obrigatório e persistente entre chamadas;
- decisão não registrada não é devolvida: se o registry recusar o
  append (corrupção), ``RegistryError`` sobe — decidir sem registrar
  quebraria a auditabilidade;
- origem é rotulada honestamente: candle sintético/fixture força o
  rótulo correspondente, mesmo se o chamador disser "mercado_atual".

Semântica de tempo (como na Etapa B da Fase 5): ``decision_ts`` é o
fechamento do último candle da janela; ``now`` é o instante de parede
da análise (usado p/ assentamento/atraso/relógio). O motor recebe
``now=decision_ts`` — o assentamento de 180 s é atraso de
disponibilidade do dado, não desloca a decisão nem afrouxa os limites
congelados de qualidade/risco do motor.
"""
from __future__ import annotations

import copy
import hashlib
import json
import time

from binary import BinaryEngine, EngineConfig, ProbabilityEstimator
from binary.risk import BinaryRiskState

from .config import SystemConfig
from .fontes import CoinbaseM1Source, SourceError, normalize_symbol
from .monitor import HealthMonitor, sondar_relogio_coinbase
from .registro import SystemRegistry

ORIGENS = ("mercado_atual", "historico", "sintetico", "fixture", "mock")


def input_hash_candles(candles) -> str:
    """SHA-256 dos candles de entrada (rastreabilidade da decisão)."""
    linhas = [[c.symbol, int(c.ts), c.open, c.high, c.low, c.close,
               c.volume, c.source] for c in candles]
    canon = json.dumps(linhas, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def _probabilidade_dict(prob) -> dict:
    if prob is None:
        return {"p_call": None, "p_put": None, "p_tie": None,
                "ci_low": None, "ci_high": None, "n_eff": None,
                "method": "indisponível (sem avaliação do motor)",
                "calibrated": False}
    return {"p_call": prob.p_call, "p_put": prob.p_put,
            "p_tie": prob.p_tie, "ci_low": prob.ci_low,
            "ci_high": prob.ci_high, "n_eff": prob.n_eff,
            "method": prob.method, "calibrated": prob.calibrated}


def _sinais_list(sinais) -> list:
    rotulos = {1: "CALL", -1: "PUT", 0: "NEUTRO"}
    return [{
        "estrategia": s.strategy,
        "versao": s.version,
        "direcao": int(s.direction),
        "rotulo": rotulos.get(int(s.direction), "NEUTRO"),
        "forca": float(s.strength),
        "reasons": list(s.reasons),
        "features": {k: v for k, v in (s.features or {}).items()
                     if isinstance(v, (int, float, str, bool))
                     or v is None},
    } for s in sinais or ()]


def decisao_dict(result, *, origem, input_hash, alertas, monitor_estado,
                 registrado_em, candles=()) -> dict:
    """Serializa um DecisionResult no contrato do painel."""
    ctx = result.context
    decision_id = "dec-" + hashlib.sha256(
        f"{input_hash}|{result.decision_ts}|{result.symbol}|"
        f"{result.payout}|{result.expiry_minutes}|{origem}".encode()
    ).hexdigest()[:16]
    ultimo = candles[-1] if candles else None
    return {
        "decision_id": decision_id,
        "decisao": result.decision.value,
        "symbol": result.symbol,
        "decision_ts": int(result.decision_ts),
        "expiry_minutes": int(result.expiry_minutes),
        "payout": float(result.payout),
        "probabilidade": _probabilidade_dict(result.probability),
        "ev": ({"ev_per_unit": result.ev.ev_per_unit,
                "breakeven_p": result.ev.breakeven_p,
                "payout": result.ev.payout} if result.ev else None),
        "contexto": {
            "trend": ctx.trend if ctx else None,
            "volatility": ctx.volatility if ctx else None,
            "metrics": dict(ctx.metrics) if ctx else {},
        },
        "sinais": _sinais_list(result.strategy_signals),
        "blocks": list(result.blocks),
        "reasons": list(result.reasons),
        "data_quality": result.data_quality,
        "origem": origem,
        "input_hash": input_hash,
        "alertas": alertas,
        "monitor_estado": monitor_estado,
        "preco_referencia": ultimo.close if ultimo else None,
        "fonte": ultimo.source if ultimo else None,
        "n_candles": len(candles),
        "ultimo_candle_ts": int(ultimo.ts) if ultimo else None,
        "candles_recentes": [
            {"ts": int(c.ts), "open": c.open, "high": c.high,
             "low": c.low, "close": c.close, "volume": c.volume}
            for c in list(candles)[-60:]],
        "registrado_em": registrado_em,
        "modo": "simulacao",
    }


class OrionSystem:
    """Sistema integrado: fonte + monitor + motor + registro.

    Dependências injetáveis p/ teste (fonte fixture/sintética/mock,
    registry em diretório temporário, monitor com sonda falsa).
    Padrões: Coinbase pública assentada, registry em
    ``config.data_dir``, monitor com sonda de relógio real (só
    consultada p/ origem ``mercado_atual``), estimador NÃO calibrado.
    """

    def __init__(self, config: SystemConfig | None = None, source=None,
                 registry=None, monitor=None, estimator=None):
        self.config = config or SystemConfig()
        self.source = source or CoinbaseM1Source(
            settle_seconds=self.config.settle_seconds)
        self.registry = registry or SystemRegistry(self.config.data_dir)
        self.monitor = monitor or HealthMonitor(
            self.config, clock_probe=sondar_relogio_coinbase)
        self.estimator = estimator or ProbabilityEstimator()
        self.risk_state = BinaryRiskState()
        self.engine = self._novo_motor()

    def _novo_motor(self) -> BinaryEngine:
        return BinaryEngine(
            EngineConfig(expiry_minutes=self.config.expiry_minutes),
            probability_estimator=self.estimator)

    # -------------------------------------------------------------- treino
    def treinar_estimador(self, outcomes, train_period: str | None = None
                          ) -> dict:
        """Calibra o estimador com outcomes rotulados DO PASSADO.

        ``outcomes``: lista de ``binary.probability.LabeledOutcome`` ou
        dicts ``{direction, strength/strength_bucket, win, tie}`` de um
        período de treino declarado — nunca dados futuros nem o
        holdout. Sem treino suficiente por direção, o estimador segue
        não calibrado e o motor aguarda. O treino é registrado no
        registry (auditável) e NÃO altera estratégias nem parâmetros.
        """
        outcomes = list(outcomes or ())
        self.estimator.fit(outcomes, train_period=train_period)
        self.engine = self._novo_motor()
        info = {"n_train": self.estimator.n_train,
                "train_period": train_period,
                "min_n_eff": self.estimator.min_n_eff}
        self.registry.append("treino_estimador", {
            **info, "registrado_em": time.time()})
        return info

    # -------------------------------------------------------------- análise
    def analisar(self, candles=None, payout=None, now=None,
                 origem: str = "mercado_atual") -> dict:
        cfg = self.config
        agora = float(now) if now is not None else time.time()
        payout = cfg.payout if payout is None else payout
        if origem not in ORIGENS:
            raise ValueError(f"origem inválida: {origem!r} "
                             f"(esperado uma de {ORIGENS})")

        fonte_erro = None
        source_health = None
        if candles is None:
            try:
                candles = self.source.fetch_candles(
                    cfg.symbol, cfg.trailing_candles)
            except SourceError as exc:
                candles, fonte_erro = [], str(exc)
            try:
                source_health = self.source.health()
            except Exception:
                source_health = None
        candles = list(candles or ())
        # Rótulo honesto: a origem real dos candles manda no rótulo.
        origem = self._rotular_origem(candles, origem)

        saude = self.monitor.check(
            candles=candles, now=agora,
            source_health=source_health, fonte_erro=fonte_erro,
            registry=self.registry,
            verificar_relogio=(origem == "mercado_atual"),
            exigir_assentamento=(origem == "mercado_atual"))
        alertas = saude["alertas"]
        input_hash = input_hash_candles(candles)

        if not candles:
            resultado = self._aguardar_sem_dados(
                payout, agora, origem, input_hash, alertas,
                saude["estado"], fonte_erro)
        else:
            resultado = self._analisar_com_candles(
                candles, payout, agora, origem, input_hash, alertas,
                saude)

        # Registro ANTES de devolver (e antes de qualquer desfecho).
        # Se o livro recusar, a exceção sobe: decisão não registrada
        # não existe p/ o sistema.
        registro = self.registry.append("decisao", resultado)
        resultado = dict(resultado)
        resultado["registro"] = {"seq": registro["seq"],
                                 "record_id": registro["record_id"]}
        return resultado

    @staticmethod
    def _rotular_origem(candles, origem):
        fontes = {c.source for c in candles if c.source}
        if any(f.startswith("sintetico") for f in fontes):
            return "sintetico"
        if any(f.startswith("fixture") for f in fontes):
            return "fixture"
        if any(f.startswith("mock") for f in fontes):
            return "mock"
        return origem

    def _aguardar_sem_dados(self, payout, agora, origem, input_hash,
                            alertas, monitor_estado, fonte_erro):
        blocks = []
        if fonte_erro:
            blocks.append(f"fonte indisponível: {fonte_erro}")
        blocks.append("sem candles p/ analisar: AGUARDAR")
        prob = self.estimator.estimate(0, 0.0)
        decision_id = "dec-" + hashlib.sha256(
            f"{input_hash}|{int(agora)}|{self.config.symbol}|"
            f"{payout}|{self.config.expiry_minutes}|{origem}".encode()
        ).hexdigest()[:16]
        return {
            "decision_id": decision_id,
            "decisao": "AGUARDAR",
            "symbol": normalize_symbol(self.config.symbol),
            "decision_ts": int(agora),
            "expiry_minutes": int(self.config.expiry_minutes),
            "payout": float(payout) if isinstance(
                payout, (int, float)) else 0.0,
            "probabilidade": _probabilidade_dict(prob),
            "ev": None,
            "contexto": {"trend": None, "volatility": None, "metrics": {}},
            "sinais": [],
            "blocks": blocks,
            "reasons": ["AGUARDAR por ausência de dados (nunca fabricar "
                        "sinal)"],
            "data_quality": "indisponível",
            "origem": origem,
            "input_hash": input_hash,
            "alertas": alertas,
            "monitor_estado": monitor_estado,
            "preco_referencia": None,
            "fonte": None,
            "n_candles": 0,
            "ultimo_candle_ts": None,
            "candles_recentes": [],
            "registrado_em": agora,
            "modo": "simulacao",
        }

    def _analisar_com_candles(self, candles, payout, agora, origem,
                              input_hash, alertas, saude):
        cfg = self.config
        decision_ts = candles[-1].close_ts
        seguro = saude["seguro_para_decidir"]
        # Monitor inseguro: o motor roda só p/ contexto/sinais
        # informativos, com estado de risco DESCARTÁVEL, e a decisão é
        # forçada a AGUARDAR — nunca decisão válida, nunca consome
        # cooldown/cota de risco.
        risk_state = self.risk_state if seguro else copy.deepcopy(
            self.risk_state)
        result = self.engine.decide(
            candles, payout=payout, now=decision_ts,
            risk_state=risk_state, symbol=cfg.symbol)
        resultado = decisao_dict(
            result, origem=origem, input_hash=input_hash,
            alertas=alertas, monitor_estado=saude["estado"],
            registrado_em=agora, candles=candles)
        if not seguro:
            criticos = [a for a in alertas if a["severity"] == "critico"]
            resultado["decisao"] = "AGUARDAR"
            resultado["blocks"] = resultado["blocks"] + [
                f"monitor inseguro ({a['codigo']}): {a['mensagem']}"
                for a in criticos]
            resultado["reasons"] = resultado["reasons"] + [
                "AGUARDAR forçado pelo monitor de saúde; sinais/contexto "
                "são apenas informativos"]
            resultado["bloqueado_por_monitor"] = True
        else:
            resultado["bloqueado_por_monitor"] = False
        resultado["idade_ultimo_candle_s"] = agora - decision_ts
        return resultado
