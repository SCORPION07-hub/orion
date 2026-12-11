"""Monitor de saúde do sistema (Fase 6).

Verificações injetáveis (sonda de relógio, limites, caminhos) para
teste sem rede e sem depender do ambiente. O veredito é ternário:

- ``ok``: nada relevante;
- ``degradado``: avisos (disco apertado, memória alta) — ainda seguro
  para decidir, mas merece atenção;
- ``inseguro``: qualquer alerta ``critico`` (fonte fora, dado
  atrasado/incompleto/jovem, relógio fora do limite ou desconhecido,
  registry corrompido, serviço parado) — ``seguro_para_decidir=False``
  e o pipeline força AGUARDAR com o bloqueio registrado.

Sonda de relógio padrão: HTTPS ``/time`` da Coinbase com sessão
keep-alive e mediana dos offsets da metade de menor RTT (correção de
viés de proxy/TLS medida na Fase 5). Offset desconhecido (sonda
falhou ou RTT grande demais p/ a precisão exigida) é tratado como
inseguro quando a verificação de relógio está ativa — nunca como zero.

Log estruturado JSON com redação de segredos: chaves que pareçam
token/senha/chave de API são mascaradas recursivamente antes de
qualquer escrita.
"""
from __future__ import annotations

import json
import re
import shutil
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import SystemConfig

SEVERIDADES = ("info", "aviso", "critico")
_CHAVE_SENSIVEL = re.compile(
    r"(token|secret|senha|password|passwd|api[_-]?key|authorization|"
    r"cookie|credential|private[_-]?key)", re.IGNORECASE)


@dataclass(frozen=True)
class Alert:
    severity: str   # "info" | "aviso" | "critico"
    codigo: str
    mensagem: str
    ts: float
    detalhes: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.severity not in SEVERIDADES:
            raise ValueError(f"severity inválida: {self.severity!r}")

    def to_dict(self) -> dict:
        return {"severity": self.severity, "codigo": self.codigo,
                "mensagem": self.mensagem, "ts": self.ts,
                "detalhes": redact(self.detalhes)}


def redact(obj):
    """Mascara valores de chaves sensíveis, recursivamente."""
    if isinstance(obj, dict):
        return {str(k): ("***" if _CHAVE_SENSIVEL.search(str(k))
                         else redact(v)) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [redact(v) for v in obj]
    return obj


def log_evento(nivel: str, evento: str, logger=None, **campos) -> str:
    """Linha JSON estruturada, com segredos redigidos.

    Devolve a linha; se ``logger`` (callable str->None) for dado,
    também a entrega a ele. Nunca loga chaves/tokens.
    """
    registro = {"nivel": nivel, "evento": evento, "ts": time.time(),
                **redact(campos)}
    linha = json.dumps(registro, ensure_ascii=False, default=str)
    if logger is not None:
        logger(linha)
    return linha


# ---------------------------------------------------------- sonda de relógio
_SESSAO_TEMPO = None
URL_TEMPO_COINBASE = "https://api.exchange.coinbase.com/time"


def sondar_relogio_coinbase(timeout: float = 5.0, buscar=None,
                            relogio=None, amostras: int = 5):
    """Offset relógio local − servidor (s), ou None se desconhecido.

    Sessão HTTPS reutilizada (keep-alive) + mediana dos offsets da
    metade de menor RTT: conexão nova põe proxy+TLS antes do carimbo
    do servidor e enviesa o offset em ~0,15–0,25 s (medido na Fase 5).
    Menor RTT > 1 s => precisão insuficiente p/ o limite de 1 s =>
    None (desconhecido, bloqueia decisão ao vivo).
    """
    global _SESSAO_TEMPO
    relogio = relogio or time.time
    if buscar is None:
        def buscar():
            global _SESSAO_TEMPO
            if _SESSAO_TEMPO is None:
                import requests
                _SESSAO_TEMPO = requests.Session()
            resp = _SESSAO_TEMPO.get(URL_TEMPO_COINBASE, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
    pares = []
    for _ in range(max(1, amostras)):
        try:
            t0 = relogio()
            dados = buscar()
            t3 = relogio()
            servidor = float(dados["epoch"])
        except Exception:
            continue
        pares.append((t3 - t0, (t0 + t3) / 2 - servidor))
    if len(pares) < 3:
        return None
    pares.sort()
    if pares[0][0] > 1.0:
        return None
    metade = pares[:max(3, (len(pares) + 1) // 2)]
    return statistics.median(offset for _rtt, offset in metade)


def _memoria_processo_bytes():
    try:
        import resource
        # ru_maxrss: KB no Linux, bytes no macOS. Ambiente é Linux.
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except Exception:
        return None


class HealthMonitor:
    """Verificações de saúde com dependências injetáveis."""

    def __init__(self, config: SystemConfig | None = None,
                 clock_probe=None, disk_path=None,
                 min_free_disk_bytes: int = 100 * 1024 * 1024,
                 max_memory_bytes: int | None = 1536 * 1024 * 1024,
                 heartbeat_timeout_seconds: float = 300.0,
                 logger=None):
        self.config = config or SystemConfig()
        # None = sem sonda configurada (check avisa se pedirem relógio).
        # O pipeline injeta a sonda real p/ origem mercado_atual.
        self.clock_probe = clock_probe
        self.disk_path = Path(disk_path) if disk_path \
            else self.config.data_dir
        self.min_free_disk_bytes = int(min_free_disk_bytes)
        self.max_memory_bytes = max_memory_bytes
        self.heartbeat_timeout_seconds = float(heartbeat_timeout_seconds)
        self.logger = logger

    def check(self, candles=None, now=None, source_health=None,
              fonte_erro=None, registry=None, heartbeat_ts=None,
              clock_offset=None, verificar_relogio: bool = False,
              exigir_assentamento: bool = False) -> dict:
        """Roda as verificações; devolve estado/alertas/seguro/métricas."""
        agora = float(now) if now is not None else time.time()
        cfg = self.config
        alertas: list[Alert] = []
        metricas: dict = {}

        def alerta(severity, codigo, mensagem, **detalhes):
            alertas.append(Alert(severity, codigo, mensagem, agora,
                                 detalhes))

        # --- fonte de dados
        if fonte_erro:
            alerta("critico", "FONTE_INDISPONIVEL",
                   f"fonte de dados falhou: {fonte_erro}")
        elif source_health is not None and not source_health.get("ok", True):
            alerta("critico", "FONTE_INDISPONIVEL",
                   "fonte de dados reporta falha: "
                   f"{source_health.get('ultimo_erro')}",
                   fonte=source_health.get("fonte"))

        # --- candles: incompleto / jovem / atrasado / lacuna
        if candles is not None:
            candles = list(candles)
            metricas["n_candles"] = len(candles)
            if not candles:
                alerta("critico", "SEM_CANDLES",
                       "nenhum candle disponível p/ decidir")
            else:
                ultimo = candles[-1]
                idade = agora - (ultimo.ts + 60)
                metricas["idade_ultimo_candle_s"] = idade
                metricas["ultimo_candle_ts"] = int(ultimo.ts)
                if ultimo.ts + 60 > agora:
                    alerta("critico", "CANDLE_INCOMPLETO",
                           f"candle ts={ultimo.ts} ainda aberto "
                           f"(fecha em {ultimo.ts + 60} > agora "
                           f"{agora:.0f}); usar candle aberto é vazamento")
                elif exigir_assentamento and idade < cfg.settle_seconds:
                    alerta("critico", "CANDLE_JOVEM",
                           f"último candle fechou há {idade:.0f}s < "
                           f"assentamento {cfg.settle_seconds}s "
                           "(pode estar incompleto na CDN)")
                limite_atraso = cfg.settle_seconds + cfg.stale_limit_seconds
                if idade > limite_atraso:
                    alerta("critico", "DADOS_ATRASADOS",
                           f"último fechamento há {idade:.0f}s > limite "
                           f"{limite_atraso}s (assentamento+atraso)")
                elif idade > cfg.settle_seconds + cfg.stale_limit_seconds / 2:
                    alerta("aviso", "DADOS_ENVELHECENDO",
                           f"último fechamento há {idade:.0f}s, "
                           "aproximando do limite de atraso")
                ts_list = [c.ts for c in candles]
                if ts_list != sorted(ts_list) or \
                        len(set(ts_list)) != len(ts_list):
                    alerta("critico", "CANDLES_DESORDENADOS",
                           "candles fora de ordem ou duplicados por ts")
                else:
                    lacunas = sum(
                        1 for a, b in zip(ts_list, ts_list[1:])
                        if b - a > 60)
                    if lacunas:
                        alerta("aviso", "LACUNAS_NA_SERIE",
                               f"{lacunas} lacuna(s) > 1min na janela",
                               lacunas=lacunas)

        # --- relógio
        if verificar_relogio:
            offset = clock_offset
            if offset is None and self.clock_probe is not None:
                try:
                    resultado = self.clock_probe()
                except Exception as exc:
                    resultado = None
                    alerta("critico", "RELOGIO_DESCONHECIDO",
                           f"sonda de relógio falhou: {exc}")
                if isinstance(resultado, dict):
                    offset = resultado.get("offset_s")
                else:
                    offset = resultado
            metricas["clock_offset_s"] = offset
            if offset is None:
                if not any(a.codigo == "RELOGIO_DESCONHECIDO"
                           for a in alertas):
                    alerta("critico", "RELOGIO_DESCONHECIDO",
                           "desvio de relógio desconhecido (sem sonda ou "
                           "sonda sem precisão); decisão ao vivo bloqueada")
            elif abs(float(offset)) >= cfg.clock_limit_seconds:
                alerta("critico", "RELOGIO_FORA_DO_LIMITE",
                       f"desvio de relógio {float(offset):+.2f}s >= limite "
                       f"{cfg.clock_limit_seconds}s",
                       offset_s=float(offset))
            elif abs(float(offset)) >= cfg.clock_limit_seconds * 0.8:
                alerta("aviso", "RELOGIO_MARGEM_BAIXA",
                       f"desvio de relógio {float(offset):+.2f}s perto do "
                       f"limite {cfg.clock_limit_seconds}s",
                       offset_s=float(offset))

        # --- disco
        try:
            caminho = self.disk_path
            while not caminho.exists() and caminho.parent != caminho:
                caminho = caminho.parent
            livre = shutil.disk_usage(caminho).free
            metricas["disco_livre_bytes"] = livre
            if livre < self.min_free_disk_bytes:
                alerta("critico", "DISCO_BAIXO",
                       f"disco livre {livre} bytes < mínimo "
                       f"{self.min_free_disk_bytes}")
            elif livre < self.min_free_disk_bytes * 5:
                alerta("aviso", "DISCO_APERTADO",
                       f"disco livre {livre} bytes, margem baixa")
        except OSError as exc:
            alerta("aviso", "DISCO_NAO_VERIFICADO",
                   f"não foi possível verificar disco: {exc}")

        # --- memória do processo
        memoria = _memoria_processo_bytes()
        metricas["memoria_processo_bytes"] = memoria
        if memoria is not None and self.max_memory_bytes \
                and memoria > self.max_memory_bytes:
            alerta("aviso", "MEMORIA_ALTA",
                   f"memória do processo {memoria} bytes > teto "
                   f"{self.max_memory_bytes}")

        # --- integridade do registry
        if registry is not None:
            try:
                verif = registry.verify()
            except Exception as exc:
                verif = {"ok": False, "errors": [str(exc)]}
            metricas["registry"] = verif
            if not verif.get("ok"):
                alerta("critico", "REGISTRY_CORROMPIDO",
                       "registry com cadeia inválida: "
                       f"{verif.get('errors')}",
                       errors=verif.get("errors"))

        # --- heartbeat de serviço
        if heartbeat_ts is not None:
            idade_hb = agora - float(heartbeat_ts)
            metricas["heartbeat_idade_s"] = idade_hb
            if idade_hb > self.heartbeat_timeout_seconds:
                alerta("critico", "SERVICO_PARADO",
                       f"heartbeat há {idade_hb:.0f}s > limite "
                       f"{self.heartbeat_timeout_seconds:.0f}s")

        if any(a.severity == "critico" for a in alertas):
            estado, seguro = "inseguro", False
        elif any(a.severity == "aviso" for a in alertas):
            estado, seguro = "degradado", True
        else:
            estado, seguro = "ok", True

        resultado = {
            "estado": estado,
            "alertas": [a.to_dict() for a in alertas],
            "seguro_para_decidir": seguro,
            "metricas": metricas,
            "verificado_em": agora,
        }
        if alertas:
            log_evento("aviso" if seguro else "critico", "monitor_check",
                       logger=self.logger, estado=estado,
                       codigos=[a.codigo for a in alertas])
        return resultado
