"""Teste de preparação da Etapa A com dados SINTÉTICOS locais.

Nenhuma rede, nenhum dado real, nenhuma coleta: gera uma série
aleatória curta em memória (janela encurtada só neste processo),
exercita validação, geração de sinais, análise com simulações
reduzidas, portão e as travas dos scripts. Não escreve em
storage/fase5 nem no ledger.
"""
from __future__ import annotations

import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

# Janela sintética de 4 dias a partir do início registrado (só aqui).
comum.JANELA_FIM = comum.JANELA_INICIO + 4 * 86400
comum.COLETA_FIM = comum.JANELA_FIM

import analisar_etapa_a as analise  # noqa: E402
from validar_etapa_a import validar  # noqa: E402


def serie_sintetica() -> list[tuple]:
    rng = random.Random(7)
    preco, linhas = 2000.0, []
    for ts in range(comum.COLETA_INICIO, comum.COLETA_FIM, 60):
        abertura = preco
        preco *= 1 + rng.gauss(0, 0.001)
        linhas.append((ts, abertura, max(abertura, preco) * 1.0002,
                       min(abertura, preco) * 0.9998, preco,
                       rng.uniform(1, 10)))
    return linhas


def main() -> int:
    # 1. Hash de congelamento reproduz e confere.
    verif = comum.verificar_hash_congelamento()
    assert verif["confere"], verif
    print("PASS hash de congelamento", verif["obtido"][:16] + "...")

    # 2. Validação: série completa aprova; com lacuna grande, reprova.
    linhas = serie_sintetica()
    q = validar(linhas)
    assert q["qualidade_aprovada"] and q["completude_janela"] == 1.0, q
    furada = [r for r in linhas
              if not (comum.JANELA_INICIO + 3600 <= r[0]
                      < comum.JANELA_INICIO + 7200)]
    q2 = validar(furada)
    assert not q2["qualidade_aprovada"] and q2["lacunas_janela"] == 60, q2
    print("PASS validação (completa aprova, lacuna reprova)")

    # 3. Análise sintética roda e devolve veredito do conjunto fechado.
    resultado, sinais = analise.analisar(
        linhas, r1_sims=999, bootstrap_replicas=500)
    assert resultado["veredito"] in (
        "continua", "refutado", "inconclusivo_parar"), resultado
    assert resultado["n_sinais"] == len(sinais)
    print(f"PASS análise sintética: {len(sinais)} sinais, "
          f"veredito={resultado['veredito']} (dado sintético, sem "
          f"significado)")

    # 4. Portão: três desfechos conforme V2 §6.1.
    assert analise.portao(0.01, 0.01, 0.5, 2000, -0.01, 0.03) \
        == "continua"
    assert analise.portao(-0.03, 0.5, 0.5, 2000, -0.05, -0.01) \
        == "refutado"
    assert analise.portao(0.01, 0.20, 0.5, 2000, -0.01, 0.03) \
        == "inconclusivo_parar"
    assert analise.portao(0.01, 0.01, 0.9, 2000, -0.01, 0.03) \
        == "inconclusivo_parar"
    print("PASS portão (continua/refutado/inconclusivo)")

    # 5. Travas do coletor: dry-run sem rede; sem autorização, recusa.
    aqui = Path(__file__).resolve().parent
    dry = subprocess.run([sys.executable, str(aqui / "coletar_etapa_a.py"),
                          "--dry-run"], capture_output=True, text=True)
    assert dry.returncode == 0 and "sem rede" in dry.stdout, dry
    recusa = subprocess.run(
        [sys.executable, str(aqui / "coletar_etapa_a.py")],
        capture_output=True, text=True)
    assert recusa.returncode == 2 and "RECUSADO" in recusa.stderr, recusa
    print("PASS travas do coletor (dry-run ok, sem autorização recusa)")
    print(dry.stdout.strip())
    print("TODOS OS TESTES SINTÉTICOS PASSARAM — nada foi coletado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
