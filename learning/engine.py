"""Motor de aprendizado do ORION (Fase 3, sub-etapa 3.3).

Agrega avaliações, trades e contextos em aprendizados registrados
(``LearningRecord``) e propõe hipóteses motoras falsificáveis
(``HypothesisRecord``, origem ``motor``) a partir dos aprendizados
com evidência positiva.

Regras (docs/FASE3_PROPOSTA_TECNICA.md §7.2 item 8 e §7.3):

- afirmação sobre um regime específico exige ao menos 30 trades
  NAQUELA célula (estratégia × regime); hipótese global exige ao
  menos 30 trades no total;
- confiança "alta" nunca aparece sem validação independente
  (segmento "validacao") e sem bootstrap com limite inferior > 0;
- o motor não propõe investigar vantagem onde não há evidência
  positiva (expectância > 0, PF > 1 ou nenhuma perda, bootstrap
  ``ok`` com limite inferior > 0 E R1 corrigido < 0,05);
- a ausência de intervalo de confiança é um veredicto próprio
  ("sem intervalo de confiança"), nunca um zero implícito;
- tudo é gravado numa única transação e nunca duplica o que já
  existe (mesmo título e mesmo statement).
"""
import json
import re
import uuid

from core.contracts import (
    FrozenDict,
    HypothesisRecord,
    HypothesisState,
    LearningRecord,
)
from core.governance import guard_experimento
from core.timeutil import now_utc as _now
from learning.lab import classify_evidence, confidence_for_evidence_class
from strategies.metrics import profit_factor_from_pnls

__all__ = [
    "aggregate_by_regime",
    "learn",
    "propose_hypotheses",
    "superseded_learning_ids",
]

# Prefixo canônico do vínculo errata -> original (P-04): uma errata
# registra em ``evidence_refs`` o ref ``errata_de:<learning_id>``
# do aprendizado que corrige. O vínculo é legível por máquina —
# é ele que permite à evolução e ao motor pular aprendizados já
# corrigidos (EVO-ERRATA) sem ler texto livre.
ERRATA_REF_PREFIX = "errata_de:"


def superseded_learning_ids(memory):
    """Ids dos aprendizados já corrigidos por uma errata (EVO-ERRATA).

    Lê ``fetch_all("learnings")`` e devolve o conjunto dos
    ``learning_id`` que aparecem como alvo de um ref
    ``errata_de:<id>`` em ``evidence_refs`` de outro aprendizado
    (a errata). Aprendizados nesse conjunto são fato histórico
    corrigido — nunca fonte de proposta nova. A leitura é só dos
    refs (campo, não texto livre — P-30).
    """
    superseded = set()
    for row in memory.fetch_all("learnings"):
        refs = row.get("evidence_refs_json")
        if refs is None:
            continue
        for ref in json.loads(refs):
            if isinstance(ref, str) and ref.startswith(ERRATA_REF_PREFIX):
                superseded.add(ref[len(ERRATA_REF_PREFIX):])
    return superseded


def _is_errata_record(evidence_refs):
    """O registro É uma errata (correção), não um achado?

    Uma errata carrega o próprio vínculo ``errata_de:`` nos seus
    refs. Ela corrige um aprendizado — nunca é fonte de proposta.
    """
    return any(isinstance(ref, str)
               and ref.startswith(ERRATA_REF_PREFIX)
               for ref in (evidence_refs or ()))

# Critérios de aprovação/descarte declarados junto de cada hipótese
# do motor (§7.3): falsificáveis e verificáveis em validação.
APPROVAL_CRITERIA = (
    "expectância líquida > 0 com IC 90% do bootstrap com limite "
    "inferior > 0 em segmento de validação",
    "R1 p-valor corrigido < 0,05",
    "ao menos 30 trades",
)

_MIN_TRADES_REGIME_HYPOTHESIS = 30
_MIN_TRADES_REGIME_LEARNING = 5
# Meses mínimos de bootstrap — mesmo valor de
# strategies/bootstrap.py::MIN_MONTHS (duplicado aqui para não
# criar dependência de strategies no motor; manter sincronizado).
_MIN_MONTHS_BOOTSTRAP = 12
# Limiar do R1 corrigido (Bonferroni) para afirmar vantagem.
_R1_CORRIGIDO_MAX = 0.05

_TITLE_RE = re.compile(
    r"^(.*) \((global|tendencia|consolidacao|indefinido)\)$")


def _cell(returns, pnls=None):
    """Estatísticas de uma célula: n, expectância, PF e win_rate.

    Profit factor: soma dos PnLs positivos / soma dos módulos dos
    negativos, em MOEDA (``exit_capital - entry_capital``) — a
    definição canônica ÚNICA (``strategies/metrics.profit_factor_from_pnls``,
    PF-3/SEL-PF, P-19): sem trades, ``None``; só lucros e nenhuma
    perda, ``inf``. Sem PnLs, usa os retornos (que coincidem quando
    o capital é constante). O seletor
    (``learning/selector._regime_stats``) usa a MESMA função — as
    duas camadas concordam sobre o mesmo número.
    """
    n = len(returns)
    if n == 0:
        return FrozenDict({"n_trades": 0, "expectancy": None,
                           "profit_factor": None, "win_rate": None})
    if pnls is None:
        pnls = list(returns)
    profit_factor = profit_factor_from_pnls(pnls)
    return FrozenDict({
        "n_trades": n,
        "expectancy": sum(returns) / n,
        "profit_factor": profit_factor,
        "win_rate": sum(1 for r in returns if r > 0) / n,
    })


def aggregate_by_regime(memory, strategy_name, strategy_version,
                        symbol, timeframe):
    """Agrega os trades de uma combinação por regime (``ctx-v1``).

    Trades sem ``context_id`` (ou com contexto desconhecido) são
    contados à parte em ``sem_contexto`` e NÃO entram em nenhuma
    célula de regime. Células sem trades não aparecem em
    ``por_regime``. O agregado ``global`` cobre todos os trades da
    combinação, com e sem contexto.
    """
    contexts = {row["context_id"]: row["regime"]
                for row in memory.fetch_all("contexts")}
    by_regime = {}
    by_regime_pnl = {}
    all_returns = []
    all_pnls = []
    sem_contexto = 0
    for row in memory.fetch_all("trades"):
        if (row["strategy_name"] != strategy_name
                or row["strategy_version"] != strategy_version
                or row["symbol"] != symbol
                or row["timeframe"] != timeframe):
            continue
        pnl = float(row["exit_capital"]) - float(row["entry_capital"])
        all_returns.append(row["return_net"])
        all_pnls.append(pnl)
        regime = contexts.get(row["context_id"])
        if regime is None:
            sem_contexto += 1
        else:
            by_regime.setdefault(regime, []).append(row["return_net"])
            by_regime_pnl.setdefault(regime, []).append(pnl)
    return FrozenDict({
        "global": _cell(all_returns, all_pnls),
        "por_regime": FrozenDict(
            {regime: _cell(returns, by_regime_pnl[regime])
             for regime, returns in by_regime.items()}),
        "sem_contexto": sem_contexto,
    })


def _fmt_pct(value):
    """Expectância em percentagem, no formato pt-BR ("-0,17%")."""
    if value is None:
        return "n/d"
    return f"{value * 100:.2f}%".replace(".", ",")


def _fmt_pf(value):
    """Profit factor no formato pt-BR ("0,79"); "n/d" sem perdas."""
    if value is None:
        return "n/d"
    if value == float("inf"):
        return "∞"
    return f"{value:.2f}".replace(".", ",")


def _fmt_p(value):
    """p-valor no formato pt-BR ("0,51"); "n/d" sem valor."""
    if value is None:
        return "n/d"
    return f"{value:.2f}".replace(".", ",")


def _fmt_ic(value):
    """Limite de IC no formato pt-BR com 4 casas ("-0,0059")."""
    if value is None:
        return "n/d"
    return f"{value:.4f}".replace(".", ",")


def _r1_corrigido(r1_pvalue, family_m):
    """R1 p-valor corrigido (Bonferroni, diagnóstico §6).

    ``min(1, p · 2 · family_m)``. ``None`` quando o p bruto ou a
    família são desconhecidos — R1 desconhecido, nunca significativo.
    """
    if r1_pvalue is None or family_m is None:
        return None
    return min(1.0, float(r1_pvalue) * 2 * int(family_m))


def _verdict(expectancy, profit_factor, bootstrap_status, ci_low,
             r1_pvalue=None, family_m=None):
    """Veredicto factual (vocabulário fechado, B5).

    - "com evidência de vantagem" — SOMENTE com expectância > 0 E
      (PF > 1, incluindo PF `inf` por ausência de perdas — P-19:
      `inf` é a semântica canônica de PF sem perdas, PF-3) E
      ``bootstrap_status == "ok"`` E ``ci_low > 0`` E R1 corrigido
      (Bonferroni) < 0,05. ``None`` em qualquer evidência falha
      fechado: nunca é vantagem.
    - "sem intervalo de confiança" — estimativas pontuais positivas
      (expectância > 0 e PF > 1, ou PF indefinido), mas
      ``bootstrap_status != "ok"``: não há IC para julgar.
    - "sem evidência de vantagem" — todos os demais casos
      (expectância <= 0, PF <= 1, ou ``status == "ok"`` com
      ``ci_low <= 0``, ou R1 corrigido >= 0,05/desconhecido).

    ``bootstrap_status`` e ``ci_low`` são obrigatórios (sem default
    que permita esquecer); ``bootstrap_status=None`` (ausência) é
    tratado como "sem IC", nunca como vantagem.
    """
    point_positive = (
        expectancy is not None and expectancy > 0
        and (profit_factor is None or profit_factor > 1))
    if not point_positive:
        return "sem evidência de vantagem"
    if bootstrap_status != "ok":
        return "sem intervalo de confiança"
    if ci_low is None or ci_low <= 0:
        return "sem evidência de vantagem"
    r1_corr = _r1_corrigido(r1_pvalue, family_m)
    if r1_corr is None or r1_corr >= _R1_CORRIGIDO_MAX:
        return "sem evidência de vantagem"
    return "com evidência de vantagem"


def _entry_months(memory, strategy_name, strategy_version, symbol,
                  timeframe):
    """Meses distintos (``YYYY-MM``) de entrada dos trades da combinação."""
    months = set()
    for row in memory.fetch_all("trades"):
        if (row["strategy_name"] != strategy_name
                or row["strategy_version"] != strategy_version
                or row["symbol"] != symbol
                or row["timeframe"] != timeframe):
            continue
        entry = row["entry_time"]
        months.add(entry[:7] if isinstance(entry, str)
                   else entry.strftime("%Y-%m"))
    return months


def _combo_bootstrap(memory, evaluations, key):
    """Evidência de bootstrap da combinação (global, não por célula).

    Devolve ``(status, ci_low, ci_high, n_months, reason)``: o IC da
    avaliação de referência quando existe (``status == "ok"``); sem
    bootstrap registrado, o motivo é derivado dos meses de entrada
    dos trades (``sem_trades`` / ``poucos_meses`` / ``sem_bootstrap``
    quando há >= 12 meses mas nenhum resultado registrado).
    """
    chosen = _choose_evaluation(evaluations)
    raw = chosen.get("bootstrap_json")
    if raw is not None:
        boot = json.loads(raw)
        return ("ok", boot["ci_low"], boot["ci_high"],
                boot.get("n_months"), None)
    months = _entry_months(memory, *key)
    n_months = len(months)
    if n_months == 0:
        return ("sem_trades", None, None, 0,
                "sem_trades: n_trades=0")
    if n_months < _MIN_MONTHS_BOOTSTRAP:
        return ("poucos_meses", None, None, n_months,
                f"poucos_meses: n_months={n_months} "
                f"< {_MIN_MONTHS_BOOTSTRAP}")
    return ("sem_bootstrap", None, None, n_months,
            f"sem_bootstrap: n_months={n_months}, sem resultado "
            "de bootstrap registrado")


def _choose_evaluation(evaluations):
    """Avaliação de referência da combinação: maior amostra.

    Desempate determinístico pelo ``evaluation_id``.
    """
    return max(evaluations,
               key=lambda ev: (json.loads(ev["metrics_json"])["n_trades"],
                               ev["evaluation_id"]))


def _metrics_numbers(evaluation):
    """Números do aprendizado global: as métricas da avaliação.

    A avaliação é a fonte autoritativa dos números globais
    (expectância, PF em moeda, win rate, n_trades): o PF da
    avaliação usa PnL em moeda (composto), enquanto a agregação
    dos trades usaria soma de retornos — valores diferentes. A
    agregação dos trades só vale para as células de regime, onde
    não existe avaliação própria.
    """
    metrics = json.loads(evaluation["metrics_json"])
    return {
        "n_trades": metrics["n_trades"],
        "expectancy": metrics["expectancy"],
        "profit_factor": metrics["profit_factor"],
        "win_rate": metrics["win_rate"],
    }


def _global_numbers(aggregate, evaluation):
    """Números do aprendizado global (sempre da avaliação)."""
    return _metrics_numbers(evaluation)


def _verdict_suffix(verdict, status, ci_low, r1_pvalue, family_m,
                    reason, inherited=False):
    """Sufixo do statement após o veredicto (B5).

    Veredicto 2 ("sem intervalo de confiança") registra o motivo da
    ausência do IC e — como não há evidência de vantagem sem IC —
    a frase "sem evidência de vantagem" (mesmo padrão dos textos
    canônicos das erratas E-B5-06/10/11/12/13/14). Veredicto 3 com
    IC existente registra o IC negativo ou o R1 que não confirma a
    vantagem. Células de regime carregam o marcador de IC herdado.
    Devolve "" para o veredicto 1 (nada a ressalvar).
    """
    marker = ("IC global da combinação; sem IC próprio da célula"
              if inherited else "")
    if verdict == "com evidência de vantagem":
        if inherited:
            return f" ({marker})"
        return ""
    if verdict == "sem intervalo de confiança":
        parts = [p for p in (marker, f"bootstrap ausente: {reason}")
                 if p]
        return " (" + "; ".join(parts) + "); sem evidência de vantagem"
    # "sem evidência de vantagem"
    if status == "ok" and ci_low is not None and ci_low <= 0:
        detail = ("IC 90% inclui zero ou é negativo, ci_low="
                  f"{_fmt_ic(ci_low)}")
    elif status == "ok":
        r1_corr = _r1_corrigido(r1_pvalue, family_m)
        if r1_corr is None:
            detail = "R1 p-valor corrigido desconhecido"
        else:
            detail = (f"R1 p-valor corrigido {_fmt_p(r1_corr)} ≥ 0,05")
    else:
        detail = ""
    parts = [p for p in (marker, detail) if p]
    if not parts:
        return ""
    return " (" + "; ".join(parts) + ")"


def learn(memory, as_of=None, hypothesis_id=None,
          requested_by="motor"):
    """Agrega avaliações em aprendizados e os grava na memória.

    Para cada combinação (estratégia, versão, símbolo, timeframe)
    com ao menos uma avaliação: um aprendizado global e um por
    regime para cada célula com ao menos 5 trades. Cada aprendizado
    cita como evidência os ``evaluation_id`` da combinação. Grava
    tudo numa única transação, pulando os aprendizados que já
    existem (mesmo título e mesmo statement). Devolve os
    ``LearningRecord`` efetivamente gravados.

    G1/I-25 (P-11, sem exceção): o caminho de gravação exige,
    ANTES de qualquer agregação ou escrita, aprovação vinculada
    ``experimento:<hypothesis_id>`` — ``guard_experimento`` de
    ``core/governance.py``. ``hypothesis_id`` é a hipótese
    declarada da rodada (a agregação cobre todas as combinações
    avaliadas, mas a autorização é da rodada); sem ela, a recusa
    é fail-closed (``ValueError`` — não há vínculo a verificar).
    Sem aprovação vinculada, ``PermissionError`` e a tentativa
    negada é registrada (via ``require()``). ``requested_by`` é
    quem pede a gravação — "motor" nas rodadas automatizadas.

    SAMP-1 (P-28/P-30) + P-35 (Wave 2b): cada aprendizado é
    classificado pelo classificador do lab (``classify_evidence``)
    e a classe é gravada no ``LearningRecord``
    (``evidence_class``). Global com n < 5 é ``insuficiente`` e
    NÃO é gravado (fail-closed — sem global, não há célula). A
    célula é classificada sem IC próprio (``has_own_ic=False``):
    o IC herdado não conta para a classe. A confiança DERIVA da
    classe (``confidence_for_evidence_class``): "positiva" ->
    "media" ("alta" com avaliação em "validacao"); toda classe
    não-positiva -> "baixa". A regra legada de confiança
    (``_global_confidence`` / "media" na célula por IC herdado)
    foi removida com a P-35 — consequência: a célula é sempre
    "baixa" (classe "sem_evidencia") e o motor não propõe mais
    hipótese de regime; só a global propõe (decisão de mérito
    pendente do coordenador — ver relatório Wave 2b).
    """
    if hypothesis_id is None:
        raise ValueError(
            "learn() exige hypothesis_id: a rodada de aprendizado "
            "só grava com aprovação vinculada "
            "experimento:<hypothesis_id> (G1/I-25, P-11)")
    guard_experimento(memory, requested_by,
                      hypothesis_id=hypothesis_id)
    now = _now(as_of)
    evaluations = memory.fetch_all("evaluations")
    combos = {}
    for ev in evaluations:
        key = (ev["strategy_name"], ev["strategy_version"],
               ev["symbol"], ev["timeframe"])
        combos.setdefault(key, []).append(ev)
    existing = {(row["title"], row["statement"])
                for row in memory.fetch_all("learnings")}
    written = []
    with memory.transaction():
        for key, evs in combos.items():
            name, version, symbol, timeframe = key
            ev_ids = tuple(ev["evaluation_id"] for ev in evs)
            aggregate = aggregate_by_regime(memory, name, version,
                                            symbol, timeframe)
            chosen = _choose_evaluation(evs)
            numbers = _global_numbers(aggregate, chosen)
            status, ci_low, ci_high, _n_months, reason = \
                _combo_bootstrap(memory, evs, key)
            r1_pvalue = chosen["r1_pvalue"]
            family_m = chosen.get("family_m")
            verdict = _verdict(numbers["expectancy"],
                               numbers["profit_factor"], status, ci_low,
                               r1_pvalue, family_m)
            # SAMP-1 (P-28/P-30): a classe de evidência do global
            # vem do classificador do lab (``classify_evidence``) —
            # o n é o da avaliação de referência (o mesmo que o
            # statement cita). Classe "insuficiente" (n < 5):
            # fail-closed — sem global registrado, não há célula;
            # a combinação não gera NENHUM aprendizado.
            r1_corr = _r1_corrigido(r1_pvalue, family_m)
            global_class = classify_evidence(
                numbers["n_trades"], ci_low=ci_low, ci_high=ci_high,
                r1_corr=r1_corr, expectancy=numbers["expectancy"],
                profit_factor=numbers["profit_factor"],
                has_own_ic=True)
            if global_class == "insuficiente":
                continue
            # P-35 (Wave 2b): a confiança deriva da classe.
            # "alta" exige avaliação em segmento "validacao" para
            # a mesma combinação; sem ela, "positiva" é "media".
            has_validation = any(ev["segment"] == "validacao"
                                 for ev in evs)
            global_confidence = confidence_for_evidence_class(
                global_class, has_validation=has_validation)
            candidates = [(
                f"{name} {version} {symbol} {timeframe} (global)",
                f"{name} {version} em {symbol} {timeframe} "
                f"({chosen['segment']}): {numbers['n_trades']} trades, "
                f"expectância {_fmt_pct(numbers['expectancy'])}, "
                f"PF {_fmt_pf(numbers['profit_factor'])}, "
                f"R1 p={_fmt_p(r1_pvalue)} — {verdict}"
                f"{_verdict_suffix(verdict, status, ci_low, r1_pvalue, family_m, reason)}",
                global_confidence,
                global_class,
            )]
            for regime, cell in aggregate["por_regime"].items():
                if cell["n_trades"] < _MIN_TRADES_REGIME_LEARNING:
                    continue
                # A célula não tem IC próprio: o veredicto usa o IC
                # global da combinação (herdado) e o statement o
                # declara. SAMP-1 §4.4.3: o IC herdado NÃO conta
                # para classificar a célula (has_own_ic=False) — a
                # classe da célula é "sem_evidencia" (salvo
                # "insuficiente", inalcançável aqui pelo piso 5).
                # P-35 (Wave 2b): a confiança deriva da classe —
                # "sem_evidencia" é sempre "baixa". Nunca "alta"
                # nem "media" em célula.
                cell_verdict = _verdict(
                    cell["expectancy"], cell["profit_factor"], status,
                    ci_low, r1_pvalue, family_m)
                cell_class = classify_evidence(
                    cell["n_trades"], ci_low=ci_low, ci_high=ci_high,
                    r1_corr=r1_corr, expectancy=cell["expectancy"],
                    profit_factor=cell["profit_factor"],
                    has_own_ic=False)
                cell_confidence = confidence_for_evidence_class(
                    cell_class)
                candidates.append((
                    f"{name} {version} {symbol} {timeframe} ({regime})",
                    f"{name} {version} em {symbol} {timeframe} "
                    f"({regime}): {cell['n_trades']} trades, "
                    f"expectância {_fmt_pct(cell['expectancy'])}, "
                    f"PF {_fmt_pf(cell['profit_factor'])} — {cell_verdict}"
                    f"{_verdict_suffix(cell_verdict, status, ci_low, r1_pvalue, family_m, reason, inherited=True)}",
                    cell_confidence,
                    cell_class,
                ))
            for title, statement, confidence, evidence_class in candidates:
                if (title, statement) in existing:
                    continue
                record = LearningRecord(
                    learning_id=str(uuid.uuid4()),
                    title=title,
                    statement=statement,
                    evidence_refs=ev_ids,
                    confidence=confidence,
                    evidence_class=evidence_class,
                    created_at=now,
                )
                memory.append_learning(record)
                existing.add((title, statement))
                written.append(record)
    return written


def _parse_learning_title(title):
    """Extrai (estratégia, versão, símbolo, timeframe, escopo).

    Devolve None quando o título não segue o formato do ``learn``.
    """
    match = _TITLE_RE.match(title)
    if match is None:
        return None
    parts = match.group(1).rsplit(" ", 3)
    if len(parts) != 4:
        return None
    name, version, symbol, timeframe = parts
    return name, version, symbol, timeframe, match.group(2)


def _has_positive_evidence(statement):
    """O aprendizado afirma evidência positiva de vantagem?"""
    if "sem evidência de vantagem" in statement:
        return False
    return "com evidência de vantagem" in statement


def _ic_clause(status, ci_low, ci_high, n_months, scope):
    """Cláusula do IC para o texto da hipótese motora (B5b).

    A hipótese SEMPRE cita o IC (ou a ausência dele): nunca afirma
    vantagem sem IC positivo. Com IC existente e limite inferior
    <= 0, registra que o IC inclui zero/negativo. Sem bootstrap,
    cita o motivo (``poucos_meses: n_months=k`` / ``sem_trades``).
    Em escopo de regime, o IC citado é o global da combinação.
    """
    if status == "ok":
        if ci_low is not None and ci_low > 0:
            base = (f"IC 90% do bootstrap [{_fmt_ic(ci_low)}; "
                    f"{_fmt_ic(ci_high)}] (limite inferior positivo)")
        else:
            base = (f"IC 90% do bootstrap [{_fmt_ic(ci_low)}; "
                    f"{_fmt_ic(ci_high)}] — IC 90% inclui zero ou é "
                    f"negativo (ci_low={_fmt_ic(ci_low)})")
    elif status == "poucos_meses":
        base = ("sem intervalo de confiança (bootstrap ausente: "
                f"poucos_meses, n_months={n_months})")
    elif status == "sem_trades":
        base = ("sem intervalo de confiança (bootstrap ausente: "
                "sem_trades)")
    else:
        base = ("sem intervalo de confiança (bootstrap ausente: "
                f"{status}, n_months={n_months})")
    if scope != "global":
        base = ("IC global da combinação; sem IC próprio da célula — "
                + base)
    return base


def _hypothesis_text(name, version, symbol, timeframe, scope, cell,
                     ic_text):
    """Título e statement da hipótese motora de vantagem.

    O statement cita o IC (``ic_text``, de ``_ic_clause``): a
    hipótese nunca é apresentada sem o intervalo de confiança que
    a motivou — ou a ausência dele.
    """
    expectancy = _fmt_pct(cell["expectancy"])
    pf = _fmt_pf(cell["profit_factor"])
    if scope == "global":
        title = (f"{name} {version} {symbol} {timeframe} "
                 "(global): vantagem a validar")
        statement = (
            f"{name} {version} em {symbol} {timeframe} (global): "
            f"{cell['n_trades']} trades, expectância {expectancy}, "
            f"PF {pf} — hipótese: a estratégia mantém expectância "
            f"líquida positiva; {ic_text}; validar em segmento de "
            "validação com ao menos 30 trades.")
    else:
        title = (f"{name} {version} {symbol} {timeframe} "
                 f"({scope}): vantagem em {scope} a validar")
        statement = (
            f"{name} {version} em {symbol} {timeframe} ({scope}): "
            f"{cell['n_trades']} trades em {scope}, expectância "
            f"{expectancy}, PF {pf} — hipótese: a vantagem se mantém "
            f"no regime {scope}; {ic_text}; validar em segmento de "
            "validação com ao menos 30 trades na célula.")
    return title, statement


def propose_hypotheses(memory, as_of=None):
    """Propõe hipóteses motoras a partir dos aprendizados.

    Para cada aprendizado com confiança "media" ou "alta" e com
    evidência positiva de vantagem, gera UMA hipótese falsificável
    (origem "motor", pré-registrada agora, com critérios de
    aprovação declarados). Regra dos 30 por regime (§7.2 item 8):
    hipótese sobre um regime específico SÓ com >= 30 trades na
    célula; hipótese global SÓ com >= 30 trades no total — a
    verificação usa ``aggregate_by_regime``. Hipóteses cujo
    statement já existe são puladas. Aprendizados já corrigidos
    por uma errata (EVO-ERRATA: ``errata_de:`` em
    ``evidence_refs``) e os próprios registros de errata nunca
    geram hipótese — o original corrigido é fato histórico, não
    fonte de proposta. Cada hipótese é gravada junto com seu
    evento inicial ("proposta") numa única transação.
    Devolve as hipóteses efetivamente gravadas.
    """
    now = _now(as_of)
    existing = {row["statement"]
                for row in memory.fetch_all("hypotheses")}
    superseded = superseded_learning_ids(memory)
    written = []
    with memory.transaction():
        for row in memory.fetch_all("learnings"):
            if row["confidence"] not in ("media", "alta"):
                continue
            if not _has_positive_evidence(row["statement"]):
                continue
            # EVO-ERRATA: original corrigido por errata, ou o
            # próprio registro de errata, não gera hipótese.
            if row["learning_id"] in superseded:
                continue
            if _is_errata_record(
                    json.loads(row["evidence_refs_json"])):
                continue
            parsed = _parse_learning_title(row["title"])
            if parsed is None:
                continue
            name, version, symbol, timeframe, scope = parsed
            aggregate = aggregate_by_regime(memory, name, version,
                                            symbol, timeframe)
            if scope == "global":
                # Números da avaliação de referência (métricas
                # autoritativas, PF em moeda), não da agregação.
                evs = [ev for ev in memory.fetch_all("evaluations")
                       if (ev["strategy_name"] == name
                           and ev["strategy_version"] == version
                           and ev["symbol"] == symbol
                           and ev["timeframe"] == timeframe)]
                if not evs:
                    continue
                cell = _metrics_numbers(_choose_evaluation(evs))
            else:
                cell = aggregate["por_regime"].get(scope)
                if cell is None:
                    continue
            if cell["n_trades"] < _MIN_TRADES_REGIME_HYPOTHESIS:
                continue
            key = (name, version, symbol, timeframe)
            evs = [ev for ev in memory.fetch_all("evaluations")
                   if (ev["strategy_name"] == name
                       and ev["strategy_version"] == version
                       and ev["symbol"] == symbol
                       and ev["timeframe"] == timeframe)]
            if evs:
                status, ci_low, ci_high, n_months, _reason = \
                    _combo_bootstrap(memory, evs, key)
            else:
                status, ci_low, ci_high, n_months = (
                    "sem_avaliacao", None, None, 0)
            ic_text = _ic_clause(status, ci_low, ci_high, n_months,
                                 scope)
            title, statement = _hypothesis_text(
                name, version, symbol, timeframe, scope, cell, ic_text)
            if statement in existing:
                continue
            record = HypothesisRecord(
                hypothesis_id=str(uuid.uuid4()),
                title=title,
                statement=statement,
                origin="motor",
                preregistered_at=now,
                approval_criteria=APPROVAL_CRITERIA,
                experiment_ids=(),
            )
            memory.append_hypothesis(record)
            memory.append_hypothesis_state(HypothesisState(
                state_id=0,
                hypothesis_id=record.hypothesis_id,
                old_state=None,
                new_state="proposta",
                approval_id=None,
                decided_at=now,
                created_at=now,
            ))
            existing.add(statement)
            written.append(record)
    return written
