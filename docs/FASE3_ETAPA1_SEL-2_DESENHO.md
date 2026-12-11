# SEL-2 — Desenho de `check_criteria_forward` (R1–R4) (Fase 3, Etapa 1)

**Status:** BLOQUEADO POR DECISÃO — desenho, sem alteração de código.
**Decisão que falta:** **P-18** (DH-F4.3, C6 — manter o mapeamento de
`reprovar` via `evidence_summary` ou ampliar o enum de `action`, **e**
exigir marcador legível por máquina + teste de que consumidores
distinguem reprovar de inconclusivo). Decisor: Kauã/Atlas.
**Data:** 10/12/2026. **Autor:** Debi (Especialista 3 — núcleo estatístico).
**Escopo:** somente desenho + protótipo em `/tmp`. `learning/selector.py`
NÃO foi alterado; o protótipo vive em `/tmp/e1_fase3/sel2_prototipo.py`
e não entra no repositório.

Referências: `docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md` §4.6
(A1–A12, R1–R4), `docs/FASE4_ARQUITETURA_TECNICA.md` §8.2 e C6,
`docs/REVISAO_INTEGRADA_ETAPA3.md` §6.1 (decisão 7, contestada) e §6.2
(E10), `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (SEL-2),
`docs/PLANO_ATUALIZACAO_ORION.md` §6 fase B (gate de saída SEL-2).

---

## 1. O problema

`learning/selector.py` hoje só tem `check_criteria` (Fase 3, §7.2), que
devolve `aprovada`/`sem_evidencia`, e `recommend()`, que só emite
`simular`/`recomendar`/`ficar_de_fora`. **Não existe caminho de
reprovação estatística em código**: evidência negativa forte nunca vira
reprovação — o seletor só sabe aprovar ou ficar de fora. O desenho da
Fase 4 (§8.2) prevê a reprovação disjuntiva R1–R4, mas ela só existe
como tabela de limiares.

A decisão 7 do Atlas propõe mapear a reprovação sem ampliar o C6:
`action="ficar_de_fora"` + `evidence_summary.decision="reprovar"`. A
revisão a contesta como **insuficiente** — e o protótipo (§6) prova o
porquê: um registro assim é **indistinguível de um inconclusivo para
qualquer consumidor que leia só `action`** (monitor, painel,
`recommend()` futuro). Sem marcador + teste de consumidores, a
reprovação pode "sumir como ficar_de_fora comum".

## 2. Os critérios R1–R4 (Fase 4 §4.6.2 — transcritos do desenho)

Aplicam-se no marco decisório (12 ou 24 meses), por combinação, sobre a
avaliação forward mais recente, **somente em estágio F3** (IC
disponível). Basta **um** deles, preenchido integralmente, para reprovar.

| # | Critério | Limite | Justificativa (desenho) |
|---|---|---|---|
| R1 | IC todo negativo | `ci_high < 0`, com `n ≥ 30` e `n_months ≥ 12` | Evidência negativa direta: o intervalo inteiro está abaixo de zero. Espelho do critério A3 |
| R2 | PF claramente negativo | `PF < 0,8`, com `n ≥ 30` e `n_months ≥ 12` | Simétrico ao A5 com margem: abaixo de 0,8 o edge negativo não é ruído de amostra pequena |
| R3 | Drawdown catastrófico | `drawdown ≥ 50%`, com `n ≥ 30` | Acima de qualquer tolerância (o limite de aprovação é 30%); uma estratégia que perde metade do capital no forward não é candidata, qualquer que seja o resto |
| R4 | Falha consistente no tempo | `0 de 4 blocos com PF > 1` **E** `expectância < 0`, com `n ≥ 30` e `n_months ≥ 12` | Espelho do A8: falha em todos os blocos é evidência contra, não azar de um trimestre ruim |

**Inconclusivo (`ficar_de_fora`) — todo o resto:** estágios F0–F2
(antes dos 12 meses ou sem IC) são sempre inconclusivos, qualquer que
seja a estimativa pontual. R1 sem significância após correção, blocos
mistos (1–2 de 4 com PF > 1), IC largo (`ci_low ≤ 0 ≤ ci_high`) e
amostra insuficiente são inconclusivos — **não** reprovação.

**Regra de desempate (fail-closed, §8.2):** em dúvida entre
`inconclusivo` e `reprovar`, fica `inconclusivo` — a reprovação exige um
dos critérios R1–R4 preenchido integralmente. Em dúvida entre
`inconclusivo` e aprovar, fica `inconclusivo` — a aprovação exige TODOS
os A1–A12.

## 3. Desenho de `check_criteria_forward`

### 3.1 Assinatura e entrada

```python
def check_criteria_forward(cell, stage, library_state=None):
    """cell: linha da tabela de evidencias FORWARD (ver §3.2).
    stage: 'F0' | 'F1' | 'F2' | 'F3' (estagio da janela).
    Devolve {"veredicto": "aprovar" | "reprovar" | "inconclusivo",
             "criterios": {"A1": ... | None, ..., "R1": ... | None, ...},
             "motivos": [...]}.
    """
```

O veredito `aprovar` exige **todos** os A1–A12 (conjuntivos, §4.6.1);
`reprovar` exige **ao menos um** R1–R4 preenchido integralmente **e**
`stage == "F3"`; todo o resto é `inconclusivo`. Os valores `None` em
`criterios` significam "não aplicável / sem dado para avaliar" — e
`None` nunca conta nem a favor nem contra (fail-closed nos dois
sentidos).

### 3.2 A célula forward — campos novos em relação à tabela atual

A `evidence_table` atual (`selector.py:56-179`) **não tem** o que R1–R4
precisam. A tabela forward estende a célula com:

| Campo novo | Uso | Fonte |
|---|---|---|
| `n_months` | Portão de R1/R2/R4 (≥ 12) e de A2 | Bootstrap por célula (meses distintos com trades — ver E9: meses esparsos não valem como 12 meses de relógio) |
| `blocks_pf_gt_1` (0–4) | R4 (0 de 4) e A8 (≥ 3 de 4) | Cálculo novo de blocos trimestrais (não existe em código — depende da opção (d) de SEL-1 / A8) |
| `blocks_evaluated` (0–4) | R4/A8: blocos com ≥ 5 trades; se < 4 avaliados, R4 é `None` (inconclusivo), nunca reprova por falta de dado | Idem |
| `stage` | Pré-condição da reprovação (só F3 reprova) | Janela forward (Fase 4 §4.2) |
| `family_m` (já existe) | A7 (`p_corr = min(1, p × 2m)`) | Livro-razão U17 (FAM-1) — o seletor deve validar contra o U17, não confiar no campo solto |
| `r1_n_sims` (novo — ver E1) | A7 e E11: p-valores de N diferentes não são comparáveis | `EvaluationRecord.r1_n_sims` (já gravado; falta expor na célula) |

**Dependências explícitas do desenho (não resolvidas aqui):** os blocos
A8/R4 não existem em código (SEL-1 opção (d)); o `m` vigente vive no
U17 (FAM-1, P-15/P-16); os limiares A1–A12/R1–R4 dependem de P-19
(DH-F4.5); a ordem SEL-2/COST-1 depende de P-27 (E10 — A6 precisa de
COST-1/U03 antes de SEL-2, ou SEL-2 delimitado a R1–R4 com A6 pendente
registrado).

### 3.3 Avaliação de cada R (pseudocódigo — espelha o protótipo)

```
R1 = (n >= 30 and n_months >= 12 and ci_high is not None
      and ci_high < 0)                       # None se ci_high ausente
R2 = (n >= 30 and n_months >= 12 and PF is not None and PF < 0.8)
R3 = (n >= 30 and drawdown is not None and drawdown >= 0.50)
R4 = (n >= 30 and n_months >= 12 and blocks_evaluated == 4
      and blocks_pf_gt_1 == 0 and expectancy < 0)
     # blocos sem avaliacao (< 5 trades) -> R4 = None, nunca reprova

se stage != "F3": veredicto = "inconclusivo"   # R preenchido nao reprova
senao se algum R is True: veredicto = "reprovar"
senao: veredicto = "inconclusivo"
```

**Detalhes que o desenho fixa (e que a implementação deve testar):**

- **R1 com IC ausente (`ci_high is None`) é `None`, não `False`:** a
  ausência de IC é falta de evidência (inconclusivo), e o motivo deve
  distinguir "IC ausente" de "IC presente e não todo negativo" (análogo
  a M11).
- **R3 não exige `n_months ≥ 12`:** o desenho o dispensa (o drawdown
  catastrófico é evidência por si) — mas exige `n ≥ 30`. Essa assimetria
  é do desenho, não um erro meu: fica registrada para confirmação em
  P-19.
- **R4 exige os 4 blocos avaliados:** com 1–3 blocos avaliados, R4 é
  `None`. A regra "se ≥ 2 blocos forem sem avaliação, o critério é
  inconclusivo" (A8) vale para R4 do mesmo jeito: falhar em 0 blocos
  avaliados de 2 não é "falha consistente".
- **PF `inf` (sem perdas) em R2:** `inf < 0,8` é `False` — correto, mas
  o PF `inf` tem semântica própria (PF-inf) e deve ser tratado em P-19
  junto com A5.

### 3.4 Relação com `check_criteria` (Fase 3)

`check_criteria_forward` **não substitui** `check_criteria`: o seletor
da Fase 3 continua decidindo sobre o desenvolvimento com os 8 critérios
da §7.2 (alfa único 0,05, sem marcos). O forward é um segundo caminho,
com marcos (A7: 0,01/0,04), estágios (F0–F3) e reprovação. Os dois
caminhos compartilham a tabela de evidências (estendida, §3.2) e o
contrato C6 (§4) — mas **não** compartilham limiares: ler "r1 passou"
no `check_criteria` como se fosse o A7 é o erro que a revisão §3.6.2
já flagra.

## 4. Mapeamento C6 + marcador legível por máquina

### 4.1 O mapeamento da decisão 7 (e por que é insuficiente)

| Veredito forward | `action` (C6, sem ampliar o enum) | `evidence_summary.decision` |
|---|---|---|
| aprovar | `recomendar` (ou `simular`, conforme a biblioteca) | `"aprovar"` |
| **reprovar** | **`ficar_de_fora`** | **`"reprovar"`** |
| inconclusivo | `ficar_de_fora` | `"inconclusivo"` |

O problema, provado pelo protótipo (§6): **as duas últimas linhas são
idênticas para qualquer consumidor que leia só `action`**. Os
consumidores atuais que leem só `action`:

- `dashboard/data_access.py:168` — conta `recommendations WHERE
  action = 'ficar_de_fora'` (o painel mostraria reprovações como
  "ficar de fora" comum);
- `learning/simulation.py:153` — chama `recommend()` e usa o retorno;
- `learning/monitor.py` — lê recomendações para degradação/alertas.

Nenhum deles abre `evidence_summary`. A decisão 7, sozinha, faz a
reprovação existir no registro e **sumir na leitura**.

### 4.2 O marcador proposto (exigência da revisão — parte da P-18)

Acrescentar ao `evidence_summary` da reprovação (e, por simetria, de
todos os vereditos forward) um **marcador canônico**:

```python
evidence_summary = {
    "decision": "reprovar",              # decisao 7 do Atlas (legivel)
    "decision_code": "REPROVAR",         # MARCADOR (legivel por maquina)
    "rejection_criteria": ["R1", "R4"],  # quais R foram preenchidos
    "motivo": "R1: IC todo negativo (ci_high=-0.001); ...",
    # ... demais metricas da avaliacao (como hoje)
}
```

Regras do marcador:

1. **Vocabulário fechado:** `decision_code ∈ {APROVAR, REPROVAR,
   INCONCLUSIVO}`. Qualquer outro valor (ou ausência) é lido como
   `INCONCLUSIVO` — **fail-closed**: um registro sem marcador nunca é
   tratado como reprovação por acidente, e um registro legado (sem
   marcador) continua inconclusivo.
2. **`rejection_criteria` é a lista dos R preenchidos** (ex.: `["R1",
   "R4"]`), não texto livre — permite agregar ("quantas reprovações
   por R1 neste trimestre?") sem parse de string.
3. **O marcador vive no `evidence_summary`, não no `action`:** não
   amplia o enum C6 (a decisão 7 é preservada) e não muda o contrato
   `RecommendationRecord` (o campo já é `FrozenDict` livre). A
   ampliação do enum (`action="reprovado"`) continua sendo a
   alternativa da P-18 — ver §5.

### 4.3 O acessor único (a outra metade do marcador)

Um marcador sem consumidor obrigatório não resolve nada. O desenho
exige **um acessor único** que todos os consumidores usam — em vez de
cada um adivinhar chaves:

```python
def verdict_of(recommendation) -> str:
    """Veredito forward de um RecommendationRecord.
    Le evidence_summary["decision_code"]; sem marcador valido,
    devolve "INCONCLUSIVO" (fail-closed)."""
```

E a migração dos consumidores (parte da implementação da fase B):

| Consumidor | Hoje | Depois |
|---|---|---|
| `dashboard/data_access.py` | conta `action = 'ficar_de_fora'` | conta por `verdict_of` (reprovar separado de inconclusivo) |
| `learning/monitor.py` | lê recomendações sem distinguir | distingue reprovação (alerta/registro próprio) de inconclusivo |
| `learning/simulation.py` | usa `recommend()` | usa `verdict_of` no registro que consome |
| `recommend()` futuro | só emite os 3 actions | registra o `decision_code` correspondente |

## 5. Por que a decisão 7, sozinha, é insuficiente

1. **Indistinguibilidade na leitura (provado, §6):** `action` é o
   único campo que os consumidores atuais leem. `ficar_de_fora` cobre
   dois vereditos distintos (reprovar e inconclusivo) — e o segundo é
   muito mais frequente. Na prática, a reprovação some.
2. **Sem vocabulário canônico:** `evidence_summary.decision="reprovar"`
   é uma convenção de string sem dono: nada impede outro escritor de
   gravar `"reprovado"`, `"reprovada"` ou `"reject"`, e nada impede um
   leitor de comparar com o valor errado. O marcador (`decision_code`
   com vocabulário fechado + acessor único) é o que transforma a
   convenção em contrato.
3. **Sem teste de consumidores:** a decisão não exige que ninguém
   prove que os consumidores distinguem. O gate de saída da fase B
   prevê "os 4 testes de reprovação por critério + inconclusivo em
   dúvida + mapeamento sem mudar C6" — mas **nenhum** desses testes
   cobre o consumidor. O teste que falta (e que a P-18 deve exigir) é:
   *dado um registro de reprovação e um de inconclusivo, cada
   consumidor enumera os dois vereditos corretamente* — o protótipo
   (§6) é o esqueleto desse teste.
4. **Ambiguidade de escopo:** a decisão 7 não diz se o mapeamento vale
   só para o forward ou também para reprovações da Fase 3 (que não
   existem — a biblioteca tem `REPROVADA`, que já é outro caminho).
   O desenho aqui delimita: o marcador é do **veredito forward**
   (A1–A12/R1–R4); o estado `REPROVADA` da biblioteca continua sendo
   mudado só por decisão humana (§4.7.2 da Fase 4) e nunca
   automaticamente por um R preenchido.

## 6. Protótipo em /tmp (evidência)

Arquivo: `/tmp/e1_fase3/sel2_prototipo.py` (não entra no repositório).
Contém `check_criteria_forward` (R1–R4 + F3 + fail-closed),
`to_recommendation` (mapeamento C6 + marcador), `verdict_of` (acessor
único) e o teste de consumidores. Saída da execução nesta sessão:

```
reprovada (R1+R2+R4): veredicto=reprovar
  criterios={'R1': True, 'R2': True, 'R3': False, 'R4': True}
  action='ficar_de_fora' | acessor='REPROVAR'
inconclusiva: veredicto=inconclusivo
  action='ficar_de_fora' | acessor='INCONCLUSIVO'

Decisao 7 sozinha (leitura so por `action`):
  reprovada    -> ficar_de_fora
  inconclusiva -> ficar_de_fora
  DISTINGUE? False
Com o acessor (decision_code):
  reprovada    -> REPROVAR
  inconclusiva -> INCONCLUSIVO
  DISTINGUE? True

Sem marcador (registro legado): INCONCLUSIVO
R1 preenchido em F2: inconclusivo
```

O protótipo prova as duas teses do desenho: (a) a decisão 7 sozinha
não distingue; (b) marcador + acessor distinguem, com fail-closed nos
dois sentidos (sem marcador → inconclusivo; fora de F3 → inconclusivo).

## 7. O que falta decidir (P-18)

| Item | Pergunta |
|---|---|
| C6 | Manter o mapeamento via `evidence_summary` (decisão 7) ou ampliar o enum de `action` (ex.: `action="reprovado"`)? A ampliação muda o contrato e todos os consumidores de uma vez; o mapeamento preserva o contrato e exige o marcador + acessor |
| Marcador | Aprovar `decision_code` com vocabulário fechado `{APROVAR, REPROVAR, INCONCLUSIVO}` + `rejection_criteria` (lista de R) como o marcador canônico? |
| Consumidores | Exigir o teste de que cada consumidor (monitor, painel, `recommend()` futuro, simulation) distingue reprovar de inconclusivo via `verdict_of`? |
| Escopo | Confirmar que o marcador é só do veredito forward (a biblioteca `REPROVADA` continua só por decisão humana)? |

**Dependências da P-18 (não decididas aqui):** P-19 (limiares A1–A12/R1–R4
e os detalhes de R3/R4/PF-inf, §3.3), P-15/P-16 (o `m` do A7),
P-13 (o N do A7), P-27 (E10 — ordem SEL-2/COST-1: A6 pendente), SEL-1
opção (d) (o cálculo de blocos que R4/A8 precisam).

**Recomendação técnica (não decisão):** manter o mapeamento via
`evidence_summary` (não ampliar o enum C6 — a ampliação é uma mudança
de contrato com todos os consumidores, sem benefício sobre o marcador),
**com** o `decision_code` canônico, o `rejection_criteria` e o acessor
único `verdict_of`, **e** com o teste de consumidores como parte do
gate de saída da fase B (não só os 4 testes de reprovação por critério).
