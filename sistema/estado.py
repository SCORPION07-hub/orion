"""Snapshot de estado SOMENTE LEITURA para o painel (Fase 6).

``snapshot_estado`` nunca escreve nada, nunca busca rede e nunca
inventa número: ausência de dado vira ``None``/``"indisponível"``/
lista vazia. O mercado exibido é o da última decisão registrada (o
painel chama ``analisar`` para atualizar); desempenho vem das
simulações/desfechos registrados; a Fase 5 é lida somente leitura
(veredito histórico INCONCLUSIVA) sem tocar seu registry.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

from .config import SystemConfig
from .monitor import _memoria_processo_bytes
from .registro import ler_registros

AVISO_RENTABILIDADE = (
    "Modo simulação: rentabilidade NÃO comprovada. A Fase 5 encerrou "
    "INCONCLUSIVA (sem vantagem estatística demonstrada); nenhum "
    "número aqui é promessa de lucro nem autorização p/ operar.")
_RAIZ = Path(__file__).resolve().parent.parent


def _iso(epoch):
    if epoch is None:
        return None
    return datetime.fromtimestamp(float(epoch),
                                  tz=timezone.utc).isoformat()


def _resumo_decisao(payload):
    prob = payload.get("probabilidade") or {}
    ev = payload.get("ev") or {}
    return {
        "decision_id": payload.get("decision_id"),
        "decision_ts": payload.get("decision_ts"),
        "decisao": payload.get("decisao"),
        "symbol": payload.get("symbol"),
        "origem": payload.get("origem"),
        "p_call": prob.get("p_call"), "p_put": prob.get("p_put"),
        "calibrated": prob.get("calibrated"),
        "ev_per_unit": ev.get("ev_per_unit"),
        "data_quality": payload.get("data_quality"),
        "blocks": payload.get("blocks") or [],
    }


def _fase5(fase5_dir):
    base = Path(fase5_dir) if fase5_dir else _RAIZ / "storage" / "fase5"
    registry_b = base / "etapa_b" / "registry.jsonl"
    if not registry_b.exists():
        return {"veredito": None, "etapa_a_resumo": None,
                "registry_registros": None}
    n = 0
    with registry_b.open(encoding="utf-8") as fh:
        for linha in fh:
            if linha.strip():
                n += 1
    etapa_a = None
    resultados = base / "etapa_a" / "resultados.json"
    if resultados.exists():
        try:
            dados = json.loads(resultados.read_text(encoding="utf-8"))
            if isinstance(dados, dict) and "n_sinais" in dados:
                etapa_a = {
                    "portao": dados.get("veredito"),
                    "n_sinais": dados.get("n_sinais"),
                    "win_rate_decisiva": dados.get("win_rate_decisiva"),
                    "ev_por_operacao": dados.get("ev_ref_payout_0_80"),
                    "n_eff": dados.get("n_eff"),
                    "fonte": "storage/fase5/etapa_a/resultados.json "
                             "(somente leitura)",
                }
        except (OSError, ValueError):
            etapa_a = None
    if etapa_a is None:
        # Resumo documental do encerramento (docs/FASE5_RELATORIO_
        # FINAL_ENCERRAMENTO.md), rotulado como tal.
        etapa_a = {
            "portao": "CONTINUA (triagem histórica, não validação)",
            "n_sinais": 7136, "win_rate_decisiva": 0.5570,
            "ev_por_operacao": 0.002607, "n_eff": 6512,
            "fonte": "documento de encerramento da Fase 5",
        }
    return {
        "veredito": "INCONCLUSIVA (encerrada administrativamente)",
        "etapa_a_resumo": etapa_a,
        "registry_registros": n,
    }


def snapshot_estado(config: SystemConfig | None = None, now=None,
                    fase5_dir=None) -> dict:
    """Estado completo p/ o painel, somente leitura."""
    cfg = config or SystemConfig()
    agora = float(now) if now is not None else time.time()
    registros, integridade = ler_registros(cfg.data_dir)
    # Simulações podem viver em subdiretório próprio do data_dir.
    registros_sim, _ = ler_registros(cfg.data_dir / "simulacao")
    todos = registros + registros_sim

    # Decisão atual/mercado vêm só do registry principal; grades de
    # simulação (subdiretório) alimentam apenas "simulacoes".
    decisoes = [r["payload"] for r in registros
                if r.get("type") == "decisao"]
    desfechos = [r["payload"] for r in registros
                 if r.get("type") == "desfecho"]
    simulacoes = [r["payload"] for r in todos
                  if r.get("type") == "simulacao_resumo"]
    ultima = decisoes[-1] if decisoes else None
    ultima_sim = simulacoes[-1] if simulacoes else None

    alertas_ativos = (ultima or {}).get("alertas") or []
    if not integridade["ok"]:
        estado_geral = "inseguro"
    elif any(a.get("severity") == "critico" for a in alertas_ativos):
        estado_geral = "inseguro"
    elif alertas_ativos:
        estado_geral = "degradado"
    elif ultima is None:
        estado_geral = "indisponível"
    else:
        estado_geral = "ok"

    modulos = [
        {"nome": "fonte_dados",
         "status": ("indisponível" if ultima is None else
                    "degradado" if any(
                        a.get("codigo") == "FONTE_INDISPONIVEL"
                        for a in alertas_ativos) else "ok"),
         "detalhe": (ultima or {}).get("fonte") or "sem decisão registrada"},
        {"nome": "motor_binario", "status": "ok",
         "detalhe": "binary.BinaryEngine (CALL/PUT/AGUARDAR, risco "
                    "obrigatório)"},
        {"nome": "registro",
         "status": "ok" if integridade["ok"] else "inseguro",
         "detalhe": f"{integridade['n_records']} registros, "
                    f"cadeia {'íntegra' if integridade['ok'] else 'INVÁLIDA'}"},
        {"nome": "monitor",
         "status": (ultima or {}).get("monitor_estado") or "indisponível",
         "detalhe": f"{len(alertas_ativos)} alerta(s) na última decisão"},
        {"nome": "simulacao",
         "status": "ok" if ultima_sim else "indisponível",
         "detalhe": (f"última: {ultima_sim.get('run_id')} "
                     f"({ultima_sim.get('origem')})" if ultima_sim
                     else "nenhuma simulação registrada")},
    ]

    # --- mercado (da última decisão; sem rede, sem invenção)
    candles_recentes = (ultima or {}).get("candles_recentes") or []
    contexto = (ultima or {}).get("contexto") or {}
    ultimo_ts = (ultima or {}).get("ultimo_candle_ts")
    indicadores = {}
    for sinal in (ultima or {}).get("sinais") or []:
        indicadores[sinal.get("estrategia")] = sinal.get("features") or {}
    mercado = {
        "symbol": (ultima or {}).get("symbol") or cfg.symbol,
        "preco_referencia": (ultima or {}).get("preco_referencia"),
        "fonte": (ultima or {}).get("fonte"),
        "timeframe": "M1",
        "candles_recentes": candles_recentes,
        "tendencia": contexto.get("trend"),
        "volatilidade": contexto.get("volatility"),
        "indicadores": indicadores,
        "qualidade": (ultima or {}).get("data_quality"),
        "idade_segundos": (agora - (ultimo_ts + 60)
                           if ultimo_ts is not None else None),
    }

    # --- desempenho (última simulação; senão desfechos registrados)
    if ultima_sim:
        desempenho = {
            "historico_decisoes": [_resumo_decisao(d)
                                   for d in decisoes[-50:]],
            "simulacoes": simulacoes[-10:],
            "acerto": ultima_sim.get("win_rate_decisiva"),
            "ev": ultima_sim.get("ev_por_operacao"),
            "drawdown": ultima_sim.get("drawdown_maximo"),
            "por_estrategia": ultima_sim.get("por_estrategia") or {},
            "por_ativo_regime": {
                ultima_sim.get("symbol"): ultima_sim.get("por_regime") or {}},
            "n": ultima_sim.get("n_sinais"),
            "n_eff": ultima_sim.get("n_eff"),
        }
    elif desfechos:
        wins = sum(1 for d in desfechos if d.get("resultado") == "win")
        losses = sum(1 for d in desfechos if d.get("resultado") == "loss")
        pnl = [d.get("pnl_unidades") or 0.0 for d in desfechos]
        acumulado = pico = drawdown = 0.0
        for valor in pnl:
            acumulado += valor
            pico = max(pico, acumulado)
            drawdown = max(drawdown, pico - acumulado)
        desempenho = {
            "historico_decisoes": [_resumo_decisao(d)
                                   for d in decisoes[-50:]],
            "simulacoes": [],
            "acerto": wins / (wins + losses) if wins + losses else None,
            "ev": sum(pnl) / len(pnl) if pnl else None,
            "drawdown": drawdown,
            "por_estrategia": {},
            "por_ativo_regime": {},
            "n": len(desfechos),
            "n_eff": None,
        }
    else:
        desempenho = {
            "historico_decisoes": [_resumo_decisao(d)
                                   for d in decisoes[-50:]],
            "simulacoes": [],
            "acerto": None, "ev": None, "drawdown": None,
            "por_estrategia": {}, "por_ativo_regime": {},
            "n": 0, "n_eff": None,
        }

    # --- operação
    logs_recentes = [{
        "seq": r.get("seq"), "type": r.get("type"),
        "record_id": r.get("record_id"),
        "registrado_em": (r.get("payload") or {}).get("registrado_em"),
        "resumo": ((r.get("payload") or {}).get("decisao")
                   or (r.get("payload") or {}).get("evento")
                   or (r.get("payload") or {}).get("run_id")),
    } for r in todos[-20:]]
    erros = [a for d in decisoes[-20:] for a in (d.get("alertas") or [])
             if a.get("severity") == "critico"]
    falhas_conexao = sum(
        1 for d in decisoes for a in (d.get("alertas") or [])
        if a.get("codigo") == "FONTE_INDISPONIVEL")
    reinicializacoes = sum(1 for r in todos
                           if r.get("type") == "inicio_servico")
    ultima_execucao = None
    for r in reversed(todos):
        payload = r.get("payload") or {}
        ultima_execucao = payload.get("registrado_em") \
            or payload.get("executado_em") or payload.get("decision_ts")
        if ultima_execucao is not None:
            break

    return {
        "gerado_em": _iso(agora),
        "modo": "simulacao",
        "aviso_rentabilidade": AVISO_RENTABILIDADE,
        "visao_geral": {
            "estado": estado_geral,
            "modulos": modulos,
            "ultima_atualizacao": _iso(ultima_execucao),
            "alertas_ativos": alertas_ativos,
            "integridade": integridade,
        },
        "mercado": mercado,
        "decisao_atual": ultima,
        "desempenho": desempenho,
        "operacao": {
            "logs_recentes": logs_recentes,
            "erros": erros[-20:],
            "memoria": {"processo_bytes": _memoria_processo_bytes()},
            "servicos": [{
                "nome": "sistema",
                "status": "sob demanda (CLI/painel; sem daemon nesta frente)",
                "ultima_execucao": _iso(ultima_execucao),
            }],
            "ultima_execucao": _iso(ultima_execucao),
            "falhas_conexao": falhas_conexao,
            "reinicializacoes": reinicializacoes,
        },
        "fase5": _fase5(fase5_dir),
    }
