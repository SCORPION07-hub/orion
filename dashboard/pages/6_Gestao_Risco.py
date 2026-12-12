"""Módulo F — Gestão de Risco (somente leitura).

Exposição, limites documentados, perdas registradas, indicadores de
risco, alertas de anomalia e estado dos mecanismos de proteção.
Nunca lê o holdout (storage/history_4y/).
"""

import streamlit as st

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import common, data_access  # noqa: E402

st.set_page_config(page_title="Gestão de Risco — ORION", layout="wide")
st.title("Gestão de Risco")
st.caption("Módulo F · Somente leitura — o painel não altera nenhum dado.")
fonte = common.render_source_banner()

INDISPONIVEL = "Dados indisponíveis"


def safe_call(fn_name, *args, **kwargs):
    """Chama data_access com segurança; devolve None se indisponível."""
    try:
        return getattr(data_access, fn_name)(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - exibir motivo, não quebrar a página
        st.warning(f"Dados indisponíveis ({fn_name}): {exc}")
        return None


# ---------------------------------------------------------------------------
# Estado dos mecanismos de proteção — destaque obrigatório
# ---------------------------------------------------------------------------
st.info(
    "✅ **Proteção ativa em simulação:** no sistema integrado "
    "(Fase 6), o controle de risco é obrigatório no pipeline e pode "
    "bloquear a decisão CALL/PUT/AGUARDAR; falha de dados, relógio "
    "fora do limite ou integridade não comprovada também bloqueiam, "
    "com registro. Veja a página Sistema Integrado."
)
st.warning(
    "⚠️ **Sem operação real:** não há ordens, corretora nem dinheiro "
    "real autorizados — portanto nenhuma proteção de operação real "
    "está ativa, porque não existe operação. O módulo spot `risk/` "
    "segue fora do motor spot (limitação histórica I-09); os limites "
    "documentados abaixo são desse módulo e não protegem operação "
    "alguma hoje."
)

# ---------------------------------------------------------------------------
# 1. Exposição
# ---------------------------------------------------------------------------
st.header("Exposição")
trades = safe_call("get_trades", 100)
if trades is None:
    st.write(INDISPONIVEL)
    st.write("Sem exposição aberta registrada.")
else:
    abertos = [
        t for t in trades
        if str(t.get("status", "")).lower() in ("aberto", "open", "aberta")
    ]
    if abertos:
        st.dataframe(abertos, width="stretch")
    else:
        st.write("Sem exposição aberta registrada.")
        st.caption(
            f"{len(trades)} trades consultados (histórico); nenhum com "
            "status aberto."
        )

# ---------------------------------------------------------------------------
# 2. Limites de risco configurados (documentados)
# ---------------------------------------------------------------------------
st.header("Limites de risco configurados")
st.caption(
    "Fonte: `risk/limits.py` (classe `RiskLimits`) e "
    "`docs/AUDITORIA_FASE0.md`. Valores-padrão documentados — não "
    "validados nem aprovados pelo Atlas (M-12)."
)
st.dataframe(
    [
        {"limite": "Risco por trade", "valor": "1% do capital",
         "fonte": "risk/limits.py"},
        {"limite": "Perda diária máxima", "valor": "2% do capital",
         "fonte": "risk/limits.py"},
        {"limite": "Stop-loss", "valor": "2%", "fonte": "risk/limits.py"},
        {"limite": "Take-profit", "valor": "4%", "fonte": "risk/limits.py"},
        {"limite": "Exposição máxima", "valor": "100% do capital",
         "fonte": "risk/limits.py"},
        {"limite": "Drawdown máximo", "valor": "10% da equity",
         "fonte": "risk/limits.py"},
        {"limite": "Posições abertas (máx.)", "valor": "3",
         "fonte": "risk/limits.py"},
    ],
    width="stretch",
)
st.warning(
    "Ressalva (M-12): esses limites são descritos no próprio código como "
    "“padrões iniciais conservadores, não regras universais”. Nenhum foi "
    "aprovado pelo Atlas nem derivado de nenhuma análise. E (I-35) o "
    "limite de drawdown foi neutralizado na demo: drawdown de 58,43% "
    "com limite de 10%."
)

# ---------------------------------------------------------------------------
# 3. Perdas registradas
# ---------------------------------------------------------------------------
st.header("Perdas registradas")
if trades:
    campos_retorno = ("return_net", "return_gross", "retorno", "pnl", "resultado")
    campo = next(
        (c for c in campos_retorno if any(c in t for t in trades)), None
    )
    if campo is None:
        st.write(INDISPONIVEL)
        st.caption("Os trades disponíveis não trazem campo de retorno.")
    else:
        valores = [
            t[campo] for t in trades
            if isinstance(t.get(campo), (int, float))
        ]
        if valores:
            perdas = sorted(v for v in valores if v < 0)
            col1, col2, col3 = st.columns(3)
            col1.metric("Trades com retorno", len(valores))
            col2.metric("Trades com perda", len(perdas))
            col3.metric("Pior retorno", f"{min(valores):.2%}")
            piores = sorted(trades, key=lambda t: t.get(campo, 0))[:10]
            st.subheader("Maiores perdas observadas")
            st.dataframe(piores, width="stretch")
        else:
            st.write(INDISPONIVEL)
else:
    st.write(INDISPONIVEL)
st.caption(
    "Registro histórico (auditoria de consolidação, 10/12/2026): "
    "EXP-1 BTC 1h TrendRSI −53,64% e EXP-2 (V2) −44,31%, ambas "
    "descartadas; maior drawdown na demo do módulo de risco: "
    "58,43% (I-35)."
)

# ---------------------------------------------------------------------------
# 4. Indicadores de risco
# ---------------------------------------------------------------------------
st.header("Indicadores de risco")
experiments = safe_call("get_experiments")
if experiments:
    linhas = []
    for exp in experiments:
        linhas.append(
            {
                "experimento": exp.get("id", "?"),
                "estratégia": exp.get("estratégia", exp.get("estrategia", "?")),
                "ativo": exp.get("ativo", "?"),
                "trades": exp.get("trades", INDISPONIVEL),
                "retorno": exp.get("retorno", INDISPONIVEL),
                "profit factor": exp.get("pf", INDISPONIVEL),
                "R1 p": exp.get("r1_p", INDISPONIVEL),
                "veredito": exp.get("veredito", "?"),
            }
        )
    st.dataframe(linhas, width="stretch")
    st.caption(
        "Drawdown por experimento não está disponível na camada de dados — "
        "só são exibidos retorno e profit factor reais do banco. "
        "Snapshot sem avaliação que registra `max_drawdown=0.0` é um erro "
        "conhecido (I-03 / MON-1)."
    )
else:
    st.write(INDISPONIVEL)
    st.caption(
        f"Nenhum experimento nesta fonte ({fonte['source_label']}). "
        "Registro histórico (10/12/2026): EXP-1 TrendRSI PF 0,79; "
        "EXP-1 MACD PF 1,31."
    )

# ---------------------------------------------------------------------------
# 5. Alertas de anomalia
# ---------------------------------------------------------------------------
st.header("Alertas de anomalia")
st.markdown(
    "Anomalias registradas na auditoria de consolidação de "
    "10/12/2026 (registro histórico; depois dela houve a correção "
    "total da Fase 3 e as Fases 4–6) — nenhum alerta novo é "
    "inventado aqui:\n"
    "- **I-20 (Q1)** — volume zero real entra no backtest sem registro.\n"
    "- **I-32** — `volume_ratio` distorcido pelos próprios volumes zero "
    "(via SMA20).\n"
    "- **I-24 (VERIF-OK)** — `verify_integrity` devolve `ok` mesmo com "
    "manifesto ausente ou divergente.\n"
    "- **I-71** — vazamento na fronteira do holdout via `verify_warmup` "
    "(segundo toque no holdout).\n"
    "- **I-03 (MON-1)** — snapshot sem avaliação registra "
    "`max_drawdown=0.0` e alimenta a detecção de degradação."
)

# ---------------------------------------------------------------------------
# 6. Estado dos mecanismos de proteção
# ---------------------------------------------------------------------------
st.header("Estado dos mecanismos de proteção")
st.dataframe(
    [
        {"mecanismo": "Risco obrigatório no pipeline (Fase 6)",
         "estado": "ATIVO em simulação — pode bloquear a decisão",
         "evidência": "sistema/pipeline.py + binary/risk.py; página Sistema Integrado"},
        {"mecanismo": "Bloqueio por falha de dados/relógio/integridade",
         "estado": "ATIVO em simulação — estado seguro AGUARDAR",
         "evidência": "sistema/monitor.py (Fase 6)"},
        {"mecanismo": "Limite de drawdown (10%)",
         "estado": "Implementado, NÃO integrado, NÃO aprovado",
         "evidência": "risk/limits.py; I-09; I-35 (demo 58,43%)"},
        {"mecanismo": "Bloqueio por drawdown (RiskManager)",
         "estado": "Implementado, NÃO integrado, NÃO aprovado",
         "evidência": "risk/manager.py; I-09"},
        {"mecanismo": "Limites por trade / diário / exposição",
         "estado": "Implementado, NÃO integrado, NÃO aprovado",
         "evidência": "risk/limits.py; M-12 (não validados)"},
        {"mecanismo": "Veto a estratégia reprovada",
         "estado": "Por convenção, não imposto em código",
         "evidência": "I-39 (estado desconhecido passa como aprovado)"},
        {"mecanismo": "Gate do holdout na camada de dados",
         "estado": "Histórico 10/12/2026: não existia (B-02 / H1); "
                   "painel nunca lê storage/history_4y/",
         "evidência": "Auditoria de consolidação, 10/12/2026, B-02"},
    ],
    width="stretch",
)
st.info(
    "Conclusão: proteção ativa existe **em simulação** (risco "
    "obrigatório e bloqueios do sistema integrado). Proteção de "
    "operação real não existe porque operação real não é autorizada "
    "nem executada. Os mecanismos spot acima são registro histórico "
    "e não devem ser apresentados como proteção operacional."
)
