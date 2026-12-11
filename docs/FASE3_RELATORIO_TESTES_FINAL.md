# Fase 3 — Relatório final de testes (reprodução da suíte)

**Data:** 11/12/2026 (08:03–08:17 America/Rio_Branco; 13:03–13:17 UTC).
**Branch:** `fase3-etapa1`. **HEAD:** `4f82da1deb0201370297874f5006c8091e1e5c45`
("2a re-auditoria final da Fase 3 (independente): 119/120 corrigidos + I-33
em codigo — Fase 3 PODE ser declarada concluida").
**Objetivo:** reproduzir a suíte completa de 1.128 testes nos dois
intérpretes do projeto e guardar os logs como evidência do fechamento da
Fase 3. Nenhum teste foi alterado, afrouxado ou pulado para esta reprodução.

## Execuções

| Intérprete | Versão | Comando exato | Início (UTC) | Duração da suíte | Resultado |
|---|---|---|---|---|---|
| `python3` do sistema (`/usr/bin/python3`) | Python 3.12.3 | `python3 -m unittest discover -s tests` | 2026-12-11T13:03:34Z | 392,917 s (parede: 396 s) | **1.128 testes, OK**, exit 0 |
| `.venv` (`.venv/bin/python`) | Python 3.12.3 | `.venv/bin/python -m unittest discover -s tests` | 2026-12-11T13:12:35Z | 307,098 s (parede: 309 s) | **1.128 testes, OK**, exit 0 |

Ambos os intérpretes usam os pins de `requirements.txt` (numpy 1.26.4,
pandas 2.1.4); o `python3` do sistema é o ambiente canônico documentado no
README e o `.venv/` está sincronizado com os mesmos pins (I-72).

Falhas: **0**. Erros: **0**. Nas duas execuções.

## Logs

- `evidencias/suite_20261211_130334_4f82da1_python3.txt` — saída completa
  (stdout + stderr) da execução com `python3`, com cabeçalho (comando,
  interpretador, HEAD, início) e rodapé (fim, duração, exit code).
- `evidencias/suite_20261211_131235_4f82da1_venv.txt` — idem para o `.venv`.

## Nota de transparência

A primeira tentativa da execução no `.venv` (início 13:10:13Z) foi
interrompida por um reinício do runtime de execução, cerca de 2 minutos
depois do início, sem resultado. O log parcial foi removido e a execução
foi refeita do zero (13:12:35Z), com a nota registrada no cabeçalho do log.
O resultado acima é o da reexecução completa.

## Contexto

A suíte cresceu de 580 testes (baseline no início da correção total) para
1.128 ao fim da Fase 3. A 2ª re-auditoria independente já havia medido
1.128 testes OK em 336,690 s sob `python3`
(`docs/FASE3_REAUDITORIA_FINAL_2.md`); esta reprodução confirma o mesmo
resultado nos dois intérpretes, no HEAD final da fase.
