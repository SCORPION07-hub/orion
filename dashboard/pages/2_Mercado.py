"""Módulo B — Mercado. Somente leitura.

Fonte: dados históricos em storage/history/ (2 anos), via data_access.
Nunca lê o holdout (storage/history_4y/).
"""


import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="Mercado — ORION", layout="wide")

st.markdown(
    """
    <style>
    .orion-note { color: #8fa3b8; font-size: 0.85rem; }
    .orion-panel { border: 1px solid #1e4a5a; border-radius: 8px; padding: 12px 16px; margin: 8px 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Mercado")
fonte = common.render_source_banner()
st.markdown(
    '<p class="orion-note">Séries históricas da fonte indicada acima '
    "(storage/history/, 2 anos, quando presentes). Somente leitura "
    "nesta página — cotação atual real (Coinbase) e decisão de "
    "simulação ficam na página Sistema Integrado.</p>",
    unsafe_allow_html=True,
)


def safe_call(fn_name, *args, default=None):
    """Chama uma função de data_access; em qualquer falha retorna default."""
    fn = getattr(data_access, fn_name, None)
    if fn is None:
        return default
    try:
        return fn(*args)
    except Exception:
        return default


# ---------------------------------------------------------------- ativos
assets = safe_call("get_market_assets", default=[]) or []

if not assets:
    st.warning(
        "Nenhuma série histórica nesta fonte "
        f"({fonte['source_label']}). " + fonte["explicacao"]
    )
    st.stop()

labels = []
for a in assets:
    labels.append(
        f"{a.get('symbol', '?')} · {a.get('timeframe', '?')} "
        f"({a.get('source', '?')})"
    )

choice = st.selectbox("Ativo", options=labels, index=0)
asset = assets[labels.index(choice)]
symbol = asset.get("symbol")
timeframe = asset.get("timeframe")

st.markdown(
    f"**{symbol} · {timeframe}** — fonte: {asset.get('source', 'Dados indisponíveis')} · "
    f"{asset.get('rows', 'Dados indisponíveis')} linhas · "
    f"período: {asset.get('period_start', '?')} a {asset.get('period_end', '?')}"
)

df = safe_call("get_market_series", symbol, timeframe, default=None)

if df is None or len(df) == 0:
    st.warning("Dados indisponíveis — série histórica não encontrada para este ativo/timeframe.")
else:
    df = df.sort_index()
    close = df["close"].astype(float)

    # ---------------------------------------------------------- gráfico
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True,
        vertical_spacing=0.06, row_heights=[0.7, 0.3],
    )
    fig.add_trace(
        go.Candlestick(
            x=df.index, open=df["open"], high=df["high"],
            low=df["low"], close=df["close"], name=symbol,
            increasing_line_color="#2dd4bf", decreasing_line_color="#f87171",
        ),
        row=1, col=1,
    )
    if "volume" in df.columns:
        up = df["close"] >= df["open"]
        colors = np.where(up, "#2dd4bf", "#f87171")
        fig.add_trace(
            go.Bar(x=df.index, y=df["volume"], name="Volume",
                   marker_color=colors, opacity=0.6),
            row=2, col=1,
        )
    fig.update_layout(
        height=520, showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
        xaxis_rangeslider_visible=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#dbe7f0"),
    )
    fig.update_xaxes(gridcolor="#1e3a4a")
    fig.update_yaxes(gridcolor="#1e3a4a")
    st.plotly_chart(fig, width="stretch")

    # ------------------------------------------- volatilidade / tendência
    rets = close.pct_change().dropna()
    vol30 = rets.rolling(30).std()
    vol_atual = vol30.iloc[-1] if len(vol30) else np.nan
    vol_mediana = vol30.median() if len(vol30) else np.nan

    ema9 = close.ewm(span=9, adjust=False).mean()
    ema21 = close.ewm(span=21, adjust=False).mean()
    ema9_v, ema21_v = ema9.iloc[-1], ema21.iloc[-1]
    spread = (ema9_v - ema21_v) / ema21_v if ema21_v else np.nan
    sentido = "Alta" if ema9_v > ema21_v else "Baixa"

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric(
            "Volatilidade (janela 30 períodos)",
            "Dados indisponíveis" if pd.isna(vol_atual) else f"{vol_atual:.2%}",
            help="Desvio-padrão dos retornos do período (diário p/ 1d, horário p/ 1h), janela de 30 períodos.",
        )
    with c2:
        st.metric("EMA9", f"{ema9_v:,.2f}")
    with c3:
        st.metric("EMA21", f"{ema21_v:,.2f}")

    st.markdown(f"**Tendência (EMA9 vs EMA21): {sentido}** — "
                f"diferença de {spread:.2%} entre as médias no último período.")

    # ------------------------------------------------------------- regime
    if pd.isna(spread) or pd.isna(vol_atual) or pd.isna(vol_mediana):
        st.info("Regime de mercado: Dados indisponíveis.")
    else:
        if abs(spread) < 0.005:
            tendencia = "lateral"
        elif spread > 0:
            tendencia = "tendência de alta"
        else:
            tendencia = "tendência de baixa"
        vol_nivel = "volatilidade alta" if vol_atual > vol_mediana else "volatilidade baixa"
        st.markdown(
            '<div class="orion-panel">'
            f"<b>Regime de mercado (classificação descritiva da série histórica):</b> "
            f"{tendencia}, {vol_nivel} "
            f"(vol. 30 períodos {vol_atual:.2%} vs mediana histórica {vol_mediana:.2%})."
            "<br><span class='orion-note'>Classificação descritiva da série histórica — "
            "não é previsão nem sinal de operação.</span></div>",
            unsafe_allow_html=True,
        )

st.divider()

# ------------------------------------------------- ativos monitorados
st.subheader("Ativos monitorados")
if assets:
    rows = [
        {
            "Ativo": a.get("symbol", "Dados indisponíveis"),
            "Fonte": a.get("source", "Dados indisponíveis"),
            "Timeframe": a.get("timeframe", "Dados indisponíveis"),
            "Linhas": a.get("rows", "Dados indisponíveis"),
            "Início": a.get("period_start", "Dados indisponíveis"),
            "Fim": a.get("period_end", "Dados indisponíveis"),
            "Arquivo": a.get("file", "Dados indisponíveis"),
        }
        for a in assets
    ]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
else:
    st.warning("Dados indisponíveis.")

st.divider()

# ------------------------------------------------- comparação entre ativos
st.subheader("Comparação entre ativos — retorno normalizado")
st.markdown(
    '<p class="orion-note">Retorno normalizado no período comum (base 100 no primeiro dia comum). '
    f"Somente séries 1d da fonte atual ({fonte['source_label']}).</p>",
    unsafe_allow_html=True,
)

series_1d = [a for a in assets if a.get("timeframe") == "1d"]
if len(series_1d) < 2:
    st.warning("Dados indisponíveis — menos de 2 ativos com série 1d para comparar.")
else:
    norm = {}
    for a in series_1d:
        s = safe_call("get_market_series", a.get("symbol"), "1d", default=None)
        if s is not None and len(s) > 0 and "close" in s.columns:
            # normaliza o índice para a data (as séries têm horas diferentes:
            # 00:00, 03:00, 13:00) para haver período comum
            s = s["close"].astype(float).sort_index()
            s.index = pd.to_datetime(s.index, utc=True).normalize()
            norm[a.get("symbol")] = s
    if len(norm) < 2:
        st.warning("Dados indisponíveis — séries insuficientes para comparar.")
    else:
        common = None
        for s in norm.values():
            common = s.index if common is None else common.intersection(s.index)
        if common is None or len(common) == 0:
            st.warning("Dados indisponíveis — sem período comum entre os ativos.")
        else:
            fig2 = go.Figure()
            for sym, s in norm.items():
                aligned = s.loc[common]
                fig2.add_trace(go.Scatter(
                    x=aligned.index, y=aligned / aligned.iloc[0] * 100,
                    mode="lines", name=sym,
                ))
            fig2.update_layout(
                height=380, margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#dbe7f0"), yaxis_title="Índice (base 100)",
            )
            fig2.update_xaxes(gridcolor="#1e3a4a")
            fig2.update_yaxes(gridcolor="#1e3a4a")
            st.plotly_chart(fig2, width="stretch")
