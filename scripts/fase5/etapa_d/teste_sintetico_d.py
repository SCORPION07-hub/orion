"""Teste sintético do pipeline da Etapa D (sem rede, sem registry real).

Exercita métricas e classificação com sinais sintéticos de desfecho
conhecido e o dry-run mecânico sobre os sinais já registrados da
Etapa A, com simulações reduzidas e sem tirar conclusão nova.
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avaliar_etapa_d as d  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
T0 = 1_800_000_000  # epoch sintética alinhada a blocos de 7 dias


def sinais_sinteticos(n: int, p_win: float, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    sinais = []
    for i in range(n):
        # Probabilidade prevista variada e calibrada por construção
        # (constante tornaria a inclinação não identificável).
        prob = p_win - 0.10 if i % 2 == 0 else p_win + 0.10
        win = rng.random() < prob
        direcao = 1 if i % 2 == 0 else -1
        sinais.append({
            "t_entrada": T0 + i * 3600,  # 1 sinal/hora, sem sobreposição
            "direcao": direcao,
            "resultado": "win" if win else "loss",
            "mercado": direcao if win else -direcao,
            "pnl": 0.80 if win else -1.0,
            "prob_prevista": prob,
            "vol": 0.001 + (i % 3) * 0.001,
        })
    return sinais


def avaliar_sintetico(sinais, fronteira=True):
    marcos = {"registrados": [], "fronteira_cruzada": fronteira}
    qualidade = {"protocolo_ok": True}
    return d.avaliar(sinais, {"fonte": "sintetico"}, marcos, qualidade,
                     replicas=2000, r1_sims=5000)


def main() -> int:
    falhas = []

    def checar(nome, cond):
        print(("OK  " if cond else "FALHA ") + nome)
        if not cond:
            falhas.append(nome)

    # Vantagem grande sintética: métricas e classificação VALIDADA.
    m = avaliar_sintetico(sinais_sinteticos(3000, 0.65))
    checar("n/n_eff sintéticos", m["n_sinais_primarios"] == 3000
           and m["n_eff"] == 3000)
    checar("EV positivo sintético", m["ev_ref_payout_0_80"] > 0.1)
    checar("limite inferior unilateral > 0",
           m["bootstrap_blocos_7d"]["limite_inferior_unilateral_95"] > 0)
    checar("sensibilidade payout ordenada",
           m["sensibilidades"]["payout_hipotetico"]["0.7"]["ev"]
           < m["sensibilidades"]["payout_hipotetico"]["0.9"]["ev"])
    checar("divergência hipotética reduz EV",
           m["sensibilidades"]["divergencia_hipotetica_fracao_adversa"]
           ["0.03"] < m["ev_ref_payout_0_80"])
    c = d.classificar(m, integridade_ok=True, parada_motivo=None)
    checar("classificação VALIDADA sintética",
           c["classificacao"] == "VALIDADA")

    # Sem fronteira cruzada, mesmo com EV positivo: INCONCLUSIVA.
    m2 = avaliar_sintetico(sinais_sinteticos(3000, 0.65),
                           fronteira=False)
    checar("sem fronteira => INCONCLUSIVA",
           d.classificar(m2, True, None)["classificacao"]
           == "INCONCLUSIVA")

    # Desvantagem clara: NAO_VALIDADA.
    m3 = avaliar_sintetico(sinais_sinteticos(3000, 0.45))
    checar("EV negativo claro => NAO_VALIDADA",
           d.classificar(m3, True, None)["classificacao"]
           == "NAO_VALIDADA")

    # Integridade quebrada: INTERROMPIDA, acima de qualquer métrica.
    checar("integridade quebrada => INTERROMPIDA",
           d.classificar(m, False, None)["classificacao"]
           == "INTERROMPIDA")

    # Calibração sem probabilidade registrada: inconclusiva declarada.
    sem_prob = sinais_sinteticos(100, 0.6)
    for s in sem_prob:
        s["prob_prevista"] = None
    checar("calibração sem prob => não estimável",
           d.calibracao(sem_prob)["estimavel"] is False)

    # CLI: modo real sem autorização recusa; dry-run Etapa A confere
    # mecanicamente com os resultados já registrados, sem conclusão.
    cli = [sys.executable,
           str(Path(__file__).parent / "avaliar_etapa_d.py")]
    r = subprocess.run(cli, capture_output=True, text=True)
    checar("modo real sem flag recusa (rc=2)", r.returncode == 2)
    with tempfile.TemporaryDirectory() as tmp:
        saida = Path(tmp) / "dry.json"
        r = subprocess.run(
            cli + ["--dry-run-sinais-csv",
                   str(ROOT / "storage/fase5/etapa_a/sinais.csv"),
                   "--sintetico", "--saida", str(saida)],
            capture_output=True, text=True)
        checar("dry-run Etapa A executa", r.returncode == 0)
        if r.returncode == 0:
            res = json.loads(saida.read_text(encoding="utf-8"))
            mm = res["metricas"]
            checar("dry-run rotulado sem conclusão",
                   res["dry_run_mecanico_sem_conclusao"] is True
                   and res["classificacao"]
                   == "dry_run_sem_conclusao")
            checar("dry-run n=7136 da Etapa A",
                   mm["n_sinais_primarios"] == 7136)
            checar("dry-run EV confere com Etapa A (+0,2607%)",
                   abs(mm["ev_ref_payout_0_80"] - 0.0026065022) < 1e-9)
            checar("dry-run n_eff=6512 da Etapa A",
                   mm["n_eff"] == 6512)
        r2 = subprocess.run(
            cli + ["--dry-run-sinais-csv",
                   str(ROOT / "storage/fase5/etapa_a/sinais.csv"),
                   "--sintetico", "--saida", str(saida)],
            capture_output=True, text=True)
        checar("recusa sobrescrever saída (rc=2)", r2.returncode == 2)

    print(f"\n{len(falhas)} falha(s)")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
