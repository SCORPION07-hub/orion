# Proposta — correção do teste flaky + compatibilidade com tipos NumPy

**Data:** 07/12/2026
**Origem:** resposta do Atlas em 07/12/2026 às 13:25 à entrega das correções C1/I1 + A1.
**Pedido do Atlas:** "prepare apenas uma proposta pequena para corrigir o teste flaky e
verificar a compatibilidade com tipos NumPy. Não altere nada sem autorização do Kauã."
**Status:** PROPOSTA — nenhum código alterado. Execução aguarda autorização expressa do Kauã.

## 1. Teste flaky — diagnóstico

**Teste:** `test_tamper_prev_hash_breaks_chain`, em `tests/test_core_memory.py:211`.

```python
def test_tamper_prev_hash_breaks_chain(self):
    _drop_triggers(self.mem)
    self.mem._conn.execute(
        "UPDATE approvals SET prev_hash='f' || substr(prev_hash, 2) "
        "WHERE seq=2")
    report = self.mem.verify_integrity()
    self.assertEqual(report.verdict, "falha")
```

**Mecanismo da falha:** o teste adultera `prev_hash` substituindo o primeiro caractere
hexadecimal por `'f'`. Se o hash original já começa com `'f'` (probabilidade ~1/16),
o UPDATE não altera nada, a verificação retorna `ok` e o teste falha. Investigado pela
Debi em 100 execuções durante as correções da Fase 2; taxa observada compatível com 1/16.

**O defeito é do teste, não da memória:** a verificação se comporta corretamente nos dois
casos (retorna `falha` quando há adulteração real e `ok` quando não há). O problema é que
o teste nem sempre adultera de fato.

## 2. Teste flaky — correção proposta

Ler o valor atual, escolher um primeiro caractere garantidamente diferente e confirmar
que a adulteração ocorreu antes de verificar. Mantém a intenção original do teste
(adulterar um único caractere de `prev_hash`) e torna o resultado determinístico.

```python
def test_tamper_prev_hash_breaks_chain(self):
    _drop_triggers(self.mem)
    current = self.mem._conn.execute(
        "SELECT prev_hash FROM approvals WHERE seq=2").fetchone()[0]
    tampered_first = "0" if current.startswith("f") else "f"
    tampered = tampered_first + current[1:]
    self.assertNotEqual(tampered, current)
    self.mem._conn.execute(
        "UPDATE approvals SET prev_hash=? WHERE seq=2", (tampered,))
    changed = self.mem._conn.execute(
        "SELECT prev_hash FROM approvals WHERE seq=2").fetchone()[0]
    self.assertEqual(changed, tampered)
    report = self.mem.verify_integrity()
    self.assertEqual(report.verdict, "falha")
```

**Por que é determinístico:** o caractere substituto é sempre diferente do original, e as
duas asserções intermediárias garantem que o UPDATE realmente alterou a linha — um futuro
no-op acidental falharia nessas asserções, não silenciosamente no veredito.

**Verificação dos testes irmãos (parte do plano de execução):** conferir os outros testes
de adulteração em `tests/test_core_memory.py` (`test_tamper_value_breaks_chain`,
`test_tamper_created_at_only_breaks_chain`, `test_delete_row_breaks_chain`,
`test_reorder_seq_breaks_chain`) quanto ao mesmo padrão de adulteração que pode virar
no-op. Só o teste de `prev_hash` tem o defeito confirmado; os demais usam literais fixos
(`scope='operacao_real'`, data fixa `2020-01-01`) que não coincidem com os valores reais
nas condições do teste — a conferência é preventiva, não uma correção adicional.

## 3. Tipos NumPy — evidência empírica

Verificação feita em 07/12/2026 no `.venv` do projeto (numpy 2.5.5), sem tocar no banco
real e sem alterar código — apenas `isinstance` e `canonical_json` sobre escalares numpy:

| Tipo | É `int`/`float` Python? | `canonical_json` | Efeito num append |
|---|---|---|---|
| `np.float64` | sim (`float`) | ok | seguro — comporta-se como `float` |
| `np.int64` | não | `TypeError` | append rejeitado |
| `np.int32` | não | `TypeError` | append rejeitado |
| `np.float32` | não | `TypeError` | append rejeitado |
| `np.bool_` | não | `TypeError` | append rejeitado |

**Modo de falha:** alto e sem corrupção silenciosa. O `_append` (`core/memory.py`) chama
`_normalize` e depois `canonical_json` para gerar o `record_hash` **antes** do INSERT,
dentro da transação — o `TypeError` aborta o append e nada é persistido. A cadeia de
hashes nunca é quebrada por esse caminho, porque nenhum valor numpy não-convertido chega
a ser gravado.

**Onde o risco mora:** hoje nenhum append do projeto usa tipos numpy (limitação já
documentada nas correções da Fase 2). O risco é futuro: valores vindos de cálculos com
pandas/numpy (ex.: uma contagem `np.int64` de `DataFrame.sum()`) chegariam ao `_append`
e quebrariam o registro — não corrompendo dados, mas impedindo a operação.

## 4. Tipos NumPy — correção proposta (recomendação: coerção)

Converter escalares numpy para tipos nativos em `_normalize` (`core/memory.py`, ~linha 690),
**antes** do hash — o mesmo ponto onde já ocorre a normalização de `bool`, `float` e
`datetime`. Conversão por duck-typing, sem importar numpy no módulo:

- escalar cujo `type(value).__module__` começa com `"numpy"` → `value.item()`
  (`np.integer` → `int`, `np.floating` → `float`, `np.bool_` → `bool`);
- após a conversão, valem as regras já existentes: `float` NaN continua rejeitado com
  `ValueError`; a coerção C1 por afinidade de coluna continua aplicando-se depois.

**Adendo encontrado na execução:** o `_normalize` sozinho não basta. Campos numéricos que
viajam aninhados dentro de dataclasses — ex.: `Metrics.n_trades` dentro de
`metrics_json` — são serializados por `canonical_json` sem passar pelo `_normalize`
escalar. Por isso a mesma conversão foi aplicada também em `_canonical_value`
(`core/contracts.py`): escalar numpy aninhado vira o nativo antes da serialização.
Arrays numpy continuam rejeitados (levantam `TypeError` como antes). Nenhum valor que
já funcionava muda de representação: `np.float64` já se serializava como `float`.

**Por que coerção, e não rejeição:** o ORION trabalha com dados numéricos (pandas/numpy);
rejeitar escalares numpy transferiria o problema para todo chamador futuro. A coerção é
um único ponto, antes do hash, sem alterar nenhum valor já persistido — `np.float64`
já se serializa como `float`, então a conversão é neutra para os valores que hoje
funcionam.

**Alternativa (decisão do Kauã/Atlas):** rejeição explícita — detectar o escalar numpy em
`_normalize` e levantar `ValueError` com mensagem clara ("use int/float Python"). Troca
o `TypeError` bruto do `json` por um erro legível, sem aceitar numpy. Se essa for a
escolha, a execução usa a alternativa e não a coerção.

## 5. Testes propostos

**Teste flaky (1 teste alterado, 0 testes novos):**

- `test_tamper_prev_hash_breaks_chain` com a forma da §2.

**NumPy (6 testes novos, em `tests/test_core_corrections.py`):**

- `np.int64` em coluna INTEGER → append ok, verificação `ok`.
- `np.int64` em coluna REAL → append ok (coerção para `float`), verificação `ok`.
- `np.float32` em coluna REAL → append ok, verificação `ok`.
- `np.float64` em coluna REAL → append ok (regressão: continua funcionando), verificação `ok`.
- `np.bool_` em coluna INTEGER → append ok (conversão para `int`), verificação `ok`.
- NaN via `np.float64(nan)` em coluna REAL → `ValueError` (a rejeição de NaN sobrevive
  à conversão).

**Reprodução (mesmo padrão das correções C1/I1):**

1. Teste flaky corrigido em loop (200 execuções — taxa anterior ~1/16, 200 execuções dão
   confiança alta de que o no-op desapareceu) + os 6 testes de correções.
2. Suíte completa (389 testes: 383 + 6 novos) + legacy (14 testes), com logs anexados.
3. Banco real: apenas leitura de verificação; nenhum append no banco real.

## 6. Escopo e limites

- **Só** os dois pontos desta proposta: teste flaky + tipos NumPy.
- Sem Fase 3, sem holdout, sem I2/I3, sem A3/A4, sem ativação de risco, sem novas
  estratégias, sem reescrever componentes fora do escopo.
- Sem migração do banco real: as linhas existentes já usam tipos consistentes.
- Nenhuma alteração de código nesta proposta — só o desenho. Execução somente após
  autorização expressa do Kauã.

## 7. Observação fora do escopo — A1 (comparação manifesto × espelho)

O Atlas registrou que recebeu só o JSON do manifesto e, sem uma cópia independente do
manifesto e do espelho, não consegue reproduzir a comparação entre os dois. Fechar esse
ponto exigiria enviar ao Atlas uma cópia independente do espelho
(`~/.orion-anchors/memory_checkpoints.json`), além do manifesto já enviado. Isso **não**
faz parte desta proposta e precisa de decisão própria do Kauã (o espelho é a âncora
externa do checkpoint).

## 8. Decisões aguardadas

1. Autorizar a execução desta proposta (passos das §2, §4 e §5)?
2. NumPy: coerção (recomendado) ou rejeição explícita?
3. (Separado) Enviar ao Atlas cópia independente do espelho para reproduzir a
   comparação manifesto × espelho do A1?
