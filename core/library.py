"""Biblioteca de estratégias (Fase 2, módulo 5).

Especificação: docs/FASE1_DESENHO_TECNICO.md §4.

- Uma estratégia só existe no núcleo quando registrada em
  ``strategy_versions`` (contrato C12). Não há campo de estado
  nesta tabela: o estado atual é derivado exclusivamente do log
  ``strategy_states`` (contrato C13, §4.2).
- O registro inicial é UM ÚNICO ATO, coberto por UM ÚNICO
  ``ApprovalRecord`` de escopo ``nova_versao``: a linha da versão
  E o primeiro evento de estado (``old_state = None``) são
  persistidos na MESMA transação — se qualquer parte falhar,
  nenhuma das duas linhas é persistida (§4.4).
- Transições POSTERIORES usam o escopo ``mudanca_estado_estrategia``,
  cada uma com o seu próprio ``ApprovalRecord`` (§2.7, §4.2).
- ``REPROVADA`` é final para aquela versão; ``VALIDADA`` pode
  perder a validade. Nenhuma transição é automática e nenhuma
  classificação significa garantia de lucro.

Este módulo não altera regra nem parâmetro de nenhuma estratégia:
o registro aponta para o código existente (``strategies/*.py``).
"""
from datetime import datetime, timezone

from .contracts import StrategyState, StrategyVersion
from .governance import authorize  # noqa: F401  (reexportado p/ conveniência)

__all__ = [
    "ALLOWED_TRANSITIONS",
    "register_version",
    "change_state",
    "current_state",
    "get_version",
    "list_versions",
]

STATES = ("NOVA", "EM INVESTIGACAO", "VALIDADA", "REPROVADA",
          "EM MONITORAMENTO")

# Transições permitidas (§4.2). Todas exigem ApprovalRecord.
ALLOWED_TRANSITIONS = {
    "NOVA": ("EM INVESTIGACAO", "REPROVADA"),
    "EM INVESTIGACAO": ("VALIDADA", "REPROVADA"),
    "VALIDADA": ("EM MONITORAMENTO", "REPROVADA"),
    "EM MONITORAMENTO": ("VALIDADA", "REPROVADA"),
    "REPROVADA": (),
}


def _check_approval(memory, approval_id: str, scope: str,
                    action_id: str) -> None:
    """A aprovação existe, está aprovada, tem o escopo exato, está
    vinculada à ação exata (I2) e ainda não foi consumida?

    Em caso positivo, CONSOME a aprovação (uso único, I2): o consumo
    é registrado em ``approval_consumptions``. Esta função deve ser
    chamada DENTRO da transação da ação autorizada — se a ação
    falhar, o rollback desfaz o consumo junto.

    Formato do ``action_id`` (determinístico, exato):
    - registro: ``nova_versao:<nome>:<versao>``
    - transição: ``mudanca_estado_estrategia:<nome>:<versao>:<novo_estado>``
    """
    approval = memory.get_approval(approval_id)
    if approval is None:
        raise ValueError(f"ApprovalRecord não encontrado: {approval_id}")
    if approval.decision != "aprovado":
        raise ValueError(
            f"ApprovalRecord {approval_id} não está aprovado "
            f"(decisão: {approval.decision})")
    if approval.scope != scope:
        raise ValueError(
            f"ApprovalRecord {approval_id} tem escopo {approval.scope!r}, "
            f"mas a ação exige escopo {scope!r} (não-transitividade, §1.4)")
    if approval.action_id != action_id:
        raise ValueError(
            f"ApprovalRecord {approval_id} não está vinculado à ação "
            f"{action_id!r} (vínculo da aprovação: "
            f"{approval.action_id!r}) — uma aprovação só autoriza a "
            f"sua ação específica (I2); aprovações sem vínculo não "
            f"autorizam operações novas")
    if memory.is_approval_consumed(approval_id):
        raise ValueError(
            f"ApprovalRecord {approval_id} já foi consumido "
            f"(uso único, I2)")
    memory.consume_approval(approval_id, consumed_by=action_id)


def register_version(memory, version: StrategyVersion,
                     initial_state: str, approval_id: str,
                     decided_at: datetime | None = None) -> StrategyState:
    """Registra uma versão + o seu primeiro evento de estado (§4.4).

    UM ÚNICO ATO atômico: a linha em ``strategy_versions`` e o
    primeiro evento em ``strategy_states`` (``old_state = None``)
    são persistidos na mesma transação, cobertos por UM ÚNICO
    ``ApprovalRecord`` de escopo ``nova_versao`` (que deve existir
    antes — a aprovação é pré-condição do ato, não parte dele).
    Recusa duplicata de (``strategy_name``, ``version``).
    Devolve o evento de estado inicial, com o ``state_id`` atribuído.

    I2 (07/12/2026): a aprovação deve estar vinculada à ação exata
    ``nova_versao:<nome>:<versao>`` e é CONSUMIDA pelo registro
    (uso único). A checagem de duplicata acontece ANTES do consumo:
    uma tentativa de duplicata não gasta a aprovação.
    """
    if initial_state not in STATES:
        raise ValueError(f"estado inicial inválido: {initial_state!r}")
    if memory.get_strategy_version(version.strategy_name,
                                   version.version) is not None:
        raise ValueError(
            f"versão já registrada: {version.strategy_name} "
            f"{version.version}")
    action_id = f"nova_versao:{version.strategy_name}:{version.version}"
    decided = decided_at or datetime.now(timezone.utc)
    with memory.transaction():
        _check_approval(memory, approval_id, "nova_versao", action_id)
        memory.append_strategy_version(version)
        event = StrategyState(
            state_id=0,
            strategy_name=version.strategy_name,
            version=version.version,
            old_state=None,
            new_state=initial_state,
            approval_id=approval_id,
            decided_at=decided,
            created_at=decided,
        )
        state_id = memory.append_strategy_state(event)
    stored = memory.get_strategy_state_by_id(state_id)
    assert stored is not None
    return stored


def change_state(memory, name: str, version: str, new_state: str,
                 approval_id: str,
                 decided_at: datetime | None = None) -> StrategyState:
    """Muda o estado de uma versão por NOVO EVENTO (§4.2).

    Valida a transição permitida, exige ``ApprovalRecord`` de escopo
    ``mudanca_estado_estrategia`` e insere o evento em
    ``strategy_states``; nunca altera linha existente. Devolve o
    evento, com o ``state_id`` atribuído.

    I2 (07/12/2026): a aprovação deve estar vinculada à ação exata
    ``mudanca_estado_estrategia:<nome>:<versao>:<novo_estado>`` e é
    CONSUMIDA pela transição (uso único). Todas as validações que
    podem falhar acontecem ANTES do consumo: uma transição inválida
    não gasta a aprovação.
    """
    if new_state not in STATES:
        raise ValueError(f"estado inválido: {new_state!r}")
    if memory.get_strategy_version(name, version) is None:
        raise ValueError(f"versão não registrada: {name} {version}")
    current = memory.current_strategy_state(name, version)
    if current is None:
        raise ValueError(
            f"versão {name} {version} sem evento de estado — registro "
            f"incompleto (o registro inicial sempre cria o primeiro "
            f"evento, §4.4)")
    if new_state not in ALLOWED_TRANSITIONS[current]:
        raise ValueError(
            f"transição não permitida: {current} -> {new_state} "
            f"(permitidas a partir de {current}: "
            f"{', '.join(ALLOWED_TRANSITIONS[current]) or 'nenhuma'})")
    action_id = (f"mudanca_estado_estrategia:{name}:{version}:{new_state}")
    decided = decided_at or datetime.now(timezone.utc)
    with memory.transaction():
        _check_approval(memory, approval_id,
                        "mudanca_estado_estrategia", action_id)
        event = StrategyState(
            state_id=0,
            strategy_name=name,
            version=version,
            old_state=current,
            new_state=new_state,
            approval_id=approval_id,
            decided_at=decided,
            created_at=decided,
        )
        state_id = memory.append_strategy_state(event)
    stored = memory.get_strategy_state_by_id(state_id)
    assert stored is not None
    return stored


def current_state(memory, name: str, version: str) -> str | None:
    """Estado atual de uma versão (derivado do log, §4.2)."""
    return memory.current_strategy_state(name, version)


def get_version(memory, name: str, version: str) -> StrategyVersion | None:
    """Uma versão registrada, ou None."""
    return memory.get_strategy_version(name, version)


def list_versions(memory, state: str | None = None) -> list:
    """Todas as versões; com ``state``, só as que estão nele.

    O filtro por estado usa o estado DERIVADO do log (§4.2).
    """
    versions = memory.list_strategy_versions()
    if state is None:
        return versions
    if state not in STATES:
        raise ValueError(f"estado inválido: {state!r}")
    return [v for v in versions
            if memory.current_strategy_state(v.strategy_name, v.version)
            == state]
