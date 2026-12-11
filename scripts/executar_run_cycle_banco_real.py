"""Executa UM run_cycle (evolução Nível 2) no banco real — I-33, Wave 4.

Preparação da correção por execução (D-X11). Este script é o
PACOTE PRONTO para o coordenador executar após revisão — ele NÃO
executa nada sem o go-ahead explícito do coordenador, e recusa
fail-closed quando os pré-requisitos não estão cumpridos.

Pré-registro: docs/FASE3_I33_PRE_REGISTRO.md (escopo exato,
bloqueadores medidos, critério de sucesso, formato do go-ahead).

Guarda de go-ahead (D-X11): exige a flag
``--go-ahead-coordenador`` E um arquivo de go-ahead (padrão
``docs/FASE3_GO_AHEAD_I33.md``) contendo ``item: I-33`` e
``autorizado-por: coordenador``. Sem os dois, exit 2 e NENHUMA
escrita — nem no banco, nem em arquivos.

Pré-checagens (fail-closed, ANTES de qualquer escrita):
  1. integridade do banco (``verify_integrity(persist=False)``);
  2. dados forward: linhas com timestamp posterior ao fim do
     holdout (fim do desenvolvimento + 12 meses, por série) nos
     CSVs de 2 anos — sem dados forward, recusa;
  3. sobreposição: as linhas forward não podem intersectar os
     contextos já registrados da série (reexecutar sobre a mesma
     janela duplicaria trades nas células de regime do motor);
  4. E11/R-FAM: ``validate_evaluation_set`` sobre as avaliações
     mais recentes de cada par que o ciclo recomendaria — se o
     conjunto armazenado já é recusado pelo gate, o ciclo
     abortaria no meio (com escritas parciais); recusa antes;
  5. viabilidade: cada job precisa de mais linhas que o warm-up;
  6. B4 (segmento): ``run_cycle`` só aceita desenvolvimento/
     validacao — dados forward exigem decisão + mudança em
     ``learning/simulation.py`` (fora do escopo deste script).

BLOQUEADORES MEDIDOS em 11/12/2026 (ver pré-registro §4) — o
script recusa hoje, por pelo menos um deles:
  B1. Os 15 jobs originais não podem ser reconstruídos: o
      segmento de desenvolvimento (dez/2023-dez/2025) só existe
      dentro do arquivo de 4 anos (holdout, proibido); os CSVs de
      2 anos cobrem outra janela (dez/2024-dez/2026) e os últimos
      12 meses dela SÃO a janela do holdout.
  B2. A sub-janela de 12 meses (dez/2024-dez/2025) não serve:
      8/15 jobs recusados (série menor que o warm-up 250) e os 7
      restantes duplicariam trades nas células de regime (medido
      na cópia: células somam 561 trades contra 379 reais).
  B3. O gate E11/R-FAM recusa o próprio conjunto armazenado de
      BTC 1h (``family_m`` [1, 14] — V2 com m=1, demais com m=14);
      ``recommend(BTC, 1h)`` levanta ``ValueError`` no banco
      intacto (medido na cópia). O ciclo abortaria no passo 5.
  B4. ``run_cycle`` só aceita segmentos desenvolvimento/validacao
      (``learning/simulation.py``); dados forward exigiriam o
      segmento ``forward``, que ele recusa — rotular forward como
      desenvolvimento/validacao seria falsa rotulagem.

O script só executa quando: houver dados forward, o gate E11
passar para todos os pares, e B4 estiver resolvido. Até lá, ele
é o instrumento que PROVA a recusa (exit 2 + motivo exato). O
caminho de execução (``_rodar_ciclo``) está implementado e é
testado com dados sintéticos em ``tests/test_wave34_bankops.py``;
a produção o alcança quando B4 for resolvido por decisão.

Uso (coordenador, após revisão + go-ahead):
  python3 scripts/executar_run_cycle_banco_real.py \\
      --go-ahead-coordenador \\
      --go-ahead-file docs/FASE3_GO_AHEAD_I33.md
Prova em cópia (sem tocar no banco real):
  python3 scripts/executar_run_cycle_banco_real.py \\
      --go-ahead-coordenador \\
      --go-ahead-file docs/FASE3_GO_AHEAD_I33.md \\
      --copia-tmp-dir /tmp/i33-prova

NUNCA acessa o holdout (``storage/history_4y/``): só lê os CSVs
de 2 anos em ``storage/history/`` e o banco. Sem dinheiro real,
sem execução automática, sem Fase 4/B0.
"""
import argparse
import hashlib
import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from core.memory import APPEND_TABLES, Memory  # noqa: E402
from data.history import load_history  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
from learning.lab import validate_evaluation_set  # noqa: E402
from learning.simulation import run_cycle  # noqa: E402
from learning.selector import _latest_evaluations  # noqa: E402
from strategies import macd_signals, trend_rsi_signals  # noqa: E402
from strategies.trend_rsi_breakout import generate_signals as v2_signals  # noqa: E402

REAL_DB = REPO / "storage" / "memory" / "orion_memory.sqlite"
GO_AHEAD_DEFAULT = REPO / "docs" / "FASE3_GO_AHEAD_I33.md"
ITEM = "I-33"

WARM_UP = 250
HOLDOUT_MONTHS = 12
FAMILY_M_FUTURO = 15  # P-15: m=15 para decisões futuras.
# P-24: tetos de m no livro-razão com N=100.000.
M_MAX_12M = 500
M_MAX_24M = 2000

# B4 (D-X27, resolvido 11/12/2026): run_cycle aceita "forward"
# (learning/simulation.py, commit c802760, L2). Flag virado pelo
# coordenador após a mudança correspondente; a execução I-33 segue
# bloqueada por B1 (sem dados forward) — ver o pré-registro.
B4_RESOLVIDO = True

# (símbolo, fonte, timeframe, treino WF, teste WF) — mesma ordem da
# primeira carga (scripts/arquivo/primeira_carga_fase3.py).
ASSETS = [
    ("BTC", "coinbase", "1h", 4320, 2160),
    ("BTC", "coinbase", "1d", 250, 125),
    ("ETH", "coinbase", "1d", 250, 125),
    ("PETR4", "brapi", "1d", 250, 125),
    ("VALE3", "brapi", "1d", 250, 125),
    ("HGLG11", "yahoo", "1d", 250, 125),
    ("MXRF11", "yahoo", "1d", 250, 125),
]
STRATEGIES = [
    ("trend_rsi", "v1.0.0", trend_rsi_signals, 0),
    ("macd", "v1.0.0", macd_signals, 1),
]
V2 = ("trend_rsi_breakout", "v2.0.0", v2_signals, 1)


class Recusa(Exception):
    """Pré-requisito não cumprido: recusar antes de qualquer escrita."""


def sha256_hex(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verificar_go_ahead(caminho: Path, item: str = ITEM) -> tuple[bool, str]:
    """Go-ahead do coordenador: flag + arquivo com item e autor.

    O arquivo deve conter as linhas ``item: <ITEM>`` e
    ``autorizado-por: coordenador``. Sem o arquivo (ou sem as
    linhas), a execução é recusada — a flag sozinha não basta.
    """
    if not caminho.exists():
        return False, f"arquivo de go-ahead não existe: {caminho}"
    texto = caminho.read_text(encoding="utf-8")
    if f"item: {item}" not in texto:
        return False, (f"arquivo de go-ahead sem 'item: {item}': "
                       f"{caminho}")
    if "autorizado-por: coordenador" not in texto:
        return False, ("arquivo de go-ahead sem "
                       "'autorizado-por: coordenador'")
    return True, "go-ahead do coordenador conferido"


def copiar_banco(origem: Path, destino: Path) -> str:
    """Cópia via API de backup online (A3), fonte em mode=ro.

    Devolve o sha256 da cópia. A fonte nunca é aberta para escrita.
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        destino.unlink()
    src = sqlite3.connect(f"file:{origem}?mode=ro", uri=True)
    dst = sqlite3.connect(str(destino))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
    return sha256_hex(destino)


def _git_commit() -> str:
    out = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True)
    return out.stdout.strip()


def _canonico_iso(valor) -> str:
    """Instante em ISO canônico (+00:00) para comparar formatos."""
    if hasattr(valor, "isoformat"):
        ts = valor
    else:
        ts = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc).isoformat()


def _fim_desenvolvimento(mem: Memory) -> dict:
    """Fim do desenvolvimento por (símbolo, timeframe): max(as_of)."""
    fim = {}
    for row in mem.fetch_all("contexts"):
        chave = (row["symbol"], row["timeframe"])
        if row["as_of"] > fim.get(chave, ""):
            fim[chave] = row["as_of"]
    return fim


def _mais_12_meses(iso: str) -> str:
    """Soma 12 meses por calendário (dez -> dez do ano seguinte)."""
    fim = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return fim.replace(year=fim.year + 1).isoformat()


def montar_jobs_forward(mem: Memory, diretorio_dados: Path,
                        warm_up: int = WARM_UP) -> tuple[list, list]:
    """Monta os jobs forward (dados posteriores ao fim do holdout).

    Devolve (jobs, bloqueios). Cada bloqueio é uma string com o
    motivo exato — se houver qualquer bloqueio, o chamador recusa
    a execução inteira (nada parcial). Os jobs trazem título e
    enunciado pré-registrado (a hipótese é registrada na
    execução); o segmento é ``forward`` (P-08).
    """
    import pandas as pd

    fim_dev = _fim_desenvolvimento(mem)
    contextos = {}
    for row in mem.fetch_all("contexts"):
        contextos.setdefault((row["symbol"], row["timeframe"]),
                             set()).add(_canonico_iso(row["as_of"]))
    jobs: list = []
    bloqueios: list = []
    for symbol, source, timeframe, train, test in ASSETS:
        chave = (symbol, timeframe)
        if chave not in fim_dev:
            bloqueios.append(
                f"{symbol} {timeframe}: sem contextos no banco — "
                "não há fim de desenvolvimento para delimitar o "
                "forward")
            continue
        fim_holdout = _mais_12_meses(fim_dev[chave])
        try:
            df, _man = load_history(source, symbol, timeframe,
                                    period="2y")
        except FileNotFoundError:
            bloqueios.append(
                f"{symbol} {timeframe}: CSV de 2 anos ausente — "
                "sem dados forward")
            continue
        stamps = pd.to_datetime(df["timestamp"], utc=True)
        df = df[stamps > pd.Timestamp(fim_holdout)].reset_index(
            drop=True)
        if len(df) == 0:
            bloqueios.append(
                f"{symbol} {timeframe}: sem dados forward — nenhuma "
                f"linha posterior ao fim do holdout ({fim_holdout})")
            continue
        if len(df) <= warm_up:
            bloqueios.append(
                f"{symbol} {timeframe}: série forward curta demais "
                f"para o warm-up: {len(df)} linhas, warm_up {warm_up}")
            continue
        # Sobreposição: nenhuma linha forward pode ter instante já
        # registrado como contexto da série (janela duplicada).
        stamps_fwd = {_canonico_iso(t) for t in df["timestamp"]}
        sobrepostos = stamps_fwd & contextos.get(chave, set())
        if sobrepostos:
            bloqueios.append(
                f"{symbol} {timeframe}: {len(sobrepostos)} linhas "
                "forward intersectam contextos já registrados — "
                "a janela sobrepõe a evidência existente "
                "(duplicaria trades nas células de regime)")
            continue
        manifest = {
            "symbol": symbol, "timeframe": timeframe,
            "source": source, "segment": "forward",
            "rows": int(len(df)),
            "period_start": str(df["timestamp"].iloc[0]),
            "period_end": str(df["timestamp"].iloc[-1]),
        }
        combos = list(STRATEGIES)
        if symbol == "BTC" and timeframe == "1h":
            combos.append(V2)
        for nome, versao, fn, offset in combos:
            titulo = (f"I-33 forward: {nome} {versao} em {symbol} "
                      f"{timeframe} (forward)")
            statement = (
                f"Execucao do ciclo sobre dados forward de {nome} "
                f"{versao} em {symbol} {timeframe}: "
                f"{len(df)} linhas, "
                f"{manifest['period_start']} .. "
                f"{manifest['period_end']}.")
            jobs.append({
                "symbol": symbol, "timeframe": timeframe,
                "source": source, "df": df, "signal_fn": fn,
                "strategy_name": nome, "strategy_version": versao,
                "segment": "forward", "train": train, "test": test,
                "family_m": FAMILY_M_FUTURO,
                "r1_seed_offset": offset, "data_manifest": manifest,
                "title": titulo, "statement": statement,
            })
    return jobs, bloqueios


def pre_checar_e11(mem: Memory, pares: list) -> list:
    """Gate E11/R-FAM antes de qualquer escrita.

    Para cada par que o ciclo recomendaria, valida o conjunto das
    avaliações mais recentes. Devolve a lista de falhas (vazia =
    passa). Sem esta pré-checagem, ``run_cycle`` abortaria no
    passo 5 (recommend) DEPOIS de já ter escrito experimentos,
    aprendizados e propostas.
    """
    falhas = []
    for symbol, timeframe in pares:
        conjunto = list(_latest_evaluations(
            mem, symbol, timeframe).values())
        try:
            validate_evaluation_set(conjunto)
        except ValueError as exc:
            falhas.append(f"{symbol} {timeframe}: {exc}")
    return falhas


def _contagens(mem: Memory) -> dict:
    return {t: mem.count(t) for t in APPEND_TABLES}


def _rodar_ciclo(mem: Memory, jobs: list, relatorio_dir: Path,
                 lab_config=None, window_id: str | None = None) -> dict:
    """Executa o ciclo sobre jobs JÁ validados (escreve no banco).

    Registra a janela no livro-razão (U17, I-73: todo olhar
    futuro passa pelo livro-razão), registra as hipóteses dos jobs
    (pré-registro), executa ``run_cycle`` e verifica a integridade
    depois. Devolve o resumo do ciclo + deltas de contagem.
    """
    pre_counts = _contagens(mem)
    git = _git_commit()
    if window_id is not None:
        mem.append_family_ledger_event(
            window_id, "declaracao", FAMILY_M_FUTURO,
            n_r1_sims=(lab_config.r1_n_sims if lab_config is not None
                       else lab_mod.LabConfig().r1_n_sims),
            m_max_12m=M_MAX_12M, m_max_24m=M_MAX_24M,
            note=("I-33: janela forward declarada antes da "
                  "execução do ciclo (D-X11)."),
            git_commit=git)
    jobs_prontos = []
    for job in jobs:
        hip = lab_mod.register_hypothesis(
            mem, job["title"], job["statement"],
            ("expectância líquida > 0 com IC 90% do bootstrap com "
             "limite inferior > 0 em segmento forward",
             "R1 p-valor corrigido < 0,05",
             "ao menos 30 trades"),
            origin="humano")
        pronto = dict(job)
        pronto["hypothesis"] = hip
        jobs_prontos.append(pronto)
    resumo = run_cycle(mem, jobs_prontos, lab_config=lab_config,
                       report_dir=str(relatorio_dir))
    pos = mem.verify_integrity(persist=False)
    if pos.verdict != "ok":
        raise RuntimeError(
            f"pós-verificação falhou: veredicto {pos.verdict}, "
            f"mismatches={list(pos.mismatches)}")
    resumo["pre_counts"] = pre_counts
    resumo["post_counts"] = _contagens(mem)
    resumo["delta"] = {k: resumo["post_counts"][k] - pre_counts[k]
                       for k in pre_counts
                       if resumo["post_counts"][k] != pre_counts[k]}
    return resumo


def executar(db_path: Path, workdir: Path, diretorio_dados: Path,
             relatorio_dir: Path) -> dict:
    """Execução (após go-ahead). Pré-checagens antes de escrever."""
    mem = Memory(db_path, project_root=workdir,
                 manifest_path=workdir / "manifest.json",
                 mirror_path=workdir / "mirror.json")
    try:
        pre = mem.verify_integrity(persist=False)
        if pre.verdict != "ok":
            raise Recusa(
                f"integridade do banco: veredicto {pre.verdict}, "
                f"mismatches={list(pre.mismatches)}")
        jobs, bloqueios = montar_jobs_forward(mem, diretorio_dados)
        if bloqueios:
            raise Recusa(
                "jobs forward indisponíveis:\n  - "
                + "\n  - ".join(bloqueios))
        if not jobs:
            raise Recusa("nenhum job forward montado")
        pares = sorted({(j["symbol"], j["timeframe"]) for j in jobs})
        falhas = pre_checar_e11(mem, pares)
        if falhas:
            raise Recusa(
                "gate E11/R-FAM recusa o conjunto armazenado:\n  - "
                + "\n  - ".join(falhas))
        if not B4_RESOLVIDO:
            raise Recusa(
                "segmento 'forward' não aceito por run_cycle "
                "(learning/simulation.py: _ALLOWED_SEGMENTS = "
                "('desenvolvimento', 'validacao')). Dados forward "
                "exigem decisão do coordenador/Atlas (estender a "
                "allowlist ou novo caminho) + mudança em "
                "learning/simulation.py — fora do escopo deste "
                "script. Nenhuma escrita foi feita.")
        janela = ("forward-"
                  + datetime.now(timezone.utc).strftime("%Y%m%d"))
        return _rodar_ciclo(mem, jobs, relatorio_dir,
                            window_id=janela)
    finally:
        mem.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Executa UM run_cycle no banco real (I-33, D-X11).")
    parser.add_argument("--db", type=Path, default=REAL_DB,
                        help="banco SQLite (padrão: banco real)")
    parser.add_argument("--go-ahead-coordenador", action="store_true",
                        help="flag de go-ahead explícito do coordenador")
    parser.add_argument("--go-ahead-file", type=Path,
                        default=GO_AHEAD_DEFAULT,
                        help="arquivo de go-ahead do coordenador")
    parser.add_argument("--copia-tmp-dir", type=Path, default=None,
                        help="prova em cópia: copia o banco para este "
                        "diretório /tmp e executa lá (nunca no vivo)")
    parser.add_argument("--relatorio-dir", type=Path,
                        default=REPO / "storage" / "reports",
                        help="diretório do relatório de monitoramento")
    args = parser.parse_args(argv)

    if not args.go_ahead_coordenador:
        print("RECUSADO: falta a flag --go-ahead-coordenador "
              "(D-X11: sem go-ahead explícito, nenhuma escrita).",
              file=sys.stderr)
        return 2
    ok, motivo = verificar_go_ahead(args.go_ahead_file)
    if not ok:
        print(f"RECUSADO: {motivo}", file=sys.stderr)
        return 2
    print(f"go-ahead conferido: {motivo}", flush=True)

    if args.copia_tmp_dir is not None:
        tmp = args.copia_tmp_dir
        tmp.mkdir(parents=True, exist_ok=True)
        copia = tmp / "orion_memory_copia.sqlite"
        sha_copia = copiar_banco(args.db, copia)
        print(f"cópia via API de backup: {copia} "
              f"(sha256 {sha_copia[:16]}…)", flush=True)
        print(f"banco real sha256 (antes): "
              f"{sha256_hex(args.db)[:16]}…", flush=True)
        db_alvo, workdir = copia, tmp
    else:
        db_alvo, workdir = args.db, REPO
    try:
        resumo = executar(db_alvo, workdir, REPO / "storage" / "history",
                          args.relatorio_dir)
    except Recusa as exc:
        print(f"RECUSADO: {exc}", file=sys.stderr)
        return 2
    print("resumo do ciclo:", json.dumps(resumo, default=str, indent=2),
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
