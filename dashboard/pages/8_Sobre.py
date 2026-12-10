"""Sobre o painel (somente leitura).

O que o painel é, suas fontes de dados, o que ele NÃO faz e a
exclusão do holdout por governança.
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

st.set_page_config(page_title="Sobre o painel — ORION", layout="wide")
st.title("Sobre o painel")
st.caption("Central de Controle Visual do ORION · Somente leitura.")

st.header("O que é este painel")
st.markdown(
    "A Central de Controle Visual do ORION é um painel web local, "
    "somente leitura, que mostra o estado do projeto ORION: visão geral, "
    "mercado, inteligência e sinais, estratégias, aprendizado, gestão de "
    "risco e auditoria. Ele existe para acompanhar o projeto — não para "
    "operá-lo."
)

st.header("Fontes de dados")
st.markdown(
    "- Banco do ORION (`storage/memory/orion_memory.sqlite`), lido "
    "somente em modo leitura.\n"
    "- Relatórios em `docs/`, em especial "
    "`docs/AUDITORIA_CONSOLIDACAO_ORION.md` (auditoria de 10/12/2026, "
    "HEAD 104bc33).\n"
    "- Histórico git do repositório (`~/workspace/orion`).\n"
    "- Nada aqui é dado simulado apresentado como real: o que não existe "
    "aparece como “Dados indisponíveis”."
)
if data_access is not None:
    try:
        reports = data_access.get_reports()
        if reports:
            st.subheader("Relatórios disponíveis")
            st.dataframe(reports, width="stretch")
    except Exception:
        st.write("Relatórios: dados indisponíveis.")

st.header("O que este painel NÃO faz")
st.markdown(
    "- **Não opera.** Não envia ordens, não abre nem fecha posições, "
    "não se conecta a nenhuma corretora.\n"
    "- **Não altera nada.** Não escreve no banco, não modifica arquivos, "
    "não faz commits, não executa migrações.\n"
    "- **Não aprova estratégias.** Nenhuma estratégia está aprovada; "
    "o seletor está em 7/7 ficar de fora.\n"
    "- **Não protege operações.** A Etapa 5 de risco foi implementada, "
    "mas não está integrada nem aprovada — não há proteção ativa.\n"
    "- **Não promete acerto.** O ORION hoje não identifica vantagem "
    "estatística; o painel mostra os números reais, inclusive os "
    "negativos."
)

st.header("Holdout excluído por governança")
st.markdown(
    "O holdout (`storage/history_4y/`) está **excluído deste painel por "
    "governança**: nenhuma página o lê, mostra ou inclui, em nenhuma "
    "hipótese. Ele só pode ser aberto por decisão explícita do Kauã, "
    "quando existir um candidato que cumpra os critérios de validação."
)

st.header("Estado do projeto (10/12/2026)")
st.markdown(
    "- Auditoria e consolidação concluída: 112 problemas (12 "
    "bloqueadores, 73 importantes, 27 menores); 52 decisões pendentes; "
    "20 upgrades não iniciados; B5 com 14 erratas pendentes.\n"
    "- Suíte de testes: 580 testes, 0 falhas.\n"
    "- Novo objetivo: centro de análise e operação de opções binárias "
    "(em especificação — B0 não autorizada)."
)
