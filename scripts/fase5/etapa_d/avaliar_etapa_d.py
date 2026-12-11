"""Pipeline de avaliação final (Etapa D) da Fase 5 do ORION.

Preparação conforme docs/FASE5_PRE_REGISTRO_V3.md: avaliação única,
após o fechamento da Etapa B, exclusivamente em preço de referência
Coinbase e cenários hipotéticos de payout/custos. Nenhum dado de
corretora entra aqui; resultado em referência NÃO comprova
rentabilidade nem execução real em corretora alguma.

Modos:
- real (padrão): lê o registry append-only da Etapa B. Exige
  --confirmo-autorizacao-etapa-d; sem a flag, recusa. Registra os
  valores-p calculados no ledger append-only da Etapa B.
- --dry-run-sinais-csv CAMINHO: exercício mecânico sobre sinais já
  registrados (ex.: Etapa A). Saída rotulada dry-run, sem ledger e
  sem conclusão — não é veredito e não ajusta critério algum.
- --sintetico: reduz simulações para teste local (só com dry-run).

Critérios, métodos, seeds e simulações são os congelados na V2/V3:
payout de cenário primário 0,80, empate devolve stake, bootstrap em
blocos calendário de 7 dias com B=20.000, R1 circular com
min_shift=3 e 100.000 simulações, seed 20261211, marcos
O'Brien-Fleming 638/1.276/1.913/2.551 (Z 3,755/2,545/2,020/1,725),
alfa 0,05 unilateral. R1 mede alinhamento temporal, não vantagem
econômica; nunca é critério de validação.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import comum  # noqa: E402

from binary.stats import (PValueLedger, binomial_pvalue_vs_breakeven,  # noqa: E402
                          brier_score, effective_n_from_entry_times,
                          r1_circular_test)

PAYOUT_PRIMARIO = 0.80
PAYOUTS_CENARIO = (0.70, 0.75, 0.80, 0.85, 0.90)
DIVERGENCIAS_HIPOTETICAS = (0.0, 0.005, 0.01, 0.02, 0.03)  # fração adversa
CUSTOS_FIXOS = (0.0, 0.005, 0.01)  # fração do stake por operação
MARCOS = [(638, 3.755), (1276, 2.545), (1913, 2.020), (2551, 1.725)]
ALVO_N_EFF = 2551
P0 = 1 / 1.8  # breakeven p_cond a payout 0,80, sem empates
BINS_CALIBRACAO = [(0.0, 0.50), (0.50, 0.55), (0.55, 0.60),
                   (0.60, 0.65), (0.65, 1.0000001)]
DIR_B_PADRAO = comum.ROOT / "storage" / "fase5" / "etapa_b"


# ------------------------------------------------------------------ núcleo

def ev_exato(wins: int, losses: int, ties: int, payout: float,
             empate_perda: bool = False) -> float | None:
    n = wins + losses + ties
    if n == 0:
        return None
    return (wins * payout - losses
            - (ties if empate_perda else 0)) / n


def bootstrap_ev(sinais: list[dict], replicas: int, seed: int) -> dict:
    """Bootstrap em blocos calendário de 7 dias (alinhados à epoch).

    Retorna percentis do EV médio por operação a payout primário.
    Blocos vazios não existem; com um único bloco o intervalo colapsa
    para a média — declarado em `n_blocos` para leitura honesta.
    """
    import numpy as np
    blocos: dict[int, list[float]] = {}
    for s in sinais:
        chave = int(s["t_entrada"]) // (7 * 86400)
        blocos.setdefault(chave, []).append(s["pnl"])
    listas = [np.asarray(v) for _, v in sorted(blocos.items())]
    if not listas:
        return {"n_blocos": 0}
    rng = np.random.default_rng(seed)
    medias = np.empty(replicas)
    for b in range(replicas):
        escolha = rng.integers(0, len(listas), size=len(listas))
        medias[b] = np.concatenate([listas[i] for i in escolha]).mean()
    pct = lambda q: float(np.percentile(medias, q))  # noqa: E731
    return {"n_blocos": len(listas), "replicas": replicas, "seed": seed,
            "ic95_bilateral": [pct(2.5), pct(97.5)],
            "limite_inferior_unilateral_95": pct(5),
            "limite_superior_unilateral_95": pct(95)}


def autocorrelacao(serie: list[float], lags=(1, 2, 3, 4, 5)) -> dict:
    n = len(serie)
    if n < 10:
        return {str(l): None for l in lags}
    media = sum(serie) / n
    var = sum((x - media) ** 2 for x in serie)
    saida = {}
    for lag in lags:
        if var == 0 or lag >= n:
            saida[str(lag)] = None
            continue
        cov = sum((serie[i] - media) * (serie[i - lag] - media)
                  for i in range(lag, n))
        saida[str(lag)] = cov / var
    return saida


def calibracao(sinais_decisivos: list[dict]) -> dict:
    """Brier, skill vs climatologia, ECE (bins V2) e inclinação.

    Usa a probabilidade prevista registrada na decisão. Sem
    probabilidade registrada em todos os decisivos, calibração é
    inconclusiva — nunca fabricada a partir da força.
    """
    probs = [s.get("prob_prevista") for s in sinais_decisivos]
    if not sinais_decisivos or any(p is None for p in probs):
        return {"estimavel": False,
                "motivo": "probabilidade prevista ausente em decisivos"}
    y = [1.0 if s["resultado"] == "win" else 0.0
         for s in sinais_decisivos]
    base = sum(y) / len(y)
    brier = brier_score(probs, y)
    brier_clim = brier_score([base] * len(y), y)
    ece = 0.0
    bins = []
    for lo, hi in BINS_CALIBRACAO:
        sel = [(p, yy) for p, yy in zip(probs, y) if lo <= p < hi]
        if sel:
            mp = sum(p for p, _ in sel) / len(sel)
            my = sum(yy for _, yy in sel) / len(sel)
            ece += len(sel) / len(y) * abs(mp - my)
            bins.append({"bin": [lo, min(hi, 1.0)], "n": len(sel),
                         "prob_media": mp, "freq_obs": my})
        else:
            bins.append({"bin": [lo, min(hi, 1.0)], "n": 0,
                         "prob_media": None, "freq_obs": None})
    # Inclinação de calibração: regressão logística y ~ logit(p),
    # Newton-Raphson simples; falha => None declarado.
    inclinacao = None
    try:
        xs = [math.log(min(max(p, 1e-6), 1 - 1e-6)
                       / (1 - min(max(p, 1e-6), 1 - 1e-6)))
              for p in probs]
        a, b = 0.0, 1.0
        for _ in range(50):
            ga = gb = haa = hab = hbb = 0.0
            for x, yy in zip(xs, y):
                mu = 1 / (1 + math.exp(-(a + b * x)))
                w = mu * (1 - mu)
                ga += yy - mu
                gb += (yy - mu) * x
                haa += w
                hab += w * x
                hbb += w * x * x
            det = haa * hbb - hab * hab
            if abs(det) < 1e-12:
                raise ArithmeticError
            da = (hbb * ga - hab * gb) / det
            db = (haa * gb - hab * ga) / det
            a, b = a + da, b + db
            if abs(da) < 1e-10 and abs(db) < 1e-10:
                break
        inclinacao = b
    except (ArithmeticError, OverflowError, ValueError):
        inclinacao = None
    return {"estimavel": True, "brier": brier,
            "brier_climatologia": brier_clim,
            "brier_skill": (1 - brier / brier_clim
                            if brier_clim > 0 else None),
            "ece": ece, "inclinacao": inclinacao, "bins": bins}


def _resumo_grupo(sel: list[dict]) -> dict:
    n = len(sel)
    return {"n": n,
            "ev": (sum(s["pnl"] for s in sel) / n) if n else None,
            "lucro_bruto": sum(s["pnl"] for s in sel if s["pnl"] > 0)}


def avaliar(sinais: list[dict], distribuicao: dict, marcos: dict,
            qualidade: dict, replicas: int = comum.BOOTSTRAP_REPLICAS,
            r1_sims: int = comum.R1_SIMULACOES,
            seed: int = comum.SEED,
            baselines: dict | None = None,
            latencia_estresse: dict | None = None) -> dict:
    """Métricas completas da Etapa D sobre sinais primários reconciliados.

    Cada sinal: t_entrada, direcao (+1/-1), resultado win/loss/tie,
    mercado (+1/-1/0), pnl a payout primário, prob_prevista|None,
    vol (medida pré-decisão)|None.
    """
    sinais = sorted(sinais, key=lambda s: s["t_entrada"])
    n = len(sinais)
    wins = sum(1 for s in sinais if s["resultado"] == "win")
    losses = sum(1 for s in sinais if s["resultado"] == "loss")
    ties = n - wins - losses
    decisivos = [s for s in sinais if s["resultado"] != "tie"]
    n_eff = effective_n_from_entry_times(
        [s["t_entrada"] for s in decisivos], comum.EXPIRACAO_MINUTOS)
    win_rate = wins / len(decisivos) if decisivos else None
    ev = ev_exato(wins, losses, ties, PAYOUT_PRIMARIO)
    boot = bootstrap_ev(sinais, replicas, seed) if sinais else {"n_blocos": 0}
    z_final = ((win_rate - P0) / math.sqrt(P0 * (1 - P0) / n_eff)
               if win_rate is not None and n_eff > 0 else None)
    p_binom = None
    if decisivos and n_eff >= 1:
        n_eff_int = int(round(n_eff))
        wins_eff = max(0, min(n_eff_int, int(round(win_rate * n_eff))))
        p_binom = binomial_pvalue_vs_breakeven(
            wins_eff, n_eff_int, PAYOUT_PRIMARIO)
    r1 = (r1_circular_test([s["direcao"] for s in sinais],
                           [s["mercado"] for s in sinais],
                           n_sims=r1_sims, seed=seed,
                           min_shift=comum.R1_MIN_SHIFT)
          if sinais else None)

    # Concentração temporal: metades e meses calendário (UTC).
    metades, meses = [], {}
    if sinais:
        meio = (sinais[0]["t_entrada"] + sinais[-1]["t_entrada"]) / 2
        for rotulo, sel in (
                ("primeira_metade",
                 [s for s in sinais if s["t_entrada"] < meio]),
                ("segunda_metade",
                 [s for s in sinais if s["t_entrada"] >= meio])):
            metades.append({"periodo": rotulo, **_resumo_grupo(sel)})
        for s in sinais:
            chave = datetime.fromtimestamp(
                s["t_entrada"], timezone.utc).strftime("%Y-%m")
            meses.setdefault(chave, []).append(s)
    meses_resumo = {k: _resumo_grupo(v) for k, v in sorted(meses.items())}
    bruto_total = sum(m["lucro_bruto"] for m in meses_resumo.values())
    concentracao_mes = (
        max(m["lucro_bruto"] for m in meses_resumo.values()) / bruto_total
        if bruto_total > 0 else None)

    # Tercis de volatilidade pré-decisão (medida registrada no sinal).
    tercis = []
    com_vol = [s for s in sinais if s.get("vol") is not None]
    if len(com_vol) == n and n >= 3:
        vols = sorted(s["vol"] for s in sinais)
        for i in range(3):
            lo = vols[int(i * n / 3)]
            hi = vols[min(n - 1, int((i + 1) * n / 3))]
            sel = ([s for s in sinais if lo <= s["vol"] <= hi] if i == 2
                   else [s for s in sinais if lo <= s["vol"] < hi])
            tercis.append({"tercil": i + 1, **_resumo_grupo(sel)})

    por_direcao = {nome: _resumo_grupo(
        [s for s in sinais if s["direcao"] == d])
        for nome, d in (("call", 1), ("put", -1))}
    por_horario = {}
    for rotulo, lo, hi in (("00-06", 0, 6), ("06-12", 6, 12),
                           ("12-18", 12, 18), ("18-24", 18, 24)):
        sel = [s for s in sinais
               if lo <= datetime.fromtimestamp(
                   s["t_entrada"], timezone.utc).hour < hi]
        por_horario[rotulo + "_utc"] = _resumo_grupo(sel)

    sensibilidades = {
        "payout_hipotetico": {
            str(q): {"ev": ev_exato(wins, losses, ties, q),
                     "breakeven_p_cond": 1 / (1 + q)}
            for q in PAYOUTS_CENARIO},
        "empate_como_perda": ev_exato(wins, losses, ties,
                                      PAYOUT_PRIMARIO, empate_perda=True),
        "divergencia_hipotetica_fracao_adversa": {
            str(c): ((wins - c * len(decisivos)) * PAYOUT_PRIMARIO
                     - (losses + c * len(decisivos))) / n if n else None
            for c in DIVERGENCIAS_HIPOTETICAS},
        "custo_fixo_por_operacao": {
            str(c): (ev - c) if ev is not None else None
            for c in CUSTOS_FIXOS},
        "latencia_estresse_entrada_atrasada_1_candle": latencia_estresse,
        "nota": ("cenários hipotéticos pré-declarados; nenhum é payout "
                 "observado nem critério de aprovação isolado"),
    }

    return {
        "distribuicao": distribuicao,
        "n_sinais_primarios": n, "wins": wins, "losses": losses,
        "ties": ties, "n_decisivos": len(decisivos), "n_eff": n_eff,
        "n_sobre_1_11": len(decisivos) / 1.11 if decisivos else None,
        "win_rate_decisiva": win_rate, "breakeven_p_cond": P0,
        "ev_ref_payout_0_80": ev, "bootstrap_blocos_7d": boot,
        "z_sequencial_final": z_final, "marcos": marcos,
        "p_binomial_secundario": p_binom,
        "r1_circular_secundario": r1,
        "calibracao": calibracao(decisivos),
        "autocorrelacao_pnl_decisivos": autocorrelacao(
            [s["pnl"] for s in decisivos]),
        "metades_temporais": metades, "meses": meses_resumo,
        "concentracao_max_mes_lucro_bruto": concentracao_mes,
        "tercis_volatilidade": tercis,
        "por_direcao": por_direcao, "por_bloco_horario": por_horario,
        "baselines_descritivos": baselines,
        "sensibilidades": sensibilidades,
        "qualidade": qualidade,
    }


def classificar(m: dict, integridade_ok: bool,
                parada_motivo: str | None) -> dict:
    """Classificação V3 da Etapa D, sem flexibilizar critério."""
    motivos = []
    if not integridade_ok:
        return {"classificacao": "INTERROMPIDA",
                "motivos": ["integridade do registry/hash não comprovada"]}
    if parada_motivo == "dano_de_processo":
        return {"classificacao": "INTERROMPIDA",
                "motivos": ["parada por dano de processo registrada"]}
    boot = m["bootstrap_blocos_7d"]
    ic = boot.get("ic95_bilateral")
    if ic and ic[1] < 0:
        return {"classificacao": "NAO_VALIDADA",
                "motivos": ["limite superior do IC95 do EV_ref < 0"]}
    marcos = m["marcos"]
    eficacia = bool(marcos.get("fronteira_cruzada"))
    if not eficacia:
        motivos.append("fronteira sequencial não cruzada em marco válido")
    li = boot.get("limite_inferior_unilateral_95")
    if li is None or li <= 0:
        motivos.append("limite inferior unilateral de 95% do EV_ref "
                       "não supera zero")
    cal = m["calibracao"]
    if not (cal.get("estimavel") and (cal.get("brier_skill") or 0) > 0
            and cal.get("ece") is not None and cal["ece"] <= 0.03
            and cal.get("inclinacao") is not None
            and 0.8 <= cal["inclinacao"] <= 1.25):
        motivos.append("calibração fora dos critérios V2 §9.2")
    tercis = m["tercis_volatilidade"]
    positivos = sum(1 for t in tercis
                    if t["ev"] is not None and t["ev"] > 0)
    conc = m["concentracao_max_mes_lucro_bruto"]
    if len(tercis) != 3 or positivos < 2 or conc is None or conc > 0.50:
        motivos.append("robustez fora dos critérios V2 §9.2")
    q = m["qualidade"]
    if not q.get("protocolo_ok"):
        motivos.append("qualidade/protocolo da Etapa B não comprovados")
    if not motivos:
        return {"classificacao": "VALIDADA",
                "escopo": "mercado de referência Coinbase, payout de "
                          "cenário 0,80; não comprova rentabilidade "
                          "nem execução em corretora",
                "motivos": []}
    return {"classificacao": "INCONCLUSIVA", "motivos": motivos}


# ------------------------------------------------------------------ fontes

def sinais_do_csv(caminho: Path) -> tuple[list[dict], dict]:
    """Dry-run mecânico sobre sinais já registrados (formato Etapa A)."""
    sinais = []
    with open(caminho, newline="", encoding="utf-8") as fh:
        for linha in csv.DictReader(fh):
            sinais.append({
                "t_entrada": int(linha["t_entrada"]),
                "direcao": int(linha["direcao"]),
                "resultado": linha["resultado"],
                "mercado": int(linha["mercado"]),
                "pnl": float(linha["pnl"]),
                "prob_prevista": float(linha["prob_bruta"]),
                "vol": float(linha["vol_trailing"]),
            })
    distribuicao = {
        "fonte": "sinais_csv_dry_run",
        "call": sum(1 for s in sinais if s["direcao"] == 1),
        "put": sum(1 for s in sinais if s["direcao"] == -1),
        "aguardar": None, "lacunas": None,
        "nota": "dry-run mecânico: grades sem sinal não estão no CSV",
    }
    return sinais, distribuicao


def sinais_do_registry(dir_b: Path) -> tuple[list[dict], dict, dict, dict,
                                              str | None, bool]:
    """Lê o registry da Etapa B sem escrever nada nele."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent
                           / "etapa_b"))
    import etapa_b  # noqa: E402
    servico = etapa_b.ServicoEtapaB(dir_b=dir_b)
    integridade = servico.verificar_integridade()
    regs = servico.registry.read_all()
    decisoes = {r["record_id"]: r for r in regs if r["type"] == "decisao"}
    desfechos = {r["payload"]["decision_id"]: r for r in regs
                 if r["type"] == "desfecho"}
    sinais, baselines_grade = [], []
    rng = random.Random(comum.SEED)
    for rid, reg in decisoes.items():
        des = desfechos.get(rid)
        if des is None:
            continue
        p_des = des["payload"]
        mercado = p_des.get("mercado")
        if mercado in (1, -1, 0):
            baselines_grade.append(mercado)
        sinal = reg["payload"].get("sinal_primario")
        if not sinal or p_des.get("resultado_primario") not in (
                "win", "loss", "tie"):
            continue
        feats = sinal.get("features") or {}
        vol = None
        if feats.get("bb_mid"):
            vol = ((feats["bb_upper"] - feats["bb_lower"])
                   / feats["bb_mid"])
        prob = None
        prob_motor = (reg["payload"].get("decisao_motor") or {}).get(
            "probability") or {}
        chave = "p_call" if sinal["direcao"] == 1 else "p_put"
        if isinstance(prob_motor.get(chave), (int, float)):
            prob = float(prob_motor[chave])
        sinais.append({
            "t_entrada": int(p_des["t_entrada"]),
            "direcao": int(sinal["direcao"]),
            "resultado": p_des["resultado_primario"],
            "mercado": int(mercado), "pnl": float(p_des["pnl_primario"]),
            "prob_prevista": prob, "vol": vol})
    lacunas = [r for r in regs if r["type"] == "lacuna"]
    distribuicao = {
        "fonte": "registry_etapa_b",
        "grades_decisao": len(decisoes),
        "call": sum(1 for r in decisoes.values()
                    if (r["payload"].get("sinal_primario") or {})
                    .get("direcao") == 1),
        "put": sum(1 for r in decisoes.values()
                   if (r["payload"].get("sinal_primario") or {})
                   .get("direcao") == -1),
        "aguardar_sem_sinal_ou_qualidade": sum(
            1 for r in decisoes.values()
            if not r["payload"].get("sinal_primario")),
        "lacunas": len(lacunas),
        "lacunas_por_motivo": {
            motivo: sum(1 for r in lacunas
                        if r["payload"].get("motivo") == motivo)
            for motivo in sorted({r["payload"].get("motivo")
                                  for r in lacunas})},
        "desfechos": len(desfechos),
    }

    def ev_baseline(direcoes):
        pnls = [0.0 if d == 0 or m == 0
                else PAYOUT_PRIMARIO if d == m else -1.0
                for d, m in zip(direcoes, baselines_grade)]
        return {"n_grade_reconciliada": len(pnls),
                "ev_descritivo": sum(pnls) / len(pnls) if pnls else None}
    baselines = {
        "sempre_call": ev_baseline([1] * len(baselines_grade)),
        "sempre_put": ev_baseline([-1] * len(baselines_grade)),
        "aleatorio": ev_baseline(
            [rng.choice([1, -1]) for _ in baselines_grade]),
        "momentum5": None,
        "nota_momentum5": "exige candles da grade; calculado na "
                          "análise final a partir de candles.jsonl",
    }
    marcos_regs = [r["payload"] for r in regs if r["type"] == "marco"]
    paradas = [r["payload"] for r in regs if r["type"] == "parada"]
    marcos = {
        "registrados": marcos_regs,
        "fronteira_cruzada": any(
            m.get("desfecho") == "parada_eficacia_referencia"
            for m in marcos_regs),
    }
    parada_motivo = paradas[-1].get("motivo") if paradas else None
    antes = [r["payload"].get("antes_do_desfecho")
             for r in decisoes.values()]
    qualidade = {
        "integridade": integridade,
        "decisoes_antes_do_desfecho_frac": (
            sum(1 for a in antes if a) / len(antes) if antes else None),
        "protocolo_ok": bool(
            integridade.get("ok") and antes and all(antes)),
    }
    return (sinais, distribuicao, marcos, qualidade, parada_motivo,
            bool(integridade.get("ok"))), baselines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", type=Path, default=DIR_B_PADRAO)
    ap.add_argument("--saida", type=Path, default=None)
    ap.add_argument("--dry-run-sinais-csv", type=Path, default=None)
    ap.add_argument("--sintetico", action="store_true",
                    help="simulações reduzidas; só com dry-run")
    ap.add_argument("--confirmo-autorizacao-etapa-d",
                    action="store_true")
    args = ap.parse_args()

    dry = args.dry_run_sinais_csv is not None
    if args.sintetico and not dry:
        print("ERRO: --sintetico só com --dry-run-sinais-csv.",
              file=sys.stderr)
        return 2
    if not dry and not args.confirmo_autorizacao_etapa_d:
        print("ERRO: Etapa D não autorizada. Aguardando autorização "
              "expressa do Kauã.", file=sys.stderr)
        return 2
    saida = args.saida or (args.dir / "etapa_d_resultado.json")
    if saida.exists():
        print("ERRO: saída já existe; recusando sobrescrever.",
              file=sys.stderr)
        return 2
    verif = comum.verificar_hash_congelamento()
    if not verif["confere"]:
        print("ERRO: hash de congelamento não confere.",
              file=sys.stderr)
        return 2

    replicas = 2000 if args.sintetico else comum.BOOTSTRAP_REPLICAS
    r1_sims = 5000 if args.sintetico else comum.R1_SIMULACOES
    if dry:
        sinais, distribuicao = sinais_do_csv(args.dry_run_sinais_csv)
        marcos = {"registrados": [], "fronteira_cruzada": False,
                  "nota": "dry-run: marcos sequenciais não se aplicam"}
        qualidade = {"protocolo_ok": False,
                     "nota": "dry-run mecânico sem conclusão"}
        metricas = avaliar(sinais, distribuicao, marcos, qualidade,
                           replicas=replicas, r1_sims=r1_sims)
        resultado = {"dry_run_mecanico_sem_conclusao": True,
                     "hash_congelamento": comum.HASH_CONGELAMENTO,
                     "metricas": metricas,
                     "classificacao": "dry_run_sem_conclusao"}
    else:
        (sinais, distribuicao, marcos, qualidade, parada_motivo,
         integridade_ok), baselines = sinais_do_registry(args.dir)
        metricas = avaliar(sinais, distribuicao, marcos, qualidade,
                           baselines=baselines)
        resultado = {"dry_run_mecanico_sem_conclusao": False,
                     "hash_congelamento": comum.HASH_CONGELAMENTO,
                     "metricas": metricas,
                     **classificar(metricas, integridade_ok,
                                   parada_motivo)}
        ledger = PValueLedger(str(args.dir / "pvalues.jsonl"))
        for metodo, p in (
                ("binomial_vs_breakeven",
                 metricas["p_binomial_secundario"]),
                ("r1_circular_shift",
                 (metricas["r1_circular_secundario"] or {})
                 .get("p_value"))):
            if p is not None:
                ledger.append("fase5:etapa_d:eth_reversao_15min",
                              metodo, p,
                              context={"seed": comum.SEED,
                                       "hash_congelamento":
                                           comum.HASH_CONGELAMENTO})
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(resultado, indent=1,
                                ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"classificacao": resultado["classificacao"],
                      "n_sinais": metricas["n_sinais_primarios"],
                      "ev_ref": metricas["ev_ref_payout_0_80"],
                      "n_eff": metricas["n_eff"]},
                     indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
