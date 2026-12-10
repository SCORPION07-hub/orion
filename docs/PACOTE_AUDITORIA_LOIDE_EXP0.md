# Pacote de auditoria — EXP-0 (para o Loide)

Data: 06/12/2026. Solicitante: Atlas. Auditor: Loide (independente).
Objeto: o relatório atualizado da EXP-0 (`docs/EXP0_RELATORIO.md`).

**EXP-0 aprovada pelo Atlas em 06/12/2026.** Esta auditoria não
reaprova o que o Atlas já aprovou — ela procura o que os 228 testes
não detectaram. Depois dela, o Atlas decide sobre a EXP-1.

## 1. O que auditar (escopo do Atlas)

1. Integridade do cálculo de equity e liquidação.
2. Tratamento de gaps em stops e takes.
3. Validação do warm-up.
4. Reprodução do legacy.
5. Possíveis falhas que os 228 testes não detectaram.

**Fora do escopo:** novas estratégias, EXP-1, R1 real, bootstrap de
estratégias, abertura do holdout, `core` e dashboard.

## 2. Documentos para ler (nesta ordem)

1. `docs/EXP0_RELATORIO.md` — o relatório auditado (§1–§11).
2. `docs/PLANO_EXPERIMENTOS.md` §9 — especificações da EXP-0
   (G0, R1, bootstrap, Calmar, modo legacy) e §9.7 (decisões do Atlas).
3. `docs/RESUMO_TECNICO.md` — resumo técnico do projeto.
4. `docs/REAVALIACAO_ESTRATEGIAS.md` — os resultados que o legacy
   deve reproduzir.

## 3. Código para auditar (arquivo e função)

| Ponto | Arquivo | O que verificar |
|---|---|---|
| Equity e liquidação | `strategies/backtest.py` (`_run`, `run_backtest`, `evaluate_strategy`) | A equity é construída na mesma simulação que os trades? O último ponto da equity é o valor de mercado antes da liquidação? `final_capital_mark_to_market`, `final_capital` e `liquidation_cost` são coerentes entre si e com os trades? |
| Equity e liquidação | `strategies/metrics.py` (`compute_metrics`, `max_drawdown`, `calmar_ratio`) | O drawdown usa a equity avaliada (sem warm-up)? O Calmar usa o CAGR líquido e o DD da mesma equity? `calmar_ratio` com DD zero é indefinido, nunca infinito? |
| Gaps | `risk/guards.py` (`check_stop_take_ohlc`) | Gap abaixo do stop executa na abertura? Gap acima do take executa na abertura? Sem `open_price`, o comportamento antigo é preservado? O stop prevalece no conflito no mesmo candle? |
| Gaps | `risk/manager.py` (`should_exit_ohlc`) | A abertura é repassada corretamente? |
| Gaps | `scripts/risk_demo.py` | A demonstração passa a abertura de cada candle? Os números mudaram? (Esperado: idênticos — ver §5.) |
| Warm-up | `strategies/backtest.py` (`_run`, `_validate_warm_up`) | Sinais do warm-up não executam? A equity começa na primeira linha avaliada? O B&H vai do close de `warm_up` ao último? O 70/30 é sobre as linhas avaliadas? |
| Warm-up | `strategies/walkforward.py` (`walk_forward`) | As janelas começam após o warm-up? Os sinais do teste foram calculados com o histórico anterior? |
| Warm-up | `indicators/warmup.py` (`verify_warmup`, `warmup_error`) | A comprovação é recusada sem histórico suficiente? A referência tem ao menos o dobro de histórico que o warm-up testado? O erro é normalizado pela amplitude da coluna? As colunas cobertas são as usadas pelas estratégias? |
| Legacy | `scripts/legacy_check.py` (`compare_all`) | As tolerâncias foram definidas antes da execução? A comparação cobre trades, retornos, taxas, drawdown, PF, acerto, expectância, capital final e o resumo do walk-forward? Nenhum arquivo original foi alterado? |
| R1 / bootstrap | `strategies/r1.py`, `strategies/bootstrap.py` | A especificação está correta, mesmo sem execução? O valor-p do R1 nunca é zero? O bootstrap reamostra meses completos? |

## 4. Como reproduzir

```bash
cd orion
.venv/bin/python -m unittest discover -s tests          # 228 testes
.venv/bin/python scripts/legacy_check.py                # 14/14
.venv/bin/python scripts/risk_demo.py                   # demonstração
.venv/bin/python -m unittest tests.test_exp0_warmup -v  # prova de warm-up
```

- Os testes usam mock (sem rede), exceto a prova de warm-up com o
  histórico real de BTC 1h em `storage/history/coinbase/BTC_1h.csv`
  (17.519 linhas, local).
- A demonstração usa o histórico de 2 anos em `storage/history/`.

## 5. Afirmações a verificar (com os números do relatório)

Custos de exemplo em todos os itens abaixo: **fee 0,1% por lado +
slippage 5 bps por execução** (não é taxa universal — é o exemplo
declarado do projeto; o padrão do motor é zero).

**A1. 228/228 testes aprovados.** Rode a suíte completa e confirme
o número.
**A2. Legacy 14/14.** Rode `scripts/legacy_check.py` e confirme.
**A3. Warm-up 200 abaixo de 1e-6 no BTC 1h real.** Rode
`tests.test_exp0_warmup.TestVerifyWarmupRealData` e confirme.
Warm-up 35 não comprova. Avalie se exigir o dobro de histórico
como referência é suficiente, ou se deveria ser maior.
**A4. Gap no stop executa na abertura.** Verifique os testes com
gaps sintéticos. Medição correta na demonstração (BTC 1h, 461
trades): **0 candles** com o open além do stop ou do take enquanto
a posição estava aberta; **0 saídas por gap** (88 stops disparados
pela mínima intradiária, 54 takes pela máxima). Por isso a
demonstração não mudou (-54,59%, 461 trades). O argumento anterior
("não há gaps acima de 2% ou 4% vs fechamento anterior") estava mal
formulado — ver errata §8.
**A5. MTM contra liquidação.** No cenário de teste (capital 10.000,
entrada 110, saída 130, fee 0,1% + slippage 5 bps): MTM 11.800,46,
liquidação 11.782,77, custo 17,69 (0,15% do MTM). Refaça a conta
à mão.
**A6. Custos conferidos manualmente.** Entrada 110,055, taxa 10 e
saída 119,94 no round trip; saída 129,935 na liquidação final.
Refaça a conta à mão.
**A7. Reconciliação.** O livro de operações recomposto é igual ao
capital final, na tolerância de 0,01%? A equity começa no capital
inicial? Medição real no BTC 1h TrendRSI: diferença relativa
**3,5e-15** — onze ordens abaixo da tolerância; caberia em 1e-9.
A tolerância de 0,01% é frouxa para o que mede (ver errata §8).

## 6. Ângulos que os testes podem não cobrir

- **Warm-up em `evaluate_strategy`:** o in-sample começa na linha
  de `warm_up`, mas seus sinais foram calculados com o histórico
  completo (incluindo o warm-up). Isso é o comportamento pretendido
  (histórico anterior como aquecimento) — confirme que não há vazamento
  do out-of-sample para o in-sample.
- **Walk-forward com warm-up:** as janelas usam a série avaliada;
  confirme que o teste de uma janela não usa sinais calculados com
  dados de janelas futuras.
- **Gap no take por simetria:** a regra foi aplicada ao take sem
  decisão explícita do Atlas para esse lado (ele depois confirmou:
  "mantenha"). Verifique se há algum caso em que executar o take na
  abertura é incorreto.
- **Abertura igual ao limite:** `open_price == stop` ou
  `open_price == take` — o comportamento é o esperado?
- **OBV/VWAP fora da prova de warm-up:** a prova cobre só EMA/RSI/
  MACD. Confirme que nenhum sinal usa OBV/VWAP (TrendRSI usa
  `volume_ratio`, não OBV).
- **Tolerância do legacy (1e-9) vs reconciliação (0,01%):** duas
  tolerâncias diferentes para coisas diferentes — confirme que cada
  uma é adequada ao que mede.
- **Calmar com equity curta:** o CAGR usa nº de pontos da equity /
  períodos por ano — confirme a convenção de anualização.
- **Custos na liquidação final do walk-forward:** cada janela de
  teste liquida no último close — confirme que o custo de saída é
  contabilizado em todas as janelas.

## 7. Formato esperado do relatório de auditoria

Para cada um dos 5 pontos do escopo: **aprovado / aprovado com
ressalva / reprovado**, com evidência (arquivo, linha, cálculo ou
teste reproduzido). Liste divergências encontradas, mesmo as
pequenas, e diga explicitamente se alguma delas bloqueia a EXP-1.
Inclua uma seção de "falhas que os testes não detectaram", se houver.

O relatório de auditoria deve ser enviado ao Atlas, que decide
sobre a EXP-1.

## 8. Errata — correções após o relatório parcial do Loide (06/12/2026)

O Loide auditou só o PDF (sem o repositório) e encontrou os
problemas abaixo. Todos foram verificados contra o código e os
dados reais; as correções de documento já estão aplicadas. As
correções de código propostas aguardam decisão do Atlas, depois
do relatório completo — nada foi alterado no motor durante a
auditoria.

1. **Rótulo 283/377 (PDF §3):** o PDF juntou "283 trades no teste"
   (walk-forward) com "-76,33% líquido" (full, 377 trades) na mesma
   frase. O correto: full -76,33%, 377 trades, DD 79,04%;
   walk-forward 283 trades no teste, PF 0,56, 1/6 janelas. Os
   documentos-fonte (`docs/REAVALIACAO_ESTRATEGIAS.md`, linhas 24
   e 44, e o snapshot JSON) estavam certos; o erro foi da síntese
   do PDF. Linha corrigida no resumo técnico.
2. **Argumento de gaps (afirmação A4):** "não há gaps acima de 2%
   ou 4% vs fechamento anterior" não prova que a demonstração ficou
   igual — stop/take se medem contra o nível da ordem (entrada ×
   0,98 / × 1,04), não contra o fechamento anterior. Medição
   correta executada (script de verificação, fora do repositório):
   0 candles com open além do limite com posição aberta, 0 saídas
   por gap, 88 stops pela mínima e 54 takes pela máxima. A
   conclusão (demonstração inalterada) se mantém, com o teste certo.
3. **Reconciliação 0,01%:** o Loide está certo, a tolerância é
   frouxa. Diferença relativa real medida no BTC 1h TrendRSI:
   3,5e-15 — caberia em 1e-9. Proposta para o Atlas: apertar a
   tolerância do teste `test_trade_book_matches_equity`
   (`tests/test_exp0_g0.py`, linha 105) para 1e-9.
4. **Calmar N vs N-1:** o CAGR usa `len(equity)` pontos, e não
   N-1 intervalos (`strategies/metrics.py`, `cagr` e
   `calmar_ratio`). Diferença medida: 3,9e-05 relativa no BTC 1h
   full (N=17.519) e 2,1e-03 no PETR4 1d full (N=496) — pequena,
   maior em janelas curtas. Proposta para o Atlas: usar N-1.
   Os períodos por ano **não** são uma constante única: são por
   ativo (8760 BTC 1h, 252 diário) em `scripts/reevaluate.py`
   (ASSETS) e `scripts/walkforward_report.py` (linhas 71 e 80).
5. **Status da Etapa 5:** "implementada" e "aguardando aprovação"
   não se contradizem, mas a redação era ambígua. Agora está
   explícito em todos os documentos: implementada, **não aprovada**,
   aguardando decisão do Atlas.
6. **Taxas não declaradas:** os exemplos das afirmações A5/A6 agora
   declaram fee 0,1% por lado + slippage 5 bps (os valores do
   teste `tests/test_exp0_g0.py`, linhas 32-33).
7. **Numeração:** as afirmações agora são A1–A7, para não colidir
   com a numeração das seções no PDF.
