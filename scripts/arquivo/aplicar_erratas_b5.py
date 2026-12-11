"""RASCUNHO — NÃO EXECUTAR sem aprovação explícita dos textos (P-03)
e do critério substituto do B5 (P-04).

Script one-shot das 14 erratas B5 (Fase 3, Etapa 1, Especialista 2).
Lê os textos canônicos de ``docs/B5_ERRATAS_CANONICAS.json`` (fonte
única, extraída literalmente da revisão integrada §2.1/§2.2/§2.3) e
grava, numa única transação append-only:

- 14 ``LearningRecord`` de correção (um por aprendizado afetado), com
  ``evidence_refs = ("errata_de:<learning_id original>",
  "<evaluation_id de origem>")`` e ``confidence = "baixa"``;
- 1 ``AnalysisReport`` consolidado citando os 14 ``learning_id`` s e
  os 9 ``evaluation_id`` s de origem (inclui as 2 revisões B5b nos
  ``findings``).

Modo padrão: ``--dry-run`` — só valida e mostra o que seria gravado.
Execução real: ``--executar --aprovacao P-03,P-04`` (+ confirmação
interativa, ou ``--sim``), e contra o banco de produção só com
``--confirmar-banco-real``.

O que o script NÃO faz: nenhum UPDATE/DELETE; nenhuma reescrita de
statement, hash ou ``prev_hash``; nenhum ALTER TABLE (a tabela
``learnings`` NÃO tem coluna ``correction_of`` — o vínculo vive no
marcador ``errata_de:`` em ``evidence_refs_json``); nenhuma correção
do código do motor.

Uso (validação da mecânica, SOMENTE em cópia /tmp do banco):
    cp storage/memory/orion_memory.sqlite /tmp/orion_b5.sqlite
    python scripts/aplicar_erratas_b5.py --db /tmp/orion_b5.sqlite
    python scripts/aplicar_erratas_b5.py --db /tmp/orion_b5.sqlite \\
        --executar --aprovacao P-03,P-04 --sim
"""
import argparse
import json
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from core.contracts import AnalysisReport, LearningRecord  # noqa: E402
from core.memory import Memory  # noqa: E402

DADOS = REPO / "docs/B5_ERRATAS_CANONICAS.json"
BANCO_PRODUCAO = REPO / "storage/memory/orion_memory.sqlite"


def _git_head():
    try:
        return subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
    except Exception:
        return "desconhecido"


def _contem_errata(statement):
    """O statement é um registro de errata B5?

    Comparação sem diferenciar maiúsculas/minúsculas — igual ao
    ``LIKE '%errata B5%'`` (case-insensitive em ASCII) das consultas
    de prova. O statement canônico começa com "Errata B5" (E
    maiúsculo); um teste case-sensitive devolveria 0 e deixaria a
    guarda de idempotência cega.
    """
    return "errata b5" in (statement or "").lower()
    try:
        return subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
    except Exception:
        return "desconhecido"


def carregar_dados():
    dados = json.loads(DADOS.read_text())
    erratas = dados["erratas"]
    assert len(erratas) == 14, f"esperadas 14 erratas, há {len(erratas)}"
    ids = [e["learning_id"] for e in erratas]
    assert len(set(ids)) == 14, "learning_id duplicado no JSON"
    for e in erratas:
        assert e["statement_correcao"].startswith("Errata B5 (errata_de"), \
            e["errata"]
        assert "sem evidência de vantagem" in e["statement_correcao"], \
            e["errata"]
        assert e["confidence"] == "baixa", e["errata"]
        assert e["evaluation_id"] in dados["evaluation_ids_origem"], \
            e["errata"]
    assert len(dados["evaluation_ids_origem"]) == 9
    assert len(dados["hipoteses_motoras"]) == 2
    return dados


def abrir_memoria(db_path):
    """Memory sobre a cópia indicada, com manifesto/espelho temporários.

    Nunca usa os arquivos de manifesto/espelho do repositório, para
    não tocar em nada fora do banco indicado.
    """
    tmp = Path(tempfile.mkdtemp(prefix="orion-b5-"))
    head = _git_head()

    def fake_git(root, manifest, checkpoint_id):
        return head

    return Memory(db_path, project_root=REPO,
                  manifest_path=tmp / "manifest.json",
                  mirror_path=tmp / "mirror.json",
                  git_commit_fn=fake_git)


def validar_origens(mem, dados):
    """Pré-validação (só leitura): os 14 originais existem intactos."""
    learnings = {row["learning_id"]: row
                 for row in mem.fetch_all("learnings")}
    avaliacoes = {row["evaluation_id"]
                  for row in mem.fetch_all("evaluations")}
    problemas = []
    for e in dados["erratas"]:
        row = learnings.get(e["learning_id"])
        if row is None:
            problemas.append(f"{e['errata']}: learning_id ausente")
            continue
        if row["statement"] != e["statement_original"]:
            problemas.append(
                f"{e['errata']}: statement original divergente do JSON")
        if int(row["seq"]) != e["seq"]:
            problemas.append(
                f"{e['errata']}: seq {row['seq']} != {e['seq']}")
        if e["evaluation_id"] not in avaliacoes:
            problemas.append(
                f"{e['errata']}: evaluation_id ausente")
    existentes = [row for row in mem.fetch_all("learnings")
                  if _contem_errata(row["statement"])]
    if existentes:
        problemas.append(
            f"já existem {len(existentes)} registro(s) 'errata B5' — "
            "o script é one-shot e não roda duas vezes")
    relatorio = mem.verify_integrity(persist=False)
    if relatorio.verdict != "ok":
        problemas.append(
            f"verify_integrity antes = {relatorio.verdict} (não 'ok')")
    return problemas


def montar_registros(dados, now, git_commit):
    """Os 14 LearningRecords + o AnalysisReport (ainda não gravados)."""
    correcoes = []
    for e in dados["erratas"]:
        correcoes.append(LearningRecord(
            learning_id=str(uuid.uuid4()),
            title=e["title"],
            statement=e["statement_correcao"],
            evidence_refs=(f"errata_de:{e['learning_id']}",
                           e["evaluation_id"]),
            confidence="baixa",
            created_at=now,
        ))
    findings = []
    for e in dados["erratas"]:
        linha = (f"{e['errata']} — errata_de:{e['learning_id']} — "
                 f"{e['strategy']} {e['strategy_version']} "
                 f"{e['symbol']} {e['timeframe']} ({e['scope']}) — "
                 "veredicto corrigido: sem evidência de vantagem")
        if e["subclasse"] == "A":
            linha += "; sem intervalo de confiança"
        findings.append(linha)
    for h, seq in zip(dados["hipoteses_motoras"], (16, 17)):
        findings.append(
            f"B5b — revisão da hipótese seq {seq} "
            f"(hypothesis_id {h['hypothesis_id']}) — premissa corrigida "
            "(sem evidência de desenvolvimento); status: hipótese de "
            "investigação, não candidata a aprovação")
    summary = (
        "Erratas B5 (revisão integrada §2.1, P-03): retiradas as 14 "
        "alegações 'com evidência de vantagem' dos aprendizados seq 4, "
        "5, 6, 10, 11, 12, 13, 14, 15, 16, 23, 25, 26, 28 — veredicto "
        "corrigido: sem evidência de vantagem (subclasse A: sem "
        "intervalo de confiança). Os números pontuais (expectância, PF, "
        "n) permanecem como medidas descritivas do backtest de "
        "desenvolvimento, sem inferência de vantagem. Originais "
        "preservados intactos (append-only). Revisões B5b (§2.2) das "
        "hipóteses motoras seq 16–17 incluídas nos findings. Escopo: "
        "15 combinações (macd/trend_rsi × BTC/ETH/HGLG11/MXRF11 × "
        "1h/1d); symbol/timeframe consolidados (P-52).")
    relatorio = AnalysisReport(
        report_id=str(uuid.uuid4()),
        strategy_name=None,
        strategy_version=None,
        symbol="CONSOLIDADO",
        timeframe="—",
        segment="desenvolvimento",
        summary=summary,
        findings=tuple(findings),
        evaluation_ids=tuple(dados["evaluation_ids_origem"]),
        git_commit=git_commit,
        created_at=now,
    )
    return correcoes, relatorio


def provas(mem, dados):
    """Consultas de prova após a execução (só leitura)."""
    rows = mem.fetch_all("learnings")
    problemas = []
    n_errata = sum(1 for r in rows if _contem_errata(r["statement"]))
    if n_errata != 14:
        problemas.append(f"learnings 'errata B5' = {n_errata} (esperado 14)")
    n_marcador = sum(
        1 for r in rows if "errata_de:" in r["evidence_refs_json"])
    if n_marcador != 14:
        problemas.append(
            f"learnings com marcador errata_de: = {n_marcador} (esperado 14)")
    for e in dados["erratas"]:
        n = sum(1 for r in rows
                if f"errata_de:{e['learning_id']}"
                in r["evidence_refs_json"])
        if n != 1:
            problemas.append(
                f"{e['errata']}: {n} correções com o marcador (esperado 1)")
        orig = [r for r in rows
                if r["learning_id"] == e["learning_id"]]
        if len(orig) != 1 or orig[0]["statement"] != e["statement_original"]:
            problemas.append(f"{e['errata']}: original alterado!")
    relatorios = mem.fetch_all("analysis_reports")
    ok = any(
        all(e["learning_id"] in r["findings_json"] for e in dados["erratas"])
        for r in relatorios)
    if not ok:
        problemas.append(
            "nenhum analysis_report cita os 14 learning_ids em findings")
    relatorio = mem.verify_integrity(persist=False)
    if relatorio.verdict != "ok":
        problemas.append(
            f"verify_integrity depois = {relatorio.verdict} (não 'ok')")
    return problemas


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="One-shot das 14 erratas B5 — RASCUNHO, ver o "
                    "cabeçalho do arquivo antes de executar.")
    parser.add_argument("--db", required=True,
                        help="caminho do banco SQLite (cópia /tmp para "
                             "validação; produção só com "
                             "--confirmar-banco-real)")
    parser.add_argument("--dry-run", action="store_true", default=True,
                        help="só valida e mostra (padrão)")
    parser.add_argument("--executar", action="store_true",
                        help="grava de verdade (exige --aprovacao)")
    parser.add_argument("--aprovacao", default="",
                        help="ex.: 'P-03,P-04' (obrigatório com --executar)")
    parser.add_argument("--confirmar-banco-real", action="store_true",
                        help="permite --db no banco de produção")
    parser.add_argument("--sim", action="store_true",
                        help="pula a confirmação interativa")
    args = parser.parse_args(argv)
    db_path = Path(args.db).resolve()
    if not db_path.exists():
        parser.error(f"banco não existe: {db_path}")
    if db_path == BANCO_PRODUCAO.resolve() \
            and not args.confirmar_banco_real:
        parser.error(
            "recusado: --db é o banco de produção. A validação da "
            "mecânica usa cópia /tmp; a execução real exige "
            "--confirmar-banco-real (além de --aprovacao P-03,P-04).")
    executar = args.executar
    if executar:
        aprovadas = {a.strip() for a in args.aprovacao.split(",") if a.strip()}
        faltam = {"P-03", "P-04"} - aprovadas
        if faltam:
            parser.error(
                "--executar exige --aprovacao com P-03 e P-04; faltam: "
                + ", ".join(sorted(faltam)))
    dados = carregar_dados()
    mem = abrir_memoria(db_path)
    try:
        problemas = validar_origens(mem, dados)
        if problemas:
            print("PRÉ-VALIDAÇÃO FALHOU:")
            for p in problemas:
                print(f"  - {p}")
            return 2
        print("Pré-validação OK: 14 originais intactos, nenhuma errata "
              "existente, verify_integrity = ok.")
        now = datetime.now(timezone.utc)
        correcoes, relatorio = montar_registros(dados, now, _git_head())
        if not executar:
            print(f"DRY-RUN: seriam gravados {len(correcoes)} "
                  "LearningRecords + 1 AnalysisReport:")
            for c in correcoes:
                print(f"  - {c.title} | refs={c.evidence_refs}")
            print(f"  - AnalysisReport {relatorio.report_id} | "
                  f"findings={len(relatorio.findings)} | "
                  f"evaluation_ids={len(relatorio.evaluation_ids)}")
            print("Nada foi gravado. Para executar: --executar "
                  "--aprovacao P-03,P-04 [--sim]")
            return 0
        print(f"EXECUÇÃO REAL em {db_path}")
        if not args.sim:
            resp = input("Confirmar a gravação das 14 erratas + 1 "
                         "relatório? (digite EXECUTAR B5): ").strip()
            if resp != "EXECUTAR B5":
                print("Cancelado pelo usuário. Nada foi gravado.")
                return 3
        with mem.transaction():
            for c in correcoes:
                mem.append_learning(c)
            mem.append_analysis_report(relatorio)
        print("Gravados 14 LearningRecords + 1 AnalysisReport.")
        problemas = provas(mem, dados)
        if problemas:
            print("PROVAS FALHARAM (registros já gravados — append-only):")
            for p in problemas:
                print(f"  - {p}")
            return 4
        print("PROVAS OK: 14 erratas + marcador por id + originais "
              "intactos + relatório consolidado + verify_integrity = ok.")
        return 0
    finally:
        mem.close()


if __name__ == "__main__":
    sys.exit(main())
