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

A abertura do holdout é o ato ``open_holdout()`` (R2) ou
``mint_holdout_session()`` (Wave 2b, W2-F): valida a aprovação
vinculada à ação exata, consome-a (uso único, atômico) e emite uma
``HoldoutSession``. ``open_holdout`` minta E vincula quando o
DataFrame já está em mãos; ``mint_holdout_session`` minta a sessão
NÃO VINCULADA a partir da autorização + da identidade da série
(sem DataFrame) e o vínculo acontece depois, em
``strategies.holdout.bind_session``, após o carregamento guardado.
Os guards (``guard_*``) são só pré-checagem — verificam sem
consumir. Nenhuma função aqui ativa o risco ou executa operações.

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
    "guard_experimento",
    "guard_fase",
    "open_holdout",
    "mint_holdout_session",
    "session_covers",
    "session_is_bound",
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


def guard_experimento(memory, requested_by: str,
                      hypothesis_id: str | None = None) -> bool:
    """Exige escopo ``experimento`` antes de gravar um experimento.

    G1 / I-25 (P-11, 10/12/2026): impor ``require()`` sem exceção
    no caminho de gravação. Com ``hypothesis_id``, exige também o
    vínculo exato à ação ``experimento:<hypothesis_id>`` — uma
    aprovação genérica de escopo ``experimento``, sem o vínculo,
    NÃO autoriza nenhuma gravação (fail-closed; mesmo padrão de
    vínculo de ``guard_abertura_holdout``/``open_holdout``, R2).
    Sem ``hypothesis_id``, só o escopo é verificado — é uma
    pré-checagem fraca; o caminho de gravação sempre declara a
    hipótese. Sem aprovação, levanta ``PermissionError`` e a
    tentativa negada é registrada (via ``require()``).

    FIAÇÃO PENDENTE (fora de ``core/governance.py``): este gate só
    impõe a governança quando chamado no caminho de gravação.
    Quem deve chamá-lo, antes de qualquer escrita:

    - ``learning/lab.py::run_experiment`` — no início, antes das
      demais validações::

          from core.governance import guard_experimento
          guard_experimento(memory, requested_by,
                            hypothesis_id=hypothesis.hypothesis_id)

    - ``learning/engine.py::learn()`` — no início, antes de
      agregar/gravar aprendizados, com a hipótese declarada da
      rodada (ou o identificador da agregação, quando ``learn()``
      não tiver uma única hipótese).

    Até a fiação, o G1 NÃO está resolvido: o gate existe e é
    testado aqui (``tests/test_core_governance.py``,
    ``TestGuardExperimento``), mas ``run_experiment``/``learn()``
    ainda gravam sem chamá-lo. O teste de critério do plano —
    ``tests/test_learning_lab.py::test_run_experiment_sem_aprovacao_recusado``
    — só passa após a fiação.
    """
    action_id = (f"experimento:{hypothesis_id}"
                 if hypothesis_id else None)
    action = (f"experimento {hypothesis_id}"
              if hypothesis_id else "experimento")
    return require(memory, "experimento", action, requested_by,
                   action_id=action_id)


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

    Dois estados (Wave 2b, redesenho da mintagem — W2-F):
    - NÃO VINCULADA: mintada por ``mint_holdout_session`` a partir
      da autorização + da identidade da série (símbolo/timeframe/
      fonte), SEM o DataFrame. ``dev_start_idx``/``dev_end_idx``/
      ``n_rows`` são ``None``. Ela autoriza CARREGAR a série
      (``load_history(period="4y", session=...)`` valida só a
      identidade), mas NÃO delimita nada: ``dev_segment_from_session``
      recusa sessão não vinculada.
    - VINCULADA: após ``strategies.holdout.bind_session`` validar a
      série carregada contra a sessão (símbolo/timeframe/fonte +
      cobertura) e preencher os índices. Só a sessão vinculada
      delimita desenvolvimento/holdout.

    A sessão é um registro imutável (frozen): ela PROVA a abertura,
    mas não carrega os dados — o chamador mantém o DataFrame e usa
    ``dev_end_idx``/``n_rows`` para delimitar o holdout. O consumo
    da aprovação fica registrado em ``approval_consumptions``
    (append-only, com hash), auditável por ``verify_integrity()``.

    ``source``/``warm_up``/``dev_months``/``holdout_months`` são os
    parâmetros declarados NA MINTAGEM: o vínculo usa ESTES valores,
    nunca valores escolhidos na hora da carga. ``source=None``
    significa "não declarada" (sessões antigas, mintadas por
    ``open_holdout`` sem fonte explícita).
    """
    session_id: str
    approval_id: str
    candidate: str          # "estrategia:simbolo:timeframe"
    strategy_name: str
    symbol: str
    timeframe: str
    opened_at: datetime
    requested_by: str
    source: str | None = None
    warm_up: int = 250
    dev_months: int = 24
    holdout_months: int = 12
    dev_start_idx: int | None = None
    dev_end_idx: int | None = None
    n_rows: int | None = None


def session_is_bound(session) -> bool:
    """A sessão já foi vinculada a uma série carregada?

    Vinculada = os três índices presentes (``bind_session`` já
    rodou). Não vinculada = os três ``None`` (mintada por
    ``mint_holdout_session``). Estado misto (só alguns índices) é
    inválido — nunca é construído pelos caminhos oficiais; quem
    recebe um estado misto deve recusá-lo (ver ``bind_session`` e
    ``desserializar_sessao``).
    """
    if not isinstance(session, HoldoutSession):
        return False
    idx = (session.dev_start_idx, session.dev_end_idx, session.n_rows)
    if all(v is None for v in idx):
        return False
    if all(isinstance(v, int) for v in idx):
        return True
    return False


def session_covers(session, symbol: str, timeframe: str) -> bool:
    """A sessão cobre a série pedida (símbolo/timeframe)?

    Guarda H1 (P-38): uma ``HoldoutSession`` vale só para o candidato
    declarado em ``open_holdout`` — ela não autoriza outra série.
    ``data.history.load_history(period="4y", session=...)`` usa esta
    checagem; sessão de outra série é recusada antes de qualquer
    leitura.
    """
    if not isinstance(session, HoldoutSession):
        return False
    return (str(session.symbol).upper() == str(symbol).upper()
            and str(session.timeframe) == str(timeframe))


def _parse_candidate(candidate):
    """``"estrategia:simbolo:timeframe"`` -> (strategy, symbol, tf).

    Levanta ``ValueError`` se o formato for inválido. Não consome
    nada: a validação do candidato vem antes de qualquer consumo.
    """
    parts = candidate.split(":") if isinstance(candidate, str) else []
    if len(parts) != 3 or not all(p.strip() for p in parts):
        raise ValueError(
            f"candidato inválido: {candidate!r} — esperado "
            f"'estrategia:simbolo:timeframe', ex.: 'trend_rsi:BTC:1h'")
    return tuple(p.strip() for p in parts)


def _validate_holdout_approval(memory, approval_id, candidate):
    """Valida a aprovação da abertura (sem consumir).

    Exige: existe, aprovada, escopo ``abertura_holdout``, vinculada
    à ação exata ``abertura_holdout:<candidato>``. Aprovação
    genérica ou antiga (sem vínculo) NÃO abre. Levanta
    ``ValueError`` e não consome nada.
    """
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
    return approval


def _validate_mint_params(source, warm_up, dev_months, holdout_months):
    """Valida fonte e parâmetros da divisão, sem consumir nada."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError(
            "fonte da série inválida: a mintagem exige a fonte "
            f"declarada (ex.: 'coinbase'), recebido {source!r}")
    if not isinstance(warm_up, int) or isinstance(warm_up, bool) \
            or warm_up < 0:
        raise ValueError(
            f"warm_up inválido: {warm_up!r} — esperado inteiro >= 0")
    for nome, valor in (("dev_months", dev_months),
                        ("holdout_months", holdout_months)):
        if not isinstance(valor, int) or isinstance(valor, bool) \
                or valor < 1:
            raise ValueError(
                f"{nome} inválido: {valor!r} — esperado inteiro >= 1")
    return source.strip().lower()


def _consume_holdout_approval(memory, approval_id, action_id):
    """Consome a aprovação em transação única (uso único, R2).

    Revalida o não-consumo dentro da transação (fecha a janela de
    corrida entre a checagem e o consumo). Levanta ``ValueError``
    se já consumida.
    """
    with memory.transaction():
        if memory.is_approval_consumed(approval_id):
            raise ValueError(
                f"ApprovalRecord {approval_id} já foi consumido "
                f"(uso único, R2)")
        memory.consume_approval(approval_id, consumed_by=action_id)


def mint_holdout_session(memory, approval_id: str, candidate: str,
                         source: str, requested_by: str,
                         warm_up: int = 250, dev_months: int = 24,
                         holdout_months: int = 12) -> HoldoutSession:
    """Minta a sessão do holdout SEM o DataFrame (Wave 2b, W2-F).

    Redesenho da causa raiz do bloqueio da Wave 2a: ``open_holdout``
    exigia o DataFrame para mintar, mas carregar o DataFrame exigia
    sessão — não havia chamador de produção. Aqui a sessão nasce da
    AUTORIZAÇÃO + da IDENTIDADE da série (símbolo/timeframe/fonte):
    valida o candidato, valida a aprovação vinculada à ação exata,
    valida fonte e parâmetros, consome a aprovação (uso único,
    atômico) e emite uma sessão NÃO VINCULADA (índices ``None``).

    A sessão não vinculada autoriza CARREGAR a série
    (``data.history.load_history(period="4y", session=...)`` valida
    só símbolo/timeframe); o vínculo com os índices acontece depois,
    em ``strategies.holdout.bind_session``, que valida a série
    carregada contra a sessão e recusa divergência.

    Isto entrega o MECANISMO. A CERIMÔNIA DE USO — decidir e
    registrar a autorização de uma abertura real — continua
    dependendo de decisão humana (Kauã/Atlas): mintar só funciona
    com um ``approval_id`` de uma aprovação já registrada por eles
    (``authorize`` com escopo ``abertura_holdout`` e vínculo à ação
    exata). Mintar NÃO autoriza nada por si só.

    A recusa (aprovação inválida, candidato/fonte/parâmetros
    inválidos) levanta ``ValueError`` e não consome nada.
    """
    strategy_name, symbol, timeframe = _parse_candidate(candidate)
    source = _validate_mint_params(source, warm_up, dev_months,
                                   holdout_months)
    _validate_holdout_approval(memory, approval_id, candidate)
    action_id = f"abertura_holdout:{candidate}"
    _consume_holdout_approval(memory, approval_id, action_id)
    return HoldoutSession(
        session_id=str(uuid.uuid4()),
        approval_id=approval_id,
        candidate=candidate,
        strategy_name=strategy_name,
        symbol=symbol,
        timeframe=timeframe,
        source=source,
        warm_up=int(warm_up),
        dev_months=int(dev_months),
        holdout_months=int(holdout_months),
        dev_start_idx=None,
        dev_end_idx=None,
        n_rows=None,
        opened_at=datetime.now(timezone.utc),
        requested_by=requested_by,
    )


def open_holdout(memory, approval_id: str, candidate: str, df,
                 requested_by: str, warm_up: int = 250,
                 dev_months: int = 24,
                 holdout_months: int = 12,
                 source: str | None = None) -> HoldoutSession:
    """A abertura REAL do holdout (R2): o ato que consome a aprovação.

    H1 (P-38, 10/12/2026): esta é a ÚNICA porta de entrada para as
    séries de 4 anos. ``data.history.load_history(period="4y")`` exige
    a sessão emitida aqui (e só para o candidato declarado — ver
    ``session_covers``); sem ela, a leitura é recusada. As cargas
    passadas que geraram o banco são fato consumado registrado
    append-only (LearningRecord H1) e sua repetição é proibida.

    Antes desta função, NÃO existia ponto de abertura imposto: o
    holdout são arquivos em ``storage/history_4y/`` e as funções de
    divisão (``strategies/holdout.py``) podiam ser chamadas por
    qualquer um. A partir daqui, a avaliação no holdout passa por
    esta função — ela é o ato de abertura.

    Caminho (Wave 2b): valida os dados ANTES de consumir (calcula a
    divisão sobre o DataFrame; se não houver holdout legível, a
    abertura falha e NADA é consumido), depois minta via
    ``mint_holdout_session`` (valida + consome a aprovação) e
    vincula a sessão com ``strategies.holdout.bind_session``. É o
    caminho com DataFrame em mãos; quando o DataFrame ainda não
    existe (o caso de produção), use ``mint_holdout_session`` +
    ``load_history`` + ``bind_session``.

    ``source`` (opcional): fonte declarada da série. Quando omitida,
    é inferida da coluna ``source`` do DataFrame, se ela existir e
    tiver um único valor; sem ela, a sessão fica sem fonte declarada
    (compatibilidade com sessões antigas).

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
    5. Emite a sessão vinculada.

    A recusa (aprovação inválida, candidato inválido, dados
    insuficientes) levanta ``ValueError`` e não consome nada. A
    sessão emitida não autoriza outro candidato nem outra abertura.
    """
    from strategies.holdout import bind_session, split_development
    strategy_name, symbol, timeframe = _parse_candidate(candidate)
    _validate_mint_params(
        source if source is not None else "coinbase",
        warm_up, dev_months, holdout_months)
    if source is None:
        source = _infer_source_from_df(df)
    # Passo 3 — verificar os dados ANTES de consumir.
    split_development(df, warm_up=warm_up, dev_months=dev_months,
                      holdout_months=holdout_months)
    session = mint_holdout_session(
        memory, approval_id, candidate, source, requested_by,
        warm_up=warm_up, dev_months=dev_months,
        holdout_months=holdout_months)
    # Passo 5 — vincular (recalcula a mesma divisão, determinística).
    return bind_session(df, session)


def _infer_source_from_df(df):
    """Fonte única da coluna ``source`` do DataFrame, ou None.

    Compatibilidade: o caminho antigo (``open_holdout`` sem fonte
    explícita) não declarava fonte. Sem coluna, ou com mais de um
    valor, devolve None (sessão sem fonte declarada).
    """
    try:
        values = df["source"]
    except (KeyError, TypeError):
        return None
    try:
        unique = values.dropna().unique()
    except (AttributeError, TypeError):
        return None
    if len(unique) != 1:
        return None
    value = str(unique[0]).strip()
    return value.lower() if value else None
