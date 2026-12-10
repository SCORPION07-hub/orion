"""Módulo G — Auditoria (somente leitura).

Resumo, tabela dos 112 problemas (extraída do relatório de auditoria),
erros por módulo, histórico de eventos, integridade dos registros,
testes, pendências e histórico de alterações.
Nunca lê o holdout (storage/history_4y/).
"""
import re
import sys
from pathlib import Path

import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_DOC = REPO_ROOT / "docs" / "AUDITORIA_CONSOLIDACAO_ORION.md"

if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

try:
    import data_access
except Exception:
    data_access = None

st.set_page_config(page_title="Auditoria — ORION", layout="wide")
st.title("Auditoria")
st.caption("Módulo G · Somente leitura — o painel não altera nenhum dado.")

INDISPONIVEL = "Dados indisponíveis"

# 12 bloqueadores (fallback honesto, títulos copiados do relatório §2.1).
BLOCKERS_FALLBACK = [
    {"id": "B-01", "titulo": 'Motor afirma "com evidência de vantagem" sem IC (B5)',
     "origem": "S1-02, S5 (B5), S6 (B5, B5b), S4-03", "status": "Conhecido — B5, B5b",
     "gravidade": "bloqueador"},
    {"id": "B-02", "titulo": "Gate do holdout não é imposto na camada de dados (H1)",
     "origem": "S1-01, S2 P-01, S6 (H1, E12), S4-14", "status": "Conhecido — H1, E12",
     "gravidade": "bloqueador"},
    {"id": "B-03", "titulo": "Identidade de experimento não cobre parâmetros metodológicos (E1)",
     "origem": "S1-03, S3-01, S6 (E1), S4-02", "status": "Conhecido — E1",
     "gravidade": "bloqueador"},
    {"id": "B-04", "titulo": "Critério WF do seletor inalcançável para séries 1d (SEL-1)",
     "origem": "S1-04, S3-09, S6 (SEL-1, E14), S4-04", "status": "Conhecido — SEL-1",
     "gravidade": "bloqueador"},
    {"id": "B-05", "titulo": "Piso do R1 torna o marco A7 insatisfazível para m ≥ 6 (A7-1)",
     "origem": "S1-05, S6 (A7-1), S4-01", "status": "Conhecido — A7-1",
     "gravidade": "bloqueador"},
    {"id": "B-06", "titulo": "Família de múltiplas tentativas não é única (FAM-1)",
     "origem": "S6 (FAM-1, E8, F-R1-1–F-R1-7), S4-05", "status": "Conhecido — FAM-1",
     "gravidade": "bloqueador"},
    {"id": "B-07", "titulo": "Reprovação R1–R4 não existe em código (SEL-2)",
     "origem": "S6 (SEL-2)", "status": "Conhecido — SEL-2",
     "gravidade": "bloqueador"},
    {"id": "B-08", "titulo": "Gates do Luffy sem efeito; Fase 4 bloqueada por gate morto (G-LUFFY)",
     "origem": "S6 (G-LUFFY)", "status": "Conhecido — G-LUFFY",
     "gravidade": "bloqueador"},
    {"id": "B-09", "titulo": "Fase 4 sem base no repositório (F4-BASE)",
     "origem": "S6 (F4-BASE)", "status": "Conhecido — F4-BASE",
     "gravidade": "bloqueador"},
    {"id": "B-10", "titulo": "Restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo",
     "origem": "S2 P-02", "status": "NOVO",
     "gravidade": "bloqueador"},
    {"id": "B-11", "titulo": "`-0.0` quebra a cadeia de hashes (N1)",
     "origem": "S2 P-03, S6 (N1)", "status": "Conhecido — N1",
     "gravidade": "bloqueador"},
    {"id": "B-12", "titulo": "Não existe mecanismo de correção para aprendizados (B5 sem remediação)",
     "origem": "S5 SEC5-01, S1-24", "status": "Conhecido — S1-24",
     "gravidade": "bloqueador"},
]


def safe_call(fn_name, *args, **kwargs):
    """Chama data_access com segurança; devolve None se indisponível."""
    if data_access is None:
        return None
    try:
        return getattr(data_access, fn_name)(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - exibir motivo, não quebrar a página
        st.warning(f"Dados indisponíveis ({fn_name}): {exc}")
        return None


def parse_audit_problems(path):
    """Extrai a tabela consolidada §2.1 do relatório de auditoria.

    Devolve (linhas, aviso). Linhas: id, titulo, origem, status, gravidade.
    Só lê a seção 2.1 (até a 2.2); nada é inventado.
    """
    if not path.exists():
        return [], "Relatório de auditoria não encontrado no repositório."
    text = path.read_text(encoding="utf-8", errors="replace")
    start = text.find("## 2.1 Tabela consolidada")
    end = text.find("## 2.2", start if start >= 0 else 0)
    section = text[start:end] if start >= 0 and end > start else text
    gravidade_por_secao = {
        "Bloqueadores": "bloqueador",
        "Importantes": "importante",
        "Menores": "menor",
    }
    linhas, atual = [], None
    for linha in section.splitlines():
        m = re.match(r"###\s+(Bloqueadores|Importantes|Menores)", linha)
        if m:
            atual = gravidade_por_secao[m.group(1)]
            continue
        if atual and linha.startswith("|"):
            celulas = [c.strip() for c in linha.strip().strip("|").split("|")]
            if len(celulas) >= 4 and re.match(r"^[BIM]-\d+$", celulas[0]):
                linhas.append(
                    {
                        "id": celulas[0],
                        "titulo": celulas[1],
                        "origem": celulas[2],
                        "status": celulas[3],
                        "gravidade": atual,
                    }
                )
    aviso = ""
    if len(linhas) != 112:
        aviso = (
            f"O parse do relatório encontrou {len(linhas)} problemas "
            "(esperado: 112). Os 12 bloqueadores abaixo estão completos; "
            "os demais podem estar incompletos — consulte o documento."
        )
    return linhas, aviso


# ---------------------------------------------------------------------------
# 1. Resumo
# ---------------------------------------------------------------------------
st.header("Resumo da auditoria")
summary = safe_call("get_audit_summary")
if summary is None:
    # Valores do relatório de auditoria de 10/12/2026 (fatos verificados).
    summary = {
        "total": 112, "blockers": 12, "important": 73, "minor": 27,
        "known": 76, "new": 36, "decisions_pending": 52,
        "upgrades_not_started": 20, "b5_open": 14, "e1_open": True,
        "source": "docs/AUDITORIA_CONSOLIDACAO_ORION.md (10/12/2026)",
    }
    st.caption("Resumo a partir do relatório de auditoria (camada de dados indisponível).")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Problemas (total)", summary.get("total", INDISPONIVEL))
col2.metric("Bloqueadores", summary.get("blockers", INDISPONIVEL))
col3.metric("Importantes", summary.get("important", INDISPONIVEL))
col4.metric("Menores", summary.get("minor", INDISPONIVEL))
col1b, col2b, col3b, col4b = st.columns(4)
col1b.metric("Conhecidos", summary.get("known", INDISPONIVEL))
col2b.metric("Novos", summary.get("new", INDISPONIVEL))
col3b.metric("Decisões pendentes", summary.get("decisions_pending", INDISPONIVEL))
col4b.metric("Upgrades não iniciados", summary.get("upgrades_not_started", INDISPONIVEL))
st.write(
    f"B5 em aberto: **{summary.get('b5_open', INDISPONIVEL)}** aprendizados · "
    f"E1 em aberto: **{'sim' if summary.get('e1_open') else 'não'}** · "
    f"Fonte: {summary.get('source', INDISPONIVEL)}"
)
st.warning(
    "Veredito científico: o ORION hoje NÃO consegue identificar vantagem "
    "estatística — só rejeita e fica de fora (7/7), e isso faz corretamente."
)

# ---------------------------------------------------------------------------
# 2. Tabela dos problemas
# ---------------------------------------------------------------------------
st.header("Problemas encontrados")
problemas, aviso_parse = parse_audit_problems(AUDIT_DOC)
if aviso_parse:
    st.warning(aviso_parse)
if not problemas:
    st.write(
        "Parse do relatório indisponível — exibindo os 12 bloqueadores "
        "(títulos copiados do relatório §2.1). Os demais problemas "
        "estão no documento."
    )
    problemas = BLOCKERS_FALLBACK
    st.caption(f"Total exibido: 12 de 112. Documento: {AUDIT_DOC}")
else:
    n_b = sum(1 for p in problemas if p["gravidade"] == "bloqueador")
    n_i = sum(1 for p in problemas if p["gravidade"] == "importante")
    n_m = sum(1 for p in problemas if p["gravidade"] == "menor")
    st.caption(
        f"Extraído de {AUDIT_DOC.name} §2.1 — {len(problemas)} problemas "
        f"({n_b} bloqueadores, {n_i} importantes, {n_m} menores). "
        "Atenção: o cabeçalho do relatório diz 68 importantes e 25 "
        "menores, mas as tabelas vão até I-73 e M-27; a contagem aqui é "
        "a das linhas reais do documento."
    )

gravidade = st.selectbox(
    "Filtrar por gravidade",
    ["todas", "bloqueador", "importante", "menor"],
)
busca = st.text_input("Buscar por id, título ou origem", "")
filtrados = [
    p for p in problemas
    if (gravidade == "todas" or p["gravidade"] == gravidade)
    and (not busca or busca.lower() in f"{p['id']} {p['titulo']} {p['origem']}".lower())
]
st.write(f"Exibindo {len(filtrados)} de {len(problemas)} problemas.")
st.dataframe(filtrados, width="stretch")
if len(problemas) < 112:
    st.caption(
        "Contador honesto: nem todos os 112 problemas estão nesta tabela. "
        "A lista completa está no relatório de auditoria (§2.1)."
    )

# ---------------------------------------------------------------------------
# 3. Erros por módulo
# ---------------------------------------------------------------------------
st.header("Erros por módulo")
st.dataframe(
    [
        {"módulo / área": "Motor / seletor", "erros": "B-01 (B5), B-04 (SEL-1), B-05 (A7-1), B-06 (FAM-1), B-07 (SEL-2), I-01, I-02, I-40, I-42"},
        {"módulo / área": "Holdout / governança", "erros": "B-02 (H1), B-03 (E1), B-12, I-25, I-71"},
        {"módulo / área": "Banco / integridade", "erros": "B-10 (restore), B-11 (-0.0), I-21, I-23, I-24, I-26, M-03, M-24"},
        {"módulo / área": "Dados / coleta", "erros": "I-05, I-20 (volume zero), I-31, I-32, I-46, I-67"},
        {"módulo / área": "Aprendizado / monitor", "erros": "B-01 (B5), I-03 (MON-1), I-33, I-34, I-36, I-37, I-38"},
        {"módulo / área": "Risco (risk/)", "erros": "I-09 (órfão), I-35 (DD 58,43%), M-12 (limites arbitrários)"},
        {"módulo / área": "Fase 4 / arquitetura", "erros": "B-08 (gate do Luffy), B-09 (sem base no repo)"},
        {"módulo / área": "Documentação / testes", "erros": "I-04, I-12–I-19, I-48, I-63, I-64, I-68"},
    ],
    width="stretch",
)
st.caption(
    "Mapeamento a partir dos IDs da tabela consolidada §2.1 — ver o "
    "detalhamento na §2.2 do relatório."
)

# ---------------------------------------------------------------------------
# 4. Integridade dos registros
# ---------------------------------------------------------------------------
st.header("Integridade dos registros")
overview = safe_call("get_overview")
if overview:
    def _txt(v):
        return INDISPONIVEL if v is None else str(v)

    st.dataframe(
        [
            {"item": "Integridade do banco", "valor": _txt(overview.get("db_integrity"))},
            {"item": "Tabelas", "valor": _txt(overview.get("db_tables"))},
            {"item": "Linhas no banco", "valor": _txt(overview.get("db_rows"))},
            {"item": "Linhas append-only", "valor": _txt(overview.get("db_append_only_rows"))},
            {"item": "Último checkpoint", "valor": _txt(overview.get("last_checkpoint"))},
            {"item": "Última atualização", "valor": _txt(overview.get("last_update"))},
            {"item": "Experimentos", "valor": _txt(overview.get("experiments_count"))},
            {"item": "Learnings", "valor": _txt(overview.get("learnings_count"))},
            {"item": "Trades", "valor": _txt(overview.get("trades_count"))},
            {"item": "Hipóteses", "valor": _txt(overview.get("hypotheses_count"))},
            {"item": "Aprovações", "valor": _txt(overview.get("approvals_count"))},
            {"item": "Status do seletor", "valor": _txt(overview.get("selector_status"))},
            {"item": "Detalhe do seletor", "valor": _txt(overview.get("selector_detail"))},
        ],
        width="stretch",
    )
else:
    st.write(INDISPONIVEL)
    st.caption(
        "Valores verificados na auditoria: banco íntegro, 17 tabelas, "
        "21.927 linhas (21.923 append-only)."
    )
st.warning(
    "Ressalvas registradas: B-11 (`-0.0` quebra a cadeia de hashes), "
    "B-10 (o restore copia antes de verificar) e I-24 "
    "(`verify_integrity` devolve `ok` com manifesto ausente/divergente). "
    "A integridade acima não deve ser lida como garantia absoluta."
)

# ---------------------------------------------------------------------------
# 5. Testes realizados
# ---------------------------------------------------------------------------
st.header("Testes realizados")
test_status = safe_call("get_test_status")
if test_status is None:
    test_status = {"tests": 580, "failures": 0,
                   "source": "auditoria 10/12/2026 (valor verificado)"}
    st.caption("Status a partir da auditoria (camada de dados indisponível).")
col_t1, col_t2 = st.columns(2)
col_t1.metric("Testes", test_status.get("tests", INDISPONIVEL))
col_t2.metric("Falhas", test_status.get("failures", INDISPONIVEL))
st.write(f"Fonte: {test_status.get('source', INDISPONIVEL)}")

# ---------------------------------------------------------------------------
# 6. Pendências
# ---------------------------------------------------------------------------
st.header("Pendências")
st.markdown(
    "- **52 decisões pendentes (P-01–P-52)** — plano da Etapa 3, "
    "aguardando decisão.\n"
    "- **20 upgrades não iniciados (U01–U20)**.\n"
    "- **14 erratas do B5** — texto canônico proposto, nenhuma executada; "
    "a tabela `learnings` não tem coluna `correction_of`.\n"
    "- **63 problemas conhecidos**: 62 confirmados, 0 corrigidos.\n"
    "- **E1 em aberto**: descritor com 8 chaves bloqueia reexecução "
    "com N/m novos.\n"
    "- **Experimento de 90% de acerto**: segue NÃO IDENTIFICADO."
)
reports = safe_call("get_reports")
if reports:
    st.subheader("Relatórios disponíveis")
    st.dataframe(reports, width="stretch")

# ---------------------------------------------------------------------------
# 7. Histórico de eventos e de alterações
# ---------------------------------------------------------------------------
st.header("Histórico de eventos e alterações")
git_log = safe_call("get_git_log", 15)
if git_log:
    st.dataframe(git_log, width="stretch")
else:
    st.write(INDISPONIVEL)
    st.caption(
        "HEAD auditado: 104bc33 — “Resposta à revisão da Etapa 3 "
        "(Atlas §15): 14 erratas B5, R1/A7 N=10.000, SAMP-1, impactos, "
        "conflitos — preparação, sem implementação”."
    )
st.caption(f"Documento-fonte desta página: {AUDIT_DOC}")
