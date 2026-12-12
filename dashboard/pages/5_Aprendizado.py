"""Módulo E — Aprendizado (somente leitura).

Experimentos, hipóteses, learnings, descobertas, erros identificados,
evolução das versões e resultados que precisam de mais evidências.
Nunca lê o holdout (storage/history_4y/).
"""

import streamlit as st

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="Aprendizado — ORION", layout="wide")
st.title("Aprendizado")
st.caption("Módulo E · Somente leitura — o painel não altera nenhum dado.")
fonte = common.render_source_banner()
overview = data_access.get_overview()
tests = data_access.get_test_status()

INDISPONIVEL = "Dados indisponíveis"


def safe_call(fn_name, *args, **kwargs):
    """Chama data_access com segurança; devolve None se indisponível."""
    try:
        return getattr(data_access, fn_name)(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - exibir motivo, não quebrar a página
        st.warning(f"Dados indisponíveis ({fn_name}): {exc}")
        return None


# ---------------------------------------------------------------------------
# Veredito geral atual (Fases 3–6 encerradas nos seus escopos)
# ---------------------------------------------------------------------------
st.warning(
    "Nenhuma estratégia com vantagem estatística demonstrada e "
    "rentabilidade não comprovada. A Fase 5 encerrou INCONCLUSIVA; "
    "o ORION rejeita e fica de fora quando não há evidência, e isso "
    f"ele faz corretamente. Seletor na fonte atual "
    f"({fonte['source_label']}): {overview.get('selector_status')} "
    f"({overview.get('selector_subtitle')})."
)
common.render_phase_summary()

# ---------------------------------------------------------------------------
# 1. Experimentos realizados
# ---------------------------------------------------------------------------
st.header("Experimentos realizados")
experiments = safe_call("get_experiments")
if experiments:
    st.dataframe(experiments, width="stretch")
else:
    st.write(INDISPONIVEL)
    st.markdown(
        "Nenhum experimento nesta fonte. Registro histórico "
        "(auditoria de consolidação, 10/12/2026 — não é contador "
        "atual):\n"
        "- **EXP-1 — BTC 1h TrendRSI: DESCARTAR** (−53,64%, PF 0,79)\n"
        "- **EXP-1 — BTC 1h MACD: INVESTIGAR** (+48,27%, PF 1,31)\n"
        "- **EXP-2 — V2: DESCARTADA** (−44,31%)\n"
        "- Experimento de 90% de acerto: **NÃO IDENTIFICADO** em nenhum "
        "registro do repositório."
    )

# ---------------------------------------------------------------------------
# 2. Hipóteses investigadas
# ---------------------------------------------------------------------------
st.header("Hipóteses investigadas")
hypotheses = safe_call("get_hypotheses")
if hypotheses:
    st.dataframe(hypotheses, width="stretch")
else:
    st.write(INDISPONIVEL)
st.caption(
    "Registro histórico (auditoria de consolidação, 10/12/2026, "
    "I-36): naquela data as hipóteses motoras estavam em estado "
    "`proposta`. O estado vivo é o da tabela acima, quando a fonte "
    "tem dados."
)

# ---------------------------------------------------------------------------
# 3. Histórico de learnings
# ---------------------------------------------------------------------------
st.header("Histórico de learnings")
learnings = safe_call("get_learnings")
if learnings:
    st.dataframe(learnings, width="stretch")
    labels = [
        f"{item.get('learning_id', '?')} — {item.get('title', 'sem título')}"
        for item in learnings
    ]
    escolha = st.selectbox("Detalhe de um learning", options=labels)
    if escolha:
        item = learnings[labels.index(escolha)]
        st.subheader(item.get("title", "Learning"))
        st.write(item.get("statement", INDISPONIVEL))
        st.write(
            f"Confiança: {item.get('confidence', INDISPONIVEL)} · "
            f"Criado em: {item.get('created_at', INDISPONIVEL)}"
        )
else:
    st.write(
        f"Nenhum aprendizado nesta fonte ({fonte['source_label']}). "
        + fonte["explicacao"]
    )
    st.markdown(
        "Registro histórico (auditoria de consolidação, 10/12/2026, "
        "achado B5): **14 learnings afirmavam vantagem sem intervalo "
        "de confiança positivo**, sem errata executada; a tabela "
        "`learnings` não tinha a coluna `correction_of` (B-12). "
        "Número histórico datado — não confundir com o contador vivo "
        "da fonte atual."
    )

# ---------------------------------------------------------------------------
# 4. Descobertas positivas e negativas
# ---------------------------------------------------------------------------
st.header("Descobertas positivas e negativas")
col_pos, col_neg = st.columns(2)
with col_pos:
    st.subheader("Positivas")
    st.markdown(
        "- O seletor fica de fora corretamente quando não há evidência "
        f"({overview.get('selector_subtitle')} na fonte atual).\n"
        "- Sistema integrado (Fase 6) funcional em simulação, com "
        "risco obrigatório e registro append-only.\n"
        f"- Testes: {tests['tests']} funções test_* no código "
        f"({tests['source']})."
    )
with col_neg:
    st.subheader("Negativas")
    st.markdown(
        "- **Nenhuma estratégia com vantagem demonstrada.**\n"
        "- EXP-1 BTC 1h TrendRSI descartada (−53,64%).\n"
        "- EXP-2 (V2) descartada (−44,31%).\n"
        "- B5 (registro histórico, 10/12/2026): 14 aprendizados "
        "afirmavam vantagem sem IC positivo.\n"
        "- Fase 5 INCONCLUSIVA: vantagem prospectiva não comprovada.\n"
        "- Experimento de 90% de acerto não identificado."
    )

# ---------------------------------------------------------------------------
# 5. Erros identificados
# ---------------------------------------------------------------------------
st.header("Erros identificados (registro histórico)")
st.caption(
    "Achados da auditoria de consolidação de 10/12/2026. Depois "
    "dela houve a correção total da Fase 3 e as Fases 4–6; itens "
    "abaixo são o registro daquela data, não uma lista de defeitos "
    "atuais confirmados."
)
st.markdown(
    "- **B5 / B-01** — o motor afirma vantagem sem intervalo de confiança: "
    "14 learnings comprometidos, nenhuma errata executada.\n"
    "- **B-12** — não existe mecanismo de correção para learnings "
    "(a tabela não tem `correction_of`).\n"
    "- **E1 / B-03** — o descritor de experimento tem 8 chaves e não cobre "
    "os parâmetros metodológicos (N, m, tamanhos do walk-forward); "
    "bloqueia a reexecução com N/m novos.\n"
    "- Naquela data: 63 problemas conhecidos e 20 upgrades não "
    "iniciados — ver o módulo de Auditoria (retrato histórico)."
)
st.markdown("Ver o detalhamento completo no módulo **G — Auditoria**, no menu lateral.")

# ---------------------------------------------------------------------------
# 6. Evolução das versões
# ---------------------------------------------------------------------------
st.header("Evolução das versões")
git_log = safe_call("get_git_log", 15)
if git_log:
    st.dataframe(git_log, width="stretch")
else:
    st.write(INDISPONIVEL)
st.caption(
    "O que mudou por commit vem das mensagens do próprio git log — "
    "nada aqui é inferido ou inventado."
)

# ---------------------------------------------------------------------------
# 7. Resultados que precisam de mais evidências
# ---------------------------------------------------------------------------
st.header("Resultados que precisam de mais evidências")
st.markdown(
    "Critérios de sinalização: amostra pequena (menos de 30 trades) ou "
    "ausência de intervalo de confiança / R1."
)
precisam = []
if experiments:
    for exp in experiments:
        trades = exp.get("trades")
        r1_p = exp.get("r1_p")
        motivos = []
        if isinstance(trades, (int, float)) and trades < 30:
            motivos.append(f"amostra pequena ({trades} trades)")
        if r1_p is None:
            motivos.append("R1 ausente")
        if motivos:
            precisam.append(
                {
                    "experimento": exp.get("id", "?"),
                    "estratégia": exp.get("estratégia", exp.get("estrategia", "?")),
                    "motivo": "; ".join(motivos),
                }
            )
    if precisam:
        st.dataframe(precisam, width="stretch")
    else:
        st.write("Nenhum experimento com os dados disponíveis se enquadra.")
else:
    st.write(INDISPONIVEL)
st.caption(
    "Registro histórico (auditoria de consolidação, 10/12/2026, "
    "I-44): naquela data, 12/15 avaliações tinham menos de 30 trades."
)
