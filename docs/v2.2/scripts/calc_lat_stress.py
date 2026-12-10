#!/usr/bin/env python3
"""V2.2 — Especialista 4 (sec5_cop): verificacao numerica da leitura de C_lat.

Trabalho exclusivamente documental/analitico. Nenhum dado real, nenhum acesso
ao holdout, nenhuma alteracao no sistema. Somente stdlib (math, csv).

O que verifica (formulas derivadas no rascunho docs/v2.2/drafts/sec5_cop.md):
  (A) P(flip) do desfecho quando a entrada e a expiracao sao deslocadas de
      delta minutos: sob passeio aleatorio gaussiano sem drift, as janelas
      S_t e S_{t+delta} tem correlacao rho = (D-delta)/D e
      P(sinal difere) = arccos(rho)/pi. (Mesma identidade usada na V2.1 §2.1:
      Corr(Y_t,Y_{t+k}) = (2/pi)*arcsin(rho) implica P(flip) = arccos(rho)/pi
      para o par (S_t, S_{t+k}); aqui delta e o atraso, nao o lag entre apostas.)
  (B) Erro-padrao pareado do estresse t+1: D_i = win_ref_i - win_delayed_i
      em {-1,0,+1}; E[D] = f_adv - f_fav = C_lat/100; Var(D) = f_flip -
      (f_adv-f_fav)^2; SE = sqrt(Var(D)/n_eff); limite superior unilateral
      95% = C_lat + 1,645*SE. (Aproximacao normal; o metodo decisorio e o
      bootstrap por blocos da V2.1 §4 — aqui so a ordem de grandeza.)
  (C) Sensibilidade de M_total e do limiar de C-OP4 ao valor de C_lat,
      com C_div corrigido da V2.1 §1 (7,95 pp) e C_payout = 3,27 pp
      (q_p10 = 70% vs q_nominal = 80%).
  (D) Verificacao das identidades de breakeven usadas no rascunho.

Saidas: docs/v2.2/results/calc_lat_stress.csv (4 tabelas) e log em stdout.
Uso: python3 docs/v2.2/scripts/calc_lat_stress.py | tee docs/v2.2/logs/calc_lat_stress.log
"""
import csv
import math
import os

OUT = "docs/v2.2/results/calc_lat_stress.csv"


def p_flip(delta_min: float, D_min: float) -> float:
    """P(desfecho muda) ao deslocar entrada+expiracao de delta minutos."""
    assert 0 <= delta_min < D_min
    rho = (D_min - delta_min) / D_min
    return math.acos(rho) / math.pi


def se_paired(C_lat_pp: float, f_flip: float, n_eff: float) -> float:
    """SE (pp) da diferenca pareada p_ref - p_delayed, dado C_lat em pp."""
    d = C_lat_pp / 100.0
    var = f_flip - d * d
    return 100.0 * math.sqrt(var / n_eff)


def main() -> None:
    rows = []

    # (A) P(flip) por atraso e expiracao
    print("== (A) P(flip) do desfecho por atraso delta (janela deslocada) ==")
    print("delta | D=5min | D=10min | D=15min")
    for delta_s in (5, 15, 30, 60):
        delta = delta_s / 60.0
        vals = [p_flip(delta, D) * 100 for D in (5, 10, 15)]
        print(f"{delta_s:4d}s | {vals[0]:6.2f}% | {vals[1]:6.2f}% | {vals[2]:6.2f}%")
        for D, v in zip((5, 10, 15), vals):
            rows.append(["A_flip", f"delta={delta_s}s", f"D={D}min", f"{v:.4f}", "pp"])
    print("  Leitura: atraso de 5 s (p95-alvo de C-OP6) vira ~3,36% dos "
          "desfechos a 15 min; o estresse t+1 (60 s) vira ~11,70%.")

    # (B) SE pareada e limite superior do estresse t+1 (D=15, f_flip=11,70%)
    f15 = p_flip(1.0, 15.0)
    print("\n== (B) Estresse t+1 (D=15): SE pareada e limite superior 95% ==")
    print(f"f_flip(t+1, D=15) = {f15*100:.2f}%")
    print("C_lat pontual | n_eff=166 (12m a 5/dia) | n_eff=2551 (piso de poder)")
    for c in (0.0, 1.0, 3.0, 5.85):
        # 5,85 pp = f_flip*(2*0,75-1): alfa=0,75 (metade do caminho p/ adverso total)
        se166 = se_paired(c, f15, 166)
        se2551 = se_paired(c, f15, 2551)
        up166 = c + 1.645 * se166
        up2551 = c + 1.645 * se2551
        print(f"{c:6.2f} pp | SE {se166:5.2f} -> sup {up166:5.2f} pp | "
              f"SE {se2551:5.2f} -> sup {up2551:5.2f} pp")
        rows.append(["B_se_sup", f"C_lat={c}pp", "n_eff=166",
                     f"SE={se166:.4f};sup95={up166:.4f}", "pp"])
        rows.append(["B_se_sup", f"C_lat={c}pp", "n_eff=2551",
                     f"SE={se2551:.4f};sup95={up2551:.4f}", "pp"])

    # (C) M_total e limiar de C-OP4 vs C_lat (C_div=7,95; C_payout=3,27; residuo 2)
    print("\n== (C) M_total e limiar C-OP4 vs C_lat (C_div=7,95; C_payout=3,27) ==")
    p_star = 100.0 / 1.80
    for c in (0.0, 1.0, 3.0, 5.0, 5.36, 8.0, 10.16):
        m = 2.0 + 7.95 + 3.27 + c
        print(f"C_lat={c:5.2f} pp -> M_total={m:5.2f} pp -> limiar "
              f"IC_inf(p_ref) > {p_star + m:5.2f}%")
        rows.append(["C_mtotal", f"C_lat={c}pp", "M_total/limiar",
                     f"M={m:.4f};limiar={p_star + m:.4f}", "pp"])

    # (D) Identidades de breakeven
    print("\n== (D) Identidades ==")
    p70 = 100.0 / 1.70
    cpayout = p70 - p_star
    print(f"p*(80%) = {p_star:.4f}% ; p*(70%) = {p70:.4f}% ; "
          f"C_payout = {cpayout:.4f} pp (V2.1: 3,27 pp)")
    print(f"Checagem Demo 4 (V2.1 §5.3) com C_div corrigido e C_lat=1pp: "
          f"M = 2+7,95+3,27+1,00 = {2+7.95+3.27+1.0:.2f} pp; "
          f"limiar = {p_star + 2+7.95+3.27+1.0:.2f}% (V2.1: 69,81%)")
    print(f"Checagem Demo 3 (V2.1 §5.3): EV = 0,5*(0,57*0,70-0,43) + "
          f"0,5*(0,57*0,90-0,43) = "
          f"{0.5*(0.57*0.70-0.43)+0.5*(0.57*0.90-0.43):.4f} (V2.1: +0,0260)")
    rows.append(["D_ident", "p*(80%)", "", f"{p_star:.4f}", "%"])
    rows.append(["D_ident", "p*(70%)", "", f"{p70:.4f}", "%"])
    rows.append(["D_ident", "C_payout(70% vs 80%)", "", f"{cpayout:.4f}", "pp"])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tabela", "caso", "subcaso", "valor", "unidade"])
        w.writerows(rows)
    print(f"\nCSV gravado em {OUT} ({len(rows)} linhas).")


if __name__ == "__main__":
    main()
