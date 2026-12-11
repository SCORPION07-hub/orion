# Fase 5 — Etapa A: resultado da triagem histórica

Execução autorizada explicitamente pelo Kauã em 11/12/2026 às 10:38 (America/Rio_Branco).
Desenho congelado: `docs/FASE5_PRE_REGISTRO_V2.md` (commit `b72293d`); prontidão:
`docs/FASE5_ETAPA_A_PRONTIDAO.md` (commit `35fe3fb`). Hash de congelamento verificado
antes da coleta e da análise:
`c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`.

Checklist executado exatamente como preparado, sem alterações de código congelado,
parâmetros, critérios ou janela:

```bash
python3 scripts/fase5/teste_sintetico.py          # todos passaram
python3 scripts/fase5/coletar_etapa_a.py --dry-run
python3 scripts/fase5/coletar_etapa_a.py --confirmo-autorizacao-kaua
python3 scripts/fase5/validar_etapa_a.py
python3 scripts/fase5/analisar_etapa_a.py
```

## Coleta e qualidade dos dados

- Fonte: Coinbase Exchange, candles públicos ETH-USD, granularidade 60 s.
- Janela de avaliação registrada: [2023-11-05, 2025-11-05) UTC, com 300 candles de
  aquecimento anteriores. Coleta em 11/12/2026, 15:39–15:59 UTC, 3.510 requisições,
  sem paradas (nenhum 429).
- Candles únicos: 1.052.940 (1.052.640 da janela + 300 de aquecimento).
- **Completude da janela: 100%** (mínimo exigido 99,9%). Lacunas: 0. Duplicados: 0.
  Desalinhados: 0. OHLC inconsistentes: 0. Preços não positivos: 0.
- Volume zero: 567 candles (0,054%). Pela regra travada na prontidão, 749 pontos da
  grade de 5 min foram descartados por volume zero na janela trailing; 202.640 pontos
  sem sinal. Descartes por lacuna: 0.

## Resultado da hipótese primária

Hipótese única (m=1): ETH, reversão Bollinger(20, 2σ)+RSI(14, 30/70), expiração 15 min,
grade de 5 min, entrada no open t+1, payout de referência 0,80, empate reembolsado.

| Métrica | Valor |
|---|---|
| Sinais negociados | 7.136 |
| Wins / losses / empates | 3.972 / 3.159 / 5 |
| Win rate decisiva | 55,70% (equilíbrio a payout 0,80: 55,56%) |
| **EV de referência (payout 0,80)** | **+0,26% por trade** |
| IC95 do EV (bootstrap blocos 7d, B=20.000) | [−1,91%, +2,44%] — **cruza zero** |
| n_eff | 6.512 (n/1,11 = 6.424 ao lado) |
| p_R1 circular (100.000 sims, min_shift=3, seed 20261211) | ≈ 1,0×10⁻⁵ (piso da simulação) |
| p binomial secundário vs breakeven | 0,414 |
| Brier descritivo | 0,263 |

Metades temporais: 2023-11-05→2024-11-05, n=3.560, EV +0,32%;
2024-11-05→2025-11-05, n=3.576, EV +0,20%. Concentração máxima numa metade: 50,1%.

Tercis de volatilidade (EV): −0,23% / +0,67% / +0,34%.

Baselines descritivos (grade elegível n=209.776): sempre CALL −8,87%;
sempre PUT −11,11%; aleatório −9,65%; momentum5 −11,97%.

Sensibilidade a payout (EV): 0,70 → −5,31%; 0,75 → −2,52%; 0,80 → +0,26%;
0,85 → +3,04%; 0,90 → +5,83%. Empate tratado como perda: EV +0,19%.

## Veredito do portão (V2 §6.1): **CONTINUA**

Critérios de continuação, todos cumpridos: EV > 0 (+0,26%); p_R1 < 0,05 (≈1,0×10⁻⁵);
concentração ≤ 70% (50,1%); n_eff ≥ 1.000 (6.512). Critérios de refutação não
disparados: IC95 do EV não está todo abaixo de zero e EV > −2%.

**Leitura honesta, sem maquiagem:** passar no portão de triagem não é vantagem
demonstrada. O EV pontual de +0,26% é pequeno, o IC95 cruza zero e o teste binomial
contra o breakeven não é significativo (p=0,414). O R1 significativo indica alinhamento
temporal dos sinais contra a referência deslocada, não lucratividade contra o equilíbrio
do payout. Um efeito dessa magnitude está muito abaixo do efeito de desenho (+4,4%) e
seria facilmente consumido por divergência de preços da corretora, payout efetivo menor
que 0,80 ou latência — exatamente o que as Etapas B e C existem para medir. A Etapa A
cumpriu seu papel: a hipótese não foi refutada pelo histórico intocado e segue para
validação forward, que exige autorização própria. Nada aqui autoriza a Etapa B, C0 ou a
Etapa C (bloqueada até esclarecimento formal claro da Olymp Trade e autorização
específica), nem dinheiro real. Holdout não acessado.

## Artefatos e hashes (SHA-256)

Dados brutos e resultados em `storage/fase5/etapa_a/` (ignorado pelo git, conforme o
desenho de prontidão); manifesto com hash de cada chunk coletado.

| Arquivo | SHA-256 |
|---|---|
| `ETH-USD_1m.csv` | `f85b292ef8b50194e5a51afa2d5712d349fdc2f398a41b1c73b8f80c9366a2a7` |
| `manifesto.json` | `a8bda5b30b417a9a9ca3fe3207f3081a053976649c46dd309c724628a28b03b1` |
| `qualidade.json` | `24c56ed461aeecd211f23a0d29444aa5d261875ebb44e82225422baec5e798de` |
| `resultados.json` | `4c950d44072c95458b431e111f64741953bae627719fc887ecabc85d8ecd0049` |
| `sinais.csv` | `5ac3d2340ce0e26eb8cd4d807473973e7314c37c2673256a1b6ba4ea20edbb76` |
| `pvalues.jsonl` (ledger append-only, 2 registros) | `88f41b1abaa56771db22cefb3cfb1f1ce7de91c31c1b748b434726256d82043d` |
| `coleta.log` | `c40232897bff783bffee62eb7bca6af4391ecd6bff0fc9d99085eadb09550449` |
| `analise.log` | `44ad6cbea40f82fe01db192afb32bc3a72a60911aa0b0f9fa740f1e7d00cf5a9` |
