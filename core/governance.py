"""Governança e risco — aprovações por escopo (Fase 2, módulo 10).

Especificação: docs/FASE1_DESENHO_TECNICO.md §1.4, §2.7.

Taxonomia de escopos (§2.7): cada escopo autoriza exatamente uma
classe de ação, e nenhuma outra. **Não-transitividade:** uma
aprovação nunca implica outra — aprovar a Fase 1 não autoriza a
Fase 2; aprovar a Fase 2 não autoriza operar; ativar o risco não
autoriza operar; abrir o holdout uma vez não autoriza abri-lo de
novo.

A governança RECUSA qualquer ação sensível sem um
``ApprovalRecord`` aprovado com o escopo exato, com
``PermissionError`` informando o escopo exigido, e REGISTRA a
tentativa negada (um ``ApprovalRecord`` com decisão
``"rejeitado"``, evidenciando a ação negada e o escopo exigido).

A abertura do holdout é o ato ``open_holdout()`` (R2): valida a
aprovação vinculada à ação exata, consome-a (uso único, atômico) e
emite uma ``HoldoutSession``. Os guards (``guard_*``) são só
pré-checagem — verificam sem consumir. Nenhuma função aqui ativa o
risco ou executa operações.

Este módulo NÃO importa ``risk/`` (D6): o ``risk`` está
implementado mas NÃO aprovado, e a ativação dele exige autorização
formal separada do Atlas (escopo ``ativacao_risco``). Nenhuma
função aqui ativa o risco ou executa operações.
"""
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from .contracts import ApprovalRecord

__all__ = [
    "SCOPES",
    "HoldoutSession",
    "authorize",
    "require",
    "guard_operacao_real",
    "guard_abertura_holdout",
    "guard_ativacao_risco",
    "guard_fase",
    "open_holdout",
]

# Taxonomia de escopos (§2.7). Cada escopo autoriza exatamente uma
# classe de ação, e nenhuma outra.
SCOPES = (
    "fase",
    "mudanca_estado_estrategia",
    "nova_versao",
    "mudanca_estado_hipotese",
    "experimento",
    "abertura_holdout",
    "ativacao_risco",
    "operacao_real",
)

_SCOPE_DESCRIPTIONS = {
    "fase": "executar o trabalho da fase declarada nas evidências",
    "mudanca_estado_estrategia": "uma transição de estado de uma versão, após o registro inicial",
    "nova_versao": "registrar uma nova versão de estratégia e, atomicamente, o seu primeiro evento de estado",
    "mudanca_estado_hipotese": "uma transição de estado de uma hipótese, após o registro inicial",
    "experimento": "executar um experimento pré-registrado",
    "abertura_holdout": "uma única leitura do holdout, para o candidato declarado",
    "ativacao_risco": "ativar o módulo risk como mecanismo do núcleo",
    "operacao_real": "executar operações reais (fora do núcleo; não implementado)",
}


def authorize(memory, scope: str, requested_by: str, decided_by: str,
              evidence_refs=(), decision: str = "aprovado",
              decided_at: datetime | None = None,
              action_id: str | None = None,
              phase_id: str | None = None) -> str:
    """Registra uma decisão de aprovação; devolve o ``approval_id``.

    ``decision`` é ``"aprovado"`` ou ``"rejeitado"``. Uma aprovação
    registrada aqui autoriza SOMENTE o seu escopo — ela não concede
    nenhum outro escopo (não-transitividade, §1.4).

    I2/I3 (07/12/2026): ``action_id`` vincula a aprovação a UMA
    ação específica (ex.: ``"nova_versao:trend_rsi:v1.0.0"``) e
    ``phase_id`` a UMA fase exata (ex.: ``"Fase 2"``). Sem o vínculo,
    a aprovação não autoriza operações novas que exijam vínculo.
    """
    if scope not in SCOPES:
        raise ValueError(f"escopo desconhecido: {scope!r} "
                         f"(escopos válidos: {', '.join(SCOPES)})")
    if decision not in ("aprovado", "rejeitado"):
        raise ValueError(f"decisão inválida: {decision!r}")
    approval = ApprovalRecord(
        approval_id=str(uuid.uuid4()),
        scope=scope,
        requested_by=requested_by,
        decided_by=decided_by,
        decision=decision,
        decided_at=decided_at or datetime.now(timezone.utc),
        evidence_refs=tuple(evidence_refs),
        action_id=action_id,
        phase_id=phase_id,
        )
    memory.append_approval(approval)
    return approval.approval_id


def require(memory, scope: str, action: str, requested_by: str,
            phase_id: str | None = None,
            action_id: str | None = None) -> bool:
    """Exige um ApprovalRecord aprovado com o escopo exato.

    I2/I3 (07/12/2026): ``phase_id``/``action_id``, quando
    informados, exigem correspondência exata com o vínculo da
    aprovação. Se existir, devolve True. Se não existir, REGISTRA
    a tentativa negada (ApprovalRecord com decisão ``"rejeitado"``)
    e levanta ``PermissionError`` informando o escopo exigido. Se o
    registro da negação falhar (ex.: memória em modo
    somente-leitura), a recusa continua valendo — o
    ``PermissionError`` é levantado do mesmo modo.
    """
    if scope not in SCOPES:
        raise ValueError(f"escopo desconhecido: {scope!r}")
    if memory.has_approval(scope, phase_id=phase_id, action_id=action_id):
        return True
    denial = ApprovalRecord(
        approval_id=str(uuid.uuid4()),
        scope=scope,
        requested_by=requested_by,
        decided_by="governanca",
        decision="rejeitado",
        decided_at=datetime.now(timezone.utc),
        evidence_refs=(f"acao negada: {action}",
                       f"escopo exigido: {scope}"),
        )
    try:
        memory.append_approval(denial)
    except Exception:
        # A recusa não depende do registro da negação.
        pass
    raise PermissionError(
        f"ação recusada: {action!r} exige ApprovalRecord aprovado com "
        f"escopo {scope!r} ({_SCOPE_DESCRIPTIONS[scope]}); nenhuma "
        f"aprovação implica outra (não-transitividade, §1.4)")


def guard_operacao_real(memory, requested_by: str) -> bool:
    """Exige escopo ``operacao_real`` antes de qualquer operação real."""
    return require(memory, "operacao_real", "operacao real", requested_by)


def guard_abertura_holdout(memory, requested_by: str,
                           candidate: str | None = None) -> bool:
    """Pré-checagem (NÃO consome): exige escopo ``abertura_holdout``.

    Com ``candidate``, exige também o vínculo exato à ação
    ``abertura_holdout:<candidato>`` (R2). Sem candidato, só o
    escopo é verificado — é uma pré-checagem fraca; a abertura REAL,
    com consumo único, é ``open_holdout()``. O holdout é
    default-deny (D5): sem aprovação, qualquer leitura é recusada e
    a tentativa é registrada.
    """
    action_id = (f"abertura_holdout:{candidate}" if candidate else None)
    return require(memory, "abertura_holdout",
                   f"abertura do holdout (candidato: {candidate})",
                   requested_by, action_id=action_id)


def guard_ativacao_risco(memory, requested_by: str) -> bool:
    """Exige escopo ``ativacao_risco`` antes de ativar o módulo risk."""
    return require(memory, "ativacao_risco",
                   "ativacao do modulo risk", requested_by)


def guard_fase(memory, phase: str, requested_by: str) -> bool:
    """Exige escopo ``fase`` com a fase exata declarada (I3).

    A correspondência é por igualdade exata do ``phase_id`` — nunca
    por substring: "Fase 2" não autoriza "Fase 20" nem "pré-Fase 2".
    """
    return require(memory, "fase", f"trabalho da {phase}", requested_by,
                   phase_id=phase)


# ---------------------------------------------------------------------------
# Abertura do holdout (R2, missão de conclusão da Fase 2)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HoldoutSession:
    """Sessão autorizada de leitura do holdout (R2).

    Semântica documentada:
    - ABERTURA: o ato único de autorizar a avaliação de UM candidato
      no holdout. Consome a aprovação (uso único) e emite UMA sessão.
    - SESSÃO: o contexto delimitado da avaliação — um candidato
      (``strategy:symbol:timeframe``), um período. Leituras dentro
      da sessão não precisam de nova autorização, mas não criam
      outra sessão nem reabrem o holdout.
    - LEITURA: acesso às linhas do holdout dentro de uma sessão:
      ``df[dev_end_idx:]`` (o aquecimento são os ``warm_up`` candles
      antes de ``dev_end_idx``, nunca avaliados, §2.1).

    A sessão é um registro imutável (frozen): ela PROVA a abertura,
    mas não carrega os dados — o chamador mantém o DataFrame e usa
    ``dev_end_idx``/``n_rows`` para delimitar o holdout. O consumo
    da aprovação fica registrado em ``approval_consumptions``
    (append-only, com hash), auditável por ``verify_integrity()``.
    """
    session_id: str
    approval_id: str
    candidate: str          # "estrategia:simbolo:timeframe"
    strategy_name: str
    symbol: str
    timeframe: str
    dev_start_idx: int
    dev_end_idx: int
    n_rows: int
    opened_at: datetime
    requested_by: str


def open_holdout(memory, approval_id: str, candidate: str, df,
                 requested_by: str, warm_up: int = 250,
                 dev_months: int = 24,
                 holdout_months: int = 12) -> HoldoutSession:
    """A abertura REAL do holdout (R2): o ato que consome a aprovação.

    Antes desta função, NÃO existia ponto de abertura imposto: o
    holdout são arquivos em ``storage/history_4y/`` e as funções de
    divisão (``strategies/holdout.py``) podiam ser chamadas por
    qualquer um. A partir daqui, a avaliação no holdout passa por
    esta função — ela é o ato de abertura.

    Passos:
    1. Valida o candidato (``"estrategia:simbolo:timeframe"``).
    2. Valida a aprovação: existe, aprovada, escopo
       ``abertura_holdout``, vinculada à ação exata
       ``abertura_holdout:<candidato>``. Aprovação genérica ou
       antiga (sem vínculo) NÃO abre.
    3. Verifica os dados ANTES de consumir: calcula a divisão
       (24 meses de desenvolvimento + 12 de holdout, com
       aquecimento) sobre o DataFrame fornecido. Se não houver
       holdout legível, a abertura falha e NADA é consumido.
    4. Numa ÚNICA transação, revalida o não-consumo (fecha a janela
       de corrida entre a checagem e o consumo) e consome a
       aprovação em ``approval_consumptions``.
    5. Emite a sessão.

    A recusa (aprovação inválida, candidato inválido, dados
    insuficientes) levanta ``ValueError`` e não consome nada. A
    sessão emitida não autoriza outro candidato nem outra abertura.
    """
    parts = candidate.split(":") if isinstance(candidate, str) else []
    if len(parts) != 3 or not all(p.strip() for p in parts):
        raise ValueError(
            f"candidato inválido: {candidate!r} — esperado "
            f"'estrategia:simbolo:timeframe', ex.: 'trend_rsi:BTC:1h'")
    strategy_name, symbol, timeframe = (p.strip() for p in parts)
    action_id = f"abertura_holdout:{candidate}"
    approval = memory.get_approval(approval_id)
    if approval is None:
        raise ValueError(f"ApprovalRecord não encontrado: {approval_id}")
    if approval.decision != "aprovado":
        raise ValueError(
            f"ApprovalRecord {approval_id} não está aprovado "
            f"(decisão: {approval.decision})")
    if approval.scope != "abertura_holdout":
        raise ValueError(
            f"ApprovalRecord {approval_id} tem escopo "
            f"{approval.scope!r}, mas a abertura do holdout exige "
            f"escopo 'abertura_holdout' (não-transitividade, §1.4)")
    if approval.action_id != action_id:
        raise ValueError(
            f"ApprovalRecord {approval_id} não está vinculado à ação "
            f"{action_id!r} (vínculo da aprovação: "
            f"{approval.action_id!r}) — uma aprovação genérica ou "
            f"antiga não abre o holdout (R2)")
    # Import local: core não importa strategies no nível do módulo
    # (o núcleo não conhece séries nem backtests); a divisão é
    # necessária só aqui, no ato de abertura.
    from strategies.holdout import split_development
    dev_start_idx, dev_end_idx = split_development(
        df, warm_up=warm_up, dev_months=dev_months,
        holdout_months=holdout_months)
    with memory.transaction():
        if memory.is_approval_consumed(approval_id):
            raise ValueError(
                f"ApprovalRecord {approval_id} já foi consumido "
                f"(uso único, R2)")
        memory.consume_approval(approval_id, consumed_by=action_id)
    return HoldoutSession(
        session_id=str(uuid.uuid4()),
        approval_id=approval_id,
        candidate=candidate,
        strategy_name=strategy_name,
        symbol=symbol,
        timeframe=timeframe,
        dev_start_idx=int(dev_start_idx),
        dev_end_idx=int(dev_end_idx),
        n_rows=len(df),
        opened_at=datetime.now(timezone.utc),
        requested_by=requested_by,
    )
