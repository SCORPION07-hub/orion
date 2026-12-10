"""Relatórios textuais/JSON do ciclo de aprendizado (Fase 3, 3.5).

Primeiro uso real do pacote ``reports/``: escreve um relatório em
dois formatos — JSON estruturado (para leitura por máquina) e texto
legível (para leitura humana) — e nunca sobrescreve um relatório
existente sem versionar o nome.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

__all__ = ["write_cycle_report"]


def _now_iso() -> str:
    """Instante atual em ISO-8601 UTC com ``Z``."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _base_path(output_path) -> Path:
    """Caminho base sem extensão (``.json``/``.txt`` são acrescentados)."""
    base = Path(output_path)
    if base.suffix in (".json", ".txt"):
        return base.with_suffix("")
    return base


def _versioned(base: Path) -> Path:
    """Devolve um caminho base livre, com sufixo ``_2``, ``_3``... se preciso.

    Um relatório existente no mesmo caminho nunca é sobrescrito:
    a primeira colisão vira ``<nome>_2``, a segunda ``<nome>_3``,
    e assim por diante. Os dois arquivos (``.json`` e ``.txt``)
    sempre carregam o mesmo nome base versionado.
    """
    candidate = base
    n = 2
    while (Path(str(candidate) + ".json").exists()
           or Path(str(candidate) + ".txt").exists()):
        candidate = Path(f"{base}_{n}")
        n += 1
    return candidate


def _format_section(name: str, content) -> str:
    """Uma seção formatada para o arquivo texto."""
    lines = [f"== {name} ==", ""]
    if isinstance(content, str):
        lines.append(content)
    elif isinstance(content, (dict, list)):
        lines.append(json.dumps(content, indent=2, ensure_ascii=False,
                                default=str))
    else:
        lines.append(str(content))
    return "\n".join(lines)


def write_cycle_report(output_path, title, sections) -> str:
    """Escreve um relatório em JSON e em texto; devolve o caminho do JSON.

    - ``output_path`` (str ou Path): caminho base do relatório, com
      ou sem extensão ``.json``/``.txt``. O JSON é gravado em
      ``<base>.json`` e o texto legível em ``<base>.txt``.
    - ``title``: título do relatório.
    - ``sections``: dict ``nome -> conteúdo`` (str, dict ou list).

    O JSON tem ``{"title", "generated_at" (ISO UTC), "sections"}``.
    Os diretórios-pai são criados se necessário. Se já existir um
    relatório no mesmo caminho, o nome é versionado (``_2``, ``_3``...)
    em vez de sobrescrever.
    """
    base = _versioned(_base_path(output_path))
    json_path = Path(str(base) + ".json")
    txt_path = Path(str(base) + ".txt")
    json_path.parent.mkdir(parents=True, exist_ok=True)

    generated_at = _now_iso()
    data = {"title": title, "generated_at": generated_at,
            "sections": sections}
    json_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8")

    txt_lines = [title, "", f"Gerado em: {generated_at}", ""]
    for name, content in sections.items():
        txt_lines.append(_format_section(name, content))
        txt_lines.append("")
    txt_path.write_text("\n".join(txt_lines).rstrip() + "\n",
                        encoding="utf-8")
    return str(json_path)
