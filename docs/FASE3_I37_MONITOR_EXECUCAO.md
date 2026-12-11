# I-37 — Primeira execução do monitor sobre dados reais

**Item:** I-37 (Wave 4). **Decisão-guia:** D-X11.
**Status:** EXECUTADO (caso só-leitura — autorizado pela tarefa).
**Data:** 11/12/2026, 03:35 UTC. **Autor:** W34-BANKOPS (Debi).
**Script:** `scripts/rodar_monitor_banco_real.py`.
**Relatório:** `storage/reports/monitoramento_20261211_033532.json`
(+ `.txt` com o mesmo conteúdo).

## 1. Verificação em código: o monitor só lê o banco

Lido `learning/monitor.py` (e `reports/cycle.py`):

- `check_degradation` (linha 206): SÓ LÊ — `fetch_all("performance")`
  + `detect_degradation` puro. Nenhuma escrita.
- `write_monitoring_report`: SÓ LÊ o banco — `fetch_all("performance")`,
  `count()` e `verify_integrity(persist=False)`; escreve SÓ o arquivo
  do relatório em `storage/reports/` (via `write_cycle_report`, que
  versiona `_2`, `_3`… em colisão — nunca sobrescreve).
- `snapshot_performance` ESCREVE (`append_performance_snapshot`) —
  o script NÃO o chama. Novos snapshots só na execução I-33.

**Ressalva de mecanismo (documentada, não ignorada):** `Memory`
não tem abertura em `mode=ro` — o construtor abre leitura-escrita
e o fechamento da última conexão pode consolidar o WAL no arquivo
principal. Por isso a execução foi feita sobre uma **cópia fresca
via API de backup** (fonte `mode=ro`, /tmp), com o sha256 do banco
vivo verificado antes e depois. O relatório reflete os dados reais
no instante da cópia. Execução direta no vivo exigiria um caminho
`mode=ro` em `Memory` — mudança de código para outro agente.

## 2. Execução

```
python3 scripts/rodar_monitor_banco_real.py
```

- Banco vivo sha256 antes e depois:
  `13a5a257e134d2c9737b4026c1065b06c487d320574ac27c73fc07a2f44c49ec`
  — **inalterado**.
- Cópia sha256 `828a65818d431b32dd27329646a8d406765cdd69e6bca1b0279bf19a0bffffd2`
  (idêntica à cópia da prova de 4 jobs do I-33 — mesmo banco vivo).
- Contagens da cópia antes = depois (assert do script — o monitor
  não escreveu nada).
- Integridade da cópia: `ok`, 21.941 linhas verificadas, 0 mismatches.
- Sem go-ahead (D-X11 não exige para saídas só-arquivo) e sem
  escrita no banco: as únicas escritas foram a cópia /tmp e o
  relatório em `storage/reports/`.

## 3. Resultado: baseline honesta — "amostra insuficiente"

15 combinações, 15 snapshots (1 por combinação, todos de
08/12/2026). `check_degradation` exige ≥ 2 snapshots por
combinação, então **todas as 15** devolvem:

```json
{"degraded": false, "severity": "nenhuma",
 "reasons": ["amostra insuficiente para comparar"]}
```

Não é "tudo certo" — é "não há baseline para comparar". O monitor
nunca rodou antes; o primeiro relatório ESTABELECE a baseline. A
segunda execução (após a I-33 gravar novos snapshots) poderá
detectar degradação de verdade.

Limiares do monitor v1 (§4.6.2) são PROVISÓRIOS (P-45) — a
interpretação futura deles precisa de decisão.

## 4. Próximos passos

- Rodar o script novamente após a execução I-33 (novos snapshots)
  — aí o monitor passa a comparar de fato.
- Não agendar cron até haver 2+ snapshots por combinação (hoje o
  relatório seria sempre "amostra insuficiente").
- Se o coordenador quiser execução direta no vivo (sem cópia),
  outro agente precisa implementar abertura `mode=ro` em `Memory`.
