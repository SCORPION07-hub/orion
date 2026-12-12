"""Módulo A — Visão Geral. Central de Controle Visual do ORION.

Esta página é SOMENTE LEITURA: nenhuma ação aqui executa operações,
escreve no banco ou toca no holdout. (A página Sistema Integrado,
Fase 6, registra decisões de simulação no registry do sistema —
também sem ordens/corretora.) Todos os dados desta página vêm de
dashboard.data_access. Se um dado vier None/vazio, a página mostra
"Dados indisponíveis".
"""

import sys
from pathlib import Path

import streamlit as st

# Garante o import de dashboard.data_access tanto ao rodar
# `streamlit run dashboard/app.py` da raiz quanto de outro diretório.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="ORION — Central de Controle", layout="wide")

st.markdown(
    """
    <style>
    .orion-card {
        border: 1px solid rgba(45, 212, 191, 0.25);
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    .orion-alert {
        border: 1px solid rgba(245, 158, 11, 0.45);
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }
    .orion-muted { opacity: 0.75; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ cabeçalho
st.title("ORION")
st.subheader("Intelligent Market Analysis System")
st.markdown(
    "**Esta página é somente leitura — sem execução de operações.** "
    "Ela apenas consulta o banco e os arquivos do projeto. A página "
    "Sistema Integrado (Fase 6) registra decisões de **simulação** no "
    "registry do sistema, mas nenhuma página executa ordens, fala com "
    "corretora ou toca o holdout (`storage/history_4y/`), que está "
    "excluído. Rentabilidade não comprovada."
)

with st.sidebar:
    st.header("Central de Controle")
    st.markdown("**Módulo A — Visão Geral** (esta página)")
    st.markdown(
        "Páginas (menu lateral):\n"
        "- B · Mercado\n- C · Inteligência e Sinais\n- D · Estratégias\n"
        "- E · Aprendizado\n- F · Gestão de Risco\n- G · Auditoria\n"
        "- Sobre\n- Sistema Integrado (Fase 6, simulação)"
    )
    st.divider()
    if st.button("Atualizar dados"):
        data_access.clear_cache()
        st.rerun()

fonte = common.render_source_banner()

overview = data_access.get_overview()
modules = data_access.get_module_status()
assets = data_access.get_market_assets()
audit = data_access.get_audit_summary()
tests = data_access.get_test_status()

# ------------------------------------------------------- cards de estado geral
st.header("Estado geral")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(
        "Banco de dados",
        overview.get("db_integrity")
        or ("ausente neste clone" if fonte["mode"] == "ausente"
            else "Dados indisponíveis"),
        f"{overview.get('db_tables', 0)} tabelas · "
        f"{overview.get('db_rows', 0):,} linhas · "
        f"{overview.get('data_source_label', '')}".replace(",", "."),
    )
with col2:
    st.metric(
        "Seletor",
        overview.get("selector_status") or "Dados indisponíveis",
        overview.get("selector_subtitle", ""),
    )
with col3:
    st.metric(
        "Experimentos",
        overview.get("experiments_count", 0),
        f"{overview.get('learnings_count', 0)} aprendizados",
    )
with col4:
    st.metric(
        "Funções de teste no código",
        f"{tests['tests']} testes",
        tests["source"],
    )

st.markdown(
    f"<p class='orion-muted'>Última atualização do banco: "
    f"{overview.get('last_update') or 'Dados indisponíveis'} · "
    f"Último checkpoint: "
    f"{overview.get('last_checkpoint') or 'Dados indisponíveis'} · "
    f"Linhas append-only: "
    f"{overview.get('db_append_only_rows') or 'Dados indisponíveis'}</p>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p class='orion-muted'>{overview.get('selector_detail', '')}</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------- estado dos módulos
st.header("Estado dos módulos")
if not modules:
    st.info("Dados indisponíveis")
else:
    def _emoji(status):
        if status.startswith("operacional"):
            return "🟢"
        if status.startswith("sem dados"):
            return "🟡"
        if status.startswith("proteção ativa"):
            return "🟢"
        if status.startswith("código presente"):
            return "🔵"
        return "⚪"

    for m in modules:
        st.markdown(
            f"<div class='orion-card'><strong>"
            f"{_emoji(m['status'])} {m['name']}</strong> — "
            f"{m['status']}<br>{m['detail']}"
            f"<br><span class='orion-muted'>Base do estado: "
            f"{m.get('basis', 'não declarada')}.</span></div>",
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------ ativos monitorados
st.header("Ativos monitorados")
if not assets:
    st.info(
        "Nenhuma série histórica nesta fonte "
        f"({fonte['source_label']}). " + fonte["explicacao"]
    )
else:
    st.dataframe(
        [
            {
                "Ativo": a["symbol"],
                "Fonte": a["source"],
                "Timeframe": a["timeframe"],
                "Linhas": a["rows"],
                "Início": a["period_start"],
                "Fim": a["period_end"],
            }
            for a in assets
        ],
        width="stretch",
        hide_index=True,
    )
    btc = data_access.get_market_series("BTC", "1d")
    if btc is not None and not btc.empty:
        st.markdown("**BTC 1d — fechamento (últimos 90 dias)**")
        st.line_chart(btc["close"].tail(90))

# ---------------------------------------------------------- integridade do banco
st.header("Integridade do banco")
st.markdown(
    f"<div class='orion-card'>Veredito: "
    f"<strong>{overview.get('db_integrity') or 'Dados indisponíveis'}</strong>"
    f"<br>{overview.get('db_tables', 0)} tabelas · "
    f"{overview.get('db_rows', 0):,} linhas no total · "
    f"{overview.get('db_append_only_rows', 0):,} linhas append-only · "
    f"{overview.get('trades_count', 0)} trades · "
    f"{overview.get('hypotheses_count', 0)} hipóteses · "
    f"{overview.get('approvals_count', 0)} aprovações</div>".replace(",", "."),
    unsafe_allow_html=True,
)

# ------------------------------------------------------- experimentos em andamento
st.header("Experimentos em andamento")
experiments = data_access.get_experiments()
running = [e for e in experiments if (e.get("status") or "") not in ("executado",)]
if not experiments:
    st.info(
        "Nenhum experimento nesta fonte "
        f"({fonte['source_label']}). " + fonte["explicacao"]
    )
elif not running:
    st.info(
        "Nenhum experimento em andamento — os "
        f"{len(experiments)} experimentos registrados estão com status "
        "'executado'."
    )
else:
    st.dataframe(running, width="stretch", hide_index=True)

# ---------------------------------------------------------------------- alertas
common.render_phase_summary()

st.header("Alertas e registro histórico")
st.markdown(
    f"<div class='orion-alert'><strong>⚠ Rentabilidade não "
    f"comprovada</strong> — Fase 5 encerrada INCONCLUSIVA; nenhuma "
    f"estratégia aprovada. O sistema de simulação (página Sistema "
    f"Integrado) aguarda quando não há evidência.</div>"
    f"<div class='orion-alert'><strong>Registro histórico "
    f"(10/12/2026, não é o estado atual):</strong> auditoria de "
    f"consolidação com {audit['total']} problemas "
    f"({audit['blockers']} bloqueadores), B5 com {audit['b5_open']} "
    f"aprendizados comprometidos e E1 em aberto naquela data. "
    f"Fonte: {audit['source']}. {audit['current_note']} "
    f"Ver a página Auditoria.</div>",
    unsafe_allow_html=True,
)

st.divider()
st.markdown(
    "<p class='orion-muted'>ORION — Central de Controle Visual · Módulo A "
    "(Visão Geral) · Somente leitura · Holdout excluído.</p>",
    unsafe_allow_html=True,
)
