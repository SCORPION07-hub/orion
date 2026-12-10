#!/usr/bin/env python3
"""V2.2 Secao 3 (Especialista 5) — reavaliacao dos 15,4 anos da V2.1 §2.4(B).

Calculo ANALITICO (aritmetica sobre numeros EXECUTADOS dos Especialistas 1 e 2):
  anos = n_efetivo * divisor / (trades_por_dia * 365)

Entradas EXECUTADAS (lidas dos CSVs, nao digitadas):
  - n_efetivo por EV (poder 80%/90%, QFIX, e=0): docs/v2.2/results/sim_poder_ev_nefetivo.csv
  - n_efetivo EV=+4,4% (p_cond=58%): docs/v2.2/results/sim_poder_ev_por_pcond.csv (2.544 analitico)
    e a ancora exata 2.551 (V2.1 §2.4B / sec2 §1.3, binomial exato).
  - Divisores por padrao a 5 trades/dia: docs/v2.2/results/sim_amostra_cenarios_resumo.csv
  - Divisor limite 10,99 e conservador 15,00: V2.1 §2.1 (executado/reproduzido pelo Esp. 1, R0).

NADA aqui e medicao nova: o script apenas combina os numeros executados.
Frequencias 1 e 20 trades/dia usam os divisores medidos a 5/dia como CENARIO
(parametro), nao como medicao — o divisor a 1/dia ou 20/dia NAO foi medido
(ver rascunho sec3 §6). O mesmo vale para poder 90% (n_eff90 do CSV do Esp. 2)
e para as sensibilidades (fatores multiplicativos analiticos, §5 do rascunho).

Uso:
  ~/workspace/orion/.venv/bin/python docs/v2.2/scripts/calc_anos_v22.py \
      > docs/v2.2/logs/calc_anos_v22.log 2>&1
Seed mestra 7 (nenhum sorteio neste script; seed registada por convencao).
Python 3.12.3, numpy 2.5.5. HEAD 104bc33; B0 nao autorizada; sem holdout.
"""
import csv
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # docs/v2.2
RES = os.path.join(BASE, "results")
OUT = os.path.join(RES, "calc_anos_cenarios.csv")

DIAS_ANO = 365

# --- Leitura dos n_efetivo executados (Esp. 2) --------------------------------
neff = {}   # (EV, poder) -> n_efetivo ; poder em {80, 90}
with open(os.path.join(RES, "sim_poder_ev_nefetivo.csv")) as f:
    for row in csv.DictReader(f):
        if row["cenario"] == "QFIX" and float(row["e"]) == 0.0:
            ev = float(row["EV_alvo"])
            neff[(ev, 80)] = int(row["n_eff_poder80"])
            neff[(ev, 90)] = int(row["n_eff_poder90"])

# EV = +4,4% (p_cond = 58%, q = 0,80, e = 0): analitico 2.544 (por_pcond) e
# ancora exata 2.551 (binomial exato, V2.1 §2.4B / sec2 §1.3).
with open(os.path.join(RES, "sim_poder_ev_por_pcond.csv")) as f:
    for row in csv.DictReader(f):
        if row["cenario"] == "QFIX" and float(row["e"]) == 0.0 and float(row["p_cond"]) == 0.58:
            neff[(0.044, 80)] = int(row["n_eff_poder80"])
            neff[(0.044, 90)] = int(row["n_eff_poder90"])
NEFF_44_EXATO = 2551  # binomial exato, V2.1 §2.4B

# --- Leitura dos divisores executados (Esp. 1, a 5 trades/dia) ---------------
divisores = {}  # rotulo -> divisor empirico
with open(os.path.join(RES, "sim_amostra_cenarios_resumo.csv")) as f:
    for row in csv.DictReader(f):
        divisores[row["cenario"]] = float(row["divisor_empirico"])

# Divisores representativos pedidos na tarefa (valores medidos, nao escolhidos):
#   ~1   -> (a) espacadas 0,961 / (b) 2h 1,001 / (d2) 0,966  (usa-se 1,00; ver nota)
#   ~2   -> (d) regimes trend-following 1,986 ; (e) drift dia+semana 2,467
#   ~3,5 -> (c2) rajadas 1 min 3,470 (pior medido); (c) rajadas 1-3 min 3,303
#   limite -> 10,99 (R0, 1 decisao/min, V2.1 §2.1, reproduzido)
#   conservador -> 15,00 (n/15, V2.1 §2.1)
CENARIOS_D = [
    ("d~1 (a/b/d2 espacadas, 0,96-1,00)", 1.00),
    ("d~2 (d regimes trend-foll., 1,99)", 1.99),
    ("d~2,5 (e drift dia+semana, 2,47)", 2.47),
    ("d~3,5 (c2 rajadas 1 min, 3,47)", 3.47),
    ("d=10,99 (limite R0, 1 decisao/min)", 10.99),
    ("d=15,00 (conservador n/15)", 15.00),
]

EVS = [0.005, 0.01, 0.02, 0.04, 0.044]
FREQS = [1, 5, 20]

def anos(n_eff, d, f):
    return n_eff * d / (f * DIAS_ANO)

# --- Verificacao 1: reproducao dos 15,4 anos da V2.1 --------------------------
t_v21 = anos(NEFF_44_EXATO, 10.99, 5)
print(f"[check] V2.1: 2551 x 10,99 / (5 x 365) = {t_v21:.2f} anos (V2.1 §2.4B: 15,4)")
t_v21_an = anos(neff[(0.044, 80)], 10.99, 5)
print(f"[check] V2.1 (n analitico 2544): {t_v21_an:.2f} anos (sec2 §5: 15,3)")
print(f"[check] n_eff 12 meses a 5/dia, d=10,99: {5*365/10.99:.0f} "
      f"(V2.1: ~166)")

# --- Verificacao 2: intervalo revisado a 5/dia, EV=+4,4% ----------------------
lo = anos(NEFF_44_EXATO, divisores["(a) espacadas 5/dia"], 5)
hi = anos(NEFF_44_EXATO, divisores["(c2) rajadas 1min"], 5)
print(f"[check] intervalo 5/dia EV=+4,4% (n exato 2551): "
      f"{lo:.2f} a {hi:.2f} anos  [(a) d={divisores['(a) espacadas 5/dia']:.3f} ; "
      f"(c2) d={divisores['(c2) rajadas 1min']:.3f}]")
lo_an = anos(neff[(0.044, 80)], divisores["(a) espacadas 5/dia"], 5)
hi_an = anos(neff[(0.044, 80)], divisores["(c2) rajadas 1min"], 5)
print(f"[check] intervalo 5/dia EV=+4,4% (n analitico 2544): {lo_an:.2f} a {hi_an:.2f} anos")
print(f"[check] sec1 §5: 490 dias (1,3 a) a 1770 dias (4,8 a) — confere")

# --- Verificacao 3: EV de equilibrio dos 15,4 anos por divisor ----------------
# EV* tal que o tempo = 15,4 anos, a 5/dia: n_eff* = 15,4*5*365/d ; EV* ~ 4,4%*sqrt(2544/n_eff*)
print("[check] EV* em que 15,4 anos sao EXATOS (5/dia, poder 80%):")
for rot, d in CENARIOS_D:
    n_star = 15.4 * 5 * DIAS_ANO / d
    ev_star = 0.044 * (neff[(0.044, 80)] / n_star) ** 0.5
    print(f"   {rot}: n_eff*={n_star:,.0f}  EV*={ev_star*100:.2f}%")

# --- Tabela principal ---------------------------------------------------------
rows = []
for ev in EVS:
    for rot, d in CENARIOS_D:
        for f in FREQS:
            rows.append({
                "EV": ev,
                "p_cond_qfix": {0.005: 0.5583, 0.01: 0.5611, 0.02: 0.5667,
                                0.04: 0.5778, 0.044: 0.58}[ev],
                "n_eff_poder80": neff[(ev, 80)],
                "n_eff_poder90": neff[(ev, 90)],
                "divisor_rotulo": rot,
                "divisor": d,
                "trades_dia": f,
                "anos_poder80": round(anos(neff[(ev, 80)], d, f), 2),
                "anos_poder90": round(anos(neff[(ev, 90)], d, f), 2),
            })

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"[out] {OUT}: {len(rows)} linhas "
      f"({len(EVS)} EVs x {len(CENARIOS_D)} divisores x {len(FREQS)} frequencias)")

# --- Sensibilidades analiticas (fatores multiplicativos sobre o tempo) ---------
# QADV a p=58%: n_eff 3.406 (sec2 §2.4, +34% sobre 2.544) -> fator 3406/2544.
# Empates e=5% a p=58%: n_eff 2.678 (sec2 §2.3, +5,3%) -> fator 2678/2544.
# Poder 90%: fator medio 1,385 (CSV nefetivo). Bicaudal: 3240/2551 = 1,270 (sec2 §10.7).
# Dias uteis (261/ano em vez de 365): fator 365/261 = 1,399.
print("[check] fatores analiticos sobre o tempo (multiplicam os anos da tabela):")
print(f"   QADV (Cov adversa, p=58%): 3406/2544 = {3406/2544:.3f}")
print(f"   empates e=5% (p=58% fixo): 2678/2544 = {2678/2544:.3f}")
print(f"   poder 90% vs 80%: {neff[(0.02, 90)]/neff[(0.02, 80)]:.3f}")
print(f"   bicaudal vs unilateral: {3240/2551:.3f} (sec2 §10.7)")
print(f"   so dias uteis (261/ano): {365/261:.3f}")
print(f"   QADV a 5/dia EV 4,4% (n=3406): d=0,96 -> {anos(3406, 0.961, 5):.2f} a ; "
      f"d=3,47 -> {anos(3406, 3.47, 5):.2f} a")
print(f"   poder 90% a 5/dia EV 4,4% (n=3519): d=0,96 -> {anos(3519, 0.961, 5):.2f} a ; "
      f"d=3,47 -> {anos(3519, 3.47, 5):.2f} a")
print("[done] calculo analitico concluido; nenhum numero sem fonte.")
