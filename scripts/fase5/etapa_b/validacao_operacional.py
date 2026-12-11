"""Validação operacional final da infraestrutura da Etapa B.

EXCLUSIVAMENTE ambiente isolado: diretórios temporários, dados
sintéticos, cópia descartável do registry, servidor NTP falso em
localhost. Nenhum forward real, nenhuma coleta, nenhum acesso ao
holdout ou à Olymp Trade, nenhum relógio real alterado.

Cobre: reinicialização simulada (kill -9 + retomada), substituição
de VM simulada (backup -> destruição -> restauração), duas
instâncias simultâneas, falha no meio da gravação (cauda parcial),
corrupção no meio da cadeia, âncoras, supervisor com reinício
automático e monitor de relógio com desvios de 0,5 s / 1 s / 2 s.

Uso: python3 scripts/fase5/etapa_b/validacao_operacional.py
"""
from __future__ import annotations

import json
import math
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import etapa_b as B  # noqa: E402
from binary.probability import ProbabilityEstimator  # noqa: E402

T0 = 1_800_000_000 - (1_800_000_000 % 300)
RESULTADOS = []


def registrar(nome: str, ok: bool, detalhe: str = ""):
    RESULTADOS.append((nome, ok, detalhe))
    print(f"[{'PASS' if ok else 'FAIL'}] {nome} {detalhe}")
    assert ok, f"{nome}: {detalhe}"


def candles(inicio: int, n: int, preco0: float = 2000.0):
    saida = []
    for i in range(n):
        preco = preco0 - i * 0.7 + 6 * math.sin(i / 9)
        saida.append({"ts": inicio + i * 60, "open": preco,
                      "high": preco + 1.5, "low": preco - 1.5,
                      "close": preco - 0.4, "volume": 10.0})
    return saida


def servico_rapido(dir_b: Path, **kw) -> B.ServicoEtapaB:
    # Estimador vazio: a validação é de infraestrutura, não do motor;
    # o treino real já foi exercitado em teste_sintetico_b.py.
    # settle_s=0: os fixtures sintéticos viajam no tempo e registram
    # candles "futuros"; o assentamento é testado à parte.
    kw.setdefault("settle_s", 0)
    kw.setdefault("treinar", lambda: ProbabilityEstimator())
    return B.ServicoEtapaB(dir_b=dir_b, **kw)


# ------------------------------------------------------------ filhos
def filho_servico(dir_b: str, grade_inicial: int, n_grades: int):
    """Serviço sintético: decide grades em sequência, relógio falso."""
    svc = servico_rapido(Path(dir_b))
    svc.iniciar(grade_inicial + 60)
    est = svc.estado()
    conhecidas = list(est["decisoes"]) + list(est["lacunas"])
    ultima = max(conhecidas) if conhecidas else grade_inicial - 300
    t = ultima + 300
    fim = grade_inicial + n_grades * 300
    while t < fim:
        agora = grade_inicial + 60 + (t - grade_inicial) + 1200
        if agora >= t + 960 and t < grade_inicial:
            svc.registrar_lacunas([t], agora, "servico_indisponivel_na_grade")
        else:
            svc.decidir_grade(t, t + 60)
        (Path(dir_b) / "heartbeat.txt").write_text(str(t))
        time.sleep(0.05)
        t += 300
    return 0


def filho_append(dir_b: str, n: int, rotulo: str):
    reg = B.RegistryB(Path(dir_b) / "registry.jsonl")
    for i in range(n):
        reg.append("qualidade", {"evento": rotulo, "i": i})
    return 0


def filho_instancia(dir_b: str):
    svc = servico_rapido(Path(dir_b))
    svc.iniciar(T0 + 60)
    (Path(dir_b) / "instancia_pronta.txt").write_text(str(os.getpid()))
    time.sleep(30)
    return 0


def rodar_filho(*args) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()),
         *[str(a) for a in args]],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def esperar_arquivo(caminho: Path, timeout=30.0):
    limite = time.time() + timeout
    while time.time() < limite:
        if caminho.exists():
            return True
        time.sleep(0.05)
    return False


# ------------------------------------------------------------ testes
def teste_reinicializacao(tmp: Path):
    dir_b = tmp / "reboot"
    svc = servico_rapido(dir_b)
    svc.registrar_candles(candles(T0 - 299 * 60, 300 + 200), T0 + 100000)
    filho = rodar_filho("filho-servico", dir_b, T0, 40)
    assert esperar_arquivo(dir_b / "heartbeat.txt")
    time.sleep(0.6)
    filho.kill()  # kill -9 no meio do serviço
    filho.wait()
    antes = B.RegistryB(dir_b / "registry.jsonl")
    regs_antes = antes.read_all()
    decisoes_antes = [r["payload"]["t_grade"] for r in regs_antes
                      if r["type"] == "decisao"]
    verif = antes.verify()
    registrar("reboot: cadeia íntegra após kill -9", verif["ok"],
              f"{verif['n_records']} registros, erros={verif['erros']}")
    # Retomada após "downtime" de 5 grades: viram lacunas registradas.
    retomada = T0 + 40 * 300
    filho2 = rodar_filho("filho-servico", dir_b, retomada, 5)
    saida, _ = filho2.communicate(timeout=60)
    assert filho2.returncode == 0, saida
    depois = B.RegistryB(dir_b / "registry.jsonl")
    regs = depois.read_all()
    decisoes = [r["payload"]["t_grade"] for r in regs
                if r["type"] == "decisao"]
    lacunas = [r["payload"]["t_grade"] for r in regs
               if r["type"] == "lacuna"]
    registrar("reboot: sem decisão duplicada",
              len(decisoes) == len(set(decisoes)),
              f"{len(decisoes)} decisões únicas")
    registrar("reboot: decisões anteriores preservadas",
              set(decisoes_antes) <= set(decisoes),
              f"{len(decisoes_antes)} antes, {len(decisoes)} depois")
    registrar("reboot: grades perdidas viraram lacunas",
              len(lacunas) >= 1, f"{len(lacunas)} lacunas")
    registrar("reboot: cadeia íntegra após retomada",
              depois.verify()["ok"])
    tipos = [r["type"] for r in regs]
    registrar("reboot: retomada registrada", "retomada" in tipos)


def teste_falha_gravacao(tmp: Path):
    for tentativa in range(5):
        dir_b = tmp / f"append{tentativa}"
        dir_b.mkdir(parents=True)
        filho = rodar_filho("filho-append", dir_b, 100000, "stress")
        time.sleep(0.25)
        filho.kill()
        filho.wait()
        reg = B.RegistryB(dir_b / "registry.jsonl")
        verif = reg.verify()
        # Aceitável: íntegro, ou só cauda parcial detectada.
        so_cauda = (not verif["erros"] or
                    (len(verif["erros"]) == 1 and
                     "cauda parcial" in verif["erros"][0]))
        assert so_cauda, verif
        n_antes = verif["n_records"]
        reg.append("qualidade", {"evento": "pos_recuperacao"})
        verif2 = B.RegistryB(dir_b / "registry.jsonl").verify()
        assert verif2["ok"], verif2
        seqs = [r["seq"] for r in
                B.RegistryB(dir_b / "registry.jsonl").read_all()]
        assert seqs == list(range(len(seqs))), seqs[:5]
        assert verif2["n_records"] >= n_antes + 1
    registrar("gravação: kill -9 no meio do append (5x) recupera "
              "sem seq duplicado nem registro parcial válido", True)
    # Cauda parcial fabricada deterministicamente.
    dir_b = tmp / "cauda"
    reg = B.RegistryB(dir_b / "registry.jsonl")
    reg.append("qualidade", {"evento": "a"})
    reg.append("qualidade", {"evento": "b"})
    with (dir_b / "registry.jsonl").open("ab") as fh:
        fh.write(b'{"seq": 2, "type": "decisao", "payl')  # sem newline
    reg2 = B.RegistryB(dir_b / "registry.jsonl")
    verif = reg2.verify()
    registrar("gravação: cauda parcial detectada, não aceita",
              not verif["ok"] and verif["cauda_parcial_bytes"] > 0
              and verif["n_records"] == 2, str(verif["erros"]))
    reg2.append("qualidade", {"evento": "c"})
    regs = B.RegistryB(dir_b / "registry.jsonl").read_all()
    eventos = [r["payload"].get("evento") for r in regs]
    registrar("gravação: quarentena registrada e seq preservado",
              "cauda_parcial_quarentenada" in eventos
              and [r["seq"] for r in regs] == list(range(len(regs)))
              and list(dir_b.glob("registry.jsonl.corrompido-*")),
              str(eventos))


def teste_corrupcao_e_instancias(tmp: Path):
    dir_b = tmp / "corrompido"
    svc = servico_rapido(dir_b)
    svc.iniciar(T0 + 60)
    svc.registry.append("qualidade", {"evento": "x"})
    linhas = (dir_b / "registry.jsonl").read_text().splitlines()
    adulterado = json.loads(linhas[0])
    adulterado["payload"]["registrado_em"] = "1970-01-01T00:00:00Z"
    linhas[0] = json.dumps(adulterado, sort_keys=True)
    (dir_b / "registry.jsonl").write_text("\n".join(linhas) + "\n")
    bytes_antes = (dir_b / "registry.jsonl").read_bytes()
    svc2 = servico_rapido(dir_b)
    try:
        svc2.iniciar(T0 + 120)
        recusou = False
    except RuntimeError:
        recusou = True
    registrar("integridade: corrupção no meio bloqueia inicialização "
              "sem escrever nada",
              recusou and (dir_b / "registry.jsonl").read_bytes()
              == bytes_antes)
    # Duas instâncias simultâneas: a segunda é recusada pela trava.
    dir_c = tmp / "instancias"
    servico_rapido(dir_c).registrar_candles(
        candles(T0 - 299 * 60, 316), T0 + 100000)
    f1 = rodar_filho("filho-instancia", dir_c)
    assert esperar_arquivo(dir_c / "instancia_pronta.txt")
    f2 = rodar_filho("filho-instancia", dir_c)
    saida2, _ = f2.communicate(timeout=60)
    registrar("instâncias: segunda instância simultânea recusada",
              f2.returncode != 0 and "trava" in saida2,
              saida2.strip().splitlines()[-1] if saida2.strip() else "")
    f1.kill()
    f1.wait()
    # Appends concorrentes de dois processos: seq único e encadeado.
    dir_d = tmp / "concorrente"
    dir_d.mkdir(parents=True)
    fa = rodar_filho("filho-append", dir_d, 200, "a")
    fb = rodar_filho("filho-append", dir_d, 200, "b")
    fa.communicate(timeout=120)
    fb.communicate(timeout=120)
    reg = B.RegistryB(dir_d / "registry.jsonl")
    seqs = [r["seq"] for r in reg.read_all()]
    registrar("instâncias: 400 appends concorrentes, seq 0..399 único",
              seqs == list(range(400)) and reg.verify()["ok"])


def teste_backup_substituicao(tmp: Path):
    dir_b = tmp / "vm_original"
    svc = servico_rapido(dir_b)
    svc.iniciar(T0 + 60)
    svc.registrar_candles(candles(T0 - 299 * 60, 316), T0 + 100000)
    svc.decidir_grade(T0, T0 + 60)
    svc.ancora(T0 + 4000)
    verif_antes = svc.registry.verify()
    backup = tmp / "backup"
    manifesto = B.fazer_backup(dir_b, backup)
    registrar("backup: manifesto com hash final e âncoras",
              manifesto["hash_final_registry"] == verif_antes["hash_final"]
              and manifesto["ancoras_conferem"])
    # Substituição completa: original destruído, restaura em dir novo.
    shutil.rmtree(dir_b)
    dir_novo = tmp / "vm_nova"
    restauracao = B.restaurar_backup(backup, dir_novo)
    svc_novo = servico_rapido(dir_novo)
    registrar("substituição VM: registros, seq e âncoras restaurados",
              restauracao["n_records_registry"]
              == verif_antes["n_records"]
              and svc_novo.registry.verify()["hash_final"]
              == verif_antes["hash_final"]
              and svc_novo.registry.verificar_ancoras(
                  dir_novo / "ancoras")["ok"])
    reg = svc_novo.iniciar(T0 + 7200)
    registrar("substituição VM: retomada continua a sequência",
              reg["seq"] == verif_antes["n_records"]
              and reg["type"] == "retomada")
    # Restauração sobre destino não vazio é recusada.
    try:
        B.restaurar_backup(backup, dir_novo)
        recusou = False
    except RuntimeError:
        recusou = True
    registrar("backup: restaurar sobre destino não vazio recusado", recusou)
    # Backup adulterado é recusado.
    backup_ruim = tmp / "backup_ruim"
    shutil.copytree(backup, backup_ruim)
    alvo = backup_ruim / "registry.jsonl"
    dados = bytearray(alvo.read_bytes())
    dados[len(dados) // 2] ^= 0x01
    alvo.write_bytes(bytes(dados))
    try:
        B.restaurar_backup(backup_ruim, tmp / "vm_ruim")
        recusou = False
    except RuntimeError:
        recusou = True
    registrar("backup: backup adulterado recusado na restauração", recusou)
    # Âncora adulterada é detectada.
    anc = next((dir_novo / "ancoras").glob("*.json"))
    dados_anc = json.loads(anc.read_text())
    dados_anc["hash_final"] = "f" * 64
    anc.write_text(json.dumps(dados_anc))
    registrar("âncoras: âncora adulterada detectada",
              not svc_novo.registry.verificar_ancoras(
                  dir_novo / "ancoras")["ok"])


def pacote_ntp(delta_s: float, t0: float) -> bytes:
    """Resposta NTP sintética: servidor adiantado de delta_s."""
    resp = bytearray(48)
    resp[0] = 0x24
    for inicio in (32, 40):
        agora = t0 + delta_s
        seg = int(agora) + 2208988800
        frac = int((agora - int(agora)) * 2**32)
        resp[inicio:inicio + 8] = struct.pack("!II", seg, frac)
    return bytes(resp)


def teste_relogio(tmp: Path):
    # Matemática do pacote NTP (pura, sem rede): servidor +0,5/+2 s.
    for delta, esperado in ((0.5, -0.5), (2.0, -2.0)):
        t0 = 1_800_000_000.0
        offset = B.calcular_offset_ntp(pacote_ntp(delta, t0), t0, t0)
        registrar(f"relógio: cálculo NTP mede desvio de {delta}s",
                  abs(offset - esperado) < 0.01, f"offset={offset:.3f}s")
    # Sonda HTTPS /time com transporte e relógio injetados (sem rede):
    # 5 amostras idênticas (RTT 0,2 s, servidor 2 s atrás do local).
    tempos = iter([1000.0, 1000.2] * 5)
    offset = B.sondar_tempo_coinbase(
        buscar=lambda: {"epoch": 998.1}, relogio=lambda: next(tempos))
    registrar("relógio: sonda HTTPS /time mede desvio de 2s",
              abs(offset - 2.0) < 0.01, f"offset={offset:.3f}s")
    # Viés pré-carimbo (diagnóstico 11/12/2026): espera antes do
    # carimbo do servidor infla o RTT e desloca o offset medido em
    # −espera/2. Offset verdadeiro −0,91 s; amostras limpas RTT
    # 0,17 s e amostras com espera pré-carimbo de 0,5 s (RTT 0,67 s,
    # offset aparente −1,16 s). A mediana da metade de menor RTT
    # deve recuperar ≈−0,91 s, não o valor viesado.
    amostras_sim = []  # (t0, t3, epoch_servidor)
    t = 2000.0
    for espera in (0.5, 0.0, 0.5, 0.0, 0.0):
        rtt = 0.17 + espera
        # carimbo no meio do trecho limpo, após a espera pré-carimbo
        servidor = t + espera + 0.085 + 0.91
        amostras_sim.append((t, t + rtt, servidor))
        t += 10.0
    tempos = iter([x for a in amostras_sim for x in (a[0], a[1])])
    epochs = iter([a[2] for a in amostras_sim])
    offset = B.sondar_tempo_coinbase(
        buscar=lambda: {"epoch": next(epochs)},
        relogio=lambda: next(tempos))
    registrar("relógio: sonda descarta viés pré-carimbo (proxy/TLS)",
              abs(offset - (-0.91)) < 0.01, f"offset={offset:.3f}s")
    # RTT mínimo acima de 1 s: sem precisão p/ o limite ⇒ None.
    tempos = iter([3000.0, 3002.0] * 5)
    offset = B.sondar_tempo_coinbase(
        buscar=lambda: {"epoch": 3000.0},
        relogio=lambda: next(tempos))
    registrar("relógio: RTT alto demais ⇒ offset desconhecido",
              offset is None, f"offset={offset}")
    # Ambiente: UDP de saída e sincronização do kernel nesta VM.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.sendto(b"x", ("127.0.0.1", 123))
        udp = "permitido"
    except OSError as exc:
        udp = f"bloqueado ({exc})"
    registrar("relógio: estado do ambiente registrado (UDP/kernel)",
              True, f"UDP {udp}; kernel_sincronizado="
              f"{B.kernel_sincronizado()}")
    # Bloqueio por desvio injetado: 0,5 opera; 1,0 e 2,0 bloqueiam.
    for offset_injetado, deve_bloquear in ((0.5, False), (1.0, True),
                                           (2.0, True), (None, True)):
        dir_b = tmp / f"relogio_{offset_injetado}"
        monitor = B.MonitorRelogio(sonda=lambda o=offset_injetado: o)
        svc = servico_rapido(dir_b, monitor_relogio=monitor)
        svc.iniciar(T0 + 60)
        svc.registrar_candles(candles(T0 - 299 * 60, 316), T0 + 100000)
        reg = svc.decidir_grade(T0, T0 + 60)
        if deve_bloquear:
            ok = reg["type"] == "lacuna" and \
                reg["payload"]["motivo"] == "relogio_fora_do_limite"
        else:
            ok = reg["type"] == "decisao"
        registrar(f"relógio: desvio {offset_injetado}s "
                  f"{'bloqueia' if deve_bloquear else 'permite'} decisão",
                  ok, f"registro={reg['type']}")
        eventos = [r["payload"].get("evento")
                   for r in svc.registry.read_all()
                   if r["type"] == "qualidade"]
        registrar(f"relógio: desvio {offset_injetado}s registrado",
                  any(e and "relogio" in e for e in eventos), str(eventos))
    # Retorno só após sincronização confirmada (2 sondagens boas).
    dir_b = tmp / "relogio_retorno"
    offsets = iter([2.0, 0.2, 0.2, 0.2])
    monitor = B.MonitorRelogio(sonda=lambda: next(offsets))
    svc = servico_rapido(dir_b, monitor_relogio=monitor)
    svc.registrar_candles(candles(T0 - 299 * 60, 316 + 600), T0 + 100000)
    r1 = svc.decidir_grade(T0, T0 + 60)          # 2,0 -> lacuna
    r2 = svc.decidir_grade(T0 + 300, T0 + 360)   # 0,2 (1ª boa) -> lacuna
    r3 = svc.decidir_grade(T0 + 600, T0 + 660)   # 0,2 (2ª boa) -> decide
    registrar("relógio: retorno só após sincronização confirmada",
              r1["type"] == "lacuna" and r2["type"] == "lacuna"
              and r3["type"] == "decisao",
              f"{r1['type']}/{r2['type']}/{r3['type']}")


def teste_supervisor(tmp: Path):
    dir_b = tmp / "supervisor"
    dir_b.mkdir(parents=True)
    marcador = tmp / "supervisor_marcador.txt"
    filho = tmp / "filho_supervisor.sh"
    filho.write_text(
        "#!/usr/bin/env bash\n"
        f"if [ ! -f {marcador} ]; then touch {marcador}; exit 1; fi\n"
        f"echo ok >> {marcador}\n"
        "sleep 30\n")
    filho.chmod(0o755)
    env = {**os.environ, "ORION_ETAPA_B_DIR": str(dir_b),
           "ORION_ETAPA_B_CMD": f"bash {filho}"}
    supervisor = Path(__file__).resolve().parent / "supervisor.sh"
    def sup(*args):
        return subprocess.run(["bash", str(supervisor), *args], env=env,
                              capture_output=True, text=True, timeout=60)
    r = sup("start")
    registrar("supervisor: start sobe o watchdog", r.returncode == 0,
              r.stdout.strip())
    r2 = sup("start")
    registrar("supervisor: segundo start recusado", r2.returncode != 0,
              r2.stdout.strip())
    # Filho cai na 1ª vez; watchdog reinicia (backoff inicial 5 s).
    limite = time.time() + 30
    reiniciou = False
    while time.time() < limite:
        if marcador.exists() and "ok" in marcador.read_text():
            reiniciou = True
            break
        time.sleep(0.2)
    registrar("supervisor: reinício automático após falha", reiniciou)
    r3 = sup("stop")
    time.sleep(0.5)
    r4 = sup("status")
    registrar("supervisor: stop encerra e status confirma",
              r3.returncode == 0 and "parado" in r4.stdout,
              f"{r3.stdout.strip()} / {r4.stdout.strip()}")


def teste_ambiente():
    r = subprocess.run(["systemctl", "--user", "is-system-running"],
                       capture_output=True, text=True, timeout=15)
    registrar("ambiente: systemctl --user indisponível nesta VM "
              "(declarado, supervisor é o mecanismo real)",
              r.returncode != 0, (r.stderr or r.stdout).strip())
    unidade = Path(__file__).resolve().parent / \
        "orion-fase5-etapa-b.service"
    r2 = subprocess.run(["systemd-analyze", "verify", str(unidade)],
                        capture_output=True, text=True, timeout=30)
    registrar("ambiente: unidade systemd sintaticamente válida",
              r2.returncode == 0, (r2.stderr or "").strip().splitlines()[-1]
              if r2.stderr.strip() else "")
    registrar("ambiente: dados da Etapa B vivem no home persistente",
              str(B.DIR_B).startswith(str(Path.home())),
              str(B.DIR_B))


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "filho-servico":
        return filho_servico(sys.argv[2], int(sys.argv[3]),
                             int(sys.argv[4]))
    if len(sys.argv) > 1 and sys.argv[1] == "filho-append":
        return filho_append(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    if len(sys.argv) > 1 and sys.argv[1] == "filho-instancia":
        return filho_instancia(sys.argv[2])
    with tempfile.TemporaryDirectory(prefix="orion-etapa-b-validacao-") \
            as tmp:
        tmp = Path(tmp)
        teste_ambiente()
        teste_reinicializacao(tmp)
        teste_falha_gravacao(tmp)
        teste_corrupcao_e_instancias(tmp)
        teste_backup_substituicao(tmp)
        teste_relogio(tmp)
        teste_supervisor(tmp)
    falhas = [n for n, ok, _ in RESULTADOS if not ok]
    print(f"\n{len(RESULTADOS)} verificações, {len(falhas)} falhas")
    if falhas:
        print("FALHAS:", falhas)
        return 1
    print("VALIDAÇÃO OPERACIONAL DA ETAPA B: TODOS OS TESTES PASSARAM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
