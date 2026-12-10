"""Módulo E — Aprendizado (somente leitura).

Experimentos, hipóteses, learnings, descobertas, erros identificados,
evolução das versões e resultados que precisam de mais evidências.
Nunca lê o holdout (storage/history_4y/).
"""
import sys
from pathlib import Path

import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parents[1]
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

try:
    import data_access
except Exception:
    data_access = None

st.set_page_config(page_title="Aprendizado — ORION", layout="wide")
st.title("Aprendizado")
st.caption("Módulo E · Somente leitura — o painel não altera nenhum dado.")

INDISPONIVEL = "Dados indisponíveis"


def safe_call(fn_name, *args, **kwargs):
    """Chama data_access com segurança; devolve None se indisponível."""
    if data_access is None:
        return None
    try:
        return getattr(data_access, fn_name)(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - exibir motivo, não quebrar a página
        st.warning(f"Dados indisponíveis ({fn_name}): {exc}")
        return None


if data_access is None:
    st.info(
        "A camada de dados (`dashboard/data_access.py`) ainda não está "
        "disponível. As seções abaixo mostram os fatos verificados do "
        "projeto e indicam onde os dados do banco aparecerão."
    )

# ---------------------------------------------------------------------------
# Veredito geral (fato verificado — auditoria de 10/12/2026)
# ---------------------------------------------------------------------------
st.warning(
    "Nenhuma estratégia com vantagem estatística demonstrada. "
    "Veredito científico (auditoria 10/12/2026): o ORION hoje NÃO "
    "identifica vantagem estatística — só rejeita e fica de fora, "
    "e isso ele faz corretamente. Seletor: 7/7 ficar de fora."
)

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
        "Resumo verificado (auditoria 10/12/2026):\n"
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
    "Fato verificado (auditoria, I-36): as hipóteses motoras estão paradas "
    "em estado `proposta` desde 08/12/2026, com critérios inexequíveis."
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
    st.write(INDISPONIVEL)
    st.markdown(
        "Fato verificado (B5): **14 learnings afirmam vantagem sem nenhum "
        "intervalo de confiança positivo** e nenhuma errata foi executada. "
        "A tabela `learnings` **não tem a coluna `correction_of`** — por "
        "isso nenhuma errata pode ser vinculada (B-12)."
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
        "(7/7 ficar de fora).\n"
        "- A auditoria de 10/12/2026 confirmou a integridade do banco "
        "(17 tabelas, 21.927 linhas, append-only).\n"
        "- Suíte de testes: 580 testes, 0 falhas."
    )
with col_neg:
    st.subheader("Negativas")
    st.markdown(
        "- **Nenhuma estratégia com vantagem demonstrada.**\n"
        "- EXP-1 BTC 1h TrendRSI descartada (−53,64%).\n"
        "- EXP-2 (V2) descartada (−44,31%).\n"
        "- B5: 14 aprendizados afirmam vantagem sem IC positivo.\n"
        "- Experimento de 90% de acerto não identificado."
    )

# ---------------------------------------------------------------------------
# 5. Erros identificados
# ---------------------------------------------------------------------------
st.header("Erros identificados")
st.markdown(
    "- **B5 / B-01** — o motor afirma vantagem sem intervalo de confiança: "
    "14 learnings comprometidos, nenhuma errata executada.\n"
    "- **B-12** — não existe mecanismo de correção para learnings "
    "(a tabela não tem `correction_of`).\n"
    "- **E1 / B-03** — o descritor de experimento tem 8 chaves e não cobre "
    "os parâmetros metodológicos (N, m, tamanhos do walk-forward); "
    "bloqueia a reexecução com N/m novos.\n"
    "- **63 problemas conhecidos** (62 confirmados, 0 corrigidos) e "
    "20 upgrades não iniciados — ver o módulo de Auditoria."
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
    "Fato verificado (auditoria, I-44): 12/15 avaliações têm menos de "
    "30 trades; aprendizados globais foram gerados com apenas 2 trades."
)
