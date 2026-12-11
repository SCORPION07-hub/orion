# G-LUFFY — Substituição do gate morto (Fase 3, Etapa 1)

**Status:** PREPARAÇÃO — documento, não implementação. Nenhum documento
foi editado para escrevê-lo. **BLOQUEADO POR DECISÃO: P-01 (DH-§8.1 /
DH-F4.2)** — os textos de substituição abaixo só podem ser aplicados
quando P-01 for decidida.

**Data:** 10/12/2026. **Autor:** Especialista 4 (Etapa 1 da Fase 3).
**Repositório:** `~/workspace/orion`, branch `fase3-etapa1`, HEAD
`4af852c` (+ commit EVO-1 `09b2b02`).

**Fontes:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §1 e §2 (G-LUFFY),
§8 item 1; `docs/PLANO_ATUALIZACAO_ORION.md` §6 fase A (C9), §8
DH-§8.1 (DH-0.1); `docs/REVISAO_INTEGRADA_ETAPA3.md` §6.8 decisão 1
(**VERIFICADA com ressalva**), §7 P-01. Textos atuais citados
literalmente dos arquivos, conferidos por `grep -n "Luffy"` neste HEAD.

---

## 1. O problema (G-LUFFY, resumo)

O Luffy saiu definitivamente da operação em 08/12/2026. Nenhum gate
do Luffy existe no código (verificado: nenhuma referência ao Luffy em
`learning/`, `core/`, `strategies/`) — a dependência é só documental.
Mas 9 menções com função de **gate** condicionam experimentos forward
(4.2+), revisão final e entrega ao veredito favorável do Luffy ou a
decisão explícita de prosseguir com ressalvas. Sem decisão explícita
substituindo o gate, a Fase 4 segue formalmente bloqueada nesses
pontos.

A decisão 1 do Atlas — "Atlas assume auditoria; Kaua autoridade
final" — foi julgada **VERIFICADA (com ressalva)** pela revisão
integrada (§6.8): coerente com a saída do Luffy e com o gate morto.
A ressalva, que deve ficar registrada junto com a substituição (ver
§3): **o Atlas audita agora decisões que ele próprio propôs
(decisões 2–12); a independência repousa só em Kaua como autoridade
final** — aceitável, mas deve ficar registrado que não há auditor
independente neste ciclo.

**O que P-01 precisa decidir (revisão §7):** quem autoriza os
experimentos da Fase 4 agora (Atlas como auditor + Kaua?) **e** o que
fazer com o veredito NÃO VERIFICADO da Fase 3. A substituição abaixo
pressupõe a forma proposta — Atlas como auditor, Kaua como autoridade
final — e está escrita de modo a ser aplicada mecanicamente quando
P-01 for decidida nessa forma. Se P-01 decidir outra forma, os textos
precisam ser reescritos, não só aplicados.

---

## 2. As 9 menções com função de gate — texto atual e substituição proposta

Convenção: em cada item, **Atual** é citação literal (trecho
relevante); **Substituição** é o texto proposto, pronto para aplicar;
**Nota** registra o que a troca preserva ou muda. A substituição
mantém a estrutura da frase e troca só o sujeito do gate e o
destinatário do envio — nenhuma outra palavra muda, salvo onde a nota
indica.

**Nota de contagem (verificada por `grep -n "Luffy"` neste HEAD):**
o diagnóstico cita "9 menções" mas enumera 8 linhas (59, 557, 627,
644, 661, 695, 707 + RELATORIO_FASE3:299). O `grep` encontra **10
ocorrências** nos dois arquivos: as 8 enumeradas + `:547` (checklist
de envio, G8b) e `:705` (conteúdo da entrega, G8). As 8 enumeradas
são as de função de gate (G1–G7, G9); `:547` e `:705` são referências
ao Luffy como destinatário/auditor, sem função de gate, incluídas
aqui para que a aplicação não deixe resíduo.

### G1 — `docs/FASE4_ARQUITETURA_TECNICA.md:59` (§1.4, resumo executivo)

**Atual:**

> Auditoria do Luffy da Fase 3: **NÃO VERIFICADO**; grupos A–E
> preparados para reenvio; resposta final pendente. A Fase 4 **não
> depende do veredito para o desenho**, mas a implementação dos
> experimentos forward (4.2+) fica bloqueada até veredito favorável
> ou decisão explícita de prosseguir com ressalvas registradas
> (§9.1). A correção B5 em 4.1 pode começar antes, por ser defeito
> real independente do veredito — só com autorização explícita de
> Kaua/Atlas.

**Substituição:**

> Auditoria da Fase 3: **NÃO VERIFICADO** (veredito do Luffy,
> auditor anterior, que saiu da operação em 08/12/2026 — o veredito
> permanece como estado da auditoria independente da Fase 3 até nova
> revisão); grupos A–E preparados para reenvio ao novo auditor. A
> Fase 4 **não depende do veredito para o desenho**, mas a
> implementação dos experimentos forward (4.2+) fica bloqueada até
> veredito favorável do Atlas (auditor atual) ou decisão explícita
> de Kaua de prosseguir com ressalvas registradas (§9.1). A correção
> B5 em 4.1 pode começar antes, por ser defeito real independente
> do veredito — só com autorização explícita de Kaua/Atlas.

**Nota:** o NÃO VERIFICADO **não é apagado** — ele continua sendo o
estado da auditoria independente da Fase 3 (diagnóstico §1). O que
muda é quem pode revertê-lo (o Atlas, por nova revisão) e a quem os
grupos A–E se destinam. O reenvio dos grupos A–E ao DeepSeek fica sem
objeto; o processo de auditoria desenhado (§4.9.2 — manifesto, recibo
hash por hash, ordem resistente a corte, teste de truncamento)
continua válido, adaptado ao Atlas como auditor.

### G2 — `docs/FASE4_ARQUITETURA_TECNICA.md:557` (§4.9.1 item 5, revisão final)

**Atual:**

> **Revisão final:** auditoria independente (Luffy) com recibo hash
> por hash antes do veredito; checklist de fechamento de relatório
> (I8); diff gerado por script (M8); números extraídos de artefatos
> (M9); declaração explícita de limitações em todo pacote (Q8).

**Substituição:**

> **Revisão final:** auditoria do Atlas com recibo hash por hash
> antes do veredito; checklist de fechamento de relatório (I8); diff
> gerado por script (M8); números extraídos de artefatos (M9);
> declaração explícita de limitações em todo pacote (Q8).
> **Ressalva registrada:** o Atlas audita decisões que ele próprio
> propôs; não há auditor independente neste ciclo — a independência
> repousa em Kaua como autoridade final.

**Nota:** "auditoria independente (Luffy)" vira "auditoria do Atlas"
— a palavra "independente" **não pode ser mantida**, porque seria
falsa após a ressalva da decisão 1. A ressalva é incluída no próprio
item, não só neste documento, para que nenhum leitor futuro tome a
auditoria do Atlas por independente.

### G3 — `docs/FASE4_ARQUITETURA_TECNICA.md:627` (§9.1, tabela de dependências)

**Atual:**

> | Veredito do Luffy sobre a Fase 3 | Pendente (NÃO VERIFICADO; grupos A–E para reenvio) | Experimentos forward (4.2+) **bloqueados** até veredito favorável ou decisão explícita de prosseguir com ressalvas registradas. A 4.1 (preparação + correção B5) pode começar antes, por ser defeito real independente do veredito — só com autorização explícita de Kaua/Atlas. |

**Substituição:**

> | Veredito sobre a Fase 3 (auditoria do Atlas; veredito anterior do Luffy: NÃO VERIFICADO) | Pendente (NÃO VERIFICADO; grupos A–E para reenvio ao Atlas) | Experimentos forward (4.2+) **bloqueados** até veredito favorável do Atlas ou decisão explícita de Kaua de prosseguir com ressalvas registradas. A 4.1 (preparação + correção B5) pode começar antes, por ser defeito real independente do veredito — só com autorização explícita de Kaua/Atlas. |

**Nota:** mesma preservação do NÃO VERIFICADO que em G1; o destinatário
do reenvio passa a ser o Atlas.

### G4 — `docs/FASE4_ARQUITETURA_TECNICA.md:644` (§9.3, risco de contaminação)

**Atual:**

> **Reprovação da Fase 3 por mérito contaminar a base da Fase 4.**
> O motor que a Fase 4 usaria é o mesmo que o Luffy pode reprovar —
> e B5 prova que o defeito é real, não só de processo. Mitigação:
> 4.1 corrige B5 com regressão antes de qualquer experimento;
> experimentos bloqueados até veredito favorável ou decisão
> explícita. Residual: se o Luffy apontar defeito estrutural no
> motor (não só B5), a Fase 4 pode precisar de redesenho, não só de
> correção.

**Substituição:**

> **Reprovação da Fase 3 por mérito contaminar a base da Fase 4.**
> O motor que a Fase 4 usaria é o mesmo que o Atlas pode reprovar
> em nova revisão — e B5 prova que o defeito é real, não só de
> processo. Mitigação: 4.1 corrige B5 com regressão antes de qualquer
> experimento; experimentos bloqueados até veredito favorável do
> Atlas ou decisão explícita de Kaua. Residual: se o Atlas apontar
> defeito estrutural no motor (não só B5), a Fase 4 pode precisar de
> redesenho, não só de correção.

**Nota:** o risco continua o mesmo; só muda quem pode apontar o
defeito estrutural. O veredito NÃO VERIFICADO do Luffy não é citado
aqui porque este item trata de reprovação *por mérito* futura, não do
estado atual da auditoria.

### G5 — `docs/FASE4_ARQUITETURA_TECNICA.md:661` (§9.5 nº 2, decisão humana)

**Atual:**

> 2. Veredito do Luffy sobre a Fase 3 — e, se reprovar por mérito,
> quais correções entram antes dos experimentos.

**Substituição:**

> 2. Veredito do Atlas sobre a Fase 3 (nova revisão; o veredito
> anterior do Luffy, NÃO VERIFICADO, permanece até ela) — e, se
> reprovar por mérito, quais correções entram antes dos experimentos.

**Nota:** este é o item que **é** a decisão P-01 em forma de lista.
Ao aplicar a substituição, este item deve citar a decisão P-01
tomada (data, decisor, forma) — não basta trocar o nome. Se P-01
decidir que a Fase 3 **não** será re-auditada e o NÃO VERIFICADO
permanece como estado final, este item deve dizer isso
explicitamente, em vez de prometer uma nova revisão.

### G6 — `docs/FASE4_ARQUITETURA_TECNICA.md:695` (§10, etapa 10.13)

**Atual:**

> | 10.13 | Pacote de auditoria completo + envio ao Luffy (com recibo) + entrega final | Pacote verificado por `verificar_pacote.py` = COMPLETO; recibo assinado antes do veredito |

**Substituição:**

> | 10.13 | Pacote de auditoria completo + envio ao Atlas (com recibo) + entrega final | Pacote verificado por `verificar_pacote.py` = COMPLETO; recibo assinado antes do veredito |

### G7 — `docs/FASE4_ARQUITETURA_TECNICA.md:707` (§11, entrega final)

**Atual:**

> Peça-se auditoria independente ao Luffy somente quando o pacote
> estiver completo e organizado — com recibo hash por hash antes do
> veredito. Não se enviam fragmentos esperando que ele reconstrua o
> projeto. Se o auditor encontrar problemas, corrigem-se e
> reenviam-se as evidências pertinentes.

**Substituição:**

> Peça-se auditoria ao Atlas somente quando o pacote estiver
> completo e organizado — com recibo hash por hash antes do veredito.
> Não se enviam fragmentos esperando que ele reconstrua o projeto.
> Se o auditor encontrar problemas, corrigem-se e reenviam-se as
> evidências pertinentes.

**Nota:** mesma remoção de "independente" que em G2, pelo mesmo
motivo. O canal do Atlas já existe (ChatGPT, usado pela equipe) —
mas o recibo continua necessário: veredito sem recibo completo é
"NÃO VERIFICADO — pacote incompleto", qualquer que seja o auditor
(diagnóstico §1).

### G8 — `docs/FASE4_ARQUITETURA_TECNICA.md:705` (§11, conteúdo da entrega)

**Atual (trecho final da frase):**

> ... pacote completo para o Luffy auditar.

**Substituição:**

> ... pacote completo para o Atlas auditar.

**Nota:** esta menção não estava na lista de 9 do diagnóstico (que
cita 59, 557, 627, 644, 661, 695, 707) — mas é uma referência ao
Luffy como auditor no mesmo parágrafo da entrega final e precisa da
mesma troca para não deixar resíduo. Incluída aqui como G8 para que a
busca exaustiva pós-aplicação (§4) não a redescubra como esquecimento.

### G8b — `docs/FASE4_ARQUITETURA_TECNICA.md:547` (§4.9.2 item 10, checklist de envio — ocorrência adicional)

**Atual (trecho):**

> Sem log, "o Luffy não recebeu" é indemonstrável nos dois sentidos.

**Substituição:**

> Sem log, "o Atlas não recebeu" é indemonstrável nos dois sentidos.

**Nota:** segunda ocorrência fora da lista de 7 linhas do diagnóstico
(ver G8). É uma menção ao destinatário do envio, não um gate — mas
deixa resíduo se não for trocada junto. O `grep` exaustivo do §4
deve cobri-la.

### G9 — `docs/RELATORIO_FASE3.md:299` (§7, próxima auditoria)

**Atual:**

> 7. **Próxima auditoria:** a Fase 3 aguarda auditoria independente
> (Luffy) antes de qualquer declaração de conclusão — como na Fase 2.

**Substituição:**

> 7. **Próxima auditoria:** a Fase 3 aguarda auditoria do Atlas
> (nova revisão; o veredito anterior do Luffy, NÃO VERIFICADO,
> permanece até ela) antes de qualquer declaração de conclusão —
> como na Fase 2.
> **Ressalva registrada:** o Atlas audita decisões que ele próprio
> propôs; não há auditor independente neste ciclo — a independência
> repousa em Kaua como autoridade final.

**Nota:** este é o único gate fora da arquitetura da Fase 4 — e o
único que está num relatório de fase encerrada. A substituição deve
ser aplicada como **errata documentada** (o relatório da Fase 3 não
é reescrito silenciosamente): manter o texto original visível com a
correção anotada, ou registrar a troca no histórico do documento,
conforme o padrão de correções documentais da Fase F (DOCS).

---

## 3. A ressalva — texto canônico a registrar junto com a substituição

A ressalva da decisão 1 (revisão §6.8) deve acompanhar a substituição
em todos os pontos em que a auditoria é chamada de "independente" ou
em que o leitor poderia supô-la independente. Texto canônico proposto
(para G2, G9 e qualquer outro ponto que cite a auditoria do Atlas
como independente):

> **Ressalva (decisão 1 do Atlas, VERIFICADA com ressalva pela
> revisão integrada, §6.8):** o Atlas audita agora decisões que ele
> próprio propôs (decisões 2–12 do documento "ORION — DECISÕES
> TÉCNICAS DO ATLAS", 09/12/2026). Não há auditor independente neste
> ciclo; a independência repousa só em Kaua como autoridade final.
> A Fase 3 não será "declarada concluída" sem nova revisão — e o
> veredito NÃO VERIFICADO do Luffy permanece como estado da
> auditoria independente da Fase 3 até ela.

---

## 4. Checklist de aplicação (quando P-01 for decidida)

1. Aplicar G1–G9 (incluindo G8 e G8b) acima nos dois arquivos.
2. Busca exaustiva: `grep -rn "Luffy" docs/FASE4_ARQUITETURA_TECNICA.md
   docs/RELATORIO_FASE3.md` — após a aplicação, as únicas ocorrências
   restantes devem ser as **históricas** (as menções ao veredito
   anterior do Luffy e à sua saída em 08/12/2026, introduzidas pelas
   próprias substituições) e a referência a este documento.
   Nenhuma ocorrência restante pode condicionar qualquer passo ao
   Luffy.
3. Verificar que nenhum outro documento do repo condiciona passos ao
   Luffy: `grep -rln "Luffy" docs/ scripts/ learning/ core/
   strategies/` — ocorrências fora dos dois arquivos devem ser
   avaliadas uma a uma (este documento e o diagnóstico são registro
   histórico, não gates).
4. Verificar que o código continua sem gate do Luffy (já verificado
   no diagnóstico §1; repetir o grep após a aplicação).
5. Registrar a decisão P-01 tomada (data, decisor, forma exata) no
   item G5 e no cabeçalho deste documento, e commitar a substituição
   junto com o registro da decisão — nunca a substituição sozinha,
   sem a decisão que a autoriza.

## 5. O que falta decidir (P-01)

| Decisão | Decisor | Pergunta exata |
|---|---|---|
| P-01 (DH-§8.1 / DH-F4.2) | Kauã (autoridade final), com proposta do Atlas | Quem autoriza os experimentos da Fase 4 agora (Atlas como auditor + Kaua?) **e** o que fazer com o veredito NÃO VERIFICADO da Fase 3 (nova revisão do Atlas, ou o NÃO VERIFICADO permanece como estado final)? |

**Dependência:** F4-BASE (plano §6, C9) só é criada após esta
decisão — ver `docs/FASE3_ETAPA1_F4-BASE_DESENHO.md`. Sem P-01, os
experimentos 4.2+ seguem formalmente bloqueados, e este documento é
o máximo que a Etapa 1 pode entregar sobre G-LUFFY.
