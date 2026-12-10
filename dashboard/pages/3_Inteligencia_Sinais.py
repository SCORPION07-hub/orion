"""Módulo C — Inteligência e Sinais. Somente leitura.

ATENÇÃO: não existe motor binário em operação. Esta página NÃO exibe
sinais CALL/PUT ao vivo — exibe apenas o framework especificado na V2.2
(especificação, não operação) e o estado real da validação estatística.
Nenhuma probabilidade é apresentada como certeza; não há nenhuma
probabilidade estimada real para exibir.
"""

import sys
from pathlib import Path

import streamlit as st

try:
    import data_access
except ImportError:  # execução direta da página fora do multipage
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import data_access

st.set_page_config(page_title="Inteligência e Sinais — ORION", layout="wide")

st.markdown(
    """
    <style>
    .orion-note { color: #8fa3b8; font-size: 0.85rem; }
    .orion-panel { border: 1px solid #1e4a5a; border-radius: 8px; padding: 12px 16px; margin: 8px 0; }
    .orion-alert { border: 1px solid #f59e0b; background: rgba(245,158,11,0.08); border-radius: 8px; padding: 14px 16px; margin: 8px 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Inteligência e Sinais")

# ------------------------------------------------------- aviso principal
st.markdown(
    '<div class="orion-alert">'
    "<b>Dados indisponíveis — não existe motor de sinais em operação</b><br>"
    "Nenhum sinal CALL / PUT ao vivo existe. A construção do motor binário "
    "(B0) <b>não foi autorizada</b> — existe apenas a especificação V2.2, "
    "aguardando revisão do Atlas."
    "</div>",
    unsafe_allow_html=True,
)

st.divider()

# ------------------------------------------- framework (especificação)
st.subheader("Framework de decisão — especificação V2.2 (não é sinal ao vivo)")
st.markdown(
    "O que a proposta V2.2 especifica para o futuro motor binário, "
    "caso venha a ser autorizado e validado:"
)

st.markdown(
    '<div class="orion-panel">'
    "<b>Decisão:</b> CALL / PUT / <b>AGUARDAR</b> — o padrão é AGUARDAR. "
    "O sistema deve saber quando NÃO operar: preferir ficar de fora a operar sem vantagem."
    "<br><b>Expiração avaliada:</b> 15 min (hipótese inicial, não verdade estabelecida; "
    "5 e 10 min a comparar com dados adequados)."
    "<br><b>Universo inicial:</b> BTC e ETH via Coinbase."
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("**Breakeven — taxa mínima de acerto para expectativa positiva**")
st.markdown(
    "Fórmula: p\\* = 1 / (1 + q), onde q é o payout. "
    "Ex.: payout 80% exige p > 55,6%."
)
st.table(
    {
        "Payout (q)": ["70%", "80%", "90%"],
        "Acerto mínimo p*": ["58,8%", "55,6%", "52,6%"],
    }
)
st.markdown(
    '<p class="orion-note">Acertar 53% com payout 80% dá EV de −4,6% por aposta — '
    "abaixo do breakeven, é prejuízo esperado.</p>",
    unsafe_allow_html=True,
)

st.markdown("**Critérios de operação (V2.2)**")
st.markdown(
    "- **C-OP3 — EV positivo com IC:** só operar com expectativa positiva "
    "demonstrada com intervalo de confiança, não com estimativa pontual.\n"
    "- **C-OP4 — margem M_total 14,22 pp:** margem total de segurança sobre o "
    "breakeven (limiar de acerto 69,78% no caso de referência da V2.2).\n"
    "- **Preços separados:** preço de referência do mercado e preço efetivo da "
    "corretora são coisas diferentes — na entrada e na liquidação, cada um com "
    "seu timestamp. Resultado positivo só em preço de referência não é vantagem "
    "operacional comprovada."
)

st.divider()

# ------------------------------ qualidade dos dados / confiança estatística
st.subheader("Qualidade dos dados e confiança estatística — estado real")

audit = None
fn = getattr(data_access, "get_audit_summary", None)
if fn is not None:
    try:
        audit = fn()
    except Exception:
        audit = None

if audit:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Problemas na auditoria", audit.get("total", "Dados indisponíveis"))
    c2.metric("Bloqueadores", audit.get("blockers", "Dados indisponíveis"))
    c3.metric("Decisões pendentes", audit.get("decisions_pending", "Dados indisponíveis"))
    c4.metric("B5 em aberto", audit.get("b5_open", "Dados indisponíveis"))
    st.markdown(
        f"<p class='orion-note'>Fonte: {audit.get('source', 'auditoria de consolidação')} · "
        f"conhecidos: {audit.get('known', '?')} · novos: {audit.get('new', '?')} · "
        f"upgrades não iniciados: {audit.get('upgrades_not_started', '?')}.</p>",
        unsafe_allow_html=True,
    )
else:
    st.warning("Dados indisponíveis — resumo da auditoria não retornado pela camada de dados.")

st.markdown(
    '<div class="orion-panel">'
    "<b>Sem validação fora da amostra.</b> Não há forward test nem validação prospectiva "
    "em curso para o motor binário."
    "<br><b>Veredito da auditoria de consolidação:</b> o ORION hoje <b>não identifica "
    "vantagem estatística</b> — só rejeita e fica de fora (7/7), e isso faz corretamente."
    "<br><b>Probabilidades estimadas:</b> nenhuma. Não há nenhuma probabilidade real "
    "estimada para exibir — e nenhuma é apresentada aqui como certeza."
    "</div>",
    unsafe_allow_html=True,
)
