"""Sistema Integrado (Fase 6) — painel conectado ao pacote ``sistema/``.

Mostra o snapshot real de ``sistema.estado.snapshot_estado`` (somente
leitura) e oferece apenas as ações permitidas de simulação:
atualizar análise de mercado atual (registra a decisão de simulação
no registry do sistema), executar simulação rotulada (sintética ou
fixture), verificar integridade e backup do registry. Nenhuma ação
executa ordem, fala com corretora ou altera histórico. Rentabilidade
NÃO comprovada — aviso permanente no topo.

A transformação snapshot -> exibição vive em
``dashboard/sistema_view.py`` (funções puras, testáveis sem
Streamlit); esta página só renderiza e chama a API da frente 1.
"""
import dataclasses
import sys
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard import sistema_view as view  # noqa: E402

st.set_page_config(page_title="Sistema Integrado — ORION", layout="wide")

st.markdown(
    """
    <style>
    .orion-card { border: 1px solid rgba(45,212,191,0.25);
        border-radius: 10px; padding: 12px 16px; margin-bottom: 10px; }
    .orion-alert { border: 1px solid rgba(245,158,11,0.55);
        border-radius: 10px; padding: 12px 16px; margin-bottom: 10px; }
    .orion-origem { opacity: 0.75; font-size: 0.85rem; }
    .orion-destaque { font-size: 2.2rem; font-weight: 700; }
    </style>
    """,
    unsafe_allow_html=True,
)


def _config():
    """Config do sistema; data_dir relativo ancorado na raiz do repo."""
    from sistema.config import SystemConfig

    cfg = SystemConfig.from_env()
    if not cfg.data_dir.is_absolute():
        cfg = dataclasses.replace(cfg, data_dir=REPO_ROOT / cfg.data_dir)
    return cfg


# ------------------------------------------------------------------ render
def _cards(cards, por_linha=4):
    for inicio in range(0, len(cards), por_linha):
        colunas = st.columns(por_linha)
        for coluna, card in zip(colunas, cards[inicio:inicio + por_linha]):
            with coluna:
                st.metric(card["rotulo"], card["valor"])
                if card.get("detalhe"):
                    st.caption(card["detalhe"])


def _secao(secao):
    st.header(secao["titulo"])
    st.markdown(f"<p class='orion-origem'>Origem: {secao['origem']}</p>",
                unsafe_allow_html=True)


def _tabela(linhas, vazio="indisponível — nenhum registro."):
    # Markdown, não st.dataframe: o pyarrow deste ambiente exige
    # NumPy >= 2 e o requirements pina numpy==1.26.4 (dataframe/table
    # levantam ImportError — defeito pré-existente das páginas
    # antigas). Ver dashboard.sistema_view.tabela_markdown.
    markdown = view.tabela_markdown(linhas)
    if markdown:
        st.markdown(markdown)
    else:
        st.info(vazio)


def _alertas(textos):
    for texto in textos or []:
        st.markdown(f"<div class='orion-alert'>⚠ {texto}</div>",
                    unsafe_allow_html=True)


# ------------------------------------------------------------------ ações
def _acao_analise(cfg):
    from sistema.pipeline import OrionSystem

    return OrionSystem(cfg).analisar(origem="mercado_atual")


def _acao_simulacao_sintetica(cfg, seed, n_candles):
    from sistema.fontes import SyntheticSource
    from sistema.simulacao import run_simulation

    fonte = SyntheticSource(seed=seed, n=n_candles, symbol=cfg.symbol)
    candles = fonte.fetch_candles(cfg.symbol, n_candles)
    return run_simulation(candles, config=cfg, origem="sintetico")


def _acao_simulacao_fixture(cfg, caminho):
    from sistema.fontes import FixtureSource
    from sistema.simulacao import run_simulation

    fonte = FixtureSource(caminho)
    candles = fonte.fetch_candles(cfg.symbol, 10 ** 9)
    return run_simulation(candles, config=cfg, origem="fixture")


def _acao_integridade(cfg):
    from sistema.registro import ler_registros

    return {
        "principal": ler_registros(cfg.data_dir)[1],
        "simulacao": ler_registros(cfg.data_dir / "simulacao")[1],
    }


def _acao_backup(cfg):
    from sistema.registro import SystemRegistry

    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    destino = cfg.data_dir.parent / "sistema_backups" / carimbo
    resultado = SystemRegistry(cfg.data_dir).backup(destino)
    return {"destino": str(destino), **resultado}


st.title("Sistema Integrado")
st.subheader("Fase 6 — análise e simulação (sem ordens, sem corretora)")

try:
    cfg = _config()
except Exception as exc:  # config inválida: mostrar, não quebrar
    st.error(f"Configuração inválida: {exc}")
    st.stop()

# Aviso permanente de rentabilidade não comprovada (antes de tudo).
try:
    from sistema.estado import AVISO_RENTABILIDADE, snapshot_estado

    snapshot = snapshot_estado(cfg)
except Exception as exc:
    st.error(f"Falha ao ler o estado do sistema: {exc}")
    st.stop()

st.warning(snapshot.get("aviso_rentabilidade") or AVISO_RENTABILIDADE)
st.caption(
    f"Modo: {snapshot.get('modo')} · snapshot gerado em "
    f"{view.fmt_ts(snapshot.get('gerado_em'))} · dados em {cfg.data_dir} "
    "· holdout (storage/history_4y/) fora do painel")

# ------------------------------------------------------------------ ações
st.header("Ações (simulação apenas)")
st.markdown(
    "Nenhuma ação executa ordem nem fala com corretora. “Atualizar "
    "análise” busca candles reais assentados da Coinbase e **registra "
    "a decisão de simulação** no registry; simulações são rotuladas e "
    "registradas à parte. Se o monitor estiver inseguro (ex.: relógio "
    "da máquina fora do limite de 1 s), a decisão sai **AGUARDAR** com "
    "o alerta exibido — sem contorno.")
col_a, col_b, col_c, col_d = st.columns(4)
with col_a:
    clicou_analise = st.button("Atualizar análise (mercado atual)")
with col_b:
    clicou_sim = st.button("Executar simulação sintética rotulada")
with col_c:
    clicou_integridade = st.button("Verificar integridade")
with col_d:
    clicou_backup = st.button("Backup do registry")
seed = st.number_input("Seed da simulação sintética", value=42, step=1)
n_candles = st.number_input("Candles sintéticos (M1)", value=1500,
                            min_value=400, max_value=20000, step=100)
caminho_fixture = st.text_input(
    "Arquivo de fixture (CSV/JSON) p/ simulação rotulada — opcional",
    value="")
clicou_fixture = st.button("Executar simulação com fixture rotulada")

acao = None
try:
    if clicou_analise:
        with st.spinner("Buscando Coinbase assentado e registrando "
                        "decisão de simulação…"):
            resultado = _acao_analise(cfg)
        acao = ("analise", resultado)
    elif clicou_sim:
        with st.spinner("Executando simulação sintética rotulada…"):
            resultado = _acao_simulacao_sintetica(
                cfg, int(seed), int(n_candles))
        acao = ("simulacao", resultado)
    elif clicou_fixture:
        if not caminho_fixture.strip():
            st.error("Informe o caminho do arquivo de fixture.")
        else:
            with st.spinner("Executando simulação com fixture…"):
                resultado = _acao_simulacao_fixture(
                    cfg, caminho_fixture.strip())
            acao = ("simulacao", resultado)
    elif clicou_integridade:
        acao = ("integridade", _acao_integridade(cfg))
    elif clicou_backup:
        acao = ("backup", _acao_backup(cfg))
except Exception as exc:  # erro exibido, página não quebra
    st.error(f"Ação falhou (nada foi fabricado): "
             f"{type(exc).__name__}: {exc}")

if acao is not None:
    tipo, resultado = acao
    # Snapshot fresco pós-ação (a decisão/simulação acabou de registrar).
    try:
        snapshot = snapshot_estado(cfg)
    except Exception as exc:
        st.error(f"Ação executada, mas reler o estado falhou: {exc}")
    if tipo == "analise":
        decisao = view.decisao_view(resultado)
        st.success(f"Análise registrada — decisão: "
                   f"{decisao['destaque']} (origem: {decisao['origem']})")
        _alertas(decisao["alertas"])
        for bloqueio in decisao["bloqueios"]:
            st.markdown(f"<div class='orion-alert'>Bloqueio: "
                        f"{bloqueio}</div>", unsafe_allow_html=True)
    elif tipo == "simulacao":
        sim = view.simulacao_view(resultado)
        st.success(f"Simulação registrada (origem: {sim['origem']}). "
                   f"{sim['aviso']}")
        _cards(sim["cards"])
        st.markdown("**Por estratégia (hipotético)**")
        _tabela(sim["por_estrategia"])
        st.markdown("**Por regime**")
        _tabela(sim["por_regime"])
    elif tipo == "integridade":
        integridade = view.integridade_view(resultado)
        (st.success if integridade["ok"] else st.error)(
            "Registry íntegro." if integridade["ok"]
            else "Registry com problema — ver erros abaixo.")
        _tabela(integridade["linhas"])
    elif tipo == "backup":
        st.success(f"Backup gravado em {resultado.get('destino')}")
        st.json(resultado)

# ------------------------------------------------------------------ seções
dados = view.build_view(snapshot)

secao = dados["visao_geral"]
_secao(secao)
_cards(secao["cards"])
_alertas(secao["alertas"])
if secao["alerta_relogio"]:
    st.error("Relógio da máquina fora do limite ou desconhecido: o "
             "monitor está inseguro e força AGUARDAR. Corrija o "
             "relógio do sistema operacional — o painel não contorna "
             "esse bloqueio.")
for erro in secao["integridade_erros"]:
    st.error(f"Integridade: {erro}")
st.markdown("**Módulos e fontes**")
_tabela(secao["modulos"])

secao = dados["mercado"]
_secao(secao)
_cards(secao["cards"])
figura = view.figura_candles(secao["grafico"])
if figura is not None:
    st.plotly_chart(figura, width="stretch")
else:
    st.info("Gráfico de candles indisponível — nenhuma decisão com "
            "candles registrada ainda (use “Atualizar análise”).")
st.markdown("**Indicadores (features dos sinais da última decisão)**")
_tabela(secao["indicadores"])

secao = dados["decisao"]
_secao(secao)
if not secao["disponivel"]:
    st.info(secao["texto"])
else:
    st.markdown(f"<div class='orion-destaque'>{secao['destaque']}</div>",
                unsafe_allow_html=True)
    _cards(secao["cards"])
    _alertas(secao["alertas"])
    if secao["alerta_relogio"]:
        st.error("Alerta de relógio ativo nesta decisão — monitor "
                 "inseguro, AGUARDAR forçado, sem contorno.")
    st.markdown("**Estratégias e sinais**")
    _tabela(secao["sinais"])
    st.markdown("**Bloqueios**")
    _tabela([{"Bloqueio": b} for b in secao["bloqueios"]],
            vazio="Nenhum bloqueio registrado.")
    st.markdown("**Justificativa**")
    _tabela([{"Justificativa": j} for j in secao["justificativa"]],
            vazio="indisponível")

secao = dados["desempenho"]
_secao(secao)
_cards(secao["cards"])
st.markdown("**Histórico de decisões registradas**")
_tabela(secao["historico_decisoes"])
st.markdown("**Simulações registradas**")
_tabela(secao["simulacoes"])
st.markdown("**Por estratégia (hipotético)**")
_tabela(secao["por_estrategia"])
st.markdown("**Por ativo/regime**")
_tabela(secao["por_ativo_regime"])

secao = dados["operacao"]
_secao(secao)
_cards(secao["cards"])
st.markdown("**Serviços**")
_tabela(secao["servicos"])
st.markdown("**Logs recentes (registry)**")
_tabela(secao["logs"])
st.markdown("**Erros críticos recentes**")
_alertas(secao["erros"])
if not secao["erros"]:
    st.info("Nenhum erro crítico registrado nas decisões recentes.")

secao = dados["fase5"]
_secao(secao)
st.info("Histórico encerrado: a Fase 5 terminou INCONCLUSIVA e sua "
        "prospectiva foi encerrada. Estes números são somente "
        "leitura histórica — não são simulação atual nem mercado "
        "atual, e não comprovam rentabilidade.")
_cards(secao["cards"])

st.divider()
st.caption("ORION — Sistema Integrado (Fase 6) · simulação apenas · "
           "rentabilidade não comprovada · holdout excluído · "
           "Fase 5 somente leitura histórica.")
