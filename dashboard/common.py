"""Elementos comuns das páginas da Central de Controle.

Ponte entre as duas gerações do painel: toda página clássica exibe a
mesma fonte de dados (real / ausente neste clone / demonstração
sintética), o mesmo interruptor de demonstração e o caminho para a
página Sistema Integrado (Fase 6) — sem estados contraditórios.
"""

from __future__ import annotations

import streamlit as st

from dashboard import data_access


def render_source_banner() -> dict:
    """Banner de fonte + interruptor de demonstração (barra lateral).

    Retorna o status da fonte para a página adaptar os textos.
    """
    with st.sidebar:
        st.divider()
        st.markdown("**Fonte de dados das páginas clássicas**")
        ligado = st.checkbox(
            "Demonstração sintética (dados fictícios rotulados)",
            value=data_access.demo_mode(),
            key="orion_demo_mode",
            help="Liga dados fictícios gerados em código, só para "
                 "conhecer as telas. Nunca substitui nem escreve "
                 "sobre os dados reais.",
        )
        if ligado != data_access.demo_mode():
            data_access.set_demo_mode(ligado)
            st.rerun()
        st.caption(
            "Sistema ao vivo em simulação: página **Sistema Integrado** "
            "no menu lateral (Fase 6, Coinbase, CALL/PUT/AGUARDAR)."
        )
    fonte = data_access.get_data_source_status()
    texto = f"**{fonte['titulo']}** — {fonte['explicacao']}"
    if fonte["mode"] == "demonstracao":
        st.warning(texto)
    elif fonte["mode"] == "ausente":
        st.info(texto)
    else:
        st.caption(f"Fonte: {fonte['source_label']}.")
    return fonte


def render_phase_summary() -> None:
    """Resumo verdadeiro e atual das fases (mesmo em todas as páginas)."""
    estado = data_access.get_project_state()
    st.subheader(f"Estado do projeto (atualizado em {estado['atualizado_em']})")
    for item in estado["fases"]:
        st.markdown(
            f"- **{item['fase']} — {item['estado']}**: {item['detalhe']}."
        )
    st.markdown(f"**Veredito:** {estado['veredito']}")
    st.caption(f"Operação real: {estado['operacao_real']}.")
