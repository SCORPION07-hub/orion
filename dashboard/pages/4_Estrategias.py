"""Módulo D — Estratégias. Somente leitura.

Fonte: get_strategies() da camada de dados (data_access). Nenhuma leitura
direta do banco nesta página. As estratégias são agregadas por nome:
trades e taxa de acerto somam todas as avaliações; EV, PF, R1 p e o IC
vêm da avaliação de maior amostra de cada estratégia (ver o detalhe).
"""


import pandas as pd
import streamlit as st

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="Estratégias — ORION", layout="wide")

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

st.title("Estratégias")
fonte = common.render_source_banner()

NA = "Dados indisponíveis"


def fmt_pct(v):
    if v is None:
        return NA
    try:
        return f"{float(v):.2%}"
    except (TypeError, ValueError):
        return NA


def fmt_num(v, nd=4):
    if v is None:
        return NA
    try:
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return NA


def fmt_int(v):
    if v is None:
        return NA
    try:
        return str(int(v))
    except (TypeError, ValueError):
        return NA


def fmt_ci(s):
    lo, hi = s.get("ci_low"), s.get("ci_high")
    if lo is None or hi is None:
        return NA
    return f"[{fmt_num(lo)} ; {fmt_num(hi)}]"


# ------------------------------------------------------- status do seletor
overview = None
fn_overview = getattr(data_access, "get_overview", None)
if fn_overview is not None:
    try:
        overview = fn_overview()
    except Exception:
        overview = None

selector_detail = (overview or {}).get("selector_detail")

_ov = overview or {}
st.markdown(
    '<div class="orion-alert">'
    f"<b>Seletor na fonte atual ({fonte['source_label']}): "
    f"{_ov.get('selector_status', 'indisponível')} "
    f"({_ov.get('selector_subtitle', 'sem contador')}).</b><br>"
    f"{selector_detail or 'Sem contador nesta fonte; nenhum número é inventado.'}"
    "</div>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------- lista de estratégias
fn_strat = getattr(data_access, "get_strategies", None)
if fn_strat is None:
    st.warning(
        "Dados indisponíveis — a camada de dados ainda não expõe get_strategies()."
    )
    strategies = None
else:
    try:
        strategies = fn_strat()
    except Exception as exc:
        st.warning(f"Dados indisponíveis — get_strategies() falhou: {exc}")
        strategies = None

if strategies is None:
    st.stop()

if not strategies:
    st.warning(
        "Nenhuma estratégia nesta fonte "
        f"({fonte['source_label']}). " + fonte["explicacao"]
    )
    st.stop()

rows = [
    {
        "Estratégia": s.get("name") or NA,
        "Status": s.get("status") or NA,
        "Trades (n)": fmt_int(s.get("trades")),
        "Taxa de acerto": fmt_pct(s.get("win_rate")),
        "EV": fmt_num(s.get("ev")),
        "IC EV (bootstrap)": fmt_ci(s),
        "PF": fmt_num(s.get("pf")),
        "R1 p": fmt_num(s.get("r1_p")),
    }
    for s in strategies
]

st.subheader("Estratégias cadastradas")
st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
st.markdown(
    "<p class='orion-note'>Trades e taxa de acerto agregam todas as avaliações da "
    "estratégia. EV, IC, PF e R1 p vêm da avaliação de maior amostra "
    "(ver o detalhe de cada estratégia). IC = intervalo de confiança bootstrap "
    "da expectância — quando ausente, mostra “Dados indisponíveis”.</p>",
    unsafe_allow_html=True,
)

n_aprovadas = sum(
    1 for s in strategies
    if str(s.get("status") or "").strip().lower() == "aprovada"
)
st.markdown(
    f"<p class='orion-note'>{len(strategies)} estratégia(s) na fonte "
    f"atual ({fonte['source_label']}) · {n_aprovadas} aprovada(s)."
    + (" Nenhuma estratégia aprovada — ficar de fora é o resultado "
       "científico registrado." if n_aprovadas == 0 else "")
    + "</p>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------- detalhe por estratégia
st.subheader("Desempenho individual")
for s in strategies:
    nome = s.get("name") or NA
    status = s.get("status") or NA
    with st.expander(f"{nome} — {status}"):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Trades (n)", fmt_int(s.get("trades")))
        c2.metric("Taxa de acerto", fmt_pct(s.get("win_rate")))
        c3.metric("EV", fmt_num(s.get("ev")))
        c4.metric("Profit Factor", fmt_num(s.get("pf")))
        c5, c6 = st.columns(2)
        c5.metric("R1 p", fmt_num(s.get("r1_p")))
        c6.metric("IC EV (bootstrap)", fmt_ci(s))
        detail = s.get("detail")
        if detail:
            st.markdown(f"<p class='orion-note'>{detail}</p>", unsafe_allow_html=True)
