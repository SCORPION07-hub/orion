# Relatório de execução — teste flaky + tipos NumPy

**Data:** 07/12/2026
**Origem:** proposta `docs/PROPOSTA_FLAKY_NUMPY.md` (pedido do Atlas em 07/12/2026 às 13:25).
**Autorização:** Kauã em 07/12/2026 — "autorizo tudo oq vc achar bom" (execução da
proposta, coerção NumPy como recomendado, e envio ao Atlas de cópia independente do
espelho do A1).
**Status:** EXECUTADO e verificado. Nenhum código fora do escopo autorizado foi alterado.

## 1. Teste flaky — corrigido

**Arquivo:** `tests/test_core_memory.py` (`test_tamper_prev_hash_breaks_chain`).

A correção aplicada é a da proposta §2: o teste lê o `prev_hash` atual, escolhe um
primeiro caractere garantidamente diferente (`'f'` → `'0'`, senão `'f'`) e confirma
com duas asserções que o UPDATE realmente alterou a linha antes de verificar a cadeia.

**Reprodução:** 200 execuções do teste corrigido — **200/200 OK, 0 falhas, 0 erros**
(log em `storage/reports/flaky_numpy_2026-12-07/teste_flaky_200x.txt`). Antes da
correção, a taxa de falha era ~1/16 (o hash original começava com `'f'`).

**Testes irmãos verificados:** `test_tamper_value_breaks_chain`,
`test_tamper_created_at_only_breaks_chain`, `test_delete_row_breaks_chain` e
`test_reorder_seq_breaks_chain` não têm o mesmo padrão — os valores de adulteração
(`scope='operacao_real'`/`'x'`, data fixa `2020-01-01`) não coincidem com os valores
reais nas condições dos testes. Nenhuma alteração neles.

## 2. Tipos NumPy — coerção implementada

**Arquivos:**

- `core/memory.py` — `_normalize`: escalar numpy vira o escalar nativo antes do hash
  (conversão por `value.item()` via `isinstance(value, np.generic)`, com import lazy
  de numpy; arrays numpy continuam rejeitados com `ValueError` claro).
- `core/contracts.py` — `_canonical_value`: mesma conversão para escalares aninhados
  dentro de dataclasses e dicts (ex.: `Metrics.n_trades` dentro de `metrics_json`).

**Adendo à proposta:** o `_normalize` sozinho não bastava — a primeira execução dos
testes novos falhou com `TypeError` em `canonical_json`, porque `Metrics.n_trades`
viaja aninhado dentro de `metrics_json` sem passar pelo `_normalize` escalar. A
conversão em `_canonical_value` foi o complemento necessário, seguindo a mesma regra
(escalar numpy → nativo antes do hash). A proposta foi atualizada com esse adendo
(§4). Nenhum valor que já funcionava muda de representação: `np.float64` já se
serializava como `float`.

**Testes novos (6, em `tests/test_core_corrections.py`, classe `TestNumpyTypes`):**

| Teste | Resultado |
|---|---|
| `np.int64` em coluna INTEGER (`n_trades`) → 10 | ok |
| `np.int64` em coluna REAL (`entry_price`) → 100.0 | ok |
| `np.float32` em coluna REAL (`adx14`) → 30.5 | ok |
| `np.float64` em coluna REAL (regressão) → 100.0 | ok |
| `np.bool_` em coluna INTEGER (`n_trades`) → 1 | ok |
| NaN via `np.float64` → `ValueError`, nada persistido | ok |

## 3. Reprodução

| Verificação | Resultado |
|---|---|
| Teste flaky em loop | 200/200 OK |
| Testes de correções (`test_core_corrections`) | 12/12 OK (6 C1/I1 + 6 NumPy) |
| Suíte completa | **389/389 OK** (383 + 6 novos) |
| Legacy | **14/14** (1 teste que confere 14 resultados) |

Logs em `storage/reports/flaky_numpy_2026-12-07/`:
`teste_flaky_200x.txt`, `testes_completos.txt`, `legacy.txt`.

## 4. Banco real e escopo

- Banco real verificado com `persist=False` (sem gravar relatório): veredito `ok`,
  **13 linhas** — intacto, sem alterações.
- Git: apenas os 5 arquivos do escopo — `core/contracts.py`, `core/memory.py`,
  `docs/PROPOSTA_FLAKY_NUMPY.md`, `tests/test_core_corrections.py`,
  `tests/test_core_memory.py`. Nada em `risk/`, `strategies/`, `history_4y` ou no
  banco real.

## 5. Limitações conhecidas

- A coerção cobre escalares numpy (`np.generic`). Arrays numpy continuam rejeitados —
  por desenho: um array não é um valor escalar de coluna.
- `np.datetime64` é `np.generic` e passa pela conversão via `.item()` (vira `int` ou
  `datetime` conforme a unidade); não é um tipo coberto pelos testes desta execução.
- Dicionários/listas com valores numpy aninhados em campos `*_json` são convertidos
  pela `_canonical_value`; NaN aninhado segue a regra documentada de `canonical_json`
  (serializado como `NaN`, determinístico nos dois sentidos).

## 6. Pendente — fora desta execução

- **A1 (comparação manifesto × espelho):** o Atlas não consegue reproduzir a comparação
  porque recebeu só o JSON do manifesto. O Kauã autorizou o envio de cópia independente
  do espelho (`~/.orion-anchors/memory_checkpoints.json`) junto com este relatório.
- I2/I3, A3/A4 e Fase 3 continuam pendentes, sem alteração.
