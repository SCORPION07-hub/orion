"""Módulo C — Inteligência e Sinais. Somente leitura.

O motor binário existe (Fase 4, ``binary/``) e está integrado ao
sistema de simulação (Fase 6, ``sistema/``): decisão CALL/PUT/AGUARDAR
ao vivo em simulação fica na página Sistema Integrado. Esta página
explica o framework, o estado verdadeiro da validação (Fase 5
encerrada INCONCLUSIVA, rentabilidade não comprovada) e o registro
histórico da especificação V2.2, rotulado como histórico.
"""


import streamlit as st

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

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
fonte = common.render_source_banner()

# ------------------------------------------------------- aviso principal
st.markdown(
    '<div class="orion-alert">'
    "<b>Motor binário construído e integrado — em simulação.</b><br>"
    "A decisão CALL / PUT / AGUARDAR com mercado atual (Coinbase), "
    "probabilidade, incerteza, expectativa e bloqueios fica na página "
    "<b>Sistema Integrado</b> (Fase 6), no menu lateral. Não há "
    "operação real, corretora nem dinheiro real. A Fase 5 encerrou "
    "<b>INCONCLUSIVA</b>: vantagem estatística e rentabilidade "
    "<b>não comprovadas</b> — por isso o padrão do sistema é AGUARDAR."
    "</div>",
    unsafe_allow_html=True,
)
common.render_phase_summary()

st.divider()

# ------------------------------------------- framework (especificação)
st.subheader("Framework de decisão vigente (Fases 4–6)")
st.markdown(
    "Como o motor integrado decide hoje, em simulação:"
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

st.markdown("**Critérios vigentes e registro histórico**")
st.markdown(
    "- **Gate de evidência:** sem probabilidade calibrada e expectativa "
    "positiva sustentada, a decisão é AGUARDAR — estimativa pontual "
    "não basta.\n"
    "- **Risco obrigatório:** o controle de risco do pipeline pode "
    "bloquear a decisão de simulação; falha de dados ou relógio fora "
    "do limite também bloqueia, com registro.\n"
    "- **Preços separados:** preço de referência do mercado e preço "
    "efetivo de corretora são coisas diferentes. Resultado em preço "
    "de referência (Coinbase) não comprova execução nem "
    "rentabilidade em corretora.\n"
    "- **Histórico:** a especificação V2.2 (10/12/2026) e seus "
    "critérios C-OP3/C-OP4 são o registro da fase de desenho, "
    "superados pela construção (Fase 4), pela validação encerrada "
    "INCONCLUSIVA (Fase 5) e pela integração (Fase 6)."
)

st.divider()

# ------------------------------ qualidade dos dados / confiança estatística
st.subheader("Qualidade dos dados e confiança estatística")
st.markdown(
    "Retrato histórico da auditoria de consolidação (10/12/2026) — "
    "não é o estado atual; depois dele houve a correção total da "
    "Fase 3 e as Fases 4–6:"
)

audit = None
fn = getattr(data_access, "get_audit_summary", None)
if fn is not None:
    try:
        audit = fn()
    except Exception:
        audit = None

if audit:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Problemas (10/12/2026)", audit.get("total", "Dados indisponíveis"))
    c2.metric("Bloqueadores (10/12/2026)", audit.get("blockers", "Dados indisponíveis"))
    c3.metric("Decisões pendentes (10/12/2026)", audit.get("decisions_pending", "Dados indisponíveis"))
    c4.metric("B5 em aberto (10/12/2026)", audit.get("b5_open", "Dados indisponíveis"))
    st.markdown(
        f"<p class='orion-note'>Fonte: {audit.get('source', 'auditoria de consolidação')} · "
        f"conhecidos: {audit.get('known', '?')} · novos: {audit.get('new', '?')} · "
        f"upgrades não iniciados: {audit.get('upgrades_not_started', '?')}.</p>",
        unsafe_allow_html=True,
    )
else:
    st.warning("Dados indisponíveis — resumo da auditoria não retornado pela camada de dados.")

overview = data_access.get_overview()
st.markdown(
    '<div class="orion-panel">'
    "<b>Validação prospectiva encerrada.</b> A Fase 5 terminou "
    "<b>INCONCLUSIVA</b> (encerramento administrativo, 11/12/2026): "
    "a Etapa A foi triagem histórica com intervalo cruzando zero e a "
    "coleta prospectiva não concluiu a amostra. Nenhuma vantagem "
    "econômica prospectiva foi comprovada."
    f"<br><b>Seletor na fonte atual</b> ({fonte['source_label']}): "
    f"{overview.get('selector_status')} "
    f"({overview.get('selector_subtitle')}) — ficar de fora sem "
    "evidência é o comportamento correto, não defeito."
    "<br><b>Probabilidades:</b> o sistema integrado estima "
    "probabilidade com incerteza, mas o estimador não está calibrado; "
    "sem calibração validada, o motor aguarda. Nenhuma probabilidade "
    "é apresentada como certeza."
    "</div>",
    unsafe_allow_html=True,
)
