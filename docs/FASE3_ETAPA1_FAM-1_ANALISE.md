# FAM-1 — Análise preparatória (Fase 3, Etapa 1)

**Status:** BLOQUEADO POR DECISÃO — preparação, sem alteração de código.
**Decisões que faltam:** **P-15** (DH-B.2 — confirmar a regra única R-FAM e
autorizar a tabela do livro-razão U17) e **P-16** (E8 — família decisória:
m ou 2m). Decisor: Kauã/Atlas.
**Data:** 10/12/2026. **Autor:** Debi (Especialista 3 — núcleo estatístico).
**Escopo:** somente análise e desenho. Nenhuma lógica de família foi
alterada; nenhuma tabela foi criada; o banco real não foi tocado (a
recorrigição abaixo foi feita numa cópia `/tmp`).

Referências: `docs/REVISAO_INTEGRADA_ETAPA3.md` §3.5 (R-FAM),
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (FAM-1),
`docs/PLANO_ATUALIZACAO_ORION.md` §3.1 (cadeia estatística) e §6 fase B.

---

## 1. O problema (recapitulado)

A família de múltiplas tentativas não é única na prática: a EXP-1
declarou `m=14` e a EXP-2 declarou a V2 como família própria `m=1`, mas a
família global real tem **15 combinações** (14 + V2). A V2 recebia correção
×2 em vez de ×28/×30 — **15× mais leniente**. Além disso, o binomial é
corrigido por ×m enquanto o R1 é corrigido por ×2m, e o Holm só cobre os
14 binomiais. A decisão 5 do Atlas (m=15, V2 na família global) foi
**VERIFICADA** na aritmética, com a ressalva de que a interação com o
fator 2m (E8) não foi enfrentada — essa ressalva é a P-16.

## 2. Inventário de onde `m` aparece (verificado nesta sessão)

### 2.1 Banco real (fato gravado — cópia `/tmp`, `mode=ro`)

| Tabela | `family_m` |
|---|---|
| `evaluations` seq 1–2, 4–15 (14 avaliações) | 14 |
| `evaluations` seq 3 (V2, `trend_rsi_breakout` BTC 1h) | 1 |
| `experiments` (15) | 14 (×14) / 1 (V2) — igual às avaliações |
| `git_commit` uniforme em ambas | `44393115…` (commit 4439311) |

Confere com a revisão §3.5.2. O `family_m` gravado é o `m` **declarado na
época** — nunca é reescrito (R-FAM).

### 2.2 Código (produção)

| Local | O que faz com `m` |
|---|---|
| `learning/selector.py:230` | `p_corrigido = min(1.0, pvalue * 2 * family_m)` — o seletor **confia** no `family_m` da linha da avaliação; não valida contra livro-razão nenhum (U17 não existe) nem recusa `family_m` inconsistente entre avaliações da mesma janela |
| `learning/selector.py:226-228` | Se `pvalue` ou `family_m` for `None`, o critério reprova (falha fechada — correto, preservar) |
| `learning/engine.py:169-177` | `_r1_corrigido(r1_pvalue, family_m)` = `min(1, p × 2 × family_m)` — a correção existe como função, mas o motor a usa só para citar o valor no aprendizado (ver F-R1-4, §5) |
| `learning/lab.py:116,131,450,473` | `family_m` é campo solto do `LabConfig` (default `None`), declarado por chamada, sem congelamento nem validação; gravado em `ExperimentRecord` e `EvaluationRecord` |
| `core/contracts.py:486,604` | `family_m: int \| None` em `EvaluationRecord` e `LearningRecord` ("a família controlada tem tamanho 2m") |
| `core/memory.py:303,368` | Coluna `family_m INTEGER` em `evaluations` e `experiments` |
| `learning/simulation.py:62,117` | Repassa `family_m` do job para o lab |

### 2.3 Scripts históricos (fato — ficam como estão)

| Local | O que faz com `m` |
|---|---|
| `scripts/primeira_carga_fase3.py:80-84` | `STRATEGIES` com família 14; `V2 = (..., 1, 1)` (offset 1, m=1) |
| `scripts/reevaluate_lab.py:83` | `FAMILY_SIZE = 14` |
| `scripts/reevaluate_lab.py:230` | Binomial corrigido ×14 (`bonferroni_adjust(p_raw, 14)`), não ×28 — ver F-R1-2 |
| `scripts/reevaluate_lab.py:297` | `holm_adjust` sobre os 14 p-valores binomiais brutos — ver F-R1-3 |
| `scripts/reevaluate_lab.py:310` | IC de sensibilidade `1 − 0,05/14`, não `1 − 0,05/28` — ver F-R1-2 |
| `scripts/run_exp2.py:69-70` | `FAMILY_SIZE = 1`; `FAMILY_SENSITIVITY = 15` |
| `scripts/run_exp2.py:168-170` | Binomial ×1 e sensibilidade ×15, não ×2 e ×30 — ver F-R1-2 |
| `scripts/run_exp2.py:206-209` | R1 **bruto** como critério ("4. R1 valor-p < 0,05") — ver F-R1-1 |

### 2.4 Testes (fixtures que reproduzem o declarado, não o correto)

`tests/test_core_contracts.py:139,161`;
`tests/test_core_memory.py:260,375`;
`tests/test_learning_selector.py:124,139,189,228-230,330,362,413`
(`family_m=14`; `:229` "com família 2m (m=14) o p corrigido é
min(1, 0,04·28) = 1,0"); `tests/test_learning_engine.py:108`;
`tests/test_core_corrections.py:93`. Nenhum teste exige `m` único por
janela — o gate de saída da fase B prevê 3 testes novos para isso
(`family_m` único por janela, recorrigição com revogação append-only,
p bruto nunca decisório).

## 3. Recorrigição m=15 vs m=14 — verificação nesta sessão

**Método:** cópia do banco real em `/tmp/e1_fase3/orion_copy.sqlite`
(lida com `mode=ro`; nada foi escrito nela nem no banco real). Para cada
uma das 15 avaliações, `p_corr = min(1, p_bruto × 2m)` com m=14 (×28) e
m=15 (×30), comparados nos três limiares (0,05 do seletor Fase 3; 0,01 e
0,04 do A7).

**Resultado: nenhuma avaliação muda de lado em nenhum limiar, em nenhum
dos dois m.**

| # | Estratégia / símbolo / TF | p bruto | corr. m=14 (×28) | corr. m=15 (×30) | Muda? |
|---|---|---|---|---|---|
| 1 | trend_rsi / BTC 1h | 0,5055 | 1,0000 | 1,0000 | Não |
| 2 | macd / BTC 1h | 0,2517 | 1,0000 | 1,0000 | Não |
| 3 | trend_rsi_breakout / BTC 1h (V2) | 0,7433 | 1,0000 | 1,0000 | Não |
| 4 | trend_rsi / BTC 1d | 0,1528 | 1,0000 | 1,0000 | Não |
| 5 | macd / BTC 1d | 0,7283 | 1,0000 | 1,0000 | Não |
| 6 | trend_rsi / ETH 1d | 0,3457 | 1,0000 | 1,0000 | Não |
| 7 | macd / ETH 1d | 0,4246 | 1,0000 | 1,0000 | Não |
| 8 | trend_rsi / PETR4 1d | 0,9940 | 1,0000 | 1,0000 | Não |
| 9 | macd / PETR4 1d | 0,6144 | 1,0000 | 1,0000 | Não |
| 10 | trend_rsi / VALE3 1d | 0,7692 | 1,0000 | 1,0000 | Não |
| 11 | macd / VALE3 1d | 0,4256 | 1,0000 | 1,0000 | Não |
| 12 | trend_rsi / HGLG11 1d | 0,5624 | 1,0000 | 1,0000 | Não |
| 13 | macd / HGLG11 1d | 0,5564 | 1,0000 | 1,0000 | Não |
| 14 | trend_rsi / MXRF11 1d | 0,6364 | 1,0000 | 1,0000 | Não |
| 15 | macd / MXRF11 1d | 0,7842 | 1,0000 | 1,0000 | Não |

**Por que nada muda:** o menor p bruto histórico é 0,143386 (trend_rsi /
BTC 1d); 0,143386 × 30 = 4,30 → 1,0 e × 28 = 4,01 → 1,0. Os fatores ×28
e ×30 só divergem na decisão para p bruto na faixa estreita
[alfa/30, alfa/28) de cada limiar — [0,00167, 0,00179) para alfa 0,05;
[0,000333, 0,000357) para alfa 0,01; [0,00133, 0,00143) para alfa 0,04 —
e nenhum p bruto histórico está abaixo de 0,14. A V2 é o único caso em
que o fator muda de verdade (registrado ×2 → recorrigido ×28/×30), e o
número corrigido é 1,0 nos três — continua DESCARTADA.

**Conclusão da recorrigição:** a escolha entre 14 e 15 é
metodologicamente obrigatória para o futuro (a família tem 15
combinações), mas numericamente irrelevante para o passado. Isso
**confirma** a revisão §3.5.5 com números medidos nesta sessão, não só
citados.

## 4. Desenho da tabela do livro-razão U17 (só desenho — NÃO criada)

A criação da tabela depende da P-15 (autorização para tabela nova). O
desenho abaixo segue o plano §3.1 (U17) e a regra R-FAM (§3.5.4 da
revisão), e o rigor append-only da Fase 2.

### 4.1 Finalidade

Uma única fonte de verdade por **janela**: qual é o `m` declarado, quando
foi congelado, qual é o teto de `m` por marco (dado o N do R1), e toda
recorrigição que o crescimento de `m` provocou — com revogação append-only
quando uma significância se perde. O seletor passa a **ler o `m` daqui**,
em vez de confiar no `family_m` solto de cada avaliação.

### 4.2 Esquema proposto

```sql
-- family_ledger (U17) — append-only, uma linha por evento de janela.
-- Nunca UPDATE nem DELETE; correção = nova linha que cita a anterior.
CREATE TABLE family_ledger (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    window_id TEXT NOT NULL,          -- ex.: "EXP-1+EXP-2", "F4-JANELA-1"
    event TEXT NOT NULL,              -- "declaracao" | "congelamento" |
                                      -- "crescimento_m" | "recorrigicao" |
                                      -- "revogacao"
    family_m INTEGER NOT NULL,        -- m declarado/efetivo após o evento
    n_r1_sims INTEGER,                -- N do R1 vigente na janela
    m_max_12m INTEGER,                -- teto de m p/ alfa 0,01 (dado N)
    m_max_24m INTEGER,                -- teto de m p/ alfa 0,04 (dado N)
    factor INTEGER NOT NULL,          -- 2m (P-16 decide m ou 2m; o
                                      -- fator fica registrado por evento)
    supersedes_seq INTEGER,           -- seq da linha que este evento
                                      -- corrige/revoga (NULL no 1º)
    note TEXT,                        -- ex.: "V2 incorporada: 14 -> 15"
    git_commit TEXT NOT NULL,
    created_at TEXT NOT NULL
);
```

Regras de uso (a implementar na fase B, após P-15/P-16):

1. **Declaração antes do fechamento da janela.** O `m` é o nº de
   combinações (estratégia × símbolo × timeframe) declaradas no
   pré-registro da janela. A linha de `declaracao` precede qualquer
   avaliação da janela.
2. **Congelamento por janela.** Depois de `congelamento`, o `m` da janela
   não muda; crescer `m` é um evento novo (`crescimento_m`) que
   **recorrigi tudo o que a janela já produziu**, com revogação
   append-only quando uma significância se perde (a volta, se houver, é
   uma nova revogação-reversa, nunca DELETE).
3. **O `family_m` gravado numa avaliação nunca é reescrito.** A
   recorrigição vive nesta tabela (ou num novo registro de avaliação),
   citando o valor antigo e o novo.
4. **O seletor valida.** `check_criteria` / `check_criteria_forward`
   passam a recusar (falha fechada) um conjunto de avaliações cujo
   `family_m` divirja do `m` vigente no livro-razão para a janela — e a
   recusar decidir sobre um conjunto misto de Ns (E11; gate de
   atomicidade P-23).
5. **Teto de m por marco como invariante** (P-24): `m_max_12m` e
   `m_max_24m` são calculados do N vigente (com N=10.000: 50/200; com
   N=100.000: 500/2.000) e registrados a cada evento; ultrapassar o teto
   é erro de desenho, detectável por leitura da tabela.

### 4.3 O que a tabela NÃO resolve sozinha

- Não decide m vs 2m (P-16): o `factor` fica registrado por evento, mas
  a escolha do fator é decisão humana.
- Não decide o N do R1 (P-13): o `n_r1_sims` é registrado, não escolhido,
  pela tabela.
- Não corrige os scripts históricos: `reevaluate_lab.py` e `run_exp2.py`
  ficam como fato; a recorrigição deles vive como reinterpretação
  documentada, nunca como reescrita.

## 5. F-R1-1 a F-R1-4 — dentro do escopo de FAM-1?

| Achado | O que é | Escopo |
|---|---|---|
| **F-R1-1** — `run_exp2.py:206-209` usa o R1 **bruto** como critério ("4. R1 valor-p < 0,05", sem correção) | Terceira forma do mesmo erro de família (as outras duas: m=1 na V2 e binomial ×14). Impacto no histórico: nenhum (V2: bruto 0,7433 — reprova com ou sem correção). Como defeito: real — aprovaria um bruto de 0,04 que deveria reprovar sob qualquer família | **Dentro de FAM-1.** O plano já prevê a correção (`test_r1_bruto_nunca_decide`, §3.1 FAM-1). A correção entra na fase B (FAM-1/U17); o script histórico fica como fato |
| **F-R1-2** — o binomial é corrigido por ×m, não por ×2m (`reevaluate_lab.py:230` ×14; `run_exp2.py:168-170` ×1/×15; IC `1 − 0,05/14` em `:310`) | O binomial é corrigido com metade do rigor do R1. Impacto no histórico: nenhum — os 15 binomiais brutos (0,3125–1,0000) corrigem para 1,0000 sob ×14, ×28 e ×30 (o menor bruto, 0,3125, já dá 4,375 com ×14) | **Dentro de FAM-1.** É exatamente o que a regra única R-FAM fecha ("mesmo fator 2m para R1 e binomial"). A correção entra na fase B; os scripts históricos ficam como fato |
| **F-R1-3** — Holm só nos binomiais, nunca nos 2m (`reevaluate_lab.py:297`) | Holm sobre os 14 p-valores binomiais brutos; os R1 nunca entram no Holm, e o Holm nunca é calculado sobre os 2m=28 valores-p | **Parcialmente em FAM-1.** A parte de contagem (a família tem 2m valores-p) é FAM-1. A parte de implementação é outra decisão: **P-25** (implementar Holm no lab com campo no `result_summary` ou remover "reportada" da Fase 4). Holm é secundário e não decisório — impacto de transparência, não de decisão |
| **F-R1-4** — motor e evolução citam R1 corrigido sem avaliá-lo (`learning/engine.py:42,261`; `learning/evolution.py:43`) | `_CRITERIA_R1 = "R1 p-valor corrigido (família 2m) < 0,05"` é texto, não avaliação: nenhum dos dois lê `family_m` nem calcula o corrigido. É o mecanismo que permitiu o B5 | **Parcialmente em FAM-1.** A leitura do `family_m` e da correção é FAM-1 (a regra R-FAM é o que o motor deveria ter aplicado). A correção do motor em si é **B5** (fase A). FAM-1 fornece a regra e o livro-razão que o motor corrigido deve ler; não reimplementa o motor |

**Resumo:** F-R1-1 e F-R1-2 são problemas de FAM-1 (mesma regra única os
fecha, na fase B). F-R1-3 e F-R1-4 tocam FAM-1 mas têm sua decisão
própria (P-25 e B5, respectivamente) — documentados aqui como
dependências, não como parte da implementação de FAM-1.

## 6. O que falta decidir (P-15, P-16)

| # | Decisão | O que destrava |
|---|---|---|
| **P-15** | Confirmar a regra única R-FAM (§3.5.4 da revisão): m=14 nos registros históricos e nas erratas; m=15 para decisões futuras e para a janela histórica como um todo; **autorizar a tabela nova do livro-razão (U17)** | FAM-1/U17; qualquer recorrigição |
| **P-16** | Família decisória: **m** (R1 apenas) ou **2m** (conservadorismo deliberado, com o preço registrado) | Congelamento de critérios, U17, SEL-2 |

**Recomendação técnica (não decisão):** adotar R-FAM com m=15 para a
janela histórica como um todo e para decisões futuras, mantendo m=14 nos
registros e nas erratas (fato gravado). O desenho da U17 acima já
acomoda qualquer uma das duas respostas à P-16 (o `factor` é registrado
por evento) — mas a implementação da fase B não pode começar sem as duas
decisões, porque o fator e o `m` vigente são entradas do seletor, não
detalhes de implementação.

## 7. Verificação feita nesta sessão (evidência)

- Inventário §2 conferido por `grep` no código, nos scripts e nos testes
  (linhas citadas acima); confere com a revisão §3.5.2/§3.5.3, com um
  acréscimo: `learning/engine.py:169-177` (`_r1_corrigido`) existe como
  função — a correção ×2m está implementada no motor, mas só para citação
  (F-R1-4).
- Recorrigição §3: cópia `/tmp/e1_fase3/orion_copy.sqlite` (`mode=ro`),
  15/15 avaliadas nos 3 limiares × 2 valores de m — **0 mudanças de
  veredito**. Banco real não tocado (mtime preservado — só leitura via
  cópia).
- Nenhum código foi alterado neste item; nenhuma tabela foi criada.
