# scripts/arquivo/ — scripts históricos arquivados (Wave 2a, 10/12/2026)

**NÃO EXECUTAR.** Estes scripts são o registro histórico de como o
holdout foi lido antes do fechamento H1 (P-38). Eles contêm chamadas
`load_history(..., period="4y")` SEM sessão — hoje recusadas pela
guarda em `data/history.py` (levantam `ValueError`). Foram movidos
para cá (com `git mv`, o histórico é preservado) para que nenhum
caminho vivo do repositório leia o holdout sem `HoldoutSession`.

| Arquivo | O que era | Por que foi arquivado |
|---|---|---|
| `collect_history_4y.py` | Coleta do histórico de 4 anos (EXP-1, passo 3): escrevia `storage/history_4y/` e dividia sem sessão | Coleta one-shot já executada (06/12/2026); reexecutar seria reescrever o holdout. Uma coleta futura, se autorizada, precisa ser reconstruída sob sessão — não reativando este arquivo. |
| `diagnose_regime.py` | Diagnóstico pré-registrado de frequência de sinais e regime (06/12/2026) | Diagnóstico histórico já executado; resultado em `docs/DIAGNOSTICO_REGIME.md` e `storage/reports/diagnostico_regime_2026-12-06.json`. |
| `diagnose_macd_1h.py` | Investigação diagnóstica do MACD BTC 1h (06/12/2026) | Diagnóstico histórico já executado; resultado em `docs/DIAGNOSTICO_MACD_BTC1H.md` e `storage/reports/diagnostico_macd_btc1h_2026-12-06.json`. |
| `primeira_carga_fase3.py` | Primeira carga da Fase 3: reexecução EXP-1/EXP-2 no desenvolvimento + checkpoint | One-shot já executado (08/12/2026, checkpoint `67a164b8-38a1-45bb-8b3c-1407e0c0214d`). As cargas passadas são fato consumado validado (P-38, opção A) e sua REPETIÇÃO É PROIBIDA — reexecutar este script seria uma nova carga sem sessão. |
| `aplicar_erratas_b5.py` | Aplicação das 14 erratas canônicas B5 no banco real (P-03/P-04) | One-shot já executado (10/12/2026, erratas seq 29–42 no banco). Movido para cá na Wave 3/4 (M-21). Reexecutar é recusado pelo próprio script (one-shot) e seria uma segunda aplicação das mesmas erratas. |
| `preparar_reclassificacao_exp1_i30.py` | Preparação + execução da reclassificação I-30 da EXP-1 (aprendizado seq 44) | One-shot já executado (11/12/2026 00:57:28Z, aprendizado seq 44 no banco). Movido para cá na Wave 3/4 (M-21). Reexecutar é recusado pelo próprio script (one-shot). |

Regras:
- Nenhum teste, script ou documento vivo importa ou executa estes
  arquivos. A única exceção é `tests/test_exp1_collection.py`, que
  importa `collect_history_4y.py` POR ESTE CAMINHO só para testar
  duas funções puras (`_trim_to_window` e, via `data.brapi`,
  `parse_ohlcv`) — sem executar carga nem leitura.
- Se um dia for preciso reexecutar EXP-1/EXP-2, o caminho é
  `scripts/reevaluate_lab.py` / `scripts/run_exp2.py`, com sessão
  (`--sessoes` / `--sessao`) mintada por `open_holdout` — nunca
  reativando estes arquivos.
- Não apagar sem deixar rastro: o `git log --follow` destes arquivos
  é o registro de como o holdout foi tocado no passado.
