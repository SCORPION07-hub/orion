"""Camada de apresentação do Sistema Integrado (Fase 6, frente 2).

Funções PURAS: transformam o snapshot de ``sistema.estado.
snapshot_estado`` (e os dicts de decisão/simulação/integridade) em
estruturas de exibição — cards, tabelas, séries do gráfico e textos
de alerta. Nenhum import de Streamlit aqui: a página
``dashboard/pages/9_Sistema_Integrado.py`` só renderiza o que estas
funções devolvem, o que permite testar painel↔backend sem navegador.

Regras que não se negociam:
- ausência de dado vira o texto ``"indisponível"`` — nunca um número
  inventado, nunca zero disfarçado de medição;
- toda seção carrega o rótulo de origem (mercado atual / simulação /
  histórico / sintético / fixture), para dado simulado ou histórico
  jamais se passar por mercado atual;
- alertas do monitor (ex.: relógio fora do limite) são exibidos como
  vieram do backend, sem suavização nem contorno.
"""
from __future__ import annotations

from datetime import datetime, timezone

INDISPONIVEL = "indisponível"

_ROTULOS_ORIGEM = {
    "mercado_atual": "mercado atual",
    "historico": "histórico",
    "sintetico": "sintético (rotulado — não é mercado)",
    "fixture": "fixture (arquivo rotulado — não é mercado atual)",
    "mock": "mock (teste rotulado)",
    "simulacao": "simulação",
}


def rotulo_origem(origem) -> str:
    """Rótulo humano e honesto da origem de um bloco de dados."""
    if not origem:
        return INDISPONIVEL
    texto = str(origem)
    if texto in _ROTULOS_ORIGEM:
        return _ROTULOS_ORIGEM[texto]
    if texto.startswith("sintetico"):
        return _ROTULOS_ORIGEM["sintetico"]
    if texto.startswith("fixture"):
        return _ROTULOS_ORIGEM["fixture"]
    if texto.startswith("mock"):
        return _ROTULOS_ORIGEM["mock"]
    return texto


# ------------------------------------------------------------------ formato
def _numero(valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return float(valor)


def fmt_num(valor, casas=4) -> str:
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    return f"{numero:.{casas}f}"


def fmt_pct(valor, casas=2) -> str:
    """Fração (0..1) -> percentual; None -> indisponível."""
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    return f"{numero * 100:.{casas}f}%"


def fmt_preco(valor) -> str:
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    return f"{numero:,.2f}".replace(",", "X").replace(".", ",") \
        .replace("X", ".")


def fmt_inteiro(valor) -> str:
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    return f"{int(numero):,}".replace(",", ".")


def fmt_segundos(valor) -> str:
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    if abs(numero) < 120:
        return f"{numero:.0f} s"
    return f"{numero / 60:.1f} min"


def fmt_bytes(valor) -> str:
    numero = _numero(valor)
    if numero is None:
        return INDISPONIVEL
    return f"{numero / (1024 * 1024):.1f} MiB"


def fmt_ts(valor) -> str:
    """Epoch (s) ou ISO -> texto UTC; ausência -> indisponível."""
    if valor is None or valor == "":
        return INDISPONIVEL
    numero = _numero(valor)
    if numero is not None:
        return datetime.fromtimestamp(
            numero, tz=timezone.utc).strftime("%d/%m/%Y %H:%M:%S UTC")
    return str(valor)


def fmt_texto(valor) -> str:
    if valor is None or valor == "":
        return INDISPONIVEL
    return str(valor)


def _card(rotulo, valor, detalhe=None):
    return {"rotulo": rotulo, "valor": valor, "detalhe": detalhe}


# ------------------------------------------------------------------ alertas
def alertas_textos(alertas) -> list:
    """Alertas do monitor como textos exibíveis, sem suavização."""
    textos = []
    for alerta in alertas or []:
        if not isinstance(alerta, dict):
            textos.append(str(alerta))
            continue
        severidade = alerta.get("severity") or "aviso"
        codigo = alerta.get("codigo") or "SEM_CODIGO"
        mensagem = alerta.get("mensagem") or INDISPONIVEL
        textos.append(f"[{severidade}] {codigo}: {mensagem}")
    return textos


def tem_alerta_relogio(alertas) -> bool:
    return any(isinstance(a, dict)
               and str(a.get("codigo") or "").startswith("RELOGIO")
               for a in alertas or [])


# ------------------------------------------------------------------ seções
def visao_geral_view(snapshot) -> dict:
    vg = (snapshot or {}).get("visao_geral") or {}
    integridade = vg.get("integridade") or {}
    alertas = vg.get("alertas_ativos") or []
    if integridade.get("ok") is True:
        integridade_txt = (
            f"íntegra ({fmt_inteiro(integridade.get('n_records'))} "
            "registros)")
    elif integridade.get("ok") is False:
        integridade_txt = "INVÁLIDA — ver erros"
    else:
        integridade_txt = INDISPONIVEL
    return {
        "titulo": "Visão geral",
        "origem": "estado do sistema (registry local, somente leitura)",
        "cards": [
            _card("Estado", fmt_texto(vg.get("estado"))),
            _card("Modo", fmt_texto((snapshot or {}).get("modo")),
                  "simulação apenas — sem ordens, sem corretora"),
            _card("Última atualização",
                  fmt_ts(vg.get("ultima_atualizacao"))),
            _card("Alertas ativos", fmt_inteiro(len(alertas))),
            _card("Integridade do registry", integridade_txt,
                  None if integridade.get("existe")
                  else "registry ainda não existe (nenhuma decisão "
                       "registrada)"),
            _card("Snapshot gerado em",
                  fmt_ts((snapshot or {}).get("gerado_em"))),
        ],
        "modulos": [{
            "Módulo": fmt_texto(m.get("nome")),
            "Status": fmt_texto(m.get("status")),
            "Detalhe": fmt_texto(m.get("detalhe")),
        } for m in vg.get("modulos") or [] if isinstance(m, dict)],
        "alertas": alertas_textos(alertas),
        "alerta_relogio": tem_alerta_relogio(alertas),
        "integridade_erros": list(integridade.get("errors") or []),
    }


def mercado_view(snapshot) -> dict:
    mercado = (snapshot or {}).get("mercado") or {}
    decisao = (snapshot or {}).get("decisao_atual") or {}
    origem = decisao.get("origem")
    candles = [c for c in mercado.get("candles_recentes") or []
               if isinstance(c, dict) and c.get("ts") is not None]
    grafico = {
        "x": [datetime.fromtimestamp(float(c["ts"]), tz=timezone.utc)
              .isoformat() for c in candles],
        "open": [c.get("open") for c in candles],
        "high": [c.get("high") for c in candles],
        "low": [c.get("low") for c in candles],
        "close": [c.get("close") for c in candles],
        "volume": [c.get("volume") for c in candles],
        "n": len(candles),
        "origem": rotulo_origem(origem),
        "symbol": mercado.get("symbol"),
        "timeframe": mercado.get("timeframe"),
    }
    indicadores = []
    for estrategia, features in (mercado.get("indicadores")
                                 or {}).items():
        if isinstance(features, dict) and features:
            for nome, valor in features.items():
                indicadores.append({
                    "Estratégia": fmt_texto(estrategia),
                    "Indicador": fmt_texto(nome),
                    "Valor": (fmt_num(valor) if _numero(valor)
                              is not None else fmt_texto(valor)),
                })
        else:
            indicadores.append({
                "Estratégia": fmt_texto(estrategia),
                "Indicador": INDISPONIVEL, "Valor": INDISPONIVEL})
    return {
        "titulo": "Mercado",
        "origem": (f"{rotulo_origem(origem)} — candles da última "
                   "decisão registrada (o snapshot não busca rede; "
                   "use “Atualizar análise” para buscar de novo)"),
        "cards": [
            _card("Ativo", fmt_texto(mercado.get("symbol"))),
            _card("Preço de referência",
                  fmt_preco(mercado.get("preco_referencia")),
                  "referência da fonte; não é preço de corretora"),
            _card("Fonte", fmt_texto(mercado.get("fonte"))),
            _card("Timeframe", fmt_texto(mercado.get("timeframe"))),
            _card("Tendência/regime", fmt_texto(mercado.get("tendencia"))),
            _card("Volatilidade", fmt_texto(mercado.get("volatilidade"))),
            _card("Qualidade dos dados", fmt_texto(mercado.get("qualidade"))),
            _card("Idade do último candle",
                  fmt_segundos(mercado.get("idade_segundos")),
                  "desde o fechamento do último candle da janela"),
            _card("Candles no gráfico", fmt_inteiro(len(candles))),
        ],
        "grafico": grafico,
        "indicadores": indicadores,
    }


def figura_candles(grafico):
    """Figura Plotly de candles a partir das séries do mercado_view.

    Devolve None sem candles (a página mostra “indisponível” em vez
    de um gráfico vazio/inventado).
    """
    if not grafico or not grafico.get("n"):
        return None
    import plotly.graph_objects as go

    fig = go.Figure(data=[go.Candlestick(
        x=grafico["x"], open=grafico["open"], high=grafico["high"],
        low=grafico["low"], close=grafico["close"],
        increasing_line_color="#2dd4bf",
        decreasing_line_color="#f59e0b",
        name=f"{grafico.get('symbol') or ''} "
             f"{grafico.get('timeframe') or ''}".strip())])
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis_rangeslider_visible=False,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        title=(f"Candles {grafico.get('timeframe') or ''} — origem: "
               f"{grafico.get('origem')}"))
    return fig


def decisao_view(decisao) -> dict:
    """Decisão atual (ou resultado de “Atualizar análise”)."""
    if not decisao:
        return {
            "titulo": "Inteligência e decisões",
            "origem": INDISPONIVEL,
            "disponivel": False,
            "destaque": INDISPONIVEL,
            "texto": ("Nenhuma decisão registrada ainda. Use "
                      "“Atualizar análise (mercado atual)” para "
                      "registrar a primeira (simulação)."),
            "cards": [], "sinais": [], "bloqueios": [],
            "justificativa": [], "alertas": [], "alerta_relogio": False,
        }
    prob = decisao.get("probabilidade") or {}
    ev = decisao.get("ev") or {}
    calibrada = prob.get("calibrated")
    if calibrada is True:
        calibrada_txt = "sim (estimador calibrado)"
    elif calibrada is False:
        calibrada_txt = ("não — sem calibração, probabilidade nominal "
                         "não é vantagem; o motor aguarda")
    else:
        calibrada_txt = INDISPONIVEL
    ci = (f"[{fmt_pct(prob.get('ci_low'))}, "
          f"{fmt_pct(prob.get('ci_high'))}]"
          if prob.get("ci_low") is not None
          or prob.get("ci_high") is not None else INDISPONIVEL)
    sinais = [{
        "Estratégia": fmt_texto(s.get("estrategia")),
        "Versão": fmt_texto(s.get("versao")),
        "Sinal": fmt_texto(s.get("rotulo")),
        "Força": fmt_num(s.get("forca"), 3),
        "Motivos": "; ".join(str(r) for r in s.get("reasons") or [])
                   or INDISPONIVEL,
    } for s in decisao.get("sinais") or [] if isinstance(s, dict)]
    return {
        "titulo": "Inteligência e decisões",
        "origem": rotulo_origem(decisao.get("origem")),
        "disponivel": True,
        "destaque": fmt_texto(decisao.get("decisao")),
        "texto": None,
        "cards": [
            _card("Decisão", fmt_texto(decisao.get("decisao")),
                  "CALL/PUT/AGUARDAR em simulação — nenhuma ordem "
                  "é executada"),
            _card("Ativo", fmt_texto(decisao.get("symbol"))),
            _card("Instante da decisão",
                  fmt_ts(decisao.get("decision_ts")),
                  "fechamento do último candle da janela"),
            _card("Expiração (hipótese)",
                  f"{fmt_inteiro(decisao.get('expiry_minutes'))} min"
                  if decisao.get("expiry_minutes") is not None
                  else INDISPONIVEL),
            _card("Probabilidade CALL", fmt_pct(prob.get("p_call"))),
            _card("Probabilidade PUT", fmt_pct(prob.get("p_put"))),
            _card("Intervalo de incerteza (IC)", ci,
                  fmt_texto(prob.get("method"))),
            _card("n_eff da estimativa", fmt_num(prob.get("n_eff"), 1)),
            _card("Probabilidade calibrada?", calibrada_txt),
            _card("EV por unidade", fmt_pct(ev.get("ev_per_unit")),
                  "expectativa no cenário de payout abaixo; não é "
                  "promessa de lucro"),
            _card("Payout de cenário", fmt_pct(decisao.get("payout")),
                  "hipotético — não é cotação de corretora"),
            _card("Prob. de equilíbrio",
                  fmt_pct(ev.get("breakeven_p")),
                  "acerto mínimo p/ EV zero neste payout"),
            _card("Qualidade dos dados",
                  fmt_texto(decisao.get("data_quality"))),
            _card("Monitor", fmt_texto(decisao.get("monitor_estado")),
                  "inseguro força AGUARDAR (sem contorno)"),
            _card("ID da decisão", fmt_texto(decisao.get("decision_id"))),
        ],
        "sinais": sinais,
        "bloqueios": [str(b) for b in decisao.get("blocks") or []],
        "justificativa": [str(r) for r in decisao.get("reasons") or []],
        "alertas": alertas_textos(decisao.get("alertas")),
        "alerta_relogio": tem_alerta_relogio(decisao.get("alertas")),
    }


def _linha_metricas(nome, metricas):
    metricas = metricas or {}
    return {
        "Grupo": fmt_texto(nome),
        "n": fmt_inteiro(metricas.get("n")),
        "Wins": fmt_inteiro(metricas.get("wins")),
        "Losses": fmt_inteiro(metricas.get("losses")),
        "Ties": fmt_inteiro(metricas.get("ties")),
        "Acerto decisivo": fmt_pct(metricas.get("win_rate_decisiva")),
        "EV/operação": fmt_pct(metricas.get("ev_por_operacao")),
        "Drawdown máx. (unid.)": fmt_num(metricas.get("drawdown_maximo")),
        "Hipotético?": ("sim (sinal da estratégia, decisão agregada "
                        "pode ter aguardado)"
                        if metricas.get("hipotetico") else "não"),
    }


def desempenho_view(snapshot) -> dict:
    des = (snapshot or {}).get("desempenho") or {}
    simulacoes = [s for s in des.get("simulacoes") or []
                  if isinstance(s, dict)]
    origem_sim = (rotulo_origem(simulacoes[-1].get("origem"))
                  if simulacoes else None)
    historico = [{
        "Instante": fmt_ts(d.get("decision_ts")),
        "Decisão": fmt_texto(d.get("decisao")),
        "Ativo": fmt_texto(d.get("symbol")),
        "Origem": rotulo_origem(d.get("origem")),
        "p(CALL)": fmt_pct(d.get("p_call")),
        "p(PUT)": fmt_pct(d.get("p_put")),
        "Calibrada?": ("sim" if d.get("calibrated") is True else
                       "não" if d.get("calibrated") is False
                       else INDISPONIVEL),
        "EV/unidade": fmt_pct(d.get("ev_per_unit")),
        "Qualidade": fmt_texto(d.get("data_quality")),
        "Bloqueios": fmt_inteiro(len(d.get("blocks") or [])),
    } for d in des.get("historico_decisoes") or []
        if isinstance(d, dict)]
    tabela_sim = [{
        "Run": fmt_texto(s.get("run_id")),
        "Origem": rotulo_origem(s.get("origem")),
        "Ativo": fmt_texto(s.get("symbol")),
        "Decisões": fmt_inteiro(s.get("n_decisoes")),
        "Sinais operativos": fmt_inteiro(s.get("n_sinais")),
        "n_eff": fmt_num(s.get("n_eff"), 1),
        "Acerto decisivo": fmt_pct(s.get("win_rate_decisiva")),
        "EV/operação": fmt_pct(s.get("ev_por_operacao")),
        "Drawdown máx. (unid.)": fmt_num(s.get("drawdown_maximo")),
        "Executada em": fmt_ts(s.get("executado_em")),
    } for s in simulacoes]
    por_estrategia = [_linha_metricas(nome, m) for nome, m in
                      (des.get("por_estrategia") or {}).items()]
    por_ativo_regime = []
    for ativo, regimes in (des.get("por_ativo_regime") or {}).items():
        for regime, metricas in (regimes or {}).items():
            linha = _linha_metricas(f"{ativo} · {regime}", metricas)
            linha["Decisões no regime"] = fmt_inteiro(
                (metricas or {}).get("n_decisoes"))
            por_ativo_regime.append(linha)
    return {
        "titulo": "Desempenho",
        "origem": (f"simulação ({origem_sim}) — última simulação "
                   "registrada; não é desempenho real"
                   if origem_sim else
                   "simulação — nenhuma simulação/desfecho registrado"),
        "cards": [
            _card("Acerto decisivo", fmt_pct(des.get("acerto"))),
            _card("EV por operação", fmt_pct(des.get("ev"))),
            _card("Drawdown máximo (unidades)",
                  fmt_num(des.get("drawdown"))),
            _card("n (sinais/desfechos)", fmt_inteiro(des.get("n"))),
            _card("n_eff", fmt_num(des.get("n_eff"), 1),
                  "janelas não sobrepostas"),
            _card("Decisões no histórico", fmt_inteiro(len(historico))),
            _card("Simulações registradas",
                  fmt_inteiro(len(simulacoes))),
        ],
        "historico_decisoes": historico,
        "simulacoes": tabela_sim,
        "por_estrategia": por_estrategia,
        "por_ativo_regime": por_ativo_regime,
    }


def operacao_view(snapshot) -> dict:
    op = (snapshot or {}).get("operacao") or {}
    memoria = op.get("memoria") or {}
    return {
        "titulo": "Operação e monitoramento",
        "origem": "registry local do sistema (somente leitura)",
        "cards": [
            _card("Última execução", fmt_ts(op.get("ultima_execucao"))),
            _card("Memória do processo",
                  fmt_bytes(memoria.get("processo_bytes"))),
            _card("Falhas de conexão registradas",
                  fmt_inteiro(op.get("falhas_conexao"))),
            _card("Reinicializações registradas",
                  fmt_inteiro(op.get("reinicializacoes"))),
            _card("Erros críticos recentes",
                  fmt_inteiro(len(op.get("erros") or []))),
        ],
        "servicos": [{
            "Serviço": fmt_texto(s.get("nome")),
            "Status": fmt_texto(s.get("status")),
            "Última execução": fmt_ts(s.get("ultima_execucao")),
        } for s in op.get("servicos") or [] if isinstance(s, dict)],
        "logs": [{
            "Seq": fmt_inteiro(log.get("seq")),
            "Tipo": fmt_texto(log.get("type")),
            "Registro": fmt_texto(log.get("record_id")),
            "Registrado em": fmt_ts(log.get("registrado_em")),
            "Resumo": fmt_texto(log.get("resumo")),
        } for log in op.get("logs_recentes") or []
            if isinstance(log, dict)],
        "erros": alertas_textos(op.get("erros")),
    }


def fase5_view(snapshot) -> dict:
    fase5 = (snapshot or {}).get("fase5") or {}
    etapa_a = fase5.get("etapa_a_resumo") or {}
    return {
        "titulo": "Fase 5 encerrada (histórico)",
        "origem": ("histórico encerrado — prospectiva encerrada, "
                   "somente leitura; separado de simulação e de "
                   "mercado atual"),
        "cards": [
            _card("Veredito", fmt_texto(fase5.get("veredito")),
                  "rentabilidade não comprovada"),
            _card("Registros no registry da Fase 5",
                  fmt_inteiro(fase5.get("registry_registros")),
                  "preservado, somente leitura"),
            _card("Etapa A — portão (triagem histórica)",
                  fmt_texto(etapa_a.get("portao"))),
            _card("Etapa A — sinais", fmt_inteiro(etapa_a.get("n_sinais"))),
            _card("Etapa A — acerto decisivo",
                  fmt_pct(etapa_a.get("win_rate_decisiva"))),
            _card("Etapa A — EV/operação (payout 0,80)",
                  fmt_pct(etapa_a.get("ev_por_operacao"))),
            _card("Etapa A — n_eff", fmt_num(etapa_a.get("n_eff"), 0)),
            _card("Fonte do resumo", fmt_texto(etapa_a.get("fonte"))),
        ],
    }


def build_view(snapshot) -> dict:
    """Snapshot completo -> estrutura de exibição da página."""
    snapshot = snapshot or {}
    return {
        "aviso_rentabilidade": fmt_texto(
            snapshot.get("aviso_rentabilidade")),
        "modo": fmt_texto(snapshot.get("modo")),
        "gerado_em": fmt_ts(snapshot.get("gerado_em")),
        "visao_geral": visao_geral_view(snapshot),
        "mercado": mercado_view(snapshot),
        "decisao": decisao_view(snapshot.get("decisao_atual")),
        "desempenho": desempenho_view(snapshot),
        "operacao": operacao_view(snapshot),
        "fase5": fase5_view(snapshot),
    }


# ------------------------------------------------------------------ ações
def simulacao_view(relatorio) -> dict:
    """Relatório de ``sistema.simulacao.run_simulation`` -> exibição."""
    rel = relatorio or {}
    distribuicao = rel.get("distribuicao") or {}
    return {
        "titulo": "Resultado da simulação",
        "origem": rotulo_origem(rel.get("origem")),
        "aviso": fmt_texto(rel.get("aviso")),
        "cards": [
            _card("Run", fmt_texto(rel.get("run_id"))),
            _card("Origem dos dados", rotulo_origem(rel.get("origem"))),
            _card("Ativo", fmt_texto(rel.get("symbol"))),
            _card("Candles", fmt_inteiro(rel.get("n_candles"))),
            _card("Decisões na grade", fmt_inteiro(rel.get("n_decisoes"))),
            _card("CALL / PUT / AGUARDAR",
                  f"{fmt_inteiro(distribuicao.get('CALL'))} / "
                  f"{fmt_inteiro(distribuicao.get('PUT'))} / "
                  f"{fmt_inteiro(distribuicao.get('AGUARDAR'))}"),
            _card("Sinais operativos", fmt_inteiro(rel.get("n_sinais"))),
            _card("n_eff", fmt_num(rel.get("n_eff"), 1)),
            _card("Acerto decisivo",
                  fmt_pct(rel.get("win_rate_decisiva"))),
            _card("Prob. de equilíbrio", fmt_pct(rel.get("breakeven"))),
            _card("EV por operação", fmt_pct(rel.get("ev_por_operacao"))),
            _card("PnL (unidades simuladas)",
                  fmt_num(rel.get("pnl_unidades"))),
            _card("Drawdown máximo (unidades)",
                  fmt_num(rel.get("drawdown_maximo"))),
            _card("Wins / Losses / Ties",
                  f"{fmt_inteiro(rel.get('wins'))} / "
                  f"{fmt_inteiro(rel.get('losses'))} / "
                  f"{fmt_inteiro(rel.get('ties'))}"),
        ],
        "por_estrategia": [_linha_metricas(nome, m) for nome, m in
                           (rel.get("por_estrategia") or {}).items()],
        "por_regime": [_linha_metricas(nome, m) for nome, m in
                       (rel.get("por_regime") or {}).items()],
    }


def integridade_view(resultados) -> dict:
    """``{nome: verify_dict}`` -> exibição da verificação."""
    linhas = []
    tudo_ok = True
    for nome, verify in (resultados or {}).items():
        verify = verify or {}
        ok = verify.get("ok") is True
        tudo_ok = tudo_ok and ok
        linhas.append({
            "Registry": fmt_texto(nome),
            "Existe?": "sim" if verify.get("existe") else
                       "não (nenhum registro ainda)",
            "Íntegro?": "sim" if ok else "NÃO — ver erros",
            "Registros": fmt_inteiro(verify.get("n_records")),
            "Último seq": fmt_inteiro(verify.get("last_seq")),
            "Cauda parcial (bytes)":
                fmt_inteiro(verify.get("cauda_parcial_bytes")),
            "Erros": "; ".join(str(e) for e in verify.get("errors")
                               or []) or "nenhum",
        })
    return {"titulo": "Verificação de integridade", "ok": tudo_ok,
            "linhas": linhas}


def tabela_markdown(linhas) -> str:
    """Linhas (lista de dicts) -> tabela markdown exibível.

    A página usa markdown em vez de ``st.dataframe``/``st.table``:
    neste ambiente o pyarrow instalado exige NumPy >= 2 e o
    requirements pina numpy==1.26.4, então dataframe/table levantam
    ImportError (defeito pré-existente que também afeta as páginas
    antigas). Markdown renderiza sem dependência nova e sem esconder
    dado: célula ausente vira "indisponível".
    """
    linhas = [linha for linha in linhas or [] if isinstance(linha, dict)]
    if not linhas:
        return ""
    colunas = []
    for linha in linhas:
        for coluna in linha:
            if coluna not in colunas:
                colunas.append(coluna)

    def celula(valor):
        texto = INDISPONIVEL if valor is None or valor == "" else str(valor)
        return texto.replace("|", "\\|").replace("\n", " ")

    cabecalho = "| " + " | ".join(celula(c) for c in colunas) + " |"
    separador = "|" + "---|" * len(colunas)
    corpo = ["| " + " | ".join(celula(linha.get(c)) for c in colunas)
             + " |" for linha in linhas]
    return "\n".join([cabecalho, separador] + corpo)
