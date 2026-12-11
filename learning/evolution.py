"""Sistema de evolução — Nível 2 (Fase 3, sub-etapa 3.6).

Transforma aprendizados registrados na memória em propostas de
hipóteses pré-registradas (``HypothesisRecord`` com origem
``"motor"`` e estado inicial ``"proposta"``).

A evolução SÓ PROPÕE: ela nunca chama ``core/library``, nunca muda
o estado de uma estratégia, nunca cria versão e nunca altera
parâmetro. A criação de uma versão a partir de uma proposta passa
por ``library.register_version`` com aprovação humana, como na
Fase 2 (proposta técnica §5, passo 8; §9, 3.6).

Regras de proposta (proposta técnica §7.2 e §7.3):
- só aprendizados com confiança ``"media"`` ou ``"alta"`` geram
  proposta; confiança ``"baixa"`` é ignorada;
- só aprendizados com evidência positiva geram proposta (EVO-1):
  o filtro usa o MESMO predicado do motor
  (``learning.engine._has_positive_evidence``) — um aprendizado
  ``"media"``/``"alta"`` cujo statement diz "sem evidência de
  vantagem" não gera proposta;
- a hipótese é uma afirmação falsificável no formato
  ``"Em <escopo>, <efeito> quando <condição>, medido por
  <métrica>"``, com os critérios de aprovação/descarte declarados
  junto (campo ``approval_criteria``);
- afirmação sobre um regime específico exige ao menos 30 trades
  na célula (estratégia × regime); a aprovação global exige ao
  menos 30 trades no total (EVO-2: a checagem usa
  ``aggregate_by_regime`` do motor, sobre os trades — nunca o
  número citado no texto do aprendizado);
- a proposta cita o IC descritivamente (EVO-2, P-33): o IC é
  registrado no texto da hipótese como informação, NUNCA como
  critério de aprovação nesta rodada;
- aprendizados já corrigidos por uma errata (EVO-ERRATA) e os
  próprios registros de errata nunca geram proposta;
- a proposta é idempotente: um aprendizado cuja proposta já existe
  (mesmo ``statement`` em ``hypotheses``) não gera duplicata.
"""
import json
import uuid
from datetime import datetime, timezone

from core.contracts import HypothesisRecord, HypothesisState, LearningRecord
from learning.engine import (
    _combo_bootstrap,
    _has_positive_evidence,
    _ic_clause,
    _is_errata_record,
    _parse_learning_title,
    aggregate_by_regime,
    superseded_learning_ids,
)

__all__ = ["propose_from_learnings", "describe_proposal"]

# Confianças que geram proposta, em ordem de prioridade.
_CONFIDENCE_RANK = {"alta": 0, "media": 1}

# EVO-2: amostra mínima verificada nos trades — 30 na célula
# (escopo de regime) ou 30 no total (escopo global). Mesmo valor
# da regra dos 30 do motor (proposta técnica §7.2, item 8).
_MIN_TRADES_CELL = 30

# Critérios de aprovação/descarte declarados em toda proposta
# (proposta técnica §7.2, itens 1, 3 e 6).
_CRITERIA_EXPECTANCY = (
    "expectância líquida > 0 com IC 90% do bootstrap com limite "
    "inferior > 0 em segmento de validação"
)
_CRITERIA_R1 = "R1 p-valor corrigido (família 2m) < 0,05"
_CRITERIA_SAMPLE = "ao menos 30 trades no conjunto avaliado"
# Critério adicional, só quando a afirmação é sobre um regime
# específico (proposta técnica §7.2, item 8).
_CRITERIA_REGIME_SAMPLE = (
    "ao menos 30 trades por célula, quando a afirmação for sobre "
    "um regime específico"
)

# Escopo genérico, usado quando o aprendizado não permite extrair
# um escopo mais específico do título ou do enunciado.
_GENERIC_SCOPE = "todo o conjunto avaliado"


def _learning_from_row(row: dict) -> LearningRecord:
    """Reconstrói um LearningRecord a partir de uma linha de ``fetch_all``."""
    return LearningRecord(
        learning_id=row["learning_id"],
        title=row["title"],
        statement=row["statement"],
        evidence_refs=tuple(json.loads(row["evidence_refs_json"])),
        confidence=row["confidence"],
        created_at=datetime.fromisoformat(
            row["created_at"].replace("Z", "+00:00")),
    )


def _scope_text(scope: str) -> tuple[str, bool]:
    """Texto do escopo da hipótese a partir do escopo verificado
    do título (EVO-2): o escopo vem do parse do título, não de
    busca por palavra-chave no texto — o título é dado, o texto
    é narrativa. Devolve ``(escopo, eh_regime_especifico)``.
    """
    if scope == "global":
        return _GENERIC_SCOPE, False
    labels = {
        "tendencia": "regime de tendência",
        "consolidacao": "regime de consolidação",
        "indefinido": "regime indefinido",
    }
    return labels.get(scope, f"regime de {scope}"), True


def _build_statement(learning: LearningRecord, scope: str) -> str:
    """Monta a afirmação falsificável da proposta.

    Formato: ``"Em <escopo>, <efeito> quando <condição>, medido
    por <métrica>"``. O efeito é a reprodução do padrão observado
    no aprendizado; a condição é o teste em dados não usados na
    formulação do aprendizado (validação fora-da-amostra, §7.3).
    """
    statement = learning.statement.strip().rstrip(".")
    return (
        f"Em {scope}, o padrão observado ({statement}) se reproduz "
        f"quando testado em dados não usados na formulação do "
        f"aprendizado, medido por expectância líquida"
    )


def _build_criteria(is_regime_specific: bool) -> tuple:
    """Critérios de aprovação/descarte declarados na proposta."""
    criteria = [_CRITERIA_EXPECTANCY, _CRITERIA_R1, _CRITERIA_SAMPLE]
    if is_regime_specific:
        criteria.append(_CRITERIA_REGIME_SAMPLE)
    return tuple(criteria)


def propose_from_learnings(memory, as_of=None,
                           max_proposals=None) -> list:
    """Gera propostas de hipóteses a partir dos aprendizados.

    Lê ``fetch_all("learnings")``; para cada aprendizado com
    confiança ``"media"`` ou ``"alta"`` **e** evidência positiva
    (``_has_positive_evidence`` do motor — mesmo predicado usado
    por ``propose_hypotheses``) gera UMA proposta
    (``HypothesisRecord`` com ``origin="motor"`` e
    ``preregistered_at`` em ``as_of`` ou agora, UTC), com evento
    inicial ``HypothesisState`` (``new_state="proposta"``).
    Aprendizados de confiança ``"baixa"`` são ignorados, assim como
    aprendizados ``"media"``/``"alta"`` sem evidência positiva
    (EVO-1: sem eles, 6 aprendizados ``"media"`` "sem evidência"
    do banco gerariam propostas sem fundamento); aprendizados cuja
    proposta já existe (mesmo ``statement`` em ``hypotheses``) não
    geram duplicata.

    EVO-ERRATA: aprendizados já corrigidos por uma errata B5 (o
    ``learning_id`` aparece como alvo de um ref ``errata_de:`` em
    outro aprendizado) e os próprios registros de errata são
    pulados — o original corrigido é fato histórico, não fonte de
    proposta.

    EVO-2: antes de propor, a amostra é verificada nos trades
    (``aggregate_by_regime``): escopo de regime exige >= 30 trades
    na célula; escopo global exige >= 30 trades no total. O
    título do aprendizado precisa identificar a combinação
    (formato do ``learn``) — sem ele, não há como verificar a
    amostra e a proposta NÃO é gerada (fail-closed). O IC da
    combinação é citado no texto da hipótese como informação
    descritiva (P-33) — nunca como critério de aprovação.

    Todas as gravações acontecem numa única ``memory.transaction()``:
    ou todas as propostas são registradas, ou nenhuma é.

    ``max_proposals`` limita o número de propostas geradas,
    priorizando confiança ``"alta"`` antes de ``"media"``; dentro
    da mesma confiança vale a ordem de registro dos aprendizados.

    Devolve a lista das hipóteses gravadas (vazia quando nada há
    a propor). Não altera nenhuma outra tabela.
    """
    now = as_of if as_of is not None else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    learnings = [_learning_from_row(row)
                 for row in memory.fetch_all("learnings")]
    existing_statements = {row["statement"]
                           for row in memory.fetch_all("hypotheses")}
    superseded = superseded_learning_ids(memory)

    # EVO-1: confiança media/alta NÃO basta — o aprendizado precisa
    # afirmar evidência positiva, pelo mesmo predicado do motor
    # (learning/engine.py::_has_positive_evidence). Sem esta checagem,
    # aprendizados "media" com statement "sem evidência de vantagem"
    # geravam propostas sem fundamento.
    # EVO-ERRATA: fora os corrigidos por errata e as próprias erratas.
    candidates = [learning for learning in learnings
                  if learning.confidence in _CONFIDENCE_RANK
                  and _has_positive_evidence(learning.statement)
                  and learning.learning_id not in superseded
                  and not _is_errata_record(learning.evidence_refs)]
    # "alta" antes de "media"; a ordenação é estável, então dentro
    # da mesma confiança vale a ordem de registro (seq).
    candidates.sort(key=lambda l: _CONFIDENCE_RANK[l.confidence])

    proposals = []
    for learning in candidates:
        if (max_proposals is not None
                and len(proposals) >= max_proposals):
            break
        # EVO-2: amostra verificável nos trades. Sem título no
        # formato do `learn`, não há combinação a verificar —
        # fail-closed, sem proposta.
        parsed = _parse_learning_title(learning.title)
        if parsed is None:
            continue
        name, version, symbol, timeframe, scope = parsed
        aggregate = aggregate_by_regime(memory, name, version,
                                        symbol, timeframe)
        if scope == "global":
            n_cell = aggregate["global"]["n_trades"]
        else:
            cell = aggregate["por_regime"].get(scope)
            n_cell = cell["n_trades"] if cell is not None else 0
        if n_cell < _MIN_TRADES_CELL:
            continue
        scope_text, is_regime_specific = _scope_text(scope)
        statement = _build_statement(learning, scope_text)
        # EVO-2 (P-33): o IC é citado descritivamente — nunca
        # critério. Sem avaliação registrada, registra-se a ausência.
        evs = [ev for ev in memory.fetch_all("evaluations")
               if (ev["strategy_name"] == name
                   and ev["strategy_version"] == version
                   and ev["symbol"] == symbol
                   and ev["timeframe"] == timeframe)]
        if evs:
            status, ci_low, ci_high, n_months, _reason = \
                _combo_bootstrap(memory, evs,
                                 (name, version, symbol, timeframe))
        else:
            status, ci_low, ci_high, n_months = (
                "sem_avaliacao", None, None, 0)
        ic_text = _ic_clause(status, ci_low, ci_high, n_months, scope)
        statement = (f"{statement}; {ic_text} (descritivo — P-33: "
                     "o IC não é critério de aprovação nesta rodada)")
        if statement in existing_statements:
            continue
        hypothesis = HypothesisRecord(
            hypothesis_id=str(uuid.uuid4()),
            title=f"Investigar: {learning.title}",
            statement=statement,
            origin="motor",
            preregistered_at=now,
            approval_criteria=_build_criteria(is_regime_specific),
            experiment_ids=(),
        )
        proposals.append(hypothesis)
        existing_statements.add(statement)

    if not proposals:
        return []

    with memory.transaction():
        for hypothesis in proposals:
            memory.append_hypothesis(hypothesis)
            memory.append_hypothesis_state(HypothesisState(
                state_id=0,
                hypothesis_id=hypothesis.hypothesis_id,
                old_state=None,
                new_state="proposta",
                approval_id=None,
                decided_at=now,
                created_at=now,
            ))
    return proposals


def describe_proposal(hypothesis: HypothesisRecord,
                      learning: LearningRecord) -> str:
    """Texto legível da proposta, citando o aprendizado de origem.

    Função pura: não lê nem escreve no banco. Cita o
    ``learning_id``, a confiança do aprendizado e as evidências
    (``evidence_refs``) que o sustentam.
    """
    if learning.evidence_refs:
        refs = ", ".join(learning.evidence_refs)
    else:
        refs = "nenhuma evidência registrada"
    return (
        f"Proposta '{hypothesis.title}' "
        f"(hipótese {hypothesis.hypothesis_id}): {hypothesis.statement}. "
        f"Origem: aprendizado {learning.learning_id} "
        f"('{learning.title}', confiança {learning.confidence}); "
        f"evidências: {refs}."
    )
