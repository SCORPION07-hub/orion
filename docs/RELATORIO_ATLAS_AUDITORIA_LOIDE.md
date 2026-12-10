# Relatório para o Atlas — Auditoria do Loide sobre a EXP-0 (parcial)

Data: 06/12/2026. De: Debi. Para: Atlas.

## 1. Status

- **EXP-0 aprovada por você em 06/12/2026** (228/228 testes,
  legacy 14/14, warm-up 1e-6 validado, warm-up excluído, stops e
  takes com execução na abertura em gap, MTM separado da
  liquidação).
- **Auditoria do Loide em andamento.** Relatório parcial recebido
  em 06/12/2026: ele só tinha o PDF do pacote, sem o repositório,
  então ainda não deu veredito nos 5 pontos.
- **Nada encontrado até agora que bloqueie a EXP-1** (palavras
  dele). A decisão final sobre a EXP-1 continua sendo sua, depois
  do relatório completo.
- **EXP-1 continua não autorizada. Holdout fechado.**

## 2. O que o Loide confirmou (só com o PDF)

- **Soma dos 228 testes confere:** 7+18+28+15+12+8+29+14+35+45+17.
- **MTM contra liquidação:** refez as contas e fecham com fee
  0,1% por lado + slippage 5 bps. Ele precisou inferir os
  parâmetros, porque o pacote não os declarava — corrigido (as
  afirmações agora declaram os custos).
- **Warm-up:** os erros da tabela batem com o decaimento teórico
  de EMA e RSI de Wilder (RSI: (13/14)^200 ≈ 3,7e-7, contra 3,1e-7
  reportado). Exigir referência com ao menos o dobro do warm-up é
  suficiente. Ressalva dele: a margem do MACD é apertada — 2,7e-7,
  só ~3,7x abaixo de 1e-6. Warm-up 35 (13,5% de erro no MACD, 3%
  no RSI) não deve ser usado como padrão em avaliação real.

## 3. Divergências do Loide e verificação da Debi

| # | Achado do Loide | Verificação | Situação |
|---|---|---|---|
| 1 | Argumento de gaps mal formulado: stop/take se medem contra o nível da ordem (entrada × 0,98 / × 1,04), não contra o fechamento anterior. "Sem gaps acima de 2% ou 4%" não prova que a demo ficou igual. | Teste correto executado: **0 candles** com o open além do stop ou do take com posição aberta; **0 saídas por gap** nos 461 trades (88 stops pela mínima intradiária, 54 takes pela máxima). A conclusão se mantém, agora provada do jeito certo. | Documento corrigido. |
| 2 | -76,33% aparece com amostras diferentes: 283 trades no "teste" vs 377 trades na demo, mesmo retorno. | Erro de rótulo na síntese do PDF. Os documentos-fonte estão certos: full -76,33%, **377 trades**, DD 79,04%; walk-forward **283 trades no teste**, PF 0,56, 1/6 janelas. O snapshot JSON confirma (n_trades 377; test_total_trades 283). | Corrigido no resumo técnico. |
| 3 | Reconciliação a 0,01% é frouxa: livro e equity vêm da mesma simulação, a diferença deveria ser ~1e-10. | Diferença relativa real medida no BTC 1h TrendRSI: **3,5e-15** — onze ordens abaixo da tolerância. Caberia em 1e-9. | **Proposta para você: apertar a tolerância do teste para 1e-9.** |
| 4 | Calmar: o CAGR deve usar N-1 intervalos de retorno, não N pontos. | Confirmado no código (`strategies/metrics.py`, `cagr`/`calmar_ratio`). Diferença medida: **3,9e-05** relativa no BTC 1h full (N=17.519) e **2,1e-03** no PETR4 1d full (N=496) — pequena, maior em janelas curtas. Os períodos por ano **não** são uma constante única: são por ativo (8.760 BTC 1h, 252 diário) em `scripts/reevaluate.py` e `scripts/walkforward_report.py`. | **Proposta para você: corrigir o CAGR para N-1.** |
| 5 | OBV e VWAP são cumulativos e nenhum warm-up os converge. | Correto, e estão fora da prova por isso. Nenhuma estratégia os usa (TrendRSI usa `volume_ratio`). | Sem ação. |
| 6 | Take na abertura correto para ordem limite; slippage por cima do take deveria ser explícito, se aplicado. | Não é aplicado: na demonstração, saídas por stop/take pagam **só a taxa, sem slippage** (convenção documentada em `scripts/risk_demo.py`). Abertura igual ao limite dá o mesmo preço nas duas interpretações. | Sem ação. |
| 7 | `risk` listado como "Implementado" e pendência diz "Etapa 5 aguardando aprovação" — inconsistência de estado. | A redação era ambígua. Corrigido em todos os documentos: **implementada, NÃO aprovada**, aguardando sua decisão. | Aguardando sua decisão (à parte). |
| 8 | Lista de afirmações com dois itens 7; pacote não declara taxa e slippage. | Corrigido: afirmações renumeradas A1–A7; custos de exemplo declarados (fee 0,1% + 5 bps). | Corrigido. |
| 9 | **Achado novo (na montagem das evidências):** BTC 1d e ETH 1d usam 252 períodos/ano na reavaliação, mas o cripto diário tem ~365 candles/ano (729 linhas em 2 anos). | Confirmado: `scripts/reevaluate.py` (ASSETS) usa ppy=252 para BTC 1d e ETH 1d. Sharpe, Sortino, CAGR e Calmar do cripto diário no snapshot foram anualizados com 252 — subestimados (fator √(252/365) ≈ 0,83 no Sharpe; 2,89 anos em vez de 2,0 no CAGR). Métricas de retorno (retorno total, PF, acerto, drawdown) não são afetadas. | **Proposta para você: usar 365 para o cripto diário.** |

## 4. Walk-forward — vazamento

- **O teste de cada janela usa só sinais da própria janela.**
  O último sinal do treino não é executado no teste
  (`strategies/walkforward.py`: o teste é fatiado e o backtest
  roda só sobre a fatia).
- **Cada janela liquida no último close, com custos** — por
  desenho: cada janela começa e termina zerada. Não é vazamento
  nem erro; é a contabilidade correta de uma janela que termina
  com posição aberta.
- Calcular sinais com o histórico completo não é vazamento
  (indicadores causais; o teste de truncamento do G0 cobre).

## 5. Lacuna de proveniência

O snapshot do legacy (`storage/reports/reevaluation_2026-12-06.json`)
**não registra a versão do pandas** com que foi gerado (2.1.4 ou
3.1.2, pergunta do Loide). O legacy reproduz 14/14 no venv
(pandas 3.1.2), então o ambiente atual reproduz o snapshot dentro
de 1e-9, qualquer que tenha sido a versão original. Proposta:
registrar o ambiente (versões) nas próximas gerações de snapshot.

## 6. Decisões pendentes de você

1. **Apertar a tolerância de reconciliação para 1e-9?**
   (`tests/test_exp0_g0.py`, linha 105.) Medição real: 3,5e-15.
2. **Corrigir o CAGR para N-1 intervalos?**
   (`strategies/metrics.py`.) Impacto medido: até 2,1e-03
   relativo no PETR4 1d full.
3. **Usar 365 períodos/ano para o cripto diário?**
   (`scripts/reevaluate.py`, ASSETS.) BTC 1d e ETH 1d usam 252;
   o correto é 365 (729 linhas em 2 anos).
4. **Etapa 5 (risk): aprovar?** Pendente desde a entrega
   (implementada, 35 testes, não aprovada).
5. **EXP-1:** aguardar o relatório completo do Loide.

As propostas 1, 2 e 3 são correções de código e, pela regra do
projeto, só serão aplicadas com a sua autorização, depois do
relatório completo do Loide. Nada foi alterado no motor durante
a auditoria.

## 7. O que foi enviado ao Loide

- PDF do pacote de auditoria **corrigido** (rótulo 283/377,
  argumento de gaps, status da Etapa 5, taxas declaradas,
  numeração A1–A7, errata §8).
- PDF de evidências com os **10 arquivos-fonte que ele pediu**
  (`docs/EXP0_RELATORIO.md`, `strategies/backtest.py`,
  `metrics.py`, `walkforward.py`, `risk/guards.py`,
  `manager.py`, `indicators/warmup.py`,
  `scripts/legacy_check.py`, `strategies/r1.py` e
  `bootstrap.py`), as saídas da suíte (**228/228**) e do legacy
  (**14/14**, rodados ao vivo em 06/12/2026) e a resposta ponto a
  ponto às divergências dele.
- O relatório completo dele depende desses arquivos.

## 8. Próximos passos

1. Loide entrega o relatório completo, com veredito nos 5 pontos.
2. Você decide sobre as propostas 1, 2 e 3, sobre a Etapa 5 e sobre
   a EXP-1.
