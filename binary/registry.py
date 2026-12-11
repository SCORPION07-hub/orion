"""Módulo J — registro append-only de decisões e resultados (JSONL).

Cada registro carrega ``seq``, ``prev_hash`` e ``hash`` =
sha256(prev_hash + payload canônico): adulterar linha INTERNA quebra
a cadeia e ``verify()`` detecta. Limite honesto: truncar o SUFIXO
(apagar os últimos registros) NÃO é detectável pela cadeia sozinha —
o prefixo restante continua válido; isso exige âncora externa
(hash/seq final guardado fora do arquivo). Decisão e resultado
posterior são registros SEPARADOS — o resultado referencia
``decision_id`` e nunca reescreve a decisão. IDs são determinísticos
por conteúdo+sequência.

O diretório é injetável (testes usam diretório temporário). Sem
execução de ordens: isto é só o livro de registro.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, is_dataclass
from enum import Enum
from pathlib import Path

GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class VerifyResult:
    ok: bool
    errors: tuple = ()
    n_records: int = 0


def _canonical(payload) -> str:
    return json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), default=str)


def _to_plain(obj):
    """Dataclass/enum/tuple -> estrutura JSON, preservando None."""
    if is_dataclass(obj) and not isinstance(obj, type):
        return {k: _to_plain(v) for k, v in obj.__dict__.items()
                if k not in ("context", "aggregated")}
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, dict):
        return {str(k): _to_plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_plain(v) for v in obj]
    return obj


def decision_payload(result) -> dict:
    """Payload serializável de um DecisionResult (ou dict já pronto)."""
    if isinstance(result, dict):
        return _to_plain(result)
    payload = _to_plain(result)
    # Contexto/agregado entram resumidos, se presentes.
    ctx = getattr(result, "context", None)
    if ctx is not None:
        payload["context"] = {"trend": ctx.trend,
                              "volatility": ctx.volatility,
                              "metrics": _to_plain(ctx.metrics)}
    agg = getattr(result, "aggregated", None)
    if agg is not None:
        payload["aggregated"] = {
            "direction": agg.direction, "strength": agg.strength,
            "score": agg.score, "group_scores": _to_plain(agg.group_scores),
            "divergences": list(agg.divergences)}
    return payload


class DecisionRegistry:
    def __init__(self, directory, filename: str = "decisions.jsonl"):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / filename
        self._seq, self._last_hash = self._resume()

    # ---------------------------------------------------------------- interno
    def _resume(self):
        if not self.path.exists():
            return 0, GENESIS_HASH
        ultimo = None
        with self.path.open(encoding="utf-8") as fh:
            for linha in fh:
                if linha.strip():
                    ultimo = linha
        if ultimo is None:
            return 0, GENESIS_HASH
        registro = json.loads(ultimo)  # linha corrompida => erro explícito
        return int(registro["seq"]) + 1, str(registro["hash"])

    def _append(self, tipo: str, payload: dict, id_prefix: str) -> dict:
        seq = self._seq
        corpo = {"seq": seq, "type": tipo, "payload": payload,
                 "prev_hash": self._last_hash}
        digest = hashlib.sha256(
            (self._last_hash + _canonical(corpo)).encode("utf-8")).hexdigest()
        registro = dict(corpo)
        registro["hash"] = digest
        registro["record_id"] = f"{id_prefix}-{digest[:16]}"
        if tipo == "decision":
            registro["decision_id"] = registro["record_id"]
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(_canonical(registro) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self._seq += 1
        self._last_hash = digest
        return registro

    # ---------------------------------------------------------------- API
    def record_decision(self, result) -> dict:
        """Acrescenta uma decisão; devolve o registro (com decision_id)."""
        return self._append("decision", decision_payload(result), "dec")

    def record_result(self, decision_id: str, outcome: dict) -> dict:
        """Acrescenta o resultado posterior, referenciando a decisão.

        ``outcome`` deve trazer os quatro preços observados quando
        conhecidos (broker desconhecido continua None). Recusa
        resultado para decisão inexistente.
        """
        registros = self.read_all()
        existentes = {r["decision_id"] for r in registros
                      if r.get("type") == "decision"}
        if decision_id not in existentes:
            raise ValueError(f"decision_id desconhecido: {decision_id}")
        # Um resultado por decisão: duplicado (mesmo conteúdo) ou
        # conflitante (conteúdo diferente) é recusado — corrigir exige
        # registro novo referenciando a correção, não um segundo
        # resultado ambíguo para a mesma decisão.
        anteriores = [r for r in registros if r.get("type") == "result"
                      and (r.get("payload") or {}).get("decision_id")
                      == decision_id]
        if anteriores:
            mesmo = anteriores[0]["payload"].get("outcome") == _to_plain(outcome)
            raise ValueError(
                f"resultado {'duplicado' if mesmo else 'conflitante'} p/ "
                f"decision_id {decision_id}: já existe resultado registrado")
        payload = {"decision_id": decision_id, "outcome": _to_plain(outcome)}
        return self._append("result", payload, "res")

    def read_all(self) -> list:
        if not self.path.exists():
            return []
        registros = []
        with self.path.open(encoding="utf-8") as fh:
            for linha in fh:
                if linha.strip():
                    registros.append(json.loads(linha))
        return registros

    def verify(self) -> VerifyResult:
        """Recomputa a cadeia; adulteração interna aparece.

        Não detecta truncamento de sufixo sem âncora externa (ver
        docstring do módulo).
        """
        errors: list[str] = []
        prev = GENESIS_HASH
        registros = []
        if self.path.exists():
            with self.path.open(encoding="utf-8") as fh:
                linhas = [l for l in fh if l.strip()]
            for i, linha in enumerate(linhas):
                try:
                    registros.append(json.loads(linha))
                except json.JSONDecodeError as exc:
                    errors.append(f"linha {i}: JSON inválido ({exc})")
        for esperado, registro in enumerate(registros):
            if registro.get("seq") != esperado:
                errors.append(
                    f"seq {registro.get('seq')} != esperado {esperado}")
            if registro.get("prev_hash") != prev:
                errors.append(f"seq {esperado}: prev_hash não encadeia")
            corpo = {k: registro.get(k)
                     for k in ("seq", "type", "payload", "prev_hash")}
            digest = hashlib.sha256(
                (str(registro.get("prev_hash")) + _canonical(corpo))
                .encode("utf-8")).hexdigest()
            if digest != registro.get("hash"):
                errors.append(f"seq {esperado}: hash não confere (adulterado?)")
            prefixo = "dec" if registro.get("type") == "decision" else "res"
            if registro.get("record_id") != f"{prefixo}-{digest[:16]}":
                errors.append(f"seq {esperado}: record_id não confere")
            if registro.get("type") == "decision" and \
                    registro.get("decision_id") != registro.get("record_id"):
                errors.append(f"seq {esperado}: decision_id não confere")
            prev = str(registro.get("hash"))
        return VerifyResult(ok=not errors, errors=tuple(errors),
                            n_records=len(registros))
