"""Verifica um pacote de auditoria (FASE4 §4.9.2) — sem julgar mérito.

Uso:
    python scripts/verificar_pacote.py PACOTE_DIR

Responde COMPLETO (exit 0) ou INCOMPLETO (exit != 0) antes de
qualquer análise de mérito. Verifica:
1. ``manifest.json`` existe e, por item, o arquivo existe, o sha256
   confere e o tamanho confere.
2. ``recibo.md`` existe e lista todos os hashes do manifesto
   (recibo incompleto -> INCOMPLETO).
3. ``scripts/verificar_ancora.py`` está incluído no pacote
   (com ``exit 0 = confere``).

Não lê ``storage/history_4y/`` nem o banco real — só o pacote.
Só stdlib.
"""
import hashlib
import json
import sys
from pathlib import Path


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verificar(pacote: Path) -> tuple[bool, list[str]]:
    """Devolve (completo, lista de problemas)."""
    problemas = []
    manifesto_path = pacote / "manifest.json"
    if not manifesto_path.is_file():
        return False, ["manifest.json ausente"]
    try:
        manifesto = json.loads(manifesto_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return False, [f"manifest.json inválido: {exc}"]
    itens = manifesto.get("itens", [])
    if not itens:
        problemas.append("manifesto sem itens")
    hashes = []
    for item in itens:
        caminho = item.get("caminho", "")
        alvo = pacote / caminho
        if not alvo.is_file():
            problemas.append(f"arquivo ausente: {caminho}")
            continue
        if alvo.stat().st_size != item.get("tamanho_bytes"):
            problemas.append(
                f"tamanho divergente: {caminho} "
                f"(pacote {alvo.stat().st_size} != manifesto "
                f"{item.get('tamanho_bytes')})")
        digest = _sha256(alvo)
        if digest != item.get("sha256"):
            problemas.append(f"sha256 divergente: {caminho}")
        hashes.append(item.get("sha256", ""))
    recibo_path = pacote / "recibo.md"
    if not recibo_path.is_file():
        problemas.append("recibo.md ausente")
    else:
        recibo = recibo_path.read_text(encoding="utf-8")
        faltantes = [h for h in hashes if h and h not in recibo]
        if faltantes:
            problemas.append(
                f"recibo incompleto: {len(faltantes)} hash(es) do "
                "manifesto não listados no recibo")
    ancora = pacote / "scripts/verificar_ancora.py"
    if not ancora.is_file():
        problemas.append(
            "scripts/verificar_ancora.py não incluído no pacote")
    return (not problemas), problemas


def main(argv) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    pacote = Path(argv[0])
    if not pacote.is_dir():
        print(f"pacote inexistente: {pacote}")
        return 2
    completo, problemas = verificar(pacote)
    if completo:
        print("COMPLETO")
        return 0
    print("INCOMPLETO")
    for problema in problemas:
        print(f"  - {problema}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
