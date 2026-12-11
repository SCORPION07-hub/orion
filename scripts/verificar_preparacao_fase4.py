"""Gate G4.1 — verificação da preparação da Fase 4 (FASE4 §4.1.1).

Uso:
    python scripts/verificar_preparacao_fase4.py

Exit 0 = pronto; != 0 = bloqueado (com o item reprovado nomeado).
O gate NÃO autoriza experimento sozinho — a autorização continua
sendo a decisão humana (P-02) por experimento. Não inicia coleta
forward, experimento forward nem uso do holdout.

Itens, nesta ordem (FASE4 §4.1.1):
1. Git: HEAD registrado; `git status --porcelain` vazio (o commit
   testado é o commit congelado — nunca "o código atual").
2. Suíte: execução completa com log bruto em
   `evidencias/suite_<AAAAMMDD_HHMMSS>_<commit-curto>.txt`;
   exige 0 falhas/erros; o total executado passa a ser o piso,
   registrado no relatório.
3. Banco: cópia via API online de backup (nunca cópia de arquivo
   com WAL aberto); `PRAGMA integrity_check` = ok;
   `PRAGMA foreign_key_check` sem violações; `verify_integrity()`
   = ok; contagem dupla (append-only e total) conferida contra
   `docs/CONVENCOES_CONTAGEM.md`.
4. Cadeia e checkpoints: `scripts/verificar_ancora.py` com exit 0
   e os hashes de `docs/PROVA_ANCORA_EXTERNA.md` conferindo com os
   arquivos correntes (atestação desatualizada -> falha, D2/I7).
5. Biblioteca: as 3 versões com os estados atuais conferidos
   contra o log `strategy_states`; nenhuma transição sem
   `ApprovalRecord`.
6. Bootstrap: lista as avaliações com IC null (com n_months e
   motivo) e as com IC. Nada é assumido — é listado.
7. Congelamento forward: os 7 instantes de
   `docs/FREEZE_FORWARD_v1.json` conferidos contra a tabela
   publicada em FASE4 §4.2.1.2. A conferência contra os manifestos
   de `storage/history_4y/` é trabalho do script definitivo do
   freeze (P-12) e fica registrada como pendente — este gate NÃO
   lê o holdout.

Saída: relatório `evidencias/preparacao_fase4_<data>.md`.
"""
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

DB_REAL = REPO / "storage/memory/orion_memory.sqlite"
CONVENCAO = REPO / "docs/CONVENCOES_CONTAGEM.md"
FREEZE = REPO / "docs/FREEZE_FORWARD_v1.json"
FASE4 = REPO / "docs/FASE4_ARQUITETURA_TECNICA.md"
PROVA_ANCORA = REPO / "docs/PROVA_ANCORA_EXTERNA.md"
MANIFESTO = REPO / "docs/memory_checkpoints.json"
ESPELHO = Path.home() / ".orion-anchors" / "memory_checkpoints.json"

ESTADOS_ESPERADOS = {
    ("trend_rsi", "v1.0.0"): "REPROVADA",
    ("macd", "v1.0.0"): "EM INVESTIGACAO",
    ("trend_rsi_breakout", "v2.0.0"): "REPROVADA",
}
APPEND_ONLY_EXCLUIDAS = ("schema_meta", "sqlite_sequence")


def _run(cmd, cwd=REPO, timeout=1800):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True,
                          text=True, timeout=timeout)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Item:
    def __init__(self, numero, nome):
        self.numero = numero
        self.nome = nome
        self.ok = False
        self.detalhes = []

    def linha(self, texto):
        self.detalhes.append(texto)


def item1_git(item: Item, head: str):
    sujo = _run(["git", "status", "--porcelain"]).stdout.strip()
    item.linha(f"HEAD: {head}")
    if sujo:
        item.linha("árvore SUJA (git status --porcelain não vazio):")
        for linha in sujo.splitlines():
            item.linha(f"  {linha}")
        return False
    item.linha("árvore limpa")
    return True


def item2_suite(item: Item, head: str):
    python = REPO / ".venv" / "bin" / "python"
    if not python.exists():
        python = Path(sys.executable)
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    log = (REPO / "evidencias"
           / f"suite_{carimbo}_{head[:7]}.txt")
    log.parent.mkdir(parents=True, exist_ok=True)
    proc = _run([str(python), "-m", "unittest", "discover", "-s",
                 "tests"], timeout=1800)
    log.write_text(proc.stdout + proc.stderr, encoding="utf-8")
    saida = proc.stdout + proc.stderr
    m = re.search(r"Ran (\d+) tests?", saida)
    total = int(m.group(1)) if m else -1
    ok = ("OK" in saida.splitlines()[-3:]
          or saida.rstrip().endswith("OK"))
    item.linha(f"log bruto: evidencias/{log.name}")
    item.linha(f"total executado: {total} (piso vigente a partir desta "
               "rodada)")
    item.linha(f"resultado: {'OK' if ok else 'FALHOU'} "
               f"(exit {proc.returncode})")
    if not ok:
        for linha in saida.splitlines():
            if "FAIL:" in linha or "ERROR:" in linha:
                item.linha(f"  {linha}")
    return ok and proc.returncode == 0


def _contagens(db_path: Path):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    tabelas = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")]
    counts = {}
    for t in tabelas:
        counts[t] = con.execute(
            f"SELECT COUNT(*) FROM \"{t}\"").fetchone()[0]
    con.close()
    ao = sum(v for t, v in counts.items()
             if t not in APPEND_ONLY_EXCLUIDAS)
    return counts, ao, sum(counts.values())


def item3_banco(item: Item):
    tmp = Path(tempfile.mkdtemp()) / "copia.sqlite"
    src = sqlite3.connect(f"file:{DB_REAL}?mode=ro", uri=True)
    dst = sqlite3.connect(str(tmp))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
    con = sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
    integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
    fk = con.execute("PRAGMA foreign_key_check").fetchall()
    con.close()
    item.linha(f"integrity_check: {integrity}")
    item.linha(f"foreign_key_check: {len(fk)} violação(ões)")
    if integrity != "ok" or fk:
        return False
    from core.memory import Memory
    mem = Memory(tmp, project_root=REPO, manifest_path=MANIFESTO,
                 mirror_path=ESPELHO,
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    try:
        veredito = mem.verify_integrity(persist=False).verdict
    finally:
        mem.close()
    item.linha(f"verify_integrity (cópia): {veredito}")
    if veredito != "ok":
        return False
    counts, ao, total = _contagens(tmp)
    texto = CONVENCAO.read_text(encoding="utf-8")
    m = re.search(
        r"<!-- contagem: total_geral=(\d+) append_only=(\d+) "
        r"tabelas=(\d+) tabelas_append_only=(\d+) -->", texto)
    if not m:
        item.linha("docs/CONVENCOES_CONTAGEM.md sem o marcador de "
                   "contagem — convenção ilegível por máquina")
        return False
    esp_total, esp_ao, esp_tab, esp_ao_tab = (int(x) for x in m.groups())
    n_tab = len(counts)
    n_ao_tab = sum(1 for t in counts
                   if t not in APPEND_ONLY_EXCLUIDAS)
    item.linha(f"contagem dupla: {ao} linhas em {n_ao_tab} tabelas "
               f"append-only; {total} linhas em {n_tab} tabelas")
    item.linha(f"convenção: {esp_ao} / {esp_total} "
               f"({esp_ao_tab} / {esp_tab} tabelas)")
    if (total, ao, n_tab, n_ao_tab) != (esp_total, esp_ao, esp_tab,
                                        esp_ao_tab):
        item.linha("DIVERGÊNCIA da convenção — recontar por consulta "
                   "mode=ro e atualizar docs/CONVENCOES_CONTAGEM.md")
        return False
    return True


def item4_ancora(item: Item):
    proc = _run([sys.executable, "scripts/verificar_ancora.py",
                 str(MANIFESTO), str(ESPELHO), "--repo", str(REPO)])
    item.linha(f"verificar_ancora.py: exit {proc.returncode}")
    if proc.returncode != 0:
        item.linha(proc.stdout.strip().splitlines()[-1]
                   if proc.stdout.strip() else "sem saída")
        return False
    texto = PROVA_ANCORA.read_text(encoding="utf-8")
    hashes = re.findall(r"sha256=([0-9a-f]{64})", texto)
    if len(hashes) < 2:
        item.linha("docs/PROVA_ANCORA_EXTERNA.md sem os 2 hashes "
                   "publicados")
        return False
    atual_manifesto, atual_espelho = _sha256(MANIFESTO), _sha256(ESPELHO)
    item.linha(f"manifesto: doc {hashes[0][:12]}… vs atual "
               f"{atual_manifesto[:12]}…")
    item.linha(f"espelho: doc {hashes[1][:12]}… vs atual "
               f"{atual_espelho[:12]}…")
    if hashes[0] != atual_manifesto or hashes[1] != atual_espelho:
        item.linha("atestação DESATUALIZADA em relação aos arquivos "
                   "correntes (D2/I7) — regenerar a prova")
        return False
    return True


def item5_biblioteca(item: Item):
    tmp = Path(tempfile.mkdtemp()) / "copia.sqlite"
    src = sqlite3.connect(f"file:{DB_REAL}?mode=ro", uri=True)
    dst = sqlite3.connect(str(tmp))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()
    con = sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
    ok = True
    for (nome, versao), esperado in ESTADOS_ESPERADOS.items():
        row = con.execute(
            "SELECT new_state FROM strategy_states WHERE "
            "strategy_name = ? AND version = ? ORDER BY seq DESC "
            "LIMIT 1", (nome, versao)).fetchone()
        atual = row[0] if row else "(ausente)"
        item.linha(f"{nome} {versao}: {atual} (esperado {esperado})")
        if atual != esperado:
            ok = False
    sem_aprovacao = con.execute(
        "SELECT COUNT(*) FROM strategy_states WHERE approval_id IS "
        "NULL OR approval_id NOT IN (SELECT approval_id FROM "
        "approvals)").fetchone()[0]
    item.linha(f"transições sem ApprovalRecord: {sem_aprovacao}")
    if sem_aprovacao:
        ok = False
    con.close()
    return ok


def item6_bootstrap(item: Item):
    con = sqlite3.connect(f"file:{DB_REAL}?mode=ro", uri=True)
    nulos = con.execute(
        "SELECT e.evaluation_id, e.strategy_name, e.symbol, "
        "e.timeframe, e.n_trades, COUNT(DISTINCT "
        "substr(t.entry_time, 1, 7)) FROM evaluations e LEFT JOIN "
        "trades t ON t.experiment_id = e.experiment_id WHERE "
        "e.bootstrap_json IS NULL GROUP BY e.evaluation_id "
        "ORDER BY e.strategy_name, e.symbol").fetchall()
    com_ic = con.execute(
        "SELECT evaluation_id, strategy_name, symbol, timeframe, "
        "bootstrap_json FROM evaluations WHERE bootstrap_json IS "
        "NOT NULL").fetchall()
    con.close()
    item.linha(f"avaliações com IC null: {len(nulos)}")
    for eid, nome, simb, tf, n_trades, n_meses in nulos:
        item.linha(f"  {nome} {simb} {tf} ({eid[:8]}…): "
                   f"n_trades={n_trades}, n_months={n_meses} — "
                   "poucos_meses (< 12, MIN_MONTHS)")
    item.linha(f"avaliações com IC: {len(com_ic)}")
    for eid, nome, simb, tf, boot in com_ic:
        ci_low = json.loads(boot)["ci_low"]
        item.linha(f"  {nome} {simb} {tf} ({eid[:8]}…): "
                   f"ci_low={ci_low:.6f}")
    return True


def _tabela_congelamento_publicada():
    """Lê a tabela de FASE4 §4.2.1.2 (autoridade publicada)."""
    texto = FASE4.read_text(encoding="utf-8")
    inicio = texto.find("#### 4.2.1")
    trecho = texto[inicio:inicio + 6000]
    padrao = re.compile(
        r"\| (BTC|ETH|PETR4|VALE3|HGLG11|MXRF11) \| (1h|1d) \| "
        r"(coinbase|brapi|yahoo) \| \*\*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\*\*")
    return {(m.group(1), m.group(2)): (m.group(3), m.group(4))
            for m in padrao.finditer(trecho)}


def item7_congelamento(item: Item):
    if not FREEZE.is_file():
        item.linha("docs/FREEZE_FORWARD_v1.json ausente")
        return False
    doc = json.loads(FREEZE.read_text(encoding="utf-8"))
    publicado = _tabela_congelamento_publicada()
    if len(publicado) != 7:
        item.linha("tabela publicada em FASE4 §4.2.1.2 ilegível "
                   f"({len(publicado)} séries encontradas, esperado 7)")
        return False
    ok = True
    for serie in doc.get("series", []):
        chave = (serie["simbolo"], serie["timeframe"])
        esperado = publicado.get(chave)
        if esperado is None:
            item.linha(f"série inesperada no freeze: {chave}")
            ok = False
            continue
        fonte, instante = esperado
        confere = (serie["fonte"] == fonte
                   and serie["congelamento"] == instante)
        item.linha(f"{chave[0]} {chave[1]}: {serie['congelamento']} "
                   f"({'confere' if confere else 'DIVERGE de ' + instante})")
        if not confere:
            ok = False
    if len(doc.get("series", [])) != 7:
        item.linha(f"freeze com {len(doc.get('series', []))} séries, "
                   "esperado 7")
        ok = False
    item.linha("conferência contra os manifestos de "
               "storage/history_4y/: PENDENTE (P-12, script definitivo "
               "do freeze) — este gate não lê o holdout")
    return ok


ITENS = [
    (1, "Git (HEAD + árvore limpa)", item1_git),
    (2, "Suíte completa", item2_suite),
    (3, "Banco (backup + integridade + contagem dupla)", item3_banco),
    (4, "Cadeia e checkpoints (âncora)", item4_ancora),
    (5, "Biblioteca (estados das 3 versões)", item5_biblioteca),
    (6, "Ponto de partida do bootstrap (listado)", item6_bootstrap),
    (7, "Congelamento forward (7 instantes)", item7_congelamento),
]


def main(argv) -> int:
    head = _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    resultados = []
    for numero, nome, fn in ITENS:
        item = Item(numero, nome)
        try:
            if numero in (1, 2):
                item.ok = fn(item, head)
            else:
                item.ok = fn(item)
        except Exception as exc:  # falha fechada, com o motivo
            item.linha(f"ERRO ao verificar: {exc!r}")
            item.ok = False
        resultados.append(item)
        print(f"[{'PASS' if item.ok else 'FAIL'}] G4.1.{numero} {nome}")
        for linha in item.detalhes:
            print(f"       {linha}")
    pronto = all(i.ok for i in resultados)
    relatorio = [f"# Preparação da Fase 4 — gate G4.1",
                 "",
                 f"Data (UTC): {datetime.now(timezone.utc).isoformat()}",
                 f"HEAD testado: {head}",
                 f"Veredito: {'PRONTO' if pronto else 'BLOQUEADO'}",
                 "",
                 "Este gate NÃO autoriza experimento sozinho — a "
                 "autorização continua sendo a decisão humana (P-02) "
                 "por experimento.",
                 ""]
    for item in resultados:
        relatorio.append(f"## G4.1.{item.numero} {item.nome} — "
                         f"{'PASS' if item.ok else 'FAIL'}")
        relatorio.append("")
        for linha in item.detalhes:
            relatorio.append(f"- {linha}")
        relatorio.append("")
    caminho = (REPO / "evidencias"
               / f"preparacao_fase4_{carimbo}.md")
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("\n".join(relatorio), encoding="utf-8")
    print(f"relatório: evidencias/{caminho.name}")
    print("PRONTO" if pronto else "BLOQUEADO")
    return 0 if pronto else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
