"""Aplica as transições de estado das 17 hipóteses — I-36, Wave 4.

Preparação da correção por execução (D-X11 + D-X23). Este script
é o PACOTE PRONTO para o coordenador executar após revisão — ele
NÃO escreve no banco real sem o go-ahead explícito do
coordenador, e recusa fail-closed quando os pré-requisitos não
estão cumpridos.

Critérios e transições: docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md
(revisão D-X23 — os critérios de replicação são executáveis e
foram verificados 15/15; os das motoras são inexequíveis sem
avaliação em validação; as regras R-T1–R-T4 são PROPOSTA
documentada, não aprovação do Atlas).

Transições preparadas (15 + 2):
  - 15 hipóteses de replicação (EXP-1/EXP-2, seq 1-15):
    ``proposta`` -> ``confirmada``. Cada uma passa nos 4 critérios
    registrados (n_trades exato; total_return, R1 p-valor e
    bootstrap IC inferior dentro de 1e-9 da referência), valores
    conferidos independentemente contra
    ``storage/reports/reevaluation_lab_4y_2026-12-06.json`` e
    ``storage/reports/exp2_2026-12-06.json`` (15/15 passam).
    Caminho direto (FASE1 §8.3 passo 5: após o experimento, o
    estado muda para confirmada/refutada — sem passar por
    ``em_validacao``; ver o documento I-36, regra R-T1).
  - 2 hipóteses motoras (seq 16-17): PERMANECEM em ``proposta``.
    Os critérios exigem avaliação em segmento de validação (IC>0,
    R1 corrigido < 0,05, n>=30) e não existe nenhuma avaliação em
    validação (0 avaliações; Fase 4 não autorizada). Avançá-las
    seria inventar validação. O script verifica e registra a
    permanência, sem escrever nada para elas.

Guarda de go-ahead (D-X11): exige a flag
``--go-ahead-coordenador`` E um arquivo de go-ahead (padrão
``docs/FASE3_GO_AHEAD_I36.md``) contendo ``item: I-36`` e
``autorizado-por: coordenador``. Sem os dois, exit 2 e NENHUMA
escrita. ``--somente-listar`` lista as transições planejadas e a
verificação dos critérios SEM escrever e SEM exigir go-ahead.

Cada transição é um evento append-only em ``hypothesis_states``
(nunca UPDATE): aprovação de escopo ``mudanca_estado_hipotese``
vinculada à ação exata
``mudanca_estado_hipotese:<hypothesis_id>:confirmada``
(``decided_by="coordenador (D-X23)"``) + evento
(old=``proposta``, new=``confirmada``). Idempotente: reexecutar
pula as já aplicadas (estado atual ``confirmada``) e não duplica
nada; estado ``refutada`` (final) nunca é tocado.

Uso (coordenador, após revisão + go-ahead):
  python3 scripts/aplicar_transicoes_hipoteses_i36.py \\
      --go-ahead-coordenador \\
      --go-ahead-file docs/FASE3_GO_AHEAD_I36.md
Listar sem escrever:
  python3 scripts/aplicar_transicoes_hipoteses_i36.py --somente-listar
Prova em cópia (sem tocar no banco real):
  python3 scripts/aplicar_transicoes_hipoteses_i36.py \\
      --go-ahead-coordenador \\
      --go-ahead-file docs/FASE3_GO_AHEAD_I36.md \\
      --copia-tmp-dir /tmp/i36-prova

NUNCA acessa o holdout. Sem dinheiro real, sem execução
automática, sem Fase 4/B0.
"""
import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from core.contracts import HypothesisState  # noqa: E402
from core.governance import authorize  # noqa: E402
from core.memory import Memory  # noqa: E402

REAL_DB = REPO / "storage" / "memory" / "orion_memory.sqlite"
GO_AHEAD_DEFAULT = REPO / "docs" / "FASE3_GO_AHEAD_I36.md"
ITEM = "I-36"
TOL = 1e-9
DOC_CRITERIOS = "docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md"

EXP1_JSON = REPO / "storage" / "reports" / \
    "reevaluation_lab_4y_2026-12-06.json"
EXP2_JSON = REPO / "storage" / "reports" / "exp2_2026-12-06.json"

# (hypothesis_id, estratégia, símbolo, timeframe, referência)
# Referência: "EXP-1" ou "EXP-2" (arquivos JSON acima).
REPLICACAO = [
    ("b1b91b0a-95af-445f-9b27-e1b5af426758", "trend_rsi", "BTC", "1h",
     "EXP-1"),
    ("6fbf6941-a772-4e65-b3b7-9a2c2c3c6033", "macd", "BTC", "1h",
     "EXP-1"),
    ("96cbeee3-5a52-40d0-84bf-863b75a1ed9d", "trend_rsi_breakout",
     "BTC", "1h", "EXP-2"),
    ("8a5cf758-2d5d-462d-9243-e9c735544d7d", "trend_rsi", "BTC", "1d",
     "EXP-1"),
    ("2539b65d-b24c-454f-b44f-3804694ca354", "macd", "BTC", "1d",
     "EXP-1"),
    ("e44cea60-3a54-4e94-abba-6baabf87fb19", "trend_rsi", "ETH", "1d",
     "EXP-1"),
    ("306d55ab-1da7-40f7-9d75-7cf796a59a41", "macd", "ETH", "1d",
     "EXP-1"),
    ("c981c57d-1cde-4e02-ab57-395d9dbbbfaf", "trend_rsi", "PETR4",
     "1d", "EXP-1"),
    ("cee98c3c-90f4-4b36-8000-06abd2646070", "macd", "PETR4", "1d",
     "EXP-1"),
    ("a3d0f83f-cae9-4939-a2bf-24966ec432f9", "trend_rsi", "VALE3",
     "1d", "EXP-1"),
    ("62682439-a094-4302-9338-e81f101da3a2", "macd", "VALE3", "1d",
     "EXP-1"),
    ("2c101b7b-adc1-4928-ae90-284c2b7b12e4", "trend_rsi", "HGLG11",
     "1d", "EXP-1"),
    ("751f194c-ad26-4ad5-b443-c48c6657480e", "macd", "HGLG11", "1d",
     "EXP-1"),
    ("749e6d70-a55b-479f-9b3b-f8c30e4377c2", "trend_rsi", "MXRF11",
     "1d", "EXP-1"),
    ("ef849998-6eb6-4568-8cff-5b8de975b4cf", "macd", "MXRF11", "1d",
     "EXP-1"),
]
# Hipóteses motoras: permanecem em proposta (sem validação).
MOTORAS = [
    ("bba78816-0490-40ad-8636-13d4b80682ca", "macd", "BTC", "1h",
     "global"),
    ("c921fdcc-b3d7-4bd7-9356-b8e8f9179f09", "macd", "BTC", "1h",
     "consolidacao"),
]

NOMES_EXP1 = {"trend_rsi": "TrendRSI", "macd": "MACD"}
NOMES_EXP2 = {"trend_rsi": "TrendRSI v1",
              "trend_rsi_breakout": "TrendRSI-Breakout V2"}


class Recusa(Exception):
    """Pré-requisito não cumprido: recusar antes de qualquer escrita."""


def sha256_hex(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verificar_go_ahead(caminho: Path, item: str = ITEM) -> tuple[bool, str]:
    """Go-ahead do coordenador: arquivo com item e autor."""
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


def _perto(obtido, esperado, tol=TOL) -> bool:
    """Igualdade com tolerância relativa (None == None passa)."""
    if obtido is None and esperado is None:
        return True
    if obtido is None or esperado is None:
        return False
    if esperado == 0:
        return abs(obtido) <= tol
    return abs(obtido - esperado) / abs(esperado) <= tol


def carregar_referencias() -> dict:
    """Referências EXP-1/EXP-2: {(fonte, símbolo, timeframe, nome): ref}."""
    refs = {}
    exp1 = json.loads(EXP1_JSON.read_text(encoding="utf-8"))
    for serie in exp1:
        for nome, estrat in serie["strategies"].items():
            refs[("EXP-1", serie["asset"], serie["timeframe"],
                  nome)] = estrat
    exp2 = json.loads(EXP2_JSON.read_text(encoding="utf-8"))
    for nome, estrat in exp2["strategies"].items():
        refs[("EXP-2", exp2["asset"], exp2["timeframe"], nome)] = estrat
    return refs


def estado_atual(mem: Memory, hypothesis_id: str) -> str | None:
    """Estado atual da hipótese (new_state do evento de maior seq)."""
    rows = [r for r in mem.fetch_all("hypothesis_states")
            if r["hypothesis_id"] == hypothesis_id]
    if not rows:
        return None
    rows.sort(key=lambda r: r["seq"])
    return rows[-1]["new_state"]


def verificar_replicacao(mem: Memory, refs: dict, entrada: tuple
                         ) -> tuple[bool, dict]:
    """Verifica os 4 critérios registrados da hipótese de replicação.

    Devolve (passou, detalhe). O detalhe traz os valores obtidos,
    os de referência e o resultado por critério — sem inventar
    referência: sem experimento/avaliação ou sem referência, o
    critério é BLOQUEADO (não passa).
    """
    hid, strat, symbol, timeframe, fonte = entrada
    nomes = NOMES_EXP1 if fonte == "EXP-1" else NOMES_EXP2
    detalhe = {"hypothesis_id": hid, "strategy": strat,
               "symbol": symbol, "timeframe": timeframe}
    exps = [r for r in mem.fetch_all("experiments")
            if r["hypothesis_id"] == hid]
    if len(exps) != 1:
        detalhe["erro"] = (f"esperava 1 experimento para a hipótese, "
                           f"achei {len(exps)}")
        return False, detalhe
    exp = exps[0]
    evs = [r for r in mem.fetch_all("evaluations")
           if r["experiment_id"] == exp["experiment_id"]]
    if len(evs) != 1:
        detalhe["erro"] = (f"esperava 1 avaliação para o experimento "
                           f"{exp['experiment_id']}, achei {len(evs)}")
        return False, detalhe
    ev = evs[0]
    ref = refs.get((fonte, symbol, timeframe, nomes[strat]))
    if ref is None:
        detalhe["erro"] = "referência ausente nos JSONs EXP-1/EXP-2"
        return False, detalhe
    dev = ref["development"]
    boot = json.loads(ev["bootstrap_json"]) \
        if ev.get("bootstrap_json") else None
    ci_obtido = boot["ci_low"] if boot else None
    boot_ref = ref.get("bootstrap")
    ci_ref = boot_ref.get("ci_low") \
        if isinstance(boot_ref, dict) else None
    r1_ref = ref["r1"]["pvalue"] if ref.get("r1") else None
    criterios = {
        "n_trades": ev["n_trades"] == dev["n_trades"],
        "total_return": _perto(ev["total_return"],
                               dev["total_return"]),
        "r1_pvalue": _perto(ev["r1_pvalue"], r1_ref),
        "bootstrap_ci_low": _perto(ci_obtido, ci_ref),
    }
    detalhe.update({
        "experiment_id": exp["experiment_id"],
        "evaluation_id": ev["evaluation_id"],
        "criterios": criterios,
        "obtido": {"n_trades": ev["n_trades"],
                   "total_return": ev["total_return"],
                   "r1_pvalue": ev["r1_pvalue"],
                   "bootstrap_ci_low": ci_obtido},
        "referencia": {"n_trades": dev["n_trades"],
                       "total_return": dev["total_return"],
                       "r1_pvalue": r1_ref,
                       "bootstrap_ci_low": ci_ref},
    })
    return all(criterios.values()), detalhe


def verificar_motora(mem: Memory, entrada: tuple) -> tuple[bool, dict]:
    """Verifica que a hipótese motora NÃO pode avançar.

    Devolve (pode_avancar, detalhe). Hoje sempre (False, ...):
    não existe nenhuma avaliação em segmento de validação para a
    combinação — o critério de avanço é inexequível.
    """
    hid, strat, symbol, timeframe, escopo = entrada
    evs = [r for r in mem.fetch_all("evaluations")
           if r["strategy_name"] == strat
           and r["symbol"] == symbol
           and r["timeframe"] == timeframe
           and r["segment"] == "validacao"]
    detalhe = {"hypothesis_id": hid, "strategy": strat,
               "symbol": symbol, "timeframe": timeframe,
               "escopo": escopo,
               "avaliacoes_validacao": len(evs)}
    if evs:
        detalhe["erro"] = ("existe avaliação em validação — "
                           "reavaliar o avanço manualmente")
        return True, detalhe
    detalhe["motivo"] = (
        "sem avaliação em segmento de validação: o critério de "
        "avanço (IC>0, R1 corrigido < 0,05, n>=30 em validação) é "
        "inexequível — permanece em proposta")
    return False, detalhe


def planejar(mem: Memory) -> dict:
    """Plano completo: verificação de cada hipótese, sem escrever."""
    refs = carregar_referencias()
    plano = {"replicacao": [], "motoras": []}
    for entrada in REPLICACAO:
        passou, detalhe = verificar_replicacao(mem, refs, entrada)
        detalhe["estado_atual"] = estado_atual(mem, entrada[0])
        detalhe["transicao"] = ("proposta -> confirmada"
                                if passou else "BLOQUEADA")
        plano["replicacao"].append(detalhe)
    for entrada in MOTORAS:
        pode, detalhe = verificar_motora(mem, entrada)
        detalhe["estado_atual"] = estado_atual(mem, entrada[0])
        detalhe["transicao"] = ("REAVALIAR" if pode
                                else "permanece proposta")
        plano["motoras"].append(detalhe)
    return plano


def aplicar(mem: Memory, plano: dict) -> dict:
    """Aplica as transições verificadas (eventos append-only)."""
    agora = datetime.now(timezone.utc)
    aplicadas, puladas, bloqueadas = [], [], []
    for detalhe in plano["replicacao"]:
        hid = detalhe["hypothesis_id"]
        if detalhe["transicao"] == "BLOQUEADA":
            bloqueadas.append(hid)
            continue
        if detalhe["estado_atual"] == "confirmada":
            puladas.append(hid)
            continue
        if detalhe["estado_atual"] != "proposta":
            bloqueadas.append(hid)
            continue
        approval_id = authorize(
            mem, "mudanca_estado_hipotese", "coordenador",
            "coordenador (D-X23)",
            evidence_refs=(
                f"evaluation:{detalhe['evaluation_id']}",
                DOC_CRITERIOS,
                "docs/DECISOES_FASE3_EXECUCAO.md (D-X11, D-X23)"),
            action_id=(f"mudanca_estado_hipotese:{hid}:confirmada"))
        mem.append_hypothesis_state(HypothesisState(
            state_id=0, hypothesis_id=hid, old_state="proposta",
            new_state="confirmada", approval_id=approval_id,
            decided_at=agora, created_at=agora))
        aplicadas.append(hid)
    return {"aplicadas": aplicadas, "puladas_ja_confirmadas": puladas,
            "bloqueadas": bloqueadas,
            "motoras_permanecem_proposta": [
                d["hypothesis_id"] for d in plano["motoras"]]}


def executar(db_path: Path, workdir: Path) -> dict:
    """Aplica o plano no banco indicado (após go-ahead)."""
    mem = Memory(db_path, project_root=workdir,
                 manifest_path=workdir / "manifest.json",
                 mirror_path=workdir / "mirror.json")
    try:
        pre = mem.verify_integrity(persist=False)
        if pre.verdict != "ok":
            raise Recusa(
                f"integridade do banco: veredicto {pre.verdict}, "
                f"mismatches={list(pre.mismatches)}")
        plano = planejar(mem)
        resultado = aplicar(mem, plano)
        pos = mem.verify_integrity(persist=False)
        if pos.verdict != "ok":
            raise Recusa(
                f"pós-verificação falhou: veredicto {pos.verdict}, "
                f"mismatches={list(pos.mismatches)}")
        resultado["plano"] = plano
        return resultado
    finally:
        mem.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Aplica as transições de hipóteses I-36 (D-X11/D-X23).")
    parser.add_argument("--db", type=Path, default=REAL_DB,
                        help="banco SQLite (padrão: banco real)")
    parser.add_argument("--go-ahead-coordenador", action="store_true",
                        help="flag de go-ahead explícito do coordenador")
    parser.add_argument("--go-ahead-file", type=Path,
                        default=GO_AHEAD_DEFAULT,
                        help="arquivo de go-ahead do coordenador")
    parser.add_argument("--somente-listar", action="store_true",
                        help="lista o plano e a verificação sem escrever "
                        "e sem exigir go-ahead")
    parser.add_argument("--copia-tmp-dir", type=Path, default=None,
                        help="prova em cópia: copia o banco para este "
                        "diretório /tmp e executa lá (nunca no vivo)")
    args = parser.parse_args(argv)

    if args.somente_listar:
        # Sempre numa cópia /tmp: listar nunca abre o banco vivo
        # (Memory não tem abertura mode=ro; abrir o vivo para
        # escrita poderia consolidar o WAL no arquivo principal).
        import shutil
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix="i36-listar-"))
        try:
            copia = tmp / "orion_memory_copia.sqlite"
            copiar_banco(args.db, copia)
            mem = Memory(copia, project_root=tmp,
                         manifest_path=tmp / "manifest.json",
                         mirror_path=tmp / "mirror.json")
            try:
                plano = planejar(mem)
            finally:
                mem.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(json.dumps(plano, indent=2, ensure_ascii=False,
                         default=str))
        return 0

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
        resultado = executar(db_alvo, workdir)
    except Recusa as exc:
        print(f"RECUSADO: {exc}", file=sys.stderr)
        return 2
    print("resultado:", json.dumps(
        {k: v for k, v in resultado.items() if k != "plano"},
        indent=2, ensure_ascii=False, default=str), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
