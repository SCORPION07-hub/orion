"""Sobre o painel (somente leitura).

O que o painel é, suas fontes de dados, o que ele NÃO faz e a
exclusão do holdout por governança.
"""
import streamlit as st

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="Sobre o painel — ORION", layout="wide")
st.title("Sobre o painel")
st.caption("Central de Controle Visual do ORION · Somente leitura.")

st.header("O que é este painel")
st.markdown(
    "A Central de Controle Visual do ORION é um painel web local. "
    "As páginas clássicas (Visão Geral, Mercado, Inteligência e "
    "Sinais, Estratégias, Aprendizado, Gestão de Risco, Auditoria e "
    "esta) são somente leitura. A página **Sistema Integrado** "
    "(Fase 6) é conectada ao sistema de simulação: registra decisões "
    "de simulação no registry próprio, sem ordens, sem corretora e "
    "sem dinheiro real."
)

fonte = common.render_source_banner()

st.header("Fontes de dados")
st.markdown(
    "- Banco do ORION (`storage/memory/orion_memory.sqlite`), quando "
    "presente nesta instalação, lido somente em modo leitura. Ele "
    "não é publicado no GitHub; num clone limpo ele está ausente e "
    "as páginas clássicas explicam a ausência em vez de fingir "
    "contadores.\n"
    "- Séries históricas em `storage/history/` (2 anos), quando "
    "presentes; idem, fora do GitHub.\n"
    "- Demonstração sintética opcional (barra lateral): dados "
    "fictícios gerados em código, rotulados em todas as telas, "
    "gravados fora de `storage/` e nunca misturados aos reais.\n"
    "- Sistema integrado (`sistema/`): snapshot e registry de "
    "simulação próprios, separados do banco clássico e da Fase 5.\n"
    "- Documentos do repositório (`docs/`), sempre com fonte e data "
    "quando exibidos como registro histórico.\n"
    "- Nada aqui é dado simulado apresentado como real."
)
try:
    reports = data_access.get_reports()
    if reports:
        st.subheader(
            f"Relatórios disponíveis ({fonte['source_label']})")
        st.dataframe(reports, width="stretch")
except Exception:
    st.write("Relatórios: dados indisponíveis nesta fonte.")

st.header("O que este painel NÃO faz")
overview = data_access.get_overview()
st.markdown(
    "- **Não opera.** Não envia ordens, não abre nem fecha posições, "
    "não se conecta a nenhuma corretora e não usa dinheiro real.\n"
    "- **Não altera o histórico.** Páginas clássicas não escrevem no "
    "banco; a página Sistema Integrado só acrescenta registros de "
    "simulação ao registry próprio (append-only).\n"
    "- **Não aprova estratégias.** Nenhuma estratégia está aprovada; "
    f"o seletor na fonte atual está em "
    f"{overview.get('selector_status')} "
    f"({overview.get('selector_subtitle')}).\n"
    "- **Não promete acerto nem lucro.** Rentabilidade não "
    "comprovada (Fase 5 INCONCLUSIVA); os números exibidos incluem "
    "os negativos e as ausências, rotulados."
)

st.header("Holdout excluído por governança")
st.markdown(
    "O holdout (`storage/history_4y/`) está **excluído deste painel "
    "por governança**: nenhuma página o lê, mostra ou inclui, em "
    "nenhuma hipótese."
)

common.render_phase_summary()
