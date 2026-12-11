"""Roda o monitor sobre os dados reais — I-37, Wave 4.

Primeira execução do monitor (``check_degradation``,
``learning/monitor.py:206``) sobre dados reais, com o primeiro
relatório de monitoramento em ``storage/reports/``.

Leitura do código (ver docs/FASE3_I37_MONITOR_EXECUCAO.md §1):
  - ``check_degradation`` SÓ LÊ: ``fetch_all("performance")`` +
    ``detect_degradation`` puro. Nenhuma escrita.
  - ``write_monitoring_report`` SÓ LÊ o banco:
    ``fetch_all("performance")``, ``count()`` e
    ``verify_integrity(persist=False)``; escreve SÓ o arquivo do
    relatório em ``storage/reports/``.
  - Este script NUNCA chama ``snapshot_performance`` (que grava
    snapshots no banco) — novos snapshots só na execução I-33.

Por que a execução usa uma cópia: ``Memory`` não tem abertura em
``mode=ro`` — o construtor abre leitura-escrita e o fechamento da
última conexão pode consolidar o WAL no arquivo principal. Para
garantir ZERO escrita no banco vivo, o script trabalha SEMPRE
sobre uma cópia fresca via API de backup online (A3, fonte em
``mode=ro``) em /tmp, verifica o sha256 do banco vivo antes e
depois (deve ser idêntico) e afirma que as contagens da cópia não
mudaram com a execução. O relatório reflete os dados reais no
instante da cópia (sha256 + instante registrados na saída).

O que o relatório mostra hoje (medido): 15 combinações com 1
snapshot cada — ``check_degradation`` exige >= 2 snapshots, então
todas devolvem ``severity "nenhuma"`` com o motivo "amostra
insuficiente para comparar". É o resultado honesto: o monitor
nunca rodou antes, não há baseline para comparar. A segunda
execução (após a I-33 gravar novos snapshots) poderá detectar
degradação de verdade.

Uso:
  python3 scripts/rodar_monitor_banco_real.py
  python3 scripts/rodar_monitor_banco_real.py --db <outro-banco>
  python3 scripts/rodar_monitor_banco_real.py \\
      --relatorio-dir /tmp/relatorios-teste

Sem go-ahead (D-X11 não exige para saídas só-arquivo) e sem
escrita no banco: as únicas escritas são a cópia /tmp e o
relatório em ``storage/reports/``. NUNCA acessa o holdout.
"""
import argparse
import hashlib
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from core.memory import APPEND_TABLES, Memory  # noqa: E402
from learning import monitor as monitor_mod  # noqa: E402

REAL_DB = REPO / "storage" / "memory" / "orion_memory.sqlite"
RELATORIO_DIR = REPO / "storage" / "reports"


def sha256_hex(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def copiar_banco(origem: Path, destino: Path) -> str:
    """Cópia via API de backup online (A3), fonte em mode=ro."""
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


def executar(db_path: Path, relatorio_dir: Path,
             copia_dir: Path | None = None) -> dict:
    """Executa o monitor sobre uma cópia do banco. Devolve o resumo.

    ``copia_dir``: diretório da cópia (padrão: temp novo, apagado
    no fim). O banco indicado nunca é aberto — só lido via backup.
    """
    sha_antes = sha256_hex(db_path)
    tmp = copia_dir or Path(tempfile.mkdtemp(prefix="i37-monitor-"))
    tmp.mkdir(parents=True, exist_ok=True)
    apagar_tmp = copia_dir is None
    try:
        copia = tmp / "orion_memory_copia.sqlite"
        sha_copia = copiar_banco(db_path, copia)
        mem = Memory(copia, project_root=tmp,
                     manifest_path=tmp / "manifest.json",
                     mirror_path=tmp / "mirror.json")
        try:
            pre = mem.verify_integrity(persist=False)
            if pre.verdict != "ok":
                raise RuntimeError(
                    f"integridade da cópia: veredicto {pre.verdict}, "
                    f"mismatches={list(pre.mismatches)}")
            contagens_antes = {t: mem.count(t)
                               for t in APPEND_TABLES}
            snapshots = mem.fetch_all("performance")
            combos = sorted({(r["strategy_name"],
                              r["strategy_version"], r["symbol"],
                              r["timeframe"]) for r in snapshots})
            degradacao = {}
            for nome, versao, symbol, timeframe in combos:
                degradacao[f"{nome} {versao} {symbol} {timeframe}"] = (
                    monitor_mod.check_degradation(
                        mem, nome, versao, symbol, timeframe))
            caminho = monitor_mod.write_monitoring_report(
                mem, str(relatorio_dir))
            contagens_depois = {t: mem.count(t)
                                for t in APPEND_TABLES}
            if contagens_depois != contagens_antes:
                raise RuntimeError(
                    "o monitor escreveu no banco (cópia): contagens "
                    f"mudaram: {contagens_antes} -> {contagens_depois}")
            pos = mem.verify_integrity(persist=False)
            if pos.verdict != "ok":
                raise RuntimeError(
                    f"pós-verificação falhou: veredicto {pos.verdict}")
        finally:
            mem.close()
        sha_depois = sha256_hex(db_path)
        if sha_depois != sha_antes:
            raise RuntimeError(
                "o banco vivo MUDOU durante a execução "
                f"({sha_antes[:16]}… -> {sha_depois[:16]}…) — "
                "abortar e investigar")
        return {
            "banco_sha256": sha_antes,
            "copia_sha256": sha_copia,
            "combinacoes": len(combos),
            "snapshots": len(snapshots),
            "degradacao": degradacao,
            "relatorio": caminho,
            "relatorio_txt": str(Path(caminho).with_suffix(".txt")),
            "integridade": {"verdict": pos.verdict,
                            "rows_checked": pos.rows_checked},
            "contagens": contagens_depois,
        }
    finally:
        if apagar_tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Roda o monitor sobre os dados reais (I-37).")
    parser.add_argument("--db", type=Path, default=REAL_DB,
                        help="banco SQLite (padrão: banco real)")
    parser.add_argument("--relatorio-dir", type=Path,
                        default=RELATORIO_DIR,
                        help="diretório do relatório (padrão: "
                        "storage/reports)")
    parser.add_argument("--copia-dir", type=Path, default=None,
                        help="diretório da cópia /tmp (padrão: temp "
                        "novo, apagado no fim)")
    args = parser.parse_args(argv)
    try:
        resumo = executar(args.db, args.relatorio_dir, args.copia_dir)
    except RuntimeError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    print("monitor executado sobre os dados reais "
          f"(cópia sha256 {resumo['copia_sha256'][:16]}…)", flush=True)
    print(f"relatório: {resumo['relatorio']}", flush=True)
    print(f"combinações: {resumo['combinacoes']}, "
          f"snapshots: {resumo['snapshots']}, "
          f"integridade: {resumo['integridade']['verdict']} "
          f"({resumo['integridade']['rows_checked']} linhas)",
          flush=True)
    severidades = {}
    for chave, valor in resumo["degradacao"].items():
        severidades.setdefault(valor["severity"], []).append(chave)
    for sev in sorted(severidades):
        print(f"  severidade {sev}: {len(severidades[sev])} "
              f"combinações", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
