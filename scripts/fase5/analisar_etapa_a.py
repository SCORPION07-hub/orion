"""Análise da Etapa A conforme o pré-registro V2 (§1, §6.1, §8).

Desenho idêntico ao primário: estratégia congelada
MeanReversionBollingerRsi(20, 2.0, RSI14, 30/70) sobre janela
trailing de 300 candles M1 fechados, grade de 5 min alinhada à epoch
UTC, entrada no open de t+1, expiração 15 min (close do candle que
termina em entry_ts+900s), payout de cenário 0,80, empate devolve o
stake. R1 circular min_shift=3, 100.000 simulações, seed fixa;
binomial contra breakeven sobre n_eff apenas secundário; Brier
descritivo com probabilidade bruta 0,5+0,25*força (mesma declaração
da Fase 4); IC95 do EV por bootstrap em blocos de 7 dias, B=20.000.

Interpretações travadas ANTES da coleta (registradas em
docs/FASE5_ETAPA_A_PRONTIDAO.md, sem alterar a V2):
- Sinal descartado e contado se houver lacuna ou candle de volume
  zero na janela trailing de 300 candles ou no trecho decisão->
  expiração (leitura conservadora de "grade afetada", V2 §6.1).
- n_eff primário = binary.stats.effective_n_from_entry_times sobre
  entradas decisivas (método congelado usado na Fase 4); n/1,11 é
  reportado ao lado.
- Série do R1 = pontos de decisão negociados (sinais primários),
  como em binary.validation; min_shift=3.
- Completude < 99,9% => inconclusivo por dados, sem calcular
  p-valores (não espiar resultado de dado reprovado).

Portão (V2 §6.1): continua só com EV>0, p_R1<0,05, nenhuma metade
temporal >70% do lucro bruto e n_eff>=1.000; refuta com IC95 do EV
inteiramente <0 ou EV<=-2%; qualquer outro resultado é inconclusivo
e o default é parar.

Travas: verifica hash de congelamento e SHA do CSV/manifesto antes;
recusa sobrescrever resultados/sinais; p-valores vão ao ledger
append-only. Parâmetros de simulação reduzidos só são aceitos com
--sintetico (teste local, sem ledger e fora de storage/fase5).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import comum  # noqa: E402
from validar_etapa_a import carregar_csv, validar  # noqa: E402

from binary.stats import (PValueLedger, binomial_pvalue_vs_breakeven,  # noqa: E402
                          brier_score, effective_n_from_entry_times,
                          r1_circular_test)
from binary.strategies import MeanReversionBollingerRsi  # noqa: E402
from binary.types import Candle  # noqa: E402


def gerar_sinais(linhas: list[tuple]) -> tuple[list[dict], dict]:
    """Sinais primários elegíveis + contagem de descartes por motivo."""
    por_ts = {r[0]: r for r in linhas}
    estrategia = MeanReversionBollingerRsi(20, 2.0, 14, 30.0, 70.0)
    sinais, descartes = [], {"lacuna_janela": 0, "lacuna_trecho": 0,
                             "volume_zero": 0, "sem_sinal": 0}
    elegiveis = []  # (t, direcao_baselines...) p/ baselines descritivos
    ultimo_t = comum.JANELA_FIM - 960  # expiração dentro da janela
    for t in range(comum.JANELA_INICIO, ultimo_t + 1,
                   comum.GRADE_SEGUNDOS):
        janela_ts = range(t - (comum.TRAILING_CANDLES - 1) * 60, t + 1, 60)
        trecho_ts = range(t + 60, t + 901, 60)
        if any(ts not in por_ts for ts in janela_ts):
            descartes["lacuna_janela"] += 1
            continue
        if any(ts not in por_ts for ts in trecho_ts):
            descartes["lacuna_trecho"] += 1
            continue
        if any(por_ts[ts][5] == 0
               for ts in list(janela_ts) + list(trecho_ts)):
            descartes["volume_zero"] += 1
            continue
        janela = [Candle(symbol="ETH", ts=ts, open=por_ts[ts][1],
                         high=por_ts[ts][2], low=por_ts[ts][3],
                         close=por_ts[ts][4], volume=por_ts[ts][5],
                         source="coinbase")
                  for ts in janela_ts]
        entrada = por_ts[t + 60][1]
        expiracao = por_ts[t + 900][4]
        mercado = (1 if expiracao > entrada
                   else -1 if expiracao < entrada else 0)
        elegiveis.append({"t": t, "mercado": mercado,
                          "close_t": por_ts[t][4],
                          "close_t_menos_5m": por_ts[t - 300][4]})
        sig = estrategia.evaluate(janela)
        if sig.direction == 0:
            descartes["sem_sinal"] += 1
            continue
        if mercado == 0:
            resultado, pnl = "tie", 0.0
        elif sig.direction == mercado:
            resultado, pnl = "win", comum.PAYOUT_CENARIO
        else:
            resultado, pnl = "loss", -1.0
        sinais.append({
            "t_decisao": t, "t_entrada": t + 60,
            "direcao": int(sig.direction), "forca": float(sig.strength),
            "prob_bruta": 0.5 + 0.25 * float(sig.strength),
            "preco_entrada": entrada, "preco_expiracao": expiracao,
            "mercado": mercado, "resultado": resultado, "pnl": pnl,
            "vol_trailing": statistics.pstdev(
                [math.log(janela[i].close / janela[i - 1].close)
                 for i in range(1, len(janela))])})
    return sinais, {"descartes": descartes, "elegiveis": elegiveis}


def bootstrap_ev_ic(sinais: list[dict], replicas: int,
                    seed: int) -> tuple[float, float]:
    """IC95 bilateral do EV médio: blocos calendário de 7 dias."""
    import numpy as np
    blocos: dict[int, list[float]] = {}
    for s in sinais:
        chave = (s["t_entrada"] - comum.JANELA_INICIO) // (
            comum.BOOTSTRAP_BLOCO_DIAS * 86400)
        blocos.setdefault(chave, []).append(s["pnl"])
    listas = [np.asarray(v) for _, v in sorted(blocos.items())]
    rng = np.random.default_rng(seed)
    medias = np.empty(replicas)
    for b in range(replicas):
        escolha = rng.integers(0, len(listas), size=len(listas))
        medias[b] = np.concatenate(
            [listas[i] for i in escolha]).mean()
    return float(np.percentile(medias, 2.5)), float(
        np.percentile(medias, 97.5))


def portao(ev: float, p_r1: float, concentracao_max: float,
           n_eff: float, ic_low: float, ic_high: float) -> str:
    if ic_high < 0 or ev <= -0.02:
        return "refutado"
    if ev > 0 and p_r1 < 0.05 and concentracao_max <= 0.70 \
            and n_eff >= 1000:
        return "continua"
    return "inconclusivo_parar"


def analisar(linhas: list[tuple], r1_sims: int = comum.R1_SIMULACOES,
             bootstrap_replicas: int = comum.BOOTSTRAP_REPLICAS,
             seed: int = comum.SEED) -> tuple[dict, list[dict]]:
    qualidade = validar(linhas)
    base = {"qualidade": qualidade,
            "hash_congelamento": comum.HASH_CONGELAMENTO,
            "seed": seed}
    if not qualidade["qualidade_aprovada"]:
        return {**base, "veredito": "inconclusivo_dados",
                "nota": "completude < 99,9%: sem p-valores (V2 §6.1)"}, []
    sinais, extra = gerar_sinais(linhas)
    if not sinais:
        return {**base, "veredito": "inconclusivo_parar",
                "n_sinais": 0, **extra["descartes"]}, sinais
    n = len(sinais)
    wins = sum(1 for s in sinais if s["resultado"] == "win")
    losses = sum(1 for s in sinais if s["resultado"] == "loss")
    ties = n - wins - losses
    ev = sum(s["pnl"] for s in sinais) / n
    decisivos = [s for s in sinais if s["resultado"] != "tie"]
    n_eff = effective_n_from_entry_times(
        [s["t_entrada"] for s in decisivos], comum.EXPIRACAO_MINUTOS)
    win_rate = wins / len(decisivos) if decisivos else None
    ic_low, ic_high = bootstrap_ev_ic(sinais, bootstrap_replicas, seed)
    r1 = r1_circular_test([s["direcao"] for s in sinais],
                          [s["mercado"] for s in sinais],
                          n_sims=r1_sims, seed=seed,
                          min_shift=comum.R1_MIN_SHIFT)
    p_binom = None
    if decisivos and n_eff >= 1:
        n_eff_int = int(round(n_eff))
        wins_eff = max(0, min(n_eff_int,
                              int(round(win_rate * n_eff))))
        p_binom = binomial_pvalue_vs_breakeven(
            wins_eff, n_eff_int, comum.PAYOUT_CENARIO)
    brier = brier_score(
        [s["prob_bruta"] for s in decisivos],
        [1.0 if s["resultado"] == "win" else 0.0
         for s in decisivos]) if decisivos else None
    meio = (comum.JANELA_INICIO + comum.JANELA_FIM) // 2
    metades = []
    for rotulo, sel in (("2023-11-05_2024-11-05",
                         [s for s in sinais if s["t_decisao"] < meio]),
                        ("2024-11-05_2025-11-05",
                         [s for s in sinais if s["t_decisao"] >= meio])):
        metades.append({
            "periodo": rotulo, "n": len(sel),
            "ev": (sum(s["pnl"] for s in sel) / len(sel)) if sel else None,
            "lucro_bruto": sum(s["pnl"] for s in sel if s["pnl"] > 0)})
    bruto_total = sum(m["lucro_bruto"] for m in metades)
    concentracao = (max(m["lucro_bruto"] for m in metades) / bruto_total
                    if bruto_total > 0 else 1.0)
    vols = sorted(s["vol_trailing"] for s in sinais)
    tercis = []
    for i in range(3):
        lo = vols[int(i * len(vols) / 3)]
        hi = vols[min(len(vols) - 1, int((i + 1) * len(vols) / 3))]
        sel = [s for s in sinais if lo <= s["vol_trailing"] <= hi] \
            if i == 2 else [s for s in sinais
                            if lo <= s["vol_trailing"] < hi]
        tercis.append({"tercil": i + 1, "n": len(sel),
                       "ev": (sum(s["pnl"] for s in sel) / len(sel))
                       if sel else None})
    rng = random.Random(seed)
    baselines = {}
    for nome, direcao in (
            ("sempre_call", lambda e: 1), ("sempre_put", lambda e: -1),
            ("aleatorio", lambda e: rng.choice([1, -1])),
            ("momentum5", lambda e: 1 if e["close_t"] > e["close_t_menos_5m"]
             else -1 if e["close_t"] < e["close_t_menos_5m"] else 0)):
        pnls = []
        for e in extra["elegiveis"]:
            d = direcao(e)
            if d == 0 or e["mercado"] == 0:
                pnls.append(0.0)
            elif d == e["mercado"]:
                pnls.append(comum.PAYOUT_CENARIO)
            else:
                pnls.append(-1.0)
        baselines[nome] = {"n_grade_elegivel": len(pnls),
                           "ev_descritivo": (sum(pnls) / len(pnls))
                           if pnls else None}
    resultado = {**base,
        "n_sinais": n, "wins": wins, "losses": losses, "ties": ties,
        "win_rate_decisiva": win_rate, "ev_ref_payout_0_80": ev,
        "ev_ic95_bootstrap_blocos_7d": {"low": ic_low, "high": ic_high,
                                        "replicas": bootstrap_replicas},
        "n_eff": n_eff, "n_sobre_1_11": len(decisivos) / 1.11,
        "p_r1_circular": r1["p_value"], "r1": r1,
        "p_binomial_secundario": p_binom, "brier_descritivo": brier,
        "metades_temporais": metades,
        "concentracao_max_metade": concentracao,
        "tercis_volatilidade": tercis, "baselines_descritivos": baselines,
        "sensibilidade_payout": {
            str(q): (wins * q - losses) / n
            for q in (0.70, 0.75, 0.80, 0.85, 0.90)},
        "ev_empate_perda": (wins * comum.PAYOUT_CENARIO - losses
                            - ties) / n,
        "descartes": extra["descartes"],
        "veredito": portao(ev, r1["p_value"], concentracao, n_eff,
                           ic_low, ic_high)}
    return resultado, sinais


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=Path, default=comum.ARQ_CSV)
    ap.add_argument("--manifesto", type=Path, default=comum.ARQ_MANIFESTO)
    ap.add_argument("--saida", type=Path, default=comum.ARQ_RESULTADOS)
    ap.add_argument("--sinais", type=Path, default=comum.ARQ_SINAIS)
    ap.add_argument("--sintetico", action="store_true",
                    help="teste local: simulações reduzidas, sem ledger")
    ap.add_argument("--r1-sims", type=int, default=comum.R1_SIMULACOES)
    ap.add_argument("--bootstrap-replicas", type=int,
                    default=comum.BOOTSTRAP_REPLICAS)
    args = ap.parse_args()
    if not args.sintetico and (args.r1_sims != comum.R1_SIMULACOES
                               or args.bootstrap_replicas
                               != comum.BOOTSTRAP_REPLICAS):
        print("ERRO: simulações reduzidas só com --sintetico.",
              file=sys.stderr)
        return 2
    if args.saida.exists() or args.sinais.exists():
        print("ERRO: resultados/sinais já existem; recusando "
              "sobrescrever (reexecução exige decisão registrada).",
              file=sys.stderr)
        return 2
    verif = comum.verificar_hash_congelamento()
    if not verif["confere"]:
        print("ERRO: hash de congelamento não confere.", file=sys.stderr)
        return 2
    if not args.sintetico:
        if not args.manifesto.exists():
            print("ERRO: manifesto ausente.", file=sys.stderr)
            return 2
        manifesto = json.loads(args.manifesto.read_text(encoding="utf-8"))
        if manifesto.get("arquivos", {}).get(args.csv.name) != \
                comum.sha256_arquivo(args.csv):
            print("ERRO: SHA do CSV diverge do manifesto.",
                  file=sys.stderr)
            return 2
    resultado, sinais = analisar(
        carregar_csv(args.csv), r1_sims=args.r1_sims,
        bootstrap_replicas=args.bootstrap_replicas)
    resultado["git_head"] = comum.git_head()
    resultado["sintetico"] = bool(args.sintetico)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resultado, indent=1,
                                     ensure_ascii=False),
                          encoding="utf-8")
    with open(args.sinais, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "t_decisao", "t_entrada", "direcao", "forca", "prob_bruta",
            "preco_entrada", "preco_expiracao", "mercado", "resultado",
            "pnl", "vol_trailing"])
        w.writeheader()
        w.writerows(sinais)
    if not args.sintetico and "p_r1_circular" in resultado:
        ledger = PValueLedger(str(comum.ARQ_LEDGER))
        ledger.append("fase5:etapa_a:eth_reversao_15min",
                      "r1_circular_shift", resultado["p_r1_circular"],
                      context={"n": resultado["n_sinais"],
                               "seed": comum.SEED,
                               "n_sims": comum.R1_SIMULACOES,
                               "min_shift": comum.R1_MIN_SHIFT,
                               "hash_congelamento":
                                   comum.HASH_CONGELAMENTO})
        if resultado["p_binomial_secundario"] is not None:
            ledger.append("fase5:etapa_a:eth_reversao_15min",
                          "binomial_vs_breakeven",
                          resultado["p_binomial_secundario"],
                          context={"n_eff": resultado["n_eff"],
                                   "hash_congelamento":
                                       comum.HASH_CONGELAMENTO})
    print(json.dumps({k: resultado.get(k) for k in
                      ("veredito", "n_sinais", "ev_ref_payout_0_80",
                       "p_r1_circular", "n_eff")},
                     indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
