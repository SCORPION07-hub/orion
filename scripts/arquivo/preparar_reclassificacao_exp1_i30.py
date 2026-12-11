"""RASCUNHO — NÃO EXECUTAR no banco real sem decisão do coordenador.

Script one-shot da reclassificação I-30 (Fase 3, Wave 2a, Especialista
W2-E): a EXP-1 original não tem hipótese pré-registrada no banco.

O que este script FAZ (quando autorizado): grava, numa única transação
append-only, 1 ``LearningRecord`` que reclassifica a EXP-1 original
como exploratória / não-confirmatória, pela ausência de pré-registro.
Nada é reescrito: nenhum UPDATE/DELETE, nenhuma hipótese fabricada.

O que este script NÃO faz: NÃO fabrica uma pré-registração para a
EXP-1 (isso seria inventar evidência — proibido pela regra
anti-mascaramento do Kauã, 10/12/2026 19:35). A correção honesta é
registrar a ausência encontrada e a consequência dela.

Evidência da ausência (verificado no banco real, mode=ro, em
11/12/2026 — ver ``docs/FASE3_I30_PREPARACAO.md``):
- 17 hipóteses; as 15 de seq 1–15 são "Replicação EXP-1/EXP-2" com
  ``preregistered_at`` em 08/12/2026 02:29 (primeira carga) e
  statement do tipo "a reexecução reproduz n_trades=379 e
  total_return=-0,5364 (tolerância 1e-9)" — pré-registro da
  REPLICAÇÃO, não do experimento original;
- as 2 hipóteses motoras (seq 16–17) foram criadas APÓS os
  resultados;
- nenhum ``hypothesis_states`` além de ``None → proposta`` (17/17);
- a EXP-1 (06/12/2026) foi executada a partir da metodologia
  descrita em ``docs/PLANO_EXPERIMENTOS.md``, sem ``HypothesisRecord``
  anterior à execução. A EXP-2 é a exceção correta:
  ``docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md`` (06/12/2026,
  aprovação do Atlas ANTES de qualquer teste, falsificadores
  explícitos);
- nenhum aprendizado anterior reclassifica a EXP-1 (busca em
  ``learnings`` por EXP-1/exploratório/pré-registro: 0 linhas).

Consequência registrada: os veredictos da EXP-1 valem como
experimento documentado e reproduzido, mas NÃO como experimento
pré-registrado; a família m=14 foi declarada no plano, não num
registro imutável anterior ao teste.

Modo padrão: ``--dry-run`` — só valida e mostra o que seria gravado.
Execução real: ``--executar --aprovacao <decisão do coordenador>``
(+ confirmação interativa, ou ``--sim``), e contra o banco de
produção só com ``--confirmar-banco-real`` (que NÃO deve ser passado
sem a decisão explícita do coordenador).

Uso (validação da mecânica, SOMENTE em cópia /tmp do banco):
    cp storage/memory/orion_memory.sqlite /tmp/orion_i30.sqlite
    python scripts/preparar_reclassificacao_exp1_i30.py --db /tmp/orion_i30.sqlite
    python scripts/preparar_reclassificacao_exp1_i30.py --db /tmp/orion_i30.sqlite \\
        --executar --aprovacao <decisão> --sim
"""
import argparse
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from core.contracts import LearningRecord  # noqa: E402
from core.memory import Memory  # noqa: E402

BANCO_PRODUCAO = REPO / "storage/memory/orion_memory.sqlite"

# Limites verificados na busca (11/12/2026, mode=ro). A EXP-1 original
# foi executada em 06/12/2026; qualquer pré-registro dela teria
# ``preregistered_at`` anterior a essa data. Todas as 17 hipóteses
# têm ``preregistered_at`` em 08/12/2026 ou depois.
DATA_EXP1_ORIGINAL = "2026-12-06"
N_HIPOTESES_ESPERADO = 17
N_REPLICACAO_ESPERADO = 15

TITULO = "Reclassificação I-30 — EXP-1 original: exploratória, não confirmatória"

STATEMENT = (
    "Reclassificação I-30 (auditoria, S3-05): a EXP-1 original "
    "(executada em 06/12/2026 a partir da metodologia de "
    "docs/PLANO_EXPERIMENTOS.md) NÃO tem hipótese pré-registrada no "
    "banco — nenhuma das 17 hipóteses tem preregistered_at anterior a "
    "06/12/2026. As 15 hipóteses seq 1–15 são 'Replicação EXP-1/EXP-2' "
    "com preregistered_at em 08/12/2026 (primeira carga), com "
    "statement de reprodução (n_trades=379, total_return=-0,5364): "
    "pré-registro da replicação, não do experimento original. As 2 "
    "hipóteses motoras (seq 16–17) foram criadas após os resultados. "
    "Nenhum hypothesis_states além de None → proposta (17/17). "
    "Consequência: os veredictos da EXP-1 valem como experimento "
    "documentado e reproduzido, mas NÃO como experimento "
    "pré-registrado — a EXP-1 é reclassificada como exploratória / "
    "não-confirmatória; a família m=14 foi declarada no plano, não "
    "num registro imutável anterior ao teste. A EXP-2 não é afetada: "
    "docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md (06/12/2026, "
    "aprovação do Atlas antes de qualquer teste). Nenhuma "
    "pré-registração foi fabricada aqui: a ausência foi registrada, "
    "não preenchida. Originais preservados intactos (append-only)."
)


def _git_head():
    try:
        return subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
    except Exception:
        return "desconhecido"


def abrir_memoria(db_path):
    """Memory sobre a cópia indicada, com manifesto/espelho temporários.

    Nunca usa os arquivos de manifesto/espelho do repositório, para
    não tocar em nada fora do banco indicado.
    """
    tmp = Path(tempfile.mkdtemp(prefix="orion-i30-"))
    head = _git_head()

    def fake_git(root, manifest, checkpoint_id):
        return head

    return Memory(db_path, project_root=REPO,
                  manifest_path=tmp / "manifest.json",
                  mirror_path=tmp / "mirror.json",
                  git_commit_fn=fake_git)


def validar_origens(mem):
    """Pré-validação (só leitura): a ausência é a esperada.

    Reexecuta a busca que fundamenta a reclassificação e recusa
    prosseguir se o banco divergir dela (outra hipótese, outro
    pré-registro, reclassificação já existente, integridade != ok).
    Devolve (problemas, experiment_ids_da_replicacao).
    """
    problemas = []
    hyps = mem.fetch_all("hypotheses")
    if len(hyps) != N_HIPOTESES_ESPERADO:
        problemas.append(
            f"hipóteses = {len(hyps)} (esperado {N_HIPOTESES_ESPERADO})")
    replicacao = [h for h in hyps
                  if str(h["title"]).startswith("Replicação EXP-1/EXP-2")]
    if len(replicacao) != N_REPLICACAO_ESPERADO:
        problemas.append(
            f"hipóteses de replicação = {len(replicacao)} "
            f"(esperado {N_REPLICACAO_ESPERADO})")
    anteriores = [h for h in hyps
                  if str(h["preregistered_at"])[:10] < DATA_EXP1_ORIGINAL]
    if anteriores:
        problemas.append(
            "existe(m) hipótese(s) com preregistered_at anterior a "
            f"{DATA_EXP1_ORIGINAL} — a premissa da I-30 mudou; "
            "não reclassificar sem reavaliar: "
            + ", ".join(h["hypothesis_id"] for h in anteriores))
    estados = mem.fetch_all("hypothesis_states")
    alem_proposta = [s for s in estados if s["new_state"] != "proposta"]
    if alem_proposta:
        problemas.append(
            f"há {len(alem_proposta)} hypothesis_states além de "
            "'proposta' — a premissa da I-30 mudou")
    exps = mem.fetch_all("experiments")
    exp_ids = [e["experiment_id"] for e in exps]
    if len(exp_ids) != N_REPLICACAO_ESPERADO:
        problemas.append(
            f"experimentos = {len(exp_ids)} "
            f"(esperado {N_REPLICACAO_ESPERADO})")
    existentes = [r for r in mem.fetch_all("learnings")
                  if "Reclassificação I-30" in str(r["statement"])]
    if existentes:
        problemas.append(
            f"já existe(m) {len(existentes)} registro(s) "
            "'Reclassificação I-30' — o script é one-shot e não roda "
            "duas vezes")
    relatorio = mem.verify_integrity(persist=False)
    if relatorio.verdict != "ok":
        problemas.append(
            f"verify_integrity antes = {relatorio.verdict} (não 'ok')")
    return problemas, exp_ids


def montar_registro(exp_ids, now):
    """O LearningRecord de reclassificação (ainda não gravado)."""
    return LearningRecord(
        learning_id=str(uuid.uuid4()),
        title=TITULO,
        statement=STATEMENT,
        evidence_refs=("auditoria:I-30",) + tuple(exp_ids),
        confidence="baixa",
        created_at=now,
    )


def provas(mem):
    """Consultas de prova após a execução (só leitura)."""
    rows = mem.fetch_all("learnings")
    problemas = []
    n_reclass = sum(1 for r in rows
                    if "Reclassificação I-30" in str(r["statement"]))
    if n_reclass != 1:
        problemas.append(
            f"learnings 'Reclassificação I-30' = {n_reclass} (esperado 1)")
    relatorio = mem.verify_integrity(persist=False)
    if relatorio.verdict != "ok":
        problemas.append(
            f"verify_integrity depois = {relatorio.verdict} (não 'ok')")
    return problemas


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="One-shot da reclassificação I-30 — RASCUNHO, ver o "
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
                        help="referência da decisão do coordenador que "
                             "autoriza a escrita (obrigatória com "
                             "--executar)")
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
            "--confirmar-banco-real (além de --aprovacao com a decisão "
            "do coordenador).")
    executar = args.executar
    if executar and not args.aprovacao.strip():
        parser.error(
            "--executar exige --aprovacao com a referência da decisão "
            "do coordenador (ex.: 'coordenador-Wave2a-11/12/2026').")
    mem = abrir_memoria(db_path)
    try:
        problemas, exp_ids = validar_origens(mem)
        if problemas:
            print("PRÉ-VALIDAÇÃO FALHOU:")
            for p in problemas:
                print(f"  - {p}")
            return 2
        print("Pré-validação OK: 17 hipóteses (15 de replicação, 0 com "
              "pré-registro anterior a 06/12/2026), 17 estados só "
              "'proposta', 15 experimentos, nenhuma reclassificação "
              "existente, verify_integrity = ok.")
        now = datetime.now(timezone.utc)
        registro = montar_registro(exp_ids, now)
        if not executar:
            print("DRY-RUN: seria gravado 1 LearningRecord:")
            print(f"  - {registro.title}")
            print(f"    refs={registro.evidence_refs}")
            print(f"    confidence={registro.confidence}")
            print("Nada foi gravado. Para executar: --executar "
                  "--aprovacao <decisão do coordenador> [--sim]")
            return 0
        print(f"EXECUÇÃO REAL em {db_path}")
        if not args.sim:
            resp = input(
                "Confirma gravar a reclassificação I-30? (sim/não) ")
            if resp.strip().lower() != "sim":
                print("Cancelado — nada foi gravado.")
                return 1
        n_antes = mem.count("learnings")
        with mem.transaction():
            mem.append_learning(registro)
        print(f"Gravado: {registro.title}")
        print(f"  learning_id={registro.learning_id}")
        print(f"  learnings: {n_antes} -> {mem.count('learnings')}")
        problemas = provas(mem)
        if problemas:
            print("PROVAS FALHARAM (a escrita já ocorreu — append-only, "
                  "não há desfazer):")
            for p in problemas:
                print(f"  - {p}")
            return 3
        print("Provas OK: 1 registro 'Reclassificação I-30', "
              "verify_integrity = ok, originais intactos.")
        return 0
    finally:
        mem.close()


if __name__ == "__main__":
    raise SystemExit(main())
