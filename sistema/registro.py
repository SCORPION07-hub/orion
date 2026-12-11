"""Registro append-only do sistema (Fase 6) — JSONL com hash-chain.

Livro próprio do sistema, SEPARADO do registry histórico da Fase 5
(``storage/fase5/`` é somente leitura histórica e nunca recebe nada
novo) e do holdout (``storage/history_4y/``, intocado). Diretórios
dentro dessas áreas protegidas são recusados na construção.

Robustez (padrões aprendidos na Fase 5, reimplementados aqui — o
script da Etapa B é histórico congelado e não é dependência):
- append sob trava exclusiva entre processos (``fcntl.flock``), com
  releitura incremental da cauda: ``seq`` único sob concorrência;
- ``fsync`` do arquivo e do diretório a cada append;
- cauda parcial (escrita interrompida, sem newline) nunca é aceita
  como registro: vai para quarentena (``registry.jsonl.corrompido-*``)
  no próximo append, com evento de qualidade registrado;
- corrupção interna da cadeia (hash/seq/prev_hash) BLOQUEIA append —
  nada é escrito sobre um livro adulterado;
- backup/restauração com manifesto SHA-256; destino não vazio e
  backup adulterado são recusados;
- âncora externa (hash/seq) detecta truncamento de sufixo, que a
  cadeia sozinha não detecta.

Limite honesto: quem controla o diretório inteiro (registry + âncora)
pode reescrever ambos; a âncora só protege se guardada fora daqui.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

GENESIS_HASH = "0" * 64
NOME_REGISTRY = "registry.jsonl"
NOME_ANCORA = "ancora.json"
NOME_MANIFESTO = "manifesto.json"
_AREAS_PROTEGIDAS = (("storage", "fase5"), ("storage", "history_4y"))


class RegistryError(Exception):
    """Falha tipada do registro (corrupção, backup inválido, área
    protegida). Append sobre livro corrompido levanta isto e não
    escreve nada."""


def recusar_diretorio_protegido(path) -> Path:
    """Recusa diretórios dentro da Fase 5 histórica ou do holdout."""
    caminho = Path(path)
    partes = caminho.resolve().parts
    for area in _AREAS_PROTEGIDAS:
        for i in range(len(partes) - 1):
            if partes[i:i + 2] == area:
                raise RegistryError(
                    f"diretório protegido recusado: {caminho} está dentro "
                    f"de {'/'.join(area)} (histórico/holdout intocados)")
    return caminho


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), default=str)


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _sha256_bytes(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _hash_registro(prev_hash: str, corpo: dict) -> str:
    return hashlib.sha256(
        (prev_hash + _canon(corpo)).encode("utf-8")).hexdigest()


def _scan_bytes(dados: bytes):
    """Valida a cadeia em bytes; devolve (registros, erros, cauda).

    ``cauda`` são os bytes finais sem newline (escrita interrompida),
    nunca parseados como registro.
    """
    cauda = b""
    if dados and not dados.endswith(b"\n"):
        corte = dados.rfind(b"\n") + 1
        cauda, dados = dados[corte:], dados[:corte]
    registros, erros = [], []
    prev = GENESIS_HASH
    for i, linha in enumerate(dados.decode("utf-8", "replace").splitlines()):
        if not linha.strip():
            erros.append(f"linha {i}: vazia dentro do registry")
            continue
        try:
            reg = json.loads(linha)
        except json.JSONDecodeError as exc:
            erros.append(f"linha {i}: JSON inválido ({exc})")
            continue
        if not isinstance(reg, dict):
            erros.append(f"linha {i}: registro não é objeto JSON")
            continue
        if reg.get("seq") != len(registros):
            erros.append(
                f"seq {reg.get('seq')} != esperado {len(registros)}")
        if reg.get("prev_hash") != prev:
            erros.append(f"seq {reg.get('seq')}: prev_hash não encadeia")
        corpo = {k: reg.get(k) for k in ("seq", "type", "payload",
                                         "prev_hash")}
        digest = _hash_registro(str(reg.get("prev_hash")), corpo)
        if digest != reg.get("hash"):
            erros.append(f"seq {reg.get('seq')}: hash não confere "
                         "(adulterado?)")
        esperado_id = f"{str(reg.get('type'))[:3]}-{digest[:16]}"
        if reg.get("record_id") != esperado_id:
            erros.append(f"seq {reg.get('seq')}: record_id não confere")
        prev = str(reg.get("hash"))
        registros.append(reg)
    return registros, erros, cauda


def ler_registros(directory):
    """Leitura SOMENTE LEITURA (não cria diretório nem arquivo).

    Devolve ``(registros, verify_dict)``. Diretório/arquivo ausente =>
    lista vazia e verify com ``existe=False`` (ausência declarada,
    nunca número inventado).
    """
    caminho = Path(directory) / NOME_REGISTRY
    if not caminho.exists():
        return [], {"ok": True, "errors": [], "n_records": 0,
                    "last_seq": None, "last_hash": GENESIS_HASH,
                    "existe": False, "cauda_parcial_bytes": 0}
    registros, erros, cauda = _scan_bytes(caminho.read_bytes())
    if cauda:
        erros = erros + [f"cauda parcial de {len(cauda)} bytes sem "
                         "newline (escrita interrompida?)"]
    return registros, {
        "ok": not erros,
        "errors": erros,
        "n_records": len(registros),
        "last_seq": registros[-1]["seq"] if registros else None,
        "last_hash": registros[-1]["hash"] if registros else GENESIS_HASH,
        "existe": True,
        "cauda_parcial_bytes": len(cauda),
    }


class SystemRegistry:
    """Append-only JSONL hash-chain do sistema, com trava entre
    processos. ``directory`` é criado se não existir (exceto áreas
    protegidas, recusadas)."""

    def __init__(self, directory):
        self.directory = recusar_diretorio_protegido(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / NOME_REGISTRY
        self._lock_path = self.directory / "registry.lock"
        self._seq = 0
        self._last_hash = GENESIS_HASH
        self._size = 0            # bytes completos já validados
        self._cauda_parcial = None
        self._erros = []
        self._scan_completo()

    # ---------------------------------------------------------- leitura
    def _scan_completo(self):
        self._seq, self._last_hash, self._size = 0, GENESIS_HASH, 0
        self._cauda_parcial, self._erros = None, []
        if not self.path.exists():
            return
        dados = self.path.read_bytes()
        registros, erros, cauda = _scan_bytes(dados)
        self._erros = erros
        self._cauda_parcial = cauda or None
        self._size = len(dados) - len(cauda)
        if registros:
            self._seq = int(registros[-1]["seq"]) + 1
            self._last_hash = str(registros[-1]["hash"])

    def _refresh_locked(self):
        """Atualiza seq/hash sob a trava lendo só o que cresceu."""
        if not self.path.exists():
            if self._size or self._seq:
                self._erros = ["registry desapareceu"]
            return
        tamanho = self.path.stat().st_size
        esperado = self._size + len(self._cauda_parcial or b"")
        if tamanho == esperado:
            return
        if tamanho < esperado:
            self._scan_completo()
            if not self._erros and self._cauda_parcial is None:
                self._erros = ["registry encolheu sem explicação "
                               "(truncamento?)"]
            return
        with self.path.open("rb") as fh:
            fh.seek(self._size)
            novo = fh.read()
        registros, erros, cauda = _scan_bytes(novo)
        # _scan_bytes valida a partir do genesis; aqui a cauda nova
        # encadeia no estado atual — revalidar manualmente.
        erros = []
        prev, seq = self._last_hash, self._seq
        for reg in registros:
            if reg.get("seq") != seq:
                erros.append(f"cauda: seq {reg.get('seq')} != {seq}")
            if reg.get("prev_hash") != prev:
                erros.append(f"cauda seq {seq}: prev_hash não encadeia")
            corpo = {k: reg.get(k) for k in ("seq", "type", "payload",
                                             "prev_hash")}
            if _hash_registro(str(reg.get("prev_hash")), corpo) \
                    != reg.get("hash"):
                erros.append(f"cauda seq {seq}: hash não confere")
            prev, seq = str(reg.get("hash")), seq + 1
        self._erros = erros
        self._cauda_parcial = cauda or None
        self._size += len(novo) - len(cauda)
        self._seq, self._last_hash = seq, prev

    def read_all(self) -> list:
        registros, _ = ler_registros(self.directory)
        return registros

    def verify(self) -> dict:
        _, resultado = ler_registros(self.directory)
        return resultado

    # ---------------------------------------------------------- escrita
    def append(self, tipo: str, payload: dict) -> dict:
        """Acrescenta registro; devolve o registro gravado.

        Corrupção interna => ``RegistryError`` sem escrever nada.
        Cauda parcial => quarentena + evento de qualidade + append.
        """
        import fcntl
        if not isinstance(payload, dict):
            raise RegistryError("payload deve ser dict serializável")
        with self._lock_path.open("a+") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            self._refresh_locked()
            if self._erros:
                raise RegistryError(
                    "registry com cadeia inválida, append recusado: "
                    f"{self._erros}")
            recuperacao = self._quarentenar_cauda_locked()
            if recuperacao is not None:
                self._append_locked("qualidade", {
                    "evento": "cauda_parcial_quarentenada",
                    **recuperacao,
                    "registrado_em": _agora_iso(),
                })
            return self._append_locked(str(tipo), payload)

    def _append_locked(self, tipo: str, payload: dict) -> dict:
        corpo = {"seq": self._seq, "type": tipo, "payload": payload,
                 "prev_hash": self._last_hash}
        digest = _hash_registro(self._last_hash, corpo)
        registro = dict(corpo, hash=digest,
                        record_id=f"{tipo[:3]}-{digest[:16]}")
        linha = (_canon(registro) + "\n").encode("utf-8")
        with self.path.open("ab") as fh:
            fh.write(linha)
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.directory)
        self._seq += 1
        self._last_hash = digest
        self._size += len(linha)
        return registro

    def _quarentenar_cauda_locked(self):
        if not self._cauda_parcial:
            return None
        carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        quarentena = self.directory / (
            f"{NOME_REGISTRY}.corrompido-{carimbo}-{os.getpid()}")
        quarentena.write_bytes(self._cauda_parcial)
        with quarentena.open("ab") as fh:
            fh.flush()
            os.fsync(fh.fileno())
        with self.path.open("r+b") as fh:
            fh.truncate(self._size)
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.directory)
        info = {"arquivo_quarentena": quarentena.name,
                "bytes_descartados": len(self._cauda_parcial),
                "seq_preservado": self._seq}
        self._cauda_parcial = None
        return info

    # ---------------------------------------------------------- âncora
    def ancora(self, path=None) -> dict:
        """Escreve âncora externa (n_records/last_seq/last_hash).

        Padrão: ``<directory>/ancora.json``; para proteger de verdade,
        guarde cópia fora do diretório do registry.
        """
        import fcntl
        destino = Path(path) if path else self.directory / NOME_ANCORA
        with self._lock_path.open("a+") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            self._refresh_locked()
            if self._erros:
                raise RegistryError(
                    f"âncora recusada, cadeia inválida: {self._erros}")
            dados = {
                "n_records": self._seq,
                "last_seq": self._seq - 1 if self._seq else None,
                "last_hash": self._last_hash,
                "gerado_em": _agora_iso(),
                "registry": NOME_REGISTRY,
            }
            destino.parent.mkdir(parents=True, exist_ok=True)
            tmp = destino.with_suffix(destino.suffix + ".tmp")
            tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2),
                           encoding="utf-8")
            with tmp.open("ab") as fh:
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, destino)
            _fsync_dir(destino.parent)
            return dict(dados, arquivo=str(destino))

    def verificar_ancora(self, path=None) -> dict:
        """Confere a âncora contra o prefixo correspondente do livro.

        Detecta truncamento de sufixo posterior à âncora.
        """
        origem = Path(path) if path else self.directory / NOME_ANCORA
        if not origem.exists():
            return {"ok": False, "errors": [f"âncora ausente: {origem}"],
                    "ancora": None}
        try:
            anc = json.loads(origem.read_text(encoding="utf-8"))
            n, h = int(anc["n_records"]), str(anc["last_hash"])
        except (ValueError, KeyError, TypeError) as exc:
            return {"ok": False,
                    "errors": [f"âncora ilegível: {exc}"], "ancora": None}
        registros = self.read_all()
        erros = []
        if n > len(registros):
            erros.append(
                f"registry tem {len(registros)} registros, âncora "
                f"espera {n} (truncamento de sufixo?)")
        elif n == 0:
            if h != GENESIS_HASH:
                erros.append("âncora de livro vazio com hash != genesis")
        elif registros[n - 1]["hash"] != h:
            erros.append("hash do prefixo ancorado não confere")
        return {"ok": not erros, "errors": erros, "ancora": anc,
                "n_records_registry": len(registros)}

    # ---------------------------------------------------------- backup
    def backup(self, destino) -> dict:
        """Copia registry (+âncora) p/ destino vazio, com manifesto.

        Recusa destino não vazio e livro corrompido. Devolve o
        manifesto (hashes SHA-256 por arquivo).
        """
        import fcntl
        destino = recusar_diretorio_protegido(destino)
        if destino.exists() and any(destino.iterdir()):
            raise RegistryError(
                f"destino de backup não vazio, recusado: {destino}")
        with self._lock_path.open("a+") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            self._refresh_locked()
            if self._erros:
                raise RegistryError(
                    f"backup recusado, cadeia inválida: {self._erros}")
            destino.mkdir(parents=True, exist_ok=True)
            arquivos = {}
            for nome in (NOME_REGISTRY, NOME_ANCORA):
                origem = self.directory / nome
                if origem.exists():
                    dados = origem.read_bytes()
                elif nome == NOME_REGISTRY:
                    dados = b""  # livro vazio também tem backup válido
                else:
                    continue
                (destino / nome).write_bytes(dados)
                arquivos[nome] = _sha256_bytes(dados)
            manifesto = {
                "criado_em": _agora_iso(),
                "arquivos": arquivos,
                "n_records": self._seq,
                "last_seq": self._seq - 1 if self._seq else None,
                "last_hash": self._last_hash,
            }
            (destino / NOME_MANIFESTO).write_text(
                json.dumps(manifesto, ensure_ascii=False, indent=2),
                encoding="utf-8")
            for nome in list(arquivos) + [NOME_MANIFESTO]:
                with (destino / nome).open("ab") as fh:
                    fh.flush()
                    os.fsync(fh.fileno())
            _fsync_dir(destino)
            return dict(manifesto, destino=str(destino))

    def restaurar(self, origem) -> dict:
        """Restaura backup NESTE diretório (que deve estar vazio).

        Valida manifesto e cadeia ANTES de escrever qualquer coisa;
        backup adulterado é recusado sem tocar o destino.
        """
        origem = Path(origem)
        conteudo = _validar_backup(origem)
        existentes = [p for p in self.directory.iterdir()
                      if p.name != "registry.lock"]
        if existentes:
            raise RegistryError(
                "restauração recusada: diretório de destino não vazio "
                f"({[p.name for p in existentes]}); restaure p/ um "
                "diretório novo e confira antes de substituir")
        for nome, dados in conteudo.items():
            (self.directory / nome).write_bytes(dados)
            with (self.directory / nome).open("ab") as fh:
                fh.flush()
                os.fsync(fh.fileno())
        _fsync_dir(self.directory)
        self._scan_completo()
        resultado = self.verify()
        if not resultado["ok"]:
            raise RegistryError(
                f"restauração produziu cadeia inválida: {resultado}")
        return {"restaurado_de": str(origem), "verify": resultado}

    @classmethod
    def restaurar_backup(cls, origem, destino) -> "SystemRegistry":
        """Restaura ``origem`` para ``destino`` novo e devolve o livro."""
        registro = cls(destino)
        registro.restaurar(origem)
        return registro


def _validar_backup(origem: Path) -> dict:
    """Valida manifesto+hashes+cadeia; devolve {nome: bytes}."""
    manifesto_path = origem / NOME_MANIFESTO
    if not manifesto_path.exists():
        raise RegistryError(f"backup sem manifesto: {origem}")
    try:
        manifesto = json.loads(manifesto_path.read_text(encoding="utf-8"))
        arquivos = manifesto["arquivos"]
    except (ValueError, KeyError, TypeError) as exc:
        raise RegistryError(f"manifesto ilegível: {exc}") from exc
    if NOME_REGISTRY not in arquivos:
        raise RegistryError("manifesto sem registry.jsonl")
    conteudo = {}
    for nome, hash_esperado in arquivos.items():
        if nome not in (NOME_REGISTRY, NOME_ANCORA):
            raise RegistryError(f"arquivo inesperado no manifesto: {nome}")
        caminho = origem / nome
        if not caminho.exists():
            raise RegistryError(f"arquivo do backup ausente: {nome}")
        dados = caminho.read_bytes()
        if _sha256_bytes(dados) != hash_esperado:
            raise RegistryError(
                f"backup adulterado: SHA-256 de {nome} não confere com "
                "o manifesto")
        conteudo[nome] = dados
    registros, erros, cauda = _scan_bytes(conteudo[NOME_REGISTRY])
    if erros or cauda:
        raise RegistryError(
            f"backup com cadeia inválida: {erros} cauda={len(cauda)}B")
    if manifesto.get("n_records") != len(registros):
        raise RegistryError("manifesto n_records não confere com o livro")
    last_hash = registros[-1]["hash"] if registros else GENESIS_HASH
    if manifesto.get("last_hash") != last_hash:
        raise RegistryError("manifesto last_hash não confere com o livro")
    return conteudo


def _agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
