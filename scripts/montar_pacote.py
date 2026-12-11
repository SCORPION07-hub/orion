"""Monta o pacote de auditoria da Fase 4 (FASE4 §4.9.2).

Uso:
    python scripts/montar_pacote.py --saida pacote [--veredito TEXTO]
        [--numeros '{"chave": valor, ...}'] [--itens itens.json]
        [ARQUIVO ...]

Entrada: arquivos de evidência (posicionais e/ou `--itens` JSON com
``{"caminho": ..., "afirma": ...}``). Saída: diretório com
``README.md`` (página 0), ``manifest.json`` e ``recibo.md`` + cópias
dos arquivos (mesma estrutura relativa).

Regras (FASE4 §4.9.2):
- Manifesto gerado, não escrito à mão: caminho, sha256, tamanho,
  commit git de origem e a afirmação que o item sustenta. FALHA se
  algum arquivo citado não existir.
- O pacote NUNCA inclui ``storage/history_4y/`` (P-09 / DH-F4.4):
  entregam-se hashes + relatório de execução, nunca o holdout.
- Ordem resistente a corte: página 0 = README com o veredito pedido,
  os números centrais e os hashes; depois saídas brutas; depois
  relatórios; por último o código. Com ``--verificar-truncamento``,
  simula o corte em 30% e verifica que o README continua legível.
- Todo pacote declara que o "espelho externo" é local
  (``~/.orion-anchors/``, mesma VM) e que não há carimbo de tempo
  externo — o nome correto é "espelho local", não "âncora externa".

Só stdlib. Exit != 0 = pacote inválido. Não escreve no banco real.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOLDOUT = "storage/history_4y"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_head() -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return "desconhecido"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO.resolve()))
    except ValueError:
        return str(path)


def montar(itens, saida: Path, veredito: str, numeros: dict) -> dict:
    """Monta o pacote; devolve o manifesto. Levanta ValueError se
    inválido."""
    saida.mkdir(parents=True, exist_ok=True)
    head = _git_head()
    manifest_itens = []
    for caminho, afirma in itens:
        path = Path(caminho)
        if not path.is_absolute():
            path = REPO / path
        rel = _rel(path)
        if rel == HOLDOUT or rel.startswith(HOLDOUT + "/"):
            raise ValueError(
                f"pacote recusado: {rel} está sob {HOLDOUT}/ — o "
                "holdout nunca entra no pacote (P-09/DH-F4.4); "
                "entregam-se hashes + relatório de execução")
        if not path.is_file():
            raise ValueError(
                f"pacote inválido: arquivo citado não existe: {rel}")
        destino = saida / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(path.read_bytes())
        manifest_itens.append({
            "caminho": rel,
            "sha256": _sha256(path),
            "tamanho_bytes": path.stat().st_size,
            "commit_origem": head,
            "afirma": afirma or "",
        })
    readme = ["# Pacote de auditoria — ORION",
              "",
              f"Veredito pedido: {veredito or '(não declarado)'}",
              "",
              "## Números centrais",
              ""]
    if numeros:
        for chave, valor in numeros.items():
            readme.append(f"- {chave}: {valor}")
    else:
        readme.append("- (nenhum número central declarado)")
    readme += ["",
               "## Itens (hash por hash)",
               ""]
    for item in manifest_itens:
        readme.append(f"- `{item['caminho']}` — "
                      f"sha256 `{item['sha256']}` "
                      f"({item['tamanho_bytes']} bytes)")
        if item["afirma"]:
            readme.append(f"  Sustenta: {item['afirma']}")
    readme += ["",
               "## Âncora",
               "",
               "O \"espelho externo\" é local (`~/.orion-anchors/`, mesma "
               "VM) e não há carimbo de tempo externo. Até haver carimbo "
               "externo, o nome correto é \"espelho local\", não "
               "\"âncora externa\".",
               "",
               f"Commit de origem: `{head}`.",
               ""]
    (saida / "README.md").write_text("\n".join(readme), encoding="utf-8")
    recibo = ["# Recibo do auditor",
              "",
              "Confirmo item a item, hash por hash, o que recebi, antes "
              "de qualquer veredito. Veredito sem recibo completo é "
              "\"NÃO VERIFICADO — pacote incompleto\".",
              "",
              "## Itens recebidos",
              ""]
    for item in manifest_itens:
        recibo.append(f"- [ ] `{item['caminho']}` — "
                      f"sha256 `{item['sha256']}`")
    recibo += ["",
               "Assinatura: ______________________  Data: __________",
               ""]
    (saida / "recibo.md").write_text("\n".join(recibo), encoding="utf-8")
    manifesto = {
        "pacote": "auditoria ORION",
        "git_commit": head,
        "veredito_pedido": veredito or "",
        "numeros_centrais": numeros,
        "itens": manifest_itens,
    }
    (saida / "manifest.json").write_text(
        json.dumps(manifesto, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    return manifesto


def verificar_truncamento(saida: Path) -> bool:
    """Teste de truncamento (BORDA): com o pacote cortado em 30%,
    o resumo (README, página 0) continua legível? A ordem é
    README primeiro — o resumo cabe nos primeiros 30% dos bytes."""
    readme = (saida / "README.md").read_bytes()
    total = sum(p.stat().st_size for p in saida.rglob("*") if p.is_file())
    if total == 0:
        return False
    return len(readme) <= 0.30 * total


def main(argv) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", default="pacote")
    parser.add_argument("--veredito", default="")
    parser.add_argument("--numeros", default="{}")
    parser.add_argument("--itens", default=None,
                        help="JSON: [{'caminho': ..., 'afirma': ...}]")
    parser.add_argument("--verificar-truncamento", action="store_true")
    parser.add_argument("arquivos", nargs="*")
    args = parser.parse_args(argv)
    try:
        numeros = json.loads(args.numeros)
    except json.JSONDecodeError as exc:
        print(f"números inválidos (--numeros precisa ser JSON): {exc}")
        return 2
    itens = [(a, "") for a in args.arquivos]
    if args.itens:
        try:
            for item in json.loads(Path(args.itens).read_text()):
                itens.append((item["caminho"], item.get("afirma", "")))
        except (json.JSONDecodeError, KeyError) as exc:
            print(f"itens inválidos: {exc}")
            return 2
    if not itens:
        print("nenhum arquivo citado — nada a empacotar")
        return 2
    saida = Path(args.saida)
    if not saida.is_absolute():
        saida = REPO / saida
    try:
        manifesto = montar(itens, saida, args.veredito, numeros)
    except ValueError as exc:
        print(f"pacote inválido: {exc}")
        return 1
    print(f"pacote montado: {saida} ({len(manifesto['itens'])} itens)")
    for item in manifesto["itens"]:
        print(f"  {item['caminho']} sha256={item['sha256']}")
    if args.verificar_truncamento:
        ok = verificar_truncamento(saida)
        print("truncamento 30%: "
              + ("OK — resumo legível" if ok else
                 "FALHOU — resumo não cabe nos 30%"))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
