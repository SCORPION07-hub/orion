"""Verifica a âncora externa do checkpoint (R5) — evidência auditável.

Uso:
    python scripts/verificar_ancora.py <manifesto.json> <espelho.json>
        [--repo <caminho-do-repositorio>]

O que verifica:
1. Manifesto x espelho: por checkpoint e por tabela, os campos de
   conteúdo são idênticos (``publication_commit`` só existe no
   espelho, por desenho — nunca no manifesto versionado).
2. SHA-256 dos dois arquivos recebidos (para comparar com o hash
   publicado em ``docs/PROVA_ANCORA_EXTERNA.md``, que está
   versionado em git — a prova de publicação).
3. Com ``--repo``: cada ``publication_commit`` do espelho existe no
   histórico git do repositório (o commit que publicou o manifesto).

Saída 0 = tudo confere; 1 = alguma divergência. Não escreve nada.
Só stdlib — roda em qualquer lugar, sem o ORION instalado.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _content(entry: dict) -> dict:
    return {k: v for k, v in entry.items() if k != "publication_commit"}


def main(argv) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    manifest_path, mirror_path = Path(argv[1]), Path(argv[2])
    repo = None
    if "--repo" in argv:
        repo = Path(argv[argv.index("--repo") + 1])

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mirror = json.loads(mirror_path.read_text(encoding="utf-8"))
    print(f"\nmanifesto: {manifest_path} sha256={_sha256(manifest_path)}")
    print(f"espelho:   {mirror_path} sha256={_sha256(mirror_path)}")
    latest = {}
    for e in manifest.get("entries", []):
        latest[e["table"]] = e["checkpoint_id"]
    print(f"tabelas distintas no manifesto (última entrada por tabela): "
          f"{len(latest)}")
    print("  (o manifesto é idempotente por (tabela, hash): um checkpoint "
          "só acrescenta entradas para as tabelas cuja ponta mudou — as "
          "demais mantêm a entrada do checkpoint anterior)")

    man_by_cp = {}
    for e in manifest.get("entries", []):
        man_by_cp.setdefault(e["checkpoint_id"], {})[e["table"]] = e
    mir_by_cp = {}
    for e in mirror.get("entries", []):
        mir_by_cp.setdefault(e["checkpoint_id"], {})[e["table"]] = e

    ok = True
    for cp in sorted(set(man_by_cp) | set(mir_by_cp)):
        man_tables = man_by_cp.get(cp, {})
        mir_tables = mir_by_cp.get(cp, {})
        pub = {e.get("publication_commit") for e in mir_tables.values()}
        report = {e.get("integrity_report_id")
                  for e in mir_tables.values()}
        print(f"\ncheckpoint {cp}")
        print(f"  integrity_report_id: {sorted(report)}")
        print(f"  publication_commit:  {sorted(pub)}")
        print(f"  tabelas no manifesto: {len(man_tables)} | no espelho: "
              f"{len(mir_tables)}")
        if set(man_tables) != set(mir_tables):
            print(f"  DIVERGÊNCIA: tabelas diferentes — só manifesto: "
                  f"{sorted(set(man_tables) - set(mir_tables))}; "
                  f"só espelho: {sorted(set(mir_tables) - set(man_tables))}")
            ok = False
            continue
        divergentes = [t for t in man_tables
                       if _content(man_tables[t]) != _content(mir_tables[t])]
        if divergentes:
            print(f"  DIVERGÊNCIA de conteúdo nas tabelas: {divergentes}")
            ok = False
        else:
            print(f"  manifesto x espelho: IGUAIS "
                  f"({len(man_tables)} tabelas)")

    if repo is not None:
        out = subprocess.run(
            ["git", "-C", str(repo), "log", "--format=%H"],
            capture_output=True, text=True)
        commits = set(out.stdout.split())
        for cp in sorted(mir_by_cp):
            pub = {e.get("publication_commit")
                   for e in mir_by_cp[cp].values()} - {None}
            for c in sorted(pub):
                status = "existe no git log" if c in commits \
                    else "NÃO ENCONTRADO no git log"
                print(f"  {c[:8]} ({cp[:8]}): {status}")
                if c not in commits:
                    ok = False

    print("\nRESULTADO:", "OK — âncora confere" if ok else "FALHA — divergência")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
