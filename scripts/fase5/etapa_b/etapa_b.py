"""Etapa B da Fase 5 — forward paper em referência (PREPARAÇÃO).

Desenho congelado: docs/FASE5_PRE_REGISTRO_V2.md §1, §6.2, §7, §8.
Este módulo NÃO inicia o forward por si: o subcomando `run` recusa
rodar sem `--confirmo-autorizacao-kaua`. Testes usam `--sintetico`
com relógio e feed injetados localmente, sem rede.

Regras implementadas (V2):
- motor congelado; hash de congelamento verificado na inicialização
  e a cada retomada — divergência = parada por dano de processo;
- ETH-USD M1 Coinbase, grade de decisão de 5 min alinhada à epoch,
  trailing de 300 candles fechados, entrada open t+1, expiração
  15 min (close do candle que termina em entry_ts+900), payout de
  cenário 0,80, empate devolve stake;
- sinal primário = MeanReversionBollingerRsi(20, 2σ, RSI14 30/70)
  com as regras de qualidade da Etapa A (lacuna ou volume zero na
  janela trailing/trecho ⇒ AGUARDAR por qualidade, sem sinal);
- decisão do motor (BinaryEngine, 4 estratégias, estimador treinado
  só em outcomes anteriores ao forward) registrada como secundária;
  bloqueios do motor não retiram o sinal primário da amostra (§1.3);
- registry append-only com hash-chain: decisão antes do desfecho,
  desfecho em registro novo, correção em registro novo, lacuna de
  serviço registrada como decisão não tomada (nunca fabricada);
- alvo n_eff = 2.551, teto de 18 meses, marcos O'Brien-Fleming
  638/1.276/1.913/2.551, futilidade (poder condicional < 10% nos
  marcos de 50%/75%), parada por eficácia e por dano de processo;
- monitoramento mensal só de qualidade/frequência/calibração
  descritiva — sem estatística de eficácia fora dos marcos;
- âncora externa semanal: hash final + contagem do registry em
  arquivo próprio para commit semanal;
- relógio monitorado contra fonte NTP: desvio >= 1 s (ou desvio
  desconhecido) bloqueia decisões — a grade vira lacuna registrada
  com evento de qualidade, nunca sinal fabricado; retorno somente
  após sincronização confirmada abaixo do limite;
- escrita interrompida (kill no meio do append) é detectada: a
  cauda parcial é posta em quarentena e registrada, nunca aceita
  como registro válido nem gera seq duplicado; corrupção no meio
  da cadeia bloqueia a inicialização sem escrever nada;
- uma única instância do serviço por diretório de dados (trava
  exclusiva); backup/restauração com manifesto SHA-256 e
  verificação de cadeia antes de aceitar a restauração.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import socket
import statistics
import struct
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import comum  # noqa: E402  (scripts/fase5/comum.py — constantes/hash)

from binary.engine import BinaryEngine  # noqa: E402
from binary.probability import (LabeledOutcome, ProbabilityEstimator,  # noqa: E402
                                strength_bucket)
from binary.registry import decision_payload  # noqa: E402
from binary.stats import effective_n_from_entry_times  # noqa: E402
from binary.strategies import MeanReversionBollingerRsi  # noqa: E402
from binary.types import Candle  # noqa: E402

ROOT = comum.ROOT
DIR_B = ROOT / "storage" / "fase5" / "etapa_b"
ARQ_REGISTRY = DIR_B / "registry.jsonl"
ARQ_CANDLES = DIR_B / "candles.jsonl"
ARQ_LEDGER = DIR_B / "pvalues.jsonl"
DIR_ANCORAS = DIR_B / "ancoras"
URL_CANDLES = ("https://api.exchange.coinbase.com/products/ETH-USD/candles")

GRADE = 300
TRAILING = 300
EXPIRACAO_S = 900
PAYOUT = 0.80
ALVO_N_EFF = 2551
TETO_MESES = 18
MARCOS = [(638, 3.755), (1276, 2.545), (1913, 2.020), (2551, 1.725)]
P0 = 1 / 1.8  # breakeven p_cond a payout 0,80 (V2 §7.1)
GENESIS = "0" * 64
LIMITE_DESVIO_RELOGIO_S = 1.0  # V2 §6.2: desvio de relógio < 1 s
CONFIRMACOES_RETORNO_RELOGIO = 2  # sondagens boas seguidas p/ desbloquear
INTERVALO_REGISTRO_RELOGIO_S = 3600  # registro periódico do desvio
SIMBOLO = "ETH-USD"  # símbolo do produto Coinbase e do motor
# Assentamento de candle: medido em 11/12/2026 que candles buscados
# poucos segundos/minutos após o fechamento podem vir incompletos
# do provedor/CDN (volume parcial, close pré-final e até placeholder
# volume zero com OHLC plano), revisados minutos depois. Congelar a
# primeira leitura envenena a janela trailing (volume zero ⇒
# AGUARDAR por qualidade por 5 h) e o preço de expiração. Por isso
# um candle só é armazenado/usado SETTLE_S após o seu fechamento, e
# toda busca leva cache-bust (a resposta do endpoint tem
# Cache-Control max-age=300 no CDN). A grade t é decidida em
# t+60+SETTLE_S, ainda muito antes da expiração (t+960) e com a
# mesma janela trailing: nenhum dado posterior a t entra no sinal.
SETTLE_S = 180
MARGEM_ALERTA_RELOGIO_S = 0.95  # alerta de margem baixa (sem mudar limite)


def iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), default=str)


def _fsync_dir(path: Path) -> None:
    """Persiste a entrada de diretório (criação/renomeação) em disco."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


# ---------------------------------------------------------------- relógio
def calcular_offset_ntp(dados: bytes, t0: float, t3: float):
    """Offset local−servidor de um pacote NTP de resposta (puro)."""
    if len(dados) < 48:
        return None
    def _ts(inicio: int) -> float:
        seg, frac = struct.unpack("!II", dados[inicio:inicio + 8])
        return seg - 2208988800 + frac / 2**32  # epoch NTP -> Unix
    t1, t2 = _ts(32), _ts(40)  # recebimento e transmissão no servidor
    if t1 <= 0 or t2 <= 0:
        return None
    offset_servidor = ((t1 - t0) + (t2 - t3)) / 2  # servidor − local
    return -offset_servidor  # local − servidor


def sondar_ntp(servidor: str = "pool.ntp.org", timeout: float = 3.0,
               porta: int = 123):
    """Offset (relógio local − NTP) em segundos, ou None se falhar.

    Cliente NTP mínimo (UDP/123, sem dependências). Nesta VM o UDP
    de saída pode estar bloqueado e o kernel marca STA_UNSYNC; por
    isso a sonda padrão tem alternativa HTTPS (abaixo).
    """
    pacote = bytearray(48)
    pacote[0] = 0x23  # LI=0, VN=4, Mode=3 (cliente)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            t0 = time.time()
            sock.sendto(bytes(pacote), (servidor, porta))
            dados, _ = sock.recvfrom(48)
            t3 = time.time()
    except OSError:
        return None
    return calcular_offset_ntp(dados, t0, t3)


URL_TEMPO_COINBASE = "https://api.exchange.coinbase.com/time"

_SESSAO_TEMPO = None  # sessão HTTPS reutilizada entre sondagens


def _sessao_tempo():
    global _SESSAO_TEMPO
    if _SESSAO_TEMPO is None:
        import requests
        _SESSAO_TEMPO = requests.Session()
    return _SESSAO_TEMPO


def sondar_tempo_coinbase(timeout: float = 5.0, buscar=None,
                          relogio=None, amostras: int = 5):
    """Offset local − servidor via GET /time da Coinbase (HTTPS).

    É a mesma fonte dos candles de referência; o epoch retornado tem
    fração de segundo e cada amostra é corrigida por metade do RTT.

    Correção de viés de medição (diagnóstico de 11/12/2026,
    docs/FASE5_DIAGNOSTICO_RELOGIO.md): neste ambiente todo HTTPS
    sai por proxy de egress; uma conexão nova a cada sondagem põe
    CONNECT do proxy + handshake TLS + abertura da conexão do proxy
    à origem ANTES do carimbo do servidor, e a correção por metade
    do RTT total subestima o offset em ~0,15–0,25 s (viés negativo
    medido). Por isso: (1) a sessão HTTPS é reutilizada entre
    sondagens (keep-alive, sem setup no RTT); (2) cada sondagem
    coleta `amostras` medições e usa a mediana dos offsets da
    metade de menor RTT — amostras com espera pré-carimbo têm RTT
    maior e offset mais negativo (inclinação medida ≈ −1/2) e são
    descartadas; (3) se o menor RTT passar de 1 s, a medição não
    tem precisão para o limite de 1 s e o offset é desconhecido
    (None ⇒ decisões bloqueadas, como manda o desenho). O limite
    de 1 s e o critério de bloqueio não mudam.
    `buscar`/`relogio` injetáveis para teste sem rede.
    """
    relogio = relogio or time.time
    if buscar is None:
        def buscar():
            resp = _sessao_tempo().get(URL_TEMPO_COINBASE,
                                       timeout=timeout)
            resp.raise_for_status()
            return resp.json()
    pares = []  # (rtt, offset)
    for _ in range(max(1, amostras)):
        try:
            t0 = relogio()
            dados = buscar()
            t3 = relogio()
            servidor = float(dados["epoch"])
        except Exception:
            continue
        pares.append((t3 - t0, (t0 + t3) / 2 - servidor))
    if len(pares) < 3:
        return None
    pares.sort()
    if pares[0][0] > 1.0:
        return None
    metade = pares[:max(3, (len(pares) + 1) // 2)]
    return statistics.median(offset for _rtt, offset in metade)


def sonda_padrao() -> dict:
    """NTP primeiro; HTTPS /time da Coinbase como alternativa."""
    offset = sondar_ntp()
    if offset is not None:
        return {"offset_s": offset, "fonte": "ntp"}
    offset = sondar_tempo_coinbase()
    if offset is not None:
        return {"offset_s": offset, "fonte": "coinbase_https_time"}
    return {"offset_s": None, "fonte": None}


def kernel_sincronizado():
    """Flag STA_UNSYNC do kernel via adjtimex; None se indisponível."""
    try:
        import ctypes
        class Timex(ctypes.Structure):
            _fields_ = [("modes", ctypes.c_uint), ("offset", ctypes.c_long),
                        ("freq", ctypes.c_long), ("maxerror", ctypes.c_long),
                        ("esterror", ctypes.c_long), ("status", ctypes.c_int),
                        ("constant", ctypes.c_long),
                        ("precision", ctypes.c_long),
                        ("tolerance", ctypes.c_long),
                        ("time_sec", ctypes.c_long),
                        ("time_usec", ctypes.c_long), ("tick", ctypes.c_long),
                        ("ppsfreq", ctypes.c_long), ("jitter", ctypes.c_long),
                        ("shift", ctypes.c_int), ("stabil", ctypes.c_long),
                        ("jitcnt", ctypes.c_long), ("calcnt", ctypes.c_long),
                        ("errcnt", ctypes.c_long), ("stbcnt", ctypes.c_long),
                        ("tai", ctypes.c_int),
                        ("_pad", ctypes.c_int * 11)]
        libc = ctypes.CDLL("libc.so.6", use_errno=True)
        tx = Timex()
        if libc.adjtimex(ctypes.byref(tx)) < 0:
            return None
        return not bool(tx.status & 0x0040)  # STA_UNSYNC
    except Exception:
        return None


class MonitorRelogio:
    """Bloqueia decisões com desvio >= 1 s ou desvio desconhecido.

    `sonda` injetável: callable() -> offset em segundos (local −
    fonte), dict {"offset_s", "fonte"} ou None. Em produção,
    sonda_padrao (NTP, com alternativa HTTPS /time da Coinbase).
    Retorno à operação só após CONFIRMACOES_RETORNO_RELOGIO
    sondagens seguidas abaixo do limite (sincronização confirmada,
    não uma leitura isolada).
    """

    def __init__(self, sonda=None,
                 limite: float = LIMITE_DESVIO_RELOGIO_S,
                 confirmacoes: int = CONFIRMACOES_RETORNO_RELOGIO):
        self.sonda = sonda or sonda_padrao
        self.limite = limite
        self.confirmacoes = confirmacoes
        self.bloqueado = False
        self._boas_seguidas = 0
        self.ultimo_offset = None
        self.ultima_fonte = None
        self.ultima_sondagem = None

    def verificar(self, agora: float) -> dict:
        try:
            bruto = self.sonda()
        except Exception:
            bruto = None
        if isinstance(bruto, dict):
            offset, fonte = bruto.get("offset_s"), bruto.get("fonte")
        else:
            offset, fonte = bruto, "injetada"
        self.ultimo_offset = offset
        self.ultima_fonte = fonte
        self.ultima_sondagem = agora
        dentro = offset is not None and abs(offset) < self.limite
        transicao = None
        if dentro:
            self._boas_seguidas += 1
            if self.bloqueado and \
                    self._boas_seguidas >= self.confirmacoes:
                self.bloqueado = False
                transicao = "relogio_sincronizado_operacao_retomada"
        else:
            self._boas_seguidas = 0
            if not self.bloqueado:
                self.bloqueado = True
                transicao = "relogio_fora_do_limite_decisoes_bloqueadas"
        return {"offset_s": offset, "fonte": fonte,
                "limite_s": self.limite,
                "dentro_do_limite": dentro, "bloqueado": self.bloqueado,
                "boas_seguidas": self._boas_seguidas,
                "kernel_sincronizado": kernel_sincronizado(),
                "transicao": transicao}


# ---------------------------------------------------------------- registry
class RegistryB:
    """Append-only JSONL com hash-chain (mesmo esquema de binary.registry).

    Robustez operacional:
    - append sob trava exclusiva, com releitura da cauda: CLI de
      âncora/status ao lado do serviço não gera seq duplicado;
    - escrita interrompida (kill no meio do append) deixa cauda
      parcial sem newline: detectada na leitura, posta em quarentena
      (arquivo .corrompido-*) e truncada somente no próximo append,
      com evento de qualidade registrado — nunca aceita como válida;
    - corrupção no meio da cadeia (hash/seq/prev_hash) faz append e
      inicialização recusarem sem escrever nada;
    - fsync do arquivo e do diretório a cada append.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._seq, self._last, self._size = 0, GENESIS, 0
        self._cauda_parcial = None  # bytes sem newline no fim
        self._erros_cadeia: list = []
        self._scan_completo()

    # ---- leitura/validação
    def _scan_completo(self):
        self._seq, self._last, self._size = 0, GENESIS, 0
        self._cauda_parcial = None
        self._erros_cadeia = []
        if not self.path.exists():
            return
        dados = self.path.read_bytes()
        if dados and not dados.endswith(b"\n"):
            corte = dados.rfind(b"\n") + 1
            self._cauda_parcial = dados[corte:]
            dados = dados[:corte]
        prev = GENESIS
        for i, linha in enumerate(dados.decode("utf-8", "replace")
                                  .splitlines()):
            if not linha.strip():
                continue
            try:
                reg = json.loads(linha)
            except json.JSONDecodeError as exc:
                self._erros_cadeia.append(f"linha {i}: JSON inválido ({exc})")
                continue
            if reg.get("seq") != i:
                self._erros_cadeia.append(f"seq {reg.get('seq')} != {i}")
            if reg.get("prev_hash") != prev:
                self._erros_cadeia.append(f"seq {i}: prev_hash não encadeia")
            corpo = {k: reg.get(k)
                     for k in ("seq", "type", "payload", "prev_hash")}
            digest = hashlib.sha256(
                (str(reg.get("prev_hash")) + _canon(corpo)).encode()
            ).hexdigest()
            if digest != reg.get("hash"):
                self._erros_cadeia.append(f"seq {i}: hash não confere")
            prev = str(reg.get("hash"))
            self._seq = i + 1
            self._last = prev
        self._size = len(dados)

    def _refresh_locked(self):
        """Atualiza seq/last sob a trava, lendo só o que cresceu."""
        if not self.path.exists():
            if self._size or self._seq:
                self._erros_cadeia = ["registry desapareceu"]
            return
        tamanho = self.path.stat().st_size
        esperado = self._size + (len(self._cauda_parcial or b""))
        if tamanho == esperado:
            return
        if tamanho < esperado:
            self._scan_completo()
            if not self._erros_cadeia and self._cauda_parcial is None:
                self._erros_cadeia = ["registry encolheu sem explicação"]
            return
        with self.path.open("rb") as fh:
            fh.seek(self._size)
            novo = fh.read()
        if novo and not novo.endswith(b"\n"):
            corte = novo.rfind(b"\n") + 1
            self._cauda_parcial = novo[corte:]
            novo = novo[:corte]
        else:
            self._cauda_parcial = None
        for linha in novo.decode("utf-8", "replace").splitlines():
            if not linha.strip():
                continue
            try:
                reg = json.loads(linha)
            except json.JSONDecodeError as exc:
                self._erros_cadeia.append(f"JSON inválido na cauda ({exc})")
                continue
            if reg.get("seq") != self._seq or \
                    reg.get("prev_hash") != self._last:
                self._erros_cadeia.append(
                    f"cauda não encadeia: seq {reg.get('seq')} "
                    f"esperado {self._seq}")
            corpo = {k: reg.get(k)
                     for k in ("seq", "type", "payload", "prev_hash")}
            digest = hashlib.sha256(
                (str(reg.get("prev_hash")) + _canon(corpo)).encode()
            ).hexdigest()
            if digest != reg.get("hash"):
                self._erros_cadeia.append(
                    f"seq {reg.get('seq')}: hash não confere")
            self._seq = int(reg.get("seq", self._seq)) + 1
            self._last = str(reg.get("hash"))
        self._size += len(novo)

    def _quarentenar_cauda_locked(self) -> dict | None:
        if not self._cauda_parcial:
            return None
        carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        quarentena = self.path.with_name(
            f"{self.path.name}.corrompido-{carimbo}-{os.getpid()}")
        quarentena.write_bytes(self._cauda_parcial)
        with quarentena.open("ab") as fh:
            fh.flush()
            os.fsync(fh.fileno())
        with self.path.open("r+b") as fh:
            fh.truncate(self._size)
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.path.parent)
        info = {"arquivo_quarentena": quarentena.name,
                "bytes_descartados": len(self._cauda_parcial),
                "seq_preservado": self._seq}
        self._cauda_parcial = None
        return info

    def append(self, tipo: str, payload: dict) -> dict:
        import fcntl
        lock_path = self.path.with_suffix(".lock")
        with lock_path.open("a+") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            self._refresh_locked()
            if self._erros_cadeia:
                raise RuntimeError(
                    f"registry com cadeia inválida, append recusado: "
                    f"{self._erros_cadeia}")
            recuperacao = self._quarentenar_cauda_locked()
            if recuperacao is not None:
                self._append_locked("qualidade", {
                    "evento": "cauda_parcial_quarentenada",
                    **recuperacao,
                    "registrado_em": iso(time.time())})
            return self._append_locked(tipo, payload)

    def _append_locked(self, tipo: str, payload: dict) -> dict:
        corpo = {"seq": self._seq, "type": tipo, "payload": payload,
                 "prev_hash": self._last}
        digest = hashlib.sha256(
            (self._last + _canon(corpo)).encode()).hexdigest()
        reg = dict(corpo, hash=digest, record_id=f"{tipo[:3]}-{digest[:16]}")
        linha = (_canon(reg) + "\n").encode()
        with self.path.open("ab") as fh:
            fh.write(linha)
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.path.parent)
        self._seq += 1
        self._last = digest
        self._size += len(linha)
        return reg

    def read_all(self) -> list:
        """Registros completos, com cache incremental por offset.

        O registry é append-only e cresce por ~10 meses; reler e
        reparsear o arquivo inteiro a cada ciclo (estado() é chamado
        várias vezes por ciclo) degradaria quadraticamente. O cache
        guarda os registros já parseados e o offset em bytes; só o
        trecho novo completo é parseado. Encolhimento ou cauda
        parcial força reparse completo do prefixo válido.
        """
        if not self.path.exists():
            self._cache_regs, self._cache_offset = [], 0
            return []
        tamanho = self.path.stat().st_size
        cache = getattr(self, "_cache_regs", None)
        offset = getattr(self, "_cache_offset", 0)
        if cache is not None and tamanho == offset:
            return list(cache)
        if cache is None or tamanho < offset:
            cache, offset = [], 0
        with self.path.open("rb") as fh:
            fh.seek(offset)
            dados = fh.read()
        if dados and not dados.endswith(b"\n"):
            dados = dados[:dados.rfind(b"\n") + 1]
        novos = [json.loads(l) for l in
                 dados.decode("utf-8", "replace").splitlines() if l.strip()]
        self._cache_regs = cache + novos
        self._cache_offset = offset + len(dados)
        return list(self._cache_regs)

    def verify(self) -> dict:
        fresco = RegistryB.__new__(RegistryB)
        fresco.path = self.path
        fresco._scan_completo()
        erros = list(fresco._erros_cadeia)
        if fresco._cauda_parcial:
            erros.append(
                f"cauda parcial de {len(fresco._cauda_parcial)} bytes "
                f"sem newline (escrita interrompida?)")
        return {"ok": not erros, "erros": erros,
                "n_records": fresco._seq,
                "hash_final": fresco._last if fresco._seq else GENESIS,
                "cauda_parcial_bytes": len(fresco._cauda_parcial or b"")}

    def verificar_ancoras(self, dir_ancoras: Path) -> dict:
        """Confere cada âncora contra o prefixo correspondente."""
        regs = self.read_all()
        resultados, ok = [], True
        if Path(dir_ancoras).exists():
            for arq in sorted(Path(dir_ancoras).glob("*.json")):
                try:
                    anc = json.loads(arq.read_text(encoding="utf-8"))
                    n, h = int(anc["n_records"]), str(anc["hash_final"])
                    confere = (n <= len(regs) and
                               (regs[n - 1]["hash"] == h if n else
                                h == GENESIS))
                except Exception as exc:
                    confere, n, h = False, None, f"erro: {exc}"
                ok = ok and confere
                resultados.append({"arquivo": arq.name, "n_records": n,
                                   "hash_final": h, "confere": confere})
        return {"ok": ok, "ancoras": resultados,
                "n_records_registry": len(regs)}


# ---------------------------------------------------------------- estimador
def treinar_estimador() -> ProbabilityEstimator:
    """Treino só com outcomes anteriores ao forward (V2 §1.4).

    Etapa A (sinais.csv) + 45 dias da Fase 4 (storage/binary_m1),
    nessa ordem. Sem recalibração durante o forward.
    """
    outcomes = []
    arq_a = ROOT / "storage" / "fase5" / "etapa_a" / "sinais.csv"
    if arq_a.exists():
        with arq_a.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                outcomes.append(LabeledOutcome(
                    direction=int(r["direcao"]),
                    strength_bucket=strength_bucket(float(r["forca"])),
                    win=r["resultado"] == "win",
                    tie=r["resultado"] == "tie",
                    strategy="mean_reversion_bollinger_rsi",
                    ts=int(r["t_entrada"])))
    arq_f4 = ROOT / "storage" / "binary_m1" / "ETH_1m.csv"
    if arq_f4.exists():
        linhas = []
        with arq_f4.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                ts = int(datetime.strptime(
                    r["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
                        tzinfo=timezone.utc).timestamp())
                linhas.append((ts, float(r["open"]), float(r["high"]),
                               float(r["low"]), float(r["close"]),
                               float(r["volume"])))
        por_ts = {r[0]: r for r in linhas}
        est = MeanReversionBollingerRsi(20, 2.0, 14, 30.0, 70.0)
        if linhas:
            t = linhas[0][0] + (TRAILING - 1) * 60
            t -= t % GRADE
            while t + 960 <= linhas[-1][0] + 60:
                janela_ts = range(t - (TRAILING - 1) * 60, t + 1, 60)
                trecho = range(t + 60, t + 901, 60)
                if all(ts in por_ts and por_ts[ts][5] != 0
                       for ts in list(janela_ts) + list(trecho)):
                    janela = [Candle(SIMBOLO, ts, por_ts[ts][1], por_ts[ts][2],
                                     por_ts[ts][3], por_ts[ts][4],
                                     por_ts[ts][5], "coinbase")
                              for ts in janela_ts]
                    sig = est.evaluate(janela)
                    if sig.direction != 0:
                        entrada, exp = por_ts[t + 60][1], por_ts[t + 900][4]
                        mercado = (1 if exp > entrada
                                   else -1 if exp < entrada else 0)
                        outcomes.append(LabeledOutcome(
                            direction=int(sig.direction),
                            strength_bucket=strength_bucket(sig.strength),
                            win=mercado == sig.direction,
                            tie=mercado == 0,
                            strategy="mean_reversion_bollinger_rsi",
                            ts=t + 60))
                t += GRADE
    est = ProbabilityEstimator(min_n_eff=30.0, overlap_divisor=1.11, z=1.96)
    est.fit(outcomes, train_period="etapa_a_2023-11-05_2025-11-05+"
                                   "fase4_45d_2026-10-27_2026-12-11")
    return est


# ---------------------------------------------------------------- marcos
def estatistica_marco(sinais_decisivos: list) -> dict:
    """Z sequencial da V2 §7.1 sobre sinais primários decisivos."""
    n_eff = effective_n_from_entry_times(
        [s["t_entrada"] for s in sinais_decisivos], 15)
    wins = sum(1 for s in sinais_decisivos if s["resultado"] == "win")
    n = len(sinais_decisivos)
    p_hat = wins / n if n else 0.0
    z = ((p_hat - P0) / math.sqrt(P0 * (1 - P0) / n_eff)
         if n_eff > 0 else 0.0)
    return {"n_bruto_decisivo": n, "wins": wins, "p_cond": p_hat,
            "n_eff": n_eff, "z": z,
            "ev_ref_aprox": 1.8 * p_hat - 1 if n else None}


def poder_condicional(z: float, fracao: float) -> float:
    """CP sob tendência observada (movimento browniano, V2 §7.4)."""
    if not 0 < fracao < 1:
        raise ValueError("fracao fora de (0,1)")
    b_t = z * math.sqrt(fracao)
    theta = b_t / fracao
    arg = (MARCOS[-1][1] - b_t - theta * (1 - fracao)) / math.sqrt(
        1 - fracao)
    return 0.5 * math.erfc(arg / math.sqrt(2))


def avaliar_marco(stats: dict, marco_idx: int) -> dict:
    alvo, fronteira = MARCOS[marco_idx]
    fracao = alvo / ALVO_N_EFF
    cp = (poder_condicional(stats["z"], fracao)
          if marco_idx in (1, 2) else None)
    if stats["z"] >= fronteira:
        desfecho = "parada_eficacia_referencia"
    elif cp is not None and cp < 0.10:
        desfecho = "parada_futilidade"
    elif marco_idx == len(MARCOS) - 1:
        desfecho = "fecha_sem_eficacia"
    else:
        desfecho = "continua"
    return {"marco_n_eff": alvo, "fronteira_z": fronteira,
            "fracao_informacao": fracao, "poder_condicional": cp,
            "desfecho": desfecho, **stats}


# ---------------------------------------------------------------- serviço
class ServicoEtapaB:
    def __init__(self, dir_b: Path = DIR_B, feed=None, relogio=None,
                 monitor_relogio: MonitorRelogio | None = None,
                 settle_s: int = SETTLE_S, treinar=None):
        self.dir = Path(dir_b)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.registry = RegistryB(self.dir / "registry.jsonl")
        self.arq_candles = self.dir / "candles.jsonl"
        self.feed = feed            # callable(inicio, fim) -> list[dict]
        self.relogio = relogio or time.time
        # Monitor de relógio: injetado nos testes; em run() é criado
        # com sonda NTP real se não for fornecido.
        self.monitor_relogio = monitor_relogio
        self.settle_s = settle_s
        self._treinar = treinar or treinar_estimador
        self._ultimo_registro_relogio = None
        self._ultimo_alerta_margem = None
        self._ultimo_alerta_disco = None
        self._trava_instancia_fh = None
        self._sessao_candles = None
        self.candles: dict[int, dict] = {}
        self._carregar_candles()
        self.estrategia = MeanReversionBollingerRsi(20, 2.0, 14, 30.0, 70.0)
        # Motor preguiçoso: comandos de leitura (status/verify/ancora)
        # não pagam o treino (~30 s) nem falham se o treino falhar;
        # iniciar() constrói explicitamente antes da primeira grade.
        self._motor = None
        # Conflitos de candle já reportados (não repetir o evento a
        # cada ciclo por ~10 meses; um registro por timestamp).
        self._conflitos_reportados = set()
        for r in self.registry.read_all():
            if r["payload"].get("evento") == "candle_conflitante_ignorado":
                self._conflitos_reportados.update(
                    r["payload"].get("timestamps") or [])

    @property
    def motor(self) -> BinaryEngine:
        if self._motor is None:
            motor = BinaryEngine(probability_estimator=self._treinar())
            # Restaura o estado de risco do motor a partir dos
            # desfechos registrados: sem isto, cada reinício zerava
            # o histórico de resultados da decisão secundária.
            for r in self.registry.read_all():
                if r["type"] == "decisao":
                    dm = r["payload"].get("decisao_motor") or {}
                    if dm.get("decision") in ("CALL", "PUT"):
                        motor.risk_state.register_decision(
                            int(r["payload"]["t_decisao"]))
                elif r["type"] == "desfecho":
                    resultado = r["payload"].get("resultado_primario")
                    if resultado in ("win", "loss", "tie"):
                        motor.register_result(resultado == "win",
                                              tie=resultado == "tie")
            self._motor = motor
        return self._motor

    # ---- trava de instância única
    def adquirir_trava_instancia(self):
        """Uma só instância do serviço por diretório de dados."""
        if self._trava_instancia_fh is not None:
            return
        import fcntl
        fh = (self.dir / "servico.lock").open("a+")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            fh.close()
            raise RuntimeError(
                "outra instância da Etapa B já detém a trava de "
                f"{self.dir}; inicialização recusada")
        fh.seek(0)
        fh.truncate()
        fh.write(f"{os.getpid()}\n")
        fh.flush()
        os.fsync(fh.fileno())
        self._trava_instancia_fh = fh

    # ---- relógio
    def verificar_relogio(self, agora: float, forcar_registro=False) -> dict:
        """Sonda o desvio; registra transições e leitura periódica."""
        if self.monitor_relogio is None:
            return {"bloqueado": False, "offset_s": None,
                    "nota": "monitor não configurado (preparação/teste)"}
        resultado = self.monitor_relogio.verificar(agora)
        periodico = (self._ultimo_registro_relogio is None or
                     agora - self._ultimo_registro_relogio
                     >= INTERVALO_REGISTRO_RELOGIO_S)
        if resultado["transicao"] or periodico or forcar_registro:
            self.registry.append("qualidade", {
                "evento": resultado["transicao"] or "desvio_relogio",
                "offset_s": resultado["offset_s"],
                "fonte": resultado.get("fonte"),
                "limite_s": resultado["limite_s"],
                "bloqueado": resultado["bloqueado"],
                "kernel_sincronizado": resultado["kernel_sincronizado"],
                "registrado_em": iso(agora)})
            self._ultimo_registro_relogio = agora
        # Margem baixa sem bloqueio: alerta no máximo 1x/dia para a
        # verificação diária enxergar a deriva antes do bloqueio.
        # Não altera o limite de 1 s nem qualquer decisão.
        offset = resultado.get("offset_s")
        if (offset is not None and not resultado["bloqueado"]
                and abs(offset) >= MARGEM_ALERTA_RELOGIO_S
                and (self._ultimo_alerta_margem is None
                     or agora - self._ultimo_alerta_margem >= 86400)):
            self._ultimo_alerta_margem = agora
            self.registry.append("qualidade", {
                "evento": "margem_relogio_baixa",
                "offset_s": offset, "limite_s": resultado["limite_s"],
                "registrado_em": iso(agora)})
        return resultado

    # ---- persistência de candles (append-only, sem sobrescrever)
    def _carregar_candles(self):
        if self.arq_candles.exists():
            dados = self.arq_candles.read_bytes()
            if dados and not dados.endswith(b"\n"):
                # Cauda parcial de escrita interrompida: ignorada na
                # leitura e truncada no próximo registro de candles.
                dados = dados[:dados.rfind(b"\n") + 1]
            for linha in dados.decode("utf-8", "replace").splitlines():
                if linha.strip():
                    c = json.loads(linha)
                    self.candles[int(c["ts"])] = c

    def _truncar_cauda_candles(self, agora: float) -> None:
        """Quarentena cauda parcial lendo só o fim do arquivo.

        Ler candles.jsonl inteiro a cada ciclo degradaria com o
        crescimento de ~10 meses; basta o último bloco.
        """
        if not self.arq_candles.exists():
            return
        tamanho = self.arq_candles.stat().st_size
        if tamanho == 0:
            return
        with self.arq_candles.open("rb") as fh:
            fh.seek(max(0, tamanho - 65536))
            bloco = fh.read()
        if bloco.endswith(b"\n"):
            return
        corte_rel = bloco.rfind(b"\n") + 1
        if corte_rel == 0 and tamanho > len(bloco):
            dados = self.arq_candles.read_bytes()  # linha > 64 KiB
            corte = dados.rfind(b"\n") + 1
            parcial = dados[corte:]
        else:
            corte = tamanho - len(bloco) + corte_rel
            parcial = bloco[corte_rel:]
        quarentena = self.arq_candles.with_name(
            f"candles.jsonl.corrompido-"
            f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{os.getpid()}")
        quarentena.write_bytes(parcial)
        with self.arq_candles.open("r+b") as fh:
            fh.truncate(corte)
            fh.flush()
            os.fsync(fh.fileno())
        self.registry.append("qualidade", {
            "evento": "cauda_parcial_candles_quarentenada",
            "arquivo_quarentena": quarentena.name,
            "bytes_descartados": len(parcial),
            "registrado_em": iso(agora)})

    def registrar_candles(self, novos: list, agora: float) -> dict:
        """Armazena candles assentados; nunca sobrescreve.

        Candle ainda não assentado (fechou há menos de settle_s) é
        ignorado nesta chamada e buscado de novo depois: a primeira
        leitura logo após o fechamento pode vir incompleta do
        provedor/CDN (ver SETTLE_S). Conflito com candle já
        armazenado é reportado uma única vez por timestamp.
        """
        aceitos, conflitos, nao_assentados = 0, [], 0
        self._truncar_cauda_candles(agora)
        with self.arq_candles.open("a", encoding="utf-8") as fh:
            for c in novos:
                ts = int(c["ts"])
                if ts + 60 + self.settle_s > agora:
                    nao_assentados += 1
                    continue
                if ts in self.candles:
                    atual = self.candles[ts]
                    if any(float(atual[k]) != float(c[k]) for k in
                           ("open", "high", "low", "close", "volume")):
                        conflitos.append(ts)
                    continue
                reg = {"ts": ts, "open": float(c["open"]),
                       "high": float(c["high"]), "low": float(c["low"]),
                       "close": float(c["close"]),
                       "volume": float(c["volume"]),
                       "coletado_em": iso(agora)}
                fh.write(_canon(reg) + "\n")
                self.candles[ts] = reg
                aceitos += 1
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.dir)
        novos_conflitos = [ts for ts in conflitos
                           if ts not in self._conflitos_reportados]
        if novos_conflitos:
            self._conflitos_reportados.update(novos_conflitos)
            self.registry.append("qualidade", {
                "evento": "candle_conflitante_ignorado",
                "timestamps": novos_conflitos,
                "registrado_em": iso(agora)})
        return {"aceitos": aceitos, "conflitos": conflitos,
                "nao_assentados": nao_assentados}

    def corrigir_candles(self, assentados: list, agora: float) -> list:
        """Corrige candles armazenados jovens com valores assentados.

        Append-only: a linha original permanece em candles.jsonl e a
        correção é uma linha nova que a supersede na leitura (última
        vence), com evento de qualidade guardando antes/depois.
        Decisões já registradas não mudam; só grades futuras e
        desfechos ainda não reconciliados usam o valor corrigido.
        """
        corrigidos = []
        self._truncar_cauda_candles(agora)
        with self.arq_candles.open("a", encoding="utf-8") as fh:
            for c in assentados:
                ts = int(c["ts"])
                if ts not in self.candles:
                    continue
                if ts + 60 + self.settle_s > agora:
                    continue  # ainda não assentado: não corrigir
                atual = self.candles[ts]
                novo = {"ts": ts, "open": float(c["open"]),
                        "high": float(c["high"]), "low": float(c["low"]),
                        "close": float(c["close"]),
                        "volume": float(c["volume"]),
                        "coletado_em": iso(agora),
                        "correcao_de_coletado_em": atual["coletado_em"]}
                if all(atual[k] == novo[k] for k in
                       ("open", "high", "low", "close", "volume")):
                    # Revalidação sem diferença: linha nova marca o
                    # candle como conferido (não rebuscar todo ciclo).
                    novo.pop("correcao_de_coletado_em")
                    novo["revalidado_em"] = iso(agora)
                    fh.write(_canon(novo) + "\n")
                    self.candles[ts] = novo
                    continue
                fh.write(_canon(novo) + "\n")
                corrigidos.append({
                    "ts": ts,
                    "antes": {k: atual[k] for k in
                              ("open", "high", "low", "close", "volume")},
                    "depois": {k: novo[k] for k in
                               ("open", "high", "low", "close", "volume")}})
                self.candles[ts] = novo
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(self.dir)
        if corrigidos:
            self.registry.append("qualidade", {
                "evento": "candles_corrigidos_assentados",
                "corrigidos": corrigidos,
                "registrado_em": iso(agora)})
        return corrigidos

    def revalidar_candles_jovens(self, agora: float) -> list:
        """Rebusca e corrige candles coletados antes de assentar.

        Cobre os candles armazenados pela versão anterior (sem
        settle) e qualquer corrida residual. Com o settle ativo,
        nenhum candle novo entra jovem e isto vira no-op barato:
        só busca rede se houver candidato.
        """
        jovens = []
        for ts, c in self.candles.items():
            if ts < agora - 7 * 86400:
                continue  # fora de trailing/desfecho: sem efeito
            if c.get("correcao_de_coletado_em") or c.get("revalidado_em"):
                continue
            coletado = datetime.strptime(
                c["coletado_em"], "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=timezone.utc).timestamp()
            if coletado < ts + 60 + self.settle_s <= agora:
                jovens.append(ts)
        if not jovens:
            return []
        buscados = self.buscar_candles_coinbase(
            min(jovens), max(jovens) + 60)
        return self.corrigir_candles(
            [c for c in buscados if int(c["ts"]) in set(jovens)], agora)

    # ---- estado derivado do registry (retomada idempotente)
    def estado(self) -> dict:
        regs = self.registry.read_all()
        decisoes = {r["payload"]["t_grade"]: r for r in regs
                    if r["type"] == "decisao"}
        lacunas = {r["payload"]["t_grade"] for r in regs
                   if r["type"] == "lacuna"}
        desfechos = {r["payload"]["decision_id"] for r in regs
                     if r["type"] == "desfecho"}
        marcos = [r["payload"]["marco_n_eff"] for r in regs
                  if r["type"] == "marco"]
        paradas = [r for r in regs if r["type"] == "parada"]
        inicios = [r for r in regs if r["type"] == "inicio"]
        return {"decisoes": decisoes, "lacunas": lacunas,
                "desfechos": desfechos, "marcos": marcos,
                "paradas": paradas,
                "primeiro_inicio": (inicios[0]["payload"]["registrado_em"]
                                    if inicios else None)}

    def verificar_integridade(self) -> dict:
        hash_ok = comum.verificar_hash_congelamento()
        reg = self.registry.verify()
        return {"hash_congelamento": hash_ok, "registry": reg,
                "ok": bool(hash_ok["confere"] and reg["ok"])}

    def iniciar(self, agora: float) -> dict:
        self.adquirir_trava_instancia()
        integ = self.verificar_integridade()
        if not integ["registry"]["ok"] and \
                integ["registry"]["cauda_parcial_bytes"] and \
                len(integ["registry"]["erros"]) == 1:
            # Só cauda parcial: o append quarentena e registra o
            # evento; depois a cadeia precisa verificar limpa.
            self.registry.append("qualidade", {
                "evento": "recuperacao_cauda_parcial_na_inicializacao",
                "registrado_em": iso(agora)})
            integ = self.verificar_integridade()
        if not integ["registry"]["ok"]:
            # Cadeia inválida: recusa SEM escrever nada no registry.
            raise RuntimeError(
                f"integridade do registry falhou, inicialização "
                f"bloqueada sem escrita: {integ['registry']['erros']}")
        if not integ["hash_congelamento"]["confere"]:
            self.registry.append("parada", {
                "motivo": "dano_de_processo_hash_congelamento",
                "detalhe": integ["hash_congelamento"],
                "registrado_em": iso(agora)})
            raise RuntimeError(f"hash de congelamento diverge: {integ}")
        est = self.estado()
        if est["paradas"]:
            raise RuntimeError(
                "Etapa B já registrou parada "
                f"({est['paradas'][-1]['payload'].get('motivo')}); "
                "retomada exige auditoria e decisão registrada, "
                "nunca reinício automático")
        # Constrói o motor já na partida: falha de treino aparece
        # agora, não no meio de uma grade; e o estado de risco é
        # restaurado dos desfechos (ver propriedade motor).
        _ = self.motor
        tipo = "inicio" if est["primeiro_inicio"] is None else "retomada"
        reg = self.registry.append(tipo, {
            "registrado_em": iso(agora),
            "hash_congelamento": comum.HASH_CONGELAMENTO,
            "git_head": comum.git_head(),
            "n_records_registry": integ["registry"]["n_records"]})
        self.verificar_relogio(agora, forcar_registro=True)
        return reg

    # ---- decisão de um ponto da grade (t = abertura do último candle)
    def decidir_grade(self, t: int, agora: float) -> dict | None:
        est = self.estado()
        if t in est["decisoes"] or t in est["lacunas"]:
            return None  # idempotente: nunca duplicar
        relogio = self.verificar_relogio(agora)
        if relogio["bloqueado"]:
            # Desvio >= 1 s ou desconhecido: nenhum sinal; a grade
            # vira lacuna registrada com o desvio medido.
            return self.registry.append("lacuna", {
                "t_grade": t, "motivo": "relogio_fora_do_limite",
                "offset_s": relogio["offset_s"],
                "limite_s": relogio["limite_s"],
                "registrado_em": iso(agora)})
        janela_ts = list(range(t - (TRAILING - 1) * 60, t + 1, 60))
        faltantes = [ts for ts in janela_ts if ts not in self.candles]
        vol_zero = [ts for ts in janela_ts
                    if ts in self.candles and self.candles[ts]["volume"] == 0]
        motivos = []
        if faltantes:
            motivos.append(f"lacuna_janela:{len(faltantes)}")
        if vol_zero:
            motivos.append(f"volume_zero_janela:{len(vol_zero)}")
        sinal_primario = None
        decisao_motor = None
        if not motivos:
            janela = [Candle(SIMBOLO, ts, self.candles[ts]["open"],
                             self.candles[ts]["high"],
                             self.candles[ts]["low"],
                             self.candles[ts]["close"],
                             self.candles[ts]["volume"], "coinbase")
                      for ts in janela_ts]
            sig = self.estrategia.evaluate(janela)
            if sig.direction != 0:
                sinal_primario = {
                    "direcao": int(sig.direction),
                    "forca": float(sig.strength),
                    "features": {k: (float(v) if isinstance(
                        v, (int, float)) else str(v))
                        for k, v in sig.features.items()}}
            resultado = self.motor.decide(
                janela, payout=PAYOUT, now=t + 60, symbol=SIMBOLO)
            decisao_motor = decision_payload(resultado)
        payload = {
            "t_grade": t, "t_decisao": t + 60,
            "registrado_em": iso(agora),
            "antes_do_desfecho": agora < t + 960,
            "sinal_primario": sinal_primario,
            "decisao_motor": decisao_motor,
            "qualidade": "ok" if not motivos else "aguardar_qualidade",
            "motivos_qualidade": motivos,
            "payout_cenario": PAYOUT,
            "offset_relogio_s": relogio["offset_s"],
            "hash_congelamento": comum.HASH_CONGELAMENTO,
            "close_referencia_decisao": (
                self.candles[t]["close"] if t in self.candles else None),
        }
        if not payload["antes_do_desfecho"]:
            # Decisão tardia é dano de processo (V2 §7.4): registra como
            # lacuna, nunca como decisão válida retroativa.
            return self.registry.append("lacuna", {
                "t_grade": t, "motivo": "decisao_tardia_nao_tomada",
                "registrado_em": iso(agora)})
        return self.registry.append("decisao", payload)

    def registrar_lacunas(self, grades: list, agora: float,
                          motivo: str) -> int:
        est = self.estado()
        n = 0
        for t in grades:
            if t not in est["decisoes"] and t not in est["lacunas"]:
                self.registry.append("lacuna", {
                    "t_grade": t, "motivo": motivo,
                    "registrado_em": iso(agora)})
                n += 1
        return n

    # ---- reconciliação de desfechos vencidos
    def reconciliar(self, agora: float) -> int:
        est = self.estado()
        n = 0
        for t, reg in sorted(est["decisoes"].items()):
            if reg["record_id"] in est["desfechos"]:
                continue
            if agora < t + 960 + self.settle_s:
                continue  # expiração só com candle assentado
            entrada_c = self.candles.get(t + 60)
            exp_c = self.candles.get(t + 900)
            if entrada_c is None or exp_c is None:
                continue  # aguarda candle; lacuna vira qualidade mensal
            entrada, exp = entrada_c["open"], exp_c["close"]
            mercado = 1 if exp > entrada else -1 if exp < entrada else 0
            sinal = reg["payload"].get("sinal_primario")
            resultado = pnl = None
            if sinal:
                if mercado == 0:
                    resultado, pnl = "tie", 0.0
                elif sinal["direcao"] == mercado:
                    resultado, pnl = "win", PAYOUT
                else:
                    resultado, pnl = "loss", -1.0
            self.registry.append("desfecho", {
                "decision_id": reg["record_id"], "t_grade": t,
                "t_entrada": t + 60, "preco_entrada": entrada,
                "preco_expiracao": exp, "mercado": mercado,
                "resultado_primario": resultado, "pnl_primario": pnl,
                "registrado_em": iso(agora)})
            if sinal and resultado in ("win", "loss", "tie"):
                self.motor.register_result(resultado == "win",
                                           tie=resultado == "tie")
            n += 1
        return n

    def sinais_decisivos_reconciliados(self) -> list:
        regs = self.registry.read_all()
        decisoes = {r["record_id"]: r for r in regs
                    if r["type"] == "decisao"}
        saida = []
        for r in regs:
            if r["type"] != "desfecho":
                continue
            p = r["payload"]
            if p.get("resultado_primario") in ("win", "loss"):
                saida.append({"t_entrada": p["t_entrada"],
                              "resultado": p["resultado_primario"],
                              "decision_id": p["decision_id"],
                              "forca": decisoes[p["decision_id"]]["payload"]
                              ["sinal_primario"]["forca"]})
        return saida

    def verificar_marcos_e_paradas(self, agora: float) -> dict | None:
        est = self.estado()
        if est["paradas"]:
            return {"parado": True, "motivo": est["paradas"][-1]["payload"]}
        if est["primeiro_inicio"]:
            inicio = datetime.strptime(
                est["primeiro_inicio"], "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=timezone.utc)
            teto = inicio + timedelta(days=round(TETO_MESES * 365.25 / 12))
            if datetime.fromtimestamp(agora, timezone.utc) >= teto:
                reg = self.registry.append("parada", {
                    "motivo": "teto_18_meses_sem_poder",
                    "registrado_em": iso(agora)})
                return {"parado": True, "registro": reg}
        stats = estatistica_marco(self.sinais_decisivos_reconciliados())
        for idx, (alvo, _f) in enumerate(MARCOS):
            if alvo not in est["marcos"] and stats["n_eff"] >= alvo:
                avaliacao = avaliar_marco(stats, idx)
                avaliacao["registrado_em"] = iso(agora)
                self.registry.append("marco", avaliacao)
                self._registrar_pvalue_marco(avaliacao)
                if avaliacao["desfecho"] != "continua":
                    self.registry.append("parada", {
                        "motivo": avaliacao["desfecho"],
                        "marco_n_eff": alvo, "registrado_em": iso(agora)})
                    return {"parado": True, "marco": avaliacao}
                return {"parado": False, "marco": avaliacao}
        return None

    def _registrar_pvalue_marco(self, avaliacao: dict):
        from binary.stats import PValueLedger
        ledger = PValueLedger(str(self.dir / "pvalues.jsonl"))
        p_nominal = 0.5 * math.erfc(avaliacao["z"] / math.sqrt(2))
        ledger.append("fase5:etapa_b:eth_reversao_15min",
                      "z_sequencial_obrien_fleming", p_nominal,
                      context={"marco_n_eff": avaliacao["marco_n_eff"],
                               "z": avaliacao["z"],
                               "fronteira_z": avaliacao["fronteira_z"],
                               "hash_congelamento":
                                   comum.HASH_CONGELAMENTO})

    # ---- âncora semanal e relatório mensal (sem eficácia)
    def ancora(self, agora: float) -> dict:
        verif = self.registry.verify()
        if not verif["ok"]:
            raise RuntimeError(f"registry inválido: {verif['erros']}")
        dados = {"data": iso(agora), "n_records": verif["n_records"],
                 "hash_final": verif["hash_final"],
                 "hash_congelamento": comum.HASH_CONGELAMENTO,
                 "git_head": comum.git_head()}
        DIR_ANC = self.dir / "ancoras"
        DIR_ANC.mkdir(parents=True, exist_ok=True)
        nome = datetime.fromtimestamp(agora, timezone.utc).strftime(
            "%Y-%m-%d") + ".json"
        caminho = DIR_ANC / nome
        if caminho.exists():
            # Idempotência: crash entre escrever o arquivo e o
            # registro no registry não pode travar a âncora da
            # semana. Se o arquivo confere com o prefixo do
            # registry, completa o registro que faltar; se não
            # confere, recusa sem sobrescrever.
            existente = json.loads(caminho.read_text(encoding="utf-8"))
            conf = self.registry.verificar_ancoras(DIR_ANC)
            if not conf["ok"]:
                raise RuntimeError(
                    f"âncora {nome} existe mas não confere: {conf}")
            ja = [r for r in self.registry.read_all()
                  if r["type"] == "ancora"
                  and r["payload"].get("arquivo") == nome]
            if not ja:
                self.registry.append(
                    "ancora", {**existente, "arquivo": nome})
            return existente
        caminho.write_text(json.dumps(dados, indent=1), encoding="utf-8")
        with caminho.open("ab") as fh:
            fh.flush()
            os.fsync(fh.fileno())
        _fsync_dir(DIR_ANC)
        self.registry.append("ancora", {**dados, "arquivo": nome})
        return dados

    def relatorio_mensal(self, ano: int, mes: int) -> dict:
        """Qualidade/frequência/calibração descritiva. Sem eficácia."""
        ini = int(datetime(ano, mes, 1, tzinfo=timezone.utc).timestamp())
        fim = int((datetime(ano, mes, 1, tzinfo=timezone.utc)
                   + timedelta(days=32)).replace(day=1).timestamp())
        minutos_esperados = (fim - ini) // 60
        presentes = sum(1 for ts in self.candles if ini <= ts < fim)
        regs = self.registry.read_all()
        decisoes = [r for r in regs if r["type"] == "decisao"
                    and ini <= r["payload"]["t_grade"] < fim]
        lacunas = [r for r in regs if r["type"] == "lacuna"
                   and ini <= r["payload"]["t_grade"] < fim]
        sinais = [r for r in decisoes
                  if r["payload"].get("sinal_primario")]
        desfechos = {r["payload"]["decision_id"]: r["payload"]
                     for r in regs if r["type"] == "desfecho"}
        pares = []
        for r in sinais:
            d = desfechos.get(r["record_id"])
            prob = ((r["payload"].get("decisao_motor") or {})
                    .get("probability") or {})
            if d and d.get("resultado_primario") in ("win", "loss") \
                    and prob.get("p_win") is not None:
                pares.append((float(prob["p_win"]),
                              1.0 if d["resultado_primario"] == "win"
                              else 0.0))
        brier = (statistics.fmean((p - y) ** 2 for p, y in pares)
                 if pares else None)
        completude = presentes / minutos_esperados if minutos_esperados else 0
        return {
            "mes": f"{ano:04d}-{mes:02d}",
            "minutos_esperados": minutos_esperados,
            "minutos_presentes": presentes,
            "completude": completude,
            "qualidade_ok": completude >= 0.99,
            "mes_degradado": completude < 0.95,
            "decisoes_registradas": len(decisoes),
            "lacunas": len(lacunas),
            "lacunas_por_motivo": {
                motivo: sum(1 for r in lacunas
                            if r["payload"].get("motivo") == motivo)
                for motivo in sorted({r["payload"].get("motivo")
                                      for r in lacunas})},
            "sinais_primarios": len(sinais),
            "sinais_por_dia": len(sinais) / ((fim - ini) / 86400),
            "brier_descritivo": brier,
            "n_calibracao": len(pares),
            "nota": "sem estatística de eficácia fora dos marcos (V2 §7.2)",
        }

    # ---- loop ao vivo (só com autorização explícita)
    def buscar_candles_coinbase(self, inicio: int, fim: int) -> list:
        """Candles da Coinbase; falha de rede/HTTP nunca derruba o serviço.

        Timeout, erro HTTP ou 429 retornam os candles já obtidos
        nesta chamada (possivelmente nenhum) e registram evento de
        qualidade (throttle de 300 s). Os candles faltantes fazem a
        grade virar AGUARDAR por qualidade ou lacuna pelas regras
        existentes — nunca sinal fabricado (V2 §6.2). Defeito achado
        na partida real de 11/12/2026: ReadTimeout não tratado
        encerrava o processo e consumia reinícios do supervisor.
        """
        import requests
        saida, cursor = [], inicio
        if self._sessao_candles is None:
            self._sessao_candles = requests.Session()
        sessao = self._sessao_candles
        try:
            while cursor < fim:
                fim_chunk = min(cursor + 299 * 60, fim - 60)
                # Cache-bust: o endpoint responde com
                # Cache-Control max-age=300 no CDN; sem isto, uma
                # URL já buscada enquanto o candle formava volta
                # com o snapshot incompleto (medido 11/12/2026).
                resp = sessao.get(URL_CANDLES, params={
                    "granularity": 60,
                    "start": iso(cursor), "end": iso(fim_chunk),
                    "_": int(time.time() * 1000)},
                    timeout=30)
                if resp.status_code == 429:
                    raise requests.HTTPError("HTTP 429 Coinbase")
                resp.raise_for_status()
                for ts, low, high, open_, close, vol in resp.json():
                    saida.append({"ts": int(ts), "open": open_,
                                  "high": high, "low": low,
                                  "close": close, "volume": vol})
                cursor = fim_chunk + 60
                time.sleep(0.15)
        except (requests.RequestException, ValueError) as exc:
            agora = time.time()
            ultima = getattr(self, "_ultima_falha_coleta", 0.0)
            if agora - ultima >= 300:
                self._ultima_falha_coleta = agora
                try:
                    self.registry.append("qualidade", {
                        "evento": "falha_coleta_coinbase",
                        "erro": type(exc).__name__,
                        "detalhe": str(exc)[:200],
                        "candles_obtidos_na_chamada": len(saida),
                        "registrado_em": iso(agora)})
                except Exception:
                    pass  # registry íntegro é verificado na retomada
        return saida

    def run(self, max_ciclos: int | None = None) -> int:
        if self.monitor_relogio is None:
            self.monitor_relogio = MonitorRelogio()
        agora = self.relogio()
        self.iniciar(agora)
        agora = self.relogio()  # treino do motor pode levar ~30 s
        # Aquecimento: trailing completo antes da primeira grade futura.
        grade0 = int(agora // GRADE) * GRADE
        self.registrar_candles(
            self.buscar_candles_coinbase(grade0 - TRAILING * 60, grade0),
            agora)
        # Corrige candles jovens armazenados antes do settle existir.
        self.revalidar_candles_jovens(agora)
        ciclos = 0
        while max_ciclos is None or ciclos < max_ciclos:
            agora = self.relogio()
            # Grades vencidas desde a última decisão/lacuna conhecida.
            # A grade t só é decidida com o candle t assentado
            # (t+60+settle), ainda antes da expiração t+960.
            est = self.estado()
            conhecidas = list(est["decisoes"]) + list(est["lacunas"])
            ultima = max(conhecidas) if conhecidas else grade0 - GRADE
            t = ultima + GRADE
            lacunas_lote = []
            while t + 60 + self.settle_s <= agora:
                if agora >= t + 960:
                    lacunas_lote.append(t)
                else:
                    if lacunas_lote:
                        self.registrar_lacunas(
                            lacunas_lote, agora,
                            "servico_indisponivel_na_grade")
                        lacunas_lote = []
                    self.registrar_candles(
                        self.buscar_candles_coinbase(t - TRAILING * 60,
                                                     t + 60), agora)
                    self.revalidar_candles_jovens(agora)
                    self.decidir_grade(t, agora)
                t += GRADE
            if lacunas_lote:
                self.registrar_lacunas(
                    lacunas_lote, agora, "servico_indisponivel_na_grade")
            # Candles de desfecho: busca estreita só dos timestamps
            # que faltam ou foram coletados jovens, por decisão
            # pendente — janela limitada mesmo se um desfecho ficar
            # pendente por dias (antes a janela crescia sem teto).
            est = self.estado()
            pendentes = [t for t, r in est["decisoes"].items()
                         if r["record_id"] not in est["desfechos"]
                         and agora >= t + 960 + self.settle_s]
            for t in pendentes:
                faltam = [ts for ts in (t + 60, t + 900)
                          if ts not in self.candles]
                if faltam:
                    self.registrar_candles(
                        self.buscar_candles_coinbase(
                            min(faltam), max(faltam) + 60), agora)
            if pendentes:
                self.revalidar_candles_jovens(agora)
            self.reconciliar(agora)
            self.verificar_relogio(agora)
            self._verificar_disco(agora)
            parada = self.verificar_marcos_e_paradas(agora)
            if parada and parada.get("parado"):
                return 0
            ciclos += 1
            proxima = (int(agora // GRADE) + 1) * GRADE + 60 + self.settle_s
            time.sleep(max(1.0, min(60.0, proxima - self.relogio())))
        return 0

    def _verificar_disco(self, agora: float) -> None:
        """Alerta de disco baixo no máximo 1x/dia (qualidade)."""
        if (self._ultimo_alerta_disco is not None
                and agora - self._ultimo_alerta_disco < 86400):
            return
        try:
            livre = shutil.disk_usage(self.dir).free
        except OSError:
            return
        if livre < 5 * 1024**3:
            self._ultimo_alerta_disco = agora
            self.registry.append("qualidade", {
                "evento": "disco_baixo", "livre_bytes": livre,
                "registrado_em": iso(agora)})


# ---------------------------------------------------------------- backup
ARQUIVOS_BACKUP = ("registry.jsonl", "candles.jsonl", "pvalues.jsonl")


def fazer_backup(dir_b: Path, destino: Path) -> dict:
    """Cópia íntegra e conferível do estado da Etapa B.

    Destino precisa não existir ou estar vazio. O manifesto guarda
    SHA-256/tamanho de cada arquivo, seq/hash final do registry e a
    conferência das âncoras; restauração só aceita manifesto íntegro.
    """
    dir_b, destino = Path(dir_b), Path(destino)
    if destino.exists() and any(destino.iterdir()):
        raise RuntimeError(f"destino de backup não vazio: {destino}")
    registry = RegistryB(dir_b / "registry.jsonl")
    verif = registry.verify()
    if not verif["ok"]:
        raise RuntimeError(f"registry inválido, backup recusado: "
                           f"{verif['erros']}")
    ancoras = registry.verificar_ancoras(dir_b / "ancoras")
    if not ancoras["ok"]:
        raise RuntimeError(f"âncoras não conferem, backup recusado: "
                           f"{ancoras}")
    destino.mkdir(parents=True, exist_ok=True)
    arquivos = {}
    for nome in ARQUIVOS_BACKUP:
        origem = dir_b / nome
        if origem.exists():
            shutil.copyfile(origem, destino / nome)
            arquivos[nome] = {
                "sha256": comum.sha256_arquivo(destino / nome),
                "bytes": (destino / nome).stat().st_size}
    dir_anc = dir_b / "ancoras"
    if dir_anc.exists():
        (destino / "ancoras").mkdir(exist_ok=True)
        for arq in sorted(dir_anc.glob("*.json")):
            shutil.copyfile(arq, destino / "ancoras" / arq.name)
            arquivos[f"ancoras/{arq.name}"] = {
                "sha256": comum.sha256_arquivo(destino / "ancoras" / arq.name),
                "bytes": (destino / "ancoras" / arq.name).stat().st_size}
    manifesto = {"criado_em": iso(time.time()), "origem": str(dir_b),
                 "n_records_registry": verif["n_records"],
                 "hash_final_registry": verif["hash_final"],
                 "ancoras_conferem": ancoras["ok"], "arquivos": arquivos}
    (destino / "manifesto_backup.json").write_text(
        json.dumps(manifesto, indent=1), encoding="utf-8")
    for arq in destino.rglob("*"):
        if arq.is_file():
            with arq.open("ab") as fh:
                fh.flush()
                os.fsync(fh.fileno())
    _fsync_dir(destino)
    return manifesto


def restaurar_backup(origem: Path, dir_b: Path) -> dict:
    """Restaura somente em destino vazio e após conferir tudo."""
    origem, dir_b = Path(origem), Path(dir_b)
    if dir_b.exists() and any(dir_b.iterdir()):
        raise RuntimeError(f"destino de restauração não vazio: {dir_b}")
    manifesto = json.loads(
        (origem / "manifesto_backup.json").read_text(encoding="utf-8"))
    for nome, info in manifesto["arquivos"].items():
        arq = origem / nome
        if not arq.exists() or comum.sha256_arquivo(arq) != info["sha256"] \
                or arq.stat().st_size != info["bytes"]:
            raise RuntimeError(f"backup adulterado/incompleto: {nome}")
    registry = RegistryB(origem / "registry.jsonl")
    verif = registry.verify()
    if not verif["ok"] or \
            verif["n_records"] != manifesto["n_records_registry"] or \
            verif["hash_final"] != manifesto["hash_final_registry"]:
        raise RuntimeError(f"registry do backup não confere: {verif}")
    ancoras = registry.verificar_ancoras(origem / "ancoras")
    if not ancoras["ok"]:
        raise RuntimeError(f"âncoras do backup não conferem: {ancoras}")
    dir_b.mkdir(parents=True, exist_ok=True)
    for nome in manifesto["arquivos"]:
        destino = dir_b / nome
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem / nome, destino)
        with destino.open("ab") as fh:
            fh.flush()
            os.fsync(fh.fileno())
    _fsync_dir(dir_b)
    restaurado = RegistryB(dir_b / "registry.jsonl").verify()
    if not restaurado["ok"] or \
            restaurado["hash_final"] != manifesto["hash_final_registry"]:
        raise RuntimeError(f"restauração não verificou: {restaurado}")
    return {"restaurado_em": iso(time.time()),
            "n_records_registry": restaurado["n_records"],
            "hash_final_registry": restaurado["hash_final"],
            "ancoras_conferem": True}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", type=Path, default=DIR_B,
                    help="diretório de dados (padrão: storage/fase5/etapa_b)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--confirmo-autorizacao-kaua", action="store_true")
    sub.add_parser("status")
    sub.add_parser("verify")
    sub.add_parser("ancora")
    sub.add_parser("verificar-ancoras")
    sub.add_parser("relogio")
    p_bk = sub.add_parser("backup")
    p_bk.add_argument("destino", type=Path)
    p_rs = sub.add_parser("restaurar")
    p_rs.add_argument("origem", type=Path)
    p_mes = sub.add_parser("relatorio-mensal")
    p_mes.add_argument("ano", type=int)
    p_mes.add_argument("mes", type=int)
    args = ap.parse_args()
    if args.cmd == "run" and not args.confirmo_autorizacao_kaua:
        print("ERRO: Etapa B não autorizada. Aguardando autorização "
              "expressa do Kauã.", file=sys.stderr)
        return 2
    if args.cmd == "backup":
        print(json.dumps(fazer_backup(args.dir, args.destino), indent=1))
        return 0
    if args.cmd == "restaurar":
        print(json.dumps(restaurar_backup(args.origem, args.dir), indent=1))
        return 0
    if args.cmd == "relogio":
        monitor = MonitorRelogio()
        print(json.dumps(monitor.verificar(time.time()), indent=1))
        return 0
    servico = ServicoEtapaB(dir_b=args.dir)
    if args.cmd == "run":
        return servico.run()
    if args.cmd == "verify":
        print(json.dumps(servico.verificar_integridade(), indent=1))
        return 0
    if args.cmd == "verificar-ancoras":
        print(json.dumps(servico.registry.verificar_ancoras(
            servico.dir / "ancoras"), indent=1))
        return 0
    if args.cmd == "status":
        est = servico.estado()
        print(json.dumps({
            "decisoes": len(est["decisoes"]), "lacunas": len(est["lacunas"]),
            "desfechos": len(est["desfechos"]), "marcos": est["marcos"],
            "paradas": len(est["paradas"]),
            "primeiro_inicio": est["primeiro_inicio"],
            "candles": len(servico.candles)}, indent=1))
        return 0
    if args.cmd == "ancora":
        print(json.dumps(servico.ancora(time.time()), indent=1))
        return 0
    if args.cmd == "relatorio-mensal":
        print(json.dumps(servico.relatorio_mensal(args.ano, args.mes),
                         indent=1))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
