"""Caminho guardado do holdout para scripts (H1/P-38, Wave 2a).

Este é o ÚNICO lugar de ``scripts/`` que chama
``load_history(period="4y")`` — e só com uma ``HoldoutSession``
emitida por ``core.governance.open_holdout`` ou
``core.governance.mint_holdout_session`` (aprovação de escopo
``abertura_holdout`` vinculada ao candidato, uso único).

Como funciona (Wave 2b, W2-F — redesenho da mintagem):
- A sessão chega por ARQUIVO (``--sessao`` / ``--sessoes``): um JSON
  com os campos da sessão, mintado numa cerimônia autorizada de
  abertura. O script NUNCA minta, fabrica ou improvisa sessão, e
  nunca lê o holdout sem ela — sem sessão, recusa-se a rodar
  (falha fechada).
- A sessão pode chegar NÃO VINCULADA (mintada por
  ``mint_holdout_session`` sem o DataFrame): nesse caso o caminho é
  ``carregar_serie_guardada_com_vinculo`` — carrega com a sessão
  (o loader valida só a identidade) e VINCULA com
  ``strategies.holdout.bind_session``, que valida a série carregada
  contra a sessão (símbolo/timeframe/fonte + cobertura) e recusa
  divergência. O caminho 2-tuplas (``carregar_serie_guardada``) só
  aceita sessão já vinculada.
- A sessão é validada antes de qualquer leitura: tipo
  (``HoldoutSession``), cobertura da série pedida
  (``session_covers``), índices coerentes (``0 <= dev_start <
  dev_end <= n_rows``) e ``n_rows`` igual ao nº de linhas da série
  carregada. Qualquer divergência levanta ``ValueError`` antes de
  qualquer cálculo.
- Os índices de desenvolvimento vêm DA SESSÃO (nunca de
  ``split_development`` chamado pelo script sobre o DataFrame
  inteiro — ver ``strategies/holdout.py``).

Cerimônia de abertura (a porta de entrada executável): este módulo
roda como CLI só para MINTAR — ``python scripts/sessao_holdout.py
mint --db <banco> --approval-id <id> --candidate <candidato>
--source <fonte> --requested-by <quem> --out <sessao.json>``.
A mintagem só funciona com uma aprovação JÁ REGISTRADA por decisão
humana (Kauã/Atlas) — a CLI não autoriza nada por si só; sem
aprovação vinculada, ela recusa e não escreve nada.

Sem sessão válida não há execução: hoje não existe nenhuma abertura
autorizada de produção para reexecutar EXP-1/EXP-2, e a repetição
das cargas passadas é proibida (P-38, opção A). Os scripts
migrados, portanto, recusam-se a rodar até que Kauã/Atlas autorizem
uma abertura — esse é o estado correto (falha fechada), não um
defeito a contornar.
"""
import argparse
import dataclasses
import json
import sys
from datetime import datetime
from pathlib import Path

from core.governance import (
    HoldoutSession,
    mint_holdout_session,
    session_covers,
    session_is_bound,
)
from data.history import load_history

_CAMPOS = (
    "session_id", "approval_id", "candidate", "strategy_name",
    "symbol", "timeframe", "dev_start_idx", "dev_end_idx",
    "n_rows", "opened_at", "requested_by",
)


def serializar_sessao(session: HoldoutSession) -> dict:
    """HoldoutSession -> dict JSON puro (para o arquivo --sessao)."""
    d = dataclasses.asdict(session)
    d["opened_at"] = session.opened_at.isoformat()
    return d


def desserializar_sessao(d: dict) -> HoldoutSession:
    """Dict JSON -> HoldoutSession, com validação estrita.

    Falha fechada: campo faltando, tipo errado ou data inválida
    levanta ValueError — nunca se constrói uma sessão parcial.

    Wave 2b (W2-F): os índices aceitam ``None`` — sessão não
    vinculada tem os três ``None``; sessão vinculada tem os três
    inteiros; estado misto é recusado. Os campos novos (``source``,
    ``warm_up``, ``dev_months``, ``holdout_months``) são opcionais:
    JSON antigo (só os 11 campos) desserializa com fonte ausente e
    parâmetros com os defaults históricos (250/24/12).
    """
    if not isinstance(d, dict):
        raise ValueError(
            "sessão inválida: esperado objeto JSON, recebido "
            f"{type(d).__name__}")
    faltando = [c for c in _CAMPOS if c not in d]
    if faltando:
        raise ValueError(
            f"sessão inválida: campos faltando: {faltando}")
    indices = {}
    for campo in ("dev_start_idx", "dev_end_idx", "n_rows"):
        valor = d[campo]
        if valor is None:
            indices[campo] = None
        elif isinstance(valor, bool):
            raise ValueError(
                f"sessão inválida: {campo} deve ser inteiro ou null")
        else:
            try:
                indices[campo] = int(valor)
            except (TypeError, ValueError):
                raise ValueError(
                    f"sessão inválida: {campo} deve ser inteiro ou null")
    if not (all(v is None for v in indices.values())
            or all(isinstance(v, int) for v in indices.values())):
        raise ValueError(
            "sessão inválida: índices parcialmente vinculados "
            "(dev_start_idx/dev_end_idx/n_rows devem ser todos null "
            "ou todos inteiros)")
    fonte = d.get("source")
    if fonte is not None:
        if not isinstance(fonte, str) or not fonte.strip():
            raise ValueError(
                "sessão inválida: source deve ser texto não vazio ou null")
        fonte = fonte.strip().lower()
    params = {}
    for campo, default in (("warm_up", 250), ("dev_months", 24),
                           ("holdout_months", 12)):
        valor = d.get(campo, default)
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError(
                f"sessão inválida: {campo} deve ser inteiro")
        params[campo] = valor
    if params["warm_up"] < 0 or params["dev_months"] < 1 \
            or params["holdout_months"] < 1:
        raise ValueError(
            "sessão inválida: warm_up/dev_months/holdout_months fora "
            "do intervalo (warm_up >= 0, meses >= 1)")
    aberto = d["opened_at"]
    if isinstance(aberto, str):
        try:
            aberto = datetime.fromisoformat(
                aberto.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(
                f"sessão inválida: opened_at inválido: {aberto!r}")
    if not isinstance(aberto, datetime):
        raise ValueError("sessão inválida: opened_at deve ser data/hora")
    for campo in ("session_id", "approval_id", "candidate",
                  "strategy_name", "symbol", "timeframe",
                  "requested_by"):
        if not isinstance(d[campo], str) or not d[campo]:
            raise ValueError(
                f"sessão inválida: {campo} deve ser texto não vazio")
    return HoldoutSession(
        session_id=d["session_id"], approval_id=d["approval_id"],
        candidate=d["candidate"], strategy_name=d["strategy_name"],
        symbol=d["symbol"], timeframe=d["timeframe"],
        source=fonte, warm_up=params["warm_up"],
        dev_months=params["dev_months"],
        holdout_months=params["holdout_months"],
        dev_start_idx=indices["dev_start_idx"],
        dev_end_idx=indices["dev_end_idx"],
        n_rows=indices["n_rows"], opened_at=aberto,
        requested_by=d["requested_by"])


def carregar_sessao(path) -> HoldoutSession:
    """Lê uma sessão de um arquivo JSON (--sessao)."""
    path = Path(path)
    try:
        dados = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"arquivo de sessão não encontrado: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"arquivo de sessão inválido ({path}): {exc}")
    return desserializar_sessao(dados)


def carregar_sessoes(path) -> dict:
    """Lê várias sessões de um arquivo JSON (--sessoes).

    Formato: ``{"BTC/1h": {sessão...}, "ETH/1d": {...}}``.
    Devolve ``{(símbolo, timeframe): HoldoutSession}``. A chave
    precisa casar com o símbolo/timeframe da própria sessão.
    """
    path = Path(path)
    try:
        dados = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"arquivo de sessões não encontrado: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"arquivo de sessões inválido ({path}): {exc}")
    if not isinstance(dados, dict):
        raise ValueError(
            "arquivo de sessões inválido: esperado objeto "
            "{'SIMBOLO/TIMEFRAME': sessão}")
    sessoes = {}
    for chave, valor in dados.items():
        partes = str(chave).split("/")
        if len(partes) != 2 or not all(p.strip() for p in partes):
            raise ValueError(
                f"chave de sessão inválida: {chave!r} — esperado "
                "'SIMBOLO/TIMEFRAME'")
        sessao = desserializar_sessao(valor)
        simbolo, timeframe = (p.strip() for p in partes)
        if (sessao.symbol.upper() != simbolo.upper()
                or sessao.timeframe != timeframe):
            raise ValueError(
                f"sessão da chave {chave!r} cobre "
                f"{sessao.symbol}/{sessao.timeframe} — não casa com a chave")
        sessoes[(simbolo.upper(), timeframe)] = sessao
    return sessoes


def validar_sessao_para_serie(session, symbol, timeframe):
    """Valida a sessão para a série pedida (falha fechada).

    Exige ``HoldoutSession`` (não outro objeto) e cobertura da série
    (``session_covers``). Sessão VINCULADA: exige ainda índices
    coerentes. Sessão NÃO VINCULADA: exige fonte declarada (a
    mintagem sempre declara; sem fonte não há o que conferir contra
    o manifesto no vínculo) e índices todos ``None``. Devolve a sessão.
    """
    if not isinstance(session, HoldoutSession):
        raise ValueError(
            "sessão do holdout inválida: esperado HoldoutSession de "
            "core.governance.open_holdout (H1/P-38)")
    if not session_covers(session, symbol, timeframe):
        raise ValueError(
            "sessão do holdout não cobre a série pedida: "
            f"{symbol}/{timeframe} — a sessão vale só para o "
            "candidato declarado em open_holdout (H1/P-38)")
    if not session_is_bound(session):
        idx = (session.dev_start_idx, session.dev_end_idx,
               session.n_rows)
        if not all(v is None for v in idx):
            raise ValueError(
                "sessão do holdout inválida: índices parcialmente "
                "vinculados — sessão não vinculada tem os três null")
        if not session.source:
            raise ValueError(
                "sessão do holdout inválida: sessão não vinculada "
                "sem fonte declarada — a fonte é exigida na mintagem "
                "(W2-F)")
        return session
    start, end, n_rows = (session.dev_start_idx, session.dev_end_idx,
                          session.n_rows)
    if not (isinstance(start, int) and isinstance(end, int)
            and isinstance(n_rows, int)):
        raise ValueError(
            "sessão do holdout inválida: índices devem ser inteiros")
    if not (0 <= start < end <= n_rows) or n_rows < 1:
        raise ValueError(
            "sessão do holdout inválida: índices incoerentes "
            f"(dev {start}:{end}, n_rows {n_rows})")
    return session


def carregar_serie_guardada(source, symbol, timeframe, session):
    """Carrega a série de 4 anos pelo caminho guardado.

    Valida a sessão, lê com ``load_history(period="4y",
    session=...)`` e confere que o nº de linhas carregado é o
    ``n_rows`` da sessão. Devolve (df, manifesto).

    Só aceita sessão VINCULADA: sem índices não há o que conferir
    nem delimitar. Para sessão não vinculada, use
    ``carregar_serie_guardada_com_vinculo`` (carrega + vincula).
    """
    if not session_is_bound(session):
        raise ValueError(
            "sessão do holdout não vinculada: use "
            "carregar_serie_guardada_com_vinculo para carregar e "
            "vincular a série (W2-F) — este caminho só aceita sessão "
            "já vinculada")
    validar_sessao_para_serie(session, symbol, timeframe)
    df, manifesto = load_history(source, symbol, timeframe,
                                 period="4y", session=session)
    if len(df) != session.n_rows:
        raise ValueError(
            "série carregada diverge da sessão: "
            f"{len(df)} linhas lidas, sessão declara "
            f"n_rows={session.n_rows} — recusa (falha fechada)")
    return df, manifesto


def carregar_serie_guardada_com_vinculo(source, symbol, timeframe,
                                        session):
    """Carrega a série de 4 anos com sessão NÃO VINCULADA e vincula.

    Fluxo Wave 2b (W2-F): valida a sessão não vinculada, lê com
    ``load_history(period="4y", session=...)`` (o loader valida só
    a identidade) e vincula com ``strategies.holdout.bind_session``
    (valida símbolo/timeframe/fonte do manifesto + cobertura e
    recusa divergência). Devolve (df, manifesto, sessão vinculada).

    Sessão já vinculada é recusada aqui (use
    ``carregar_serie_guardada``); sem sessão, a leitura continua
    recusada pelo loader.
    """
    from strategies.holdout import bind_session
    if session_is_bound(session):
        raise ValueError(
            "sessão do holdout já vinculada: use "
            "carregar_serie_guardada — este caminho é só para sessão "
            "não vinculada (W2-F)")
    validar_sessao_para_serie(session, symbol, timeframe)
    df, manifesto = load_history(source, symbol, timeframe,
                                 period="4y", session=session)
    bound = bind_session(df, session, manifest=manifesto)
    return df, manifesto, bound


def main(argv=None) -> int:
    """CLI da cerimônia de abertura — SÓ minta (nunca lê o holdout).

    Uso:
        python scripts/sessao_holdout.py mint --db <banco>
            --approval-id <id> --candidate <estrategia:simbolo:tf>
            --source <fonte> --requested-by <quem>
            --out <sessao.json>
            [--warm-up 250] [--dev-months 24] [--holdout-months 12]

    A mintagem exige uma aprovação JÁ REGISTRADA por decisão humana
    (Kauã/Atlas) com escopo ``abertura_holdout`` vinculada à ação
    exata; sem ela, recusa (código 1) e não escreve nada. A sessão
    mintada é NÃO VINCULADA e vai para o arquivo ``--out`` (JSON),
    de onde os scripts a leem com ``--sessao``. Devolve 0 em sucesso.
    """
    parser = argparse.ArgumentParser(
        description="Cerimônia de abertura do holdout — mintar sessão "
                    "(exige aprovação humana pré-registrada).")
    sub = parser.add_subparsers(dest="comando", required=True)
    mint = sub.add_parser(
        "mint", help="minta a sessão não vinculada e grava o JSON")
    mint.add_argument("--db", required=True,
                      help="banco SQLite da memória")
    mint.add_argument("--approval-id", required=True)
    mint.add_argument("--candidate", required=True,
                      help="estrategia:simbolo:timeframe")
    mint.add_argument("--source", required=True,
                      help="fonte declarada da série (ex.: coinbase)")
    mint.add_argument("--requested-by", required=True)
    mint.add_argument("--out", required=True,
                      help="arquivo JSON da sessão mintada")
    mint.add_argument("--warm-up", type=int, default=250)
    mint.add_argument("--dev-months", type=int, default=24)
    mint.add_argument("--holdout-months", type=int, default=12)
    args = parser.parse_args(argv)
    if args.comando == "mint":
        from core.memory import Memory
        try:
            mem = Memory(args.db)
            try:
                session = mint_holdout_session(
                    mem, args.approval_id, args.candidate,
                    args.source, args.requested_by,
                    warm_up=args.warm_up,
                    dev_months=args.dev_months,
                    holdout_months=args.holdout_months)
            finally:
                mem.close()
        except (ValueError, PermissionError) as exc:
            print(f"mintagem recusada: {exc}", file=sys.stderr)
            return 1
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(serializar_sessao(session), indent=2),
            encoding="utf-8")
        print(f"sessão mintada: {session.session_id} "
              f"({session.candidate}, fonte {session.source}) -> {out}")
        print("sessão NÃO VINCULADA: carregue a série com "
              "carregar_serie_guardada_com_vinculo para vincular.")
        return 0
    parser.error(f"comando desconhecido: {args.comando}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
