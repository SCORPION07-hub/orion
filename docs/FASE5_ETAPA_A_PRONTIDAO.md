# ORION Fase 5 — Prontidão da Etapa A (preparação, sem execução)

**Data:** 11/12/2026 · **Branch:** `fase4-motor-binario`
**Natureza:** preparação somente. **Nada foi coletado nem executado.**
Nenhuma requisição à Coinbase foi feita nesta preparação; os scripts
foram exercitados apenas com dados sintéticos locais. A Etapa A só
começa com autorização explícita do Kauã.

## 1. Registro verificado

- Commit `b72293d` é o HEAD da branch e contém somente
  `docs/FASE5_PRE_REGISTRO_V2.md` (1.469 linhas, SHA-256 do arquivo
  `df8d42d2…`). A V2 é a única versão vigente.
- V1 `docs/FASE5_PRE_REGISTRO.md` intacta (SHA-256 `a1f09ba5…`,
  inalterado), preservada como histórico.
- **Hash de congelamento reproduzido e conferido** pelo algoritmo da
  V2 §8.1 (manifesto `HEAD d011499` + SHA-256 de cada `binary/*.py`
  + configuração canônica lida do próprio documento):
  `c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`
  — idêntico ao registrado. `binary/` não mudou desde `d011499`
  (diff vazio). Os scripts de preparação verificam o hash de novo
  antes de coletar e antes de analisar, e abortam se divergir.

## 2. Ambiente verificado

- Python 3.12.3; numpy 1.26.4, pandas 2.1.4, requests 2.31.0 —
  versões pinadas no `requirements.txt`, já instaladas. Nenhuma
  dependência nova.
- Coleta Coinbase existente reaproveitável como referência:
  `data/coinbase.py` (mesmo endpoint, teto de 300) e a paginação
  empírica da Fase 4 (`docs/FASE4_DADOS_M1.md` §2.1: extremos
  inclusivos, passo de 300 min com fim em `s+299min`, User-Agent
  obrigatório, pausa ≥ 0,15 s, parada em 429). O coletor da Etapa A
  é script novo em `scripts/fase5/` — código congelado intocado.
- Disco: 148 GB livres; estimativa da coleta ≈ 75 MB de JSON bruto
  + ≈ 55 MB de CSV. Sem impedimento.
- Análise: grade completa tem 210.528 pontos; custo medido da
  estratégia congelada projeta ≈ 1 min de geração de sinais, mais
  bootstrap (20.000 réplicas) e R1 (100.000 simulações via FFT).
  Linhas em tuplas para caber 1,05M candles em memória com folga.
- Determinismo: seed fixa `20261211` (R1, bootstrap, baseline
  aleatório), registrada nos resultados e no ledger.

## 3. Scripts preparados (`scripts/fase5/`)

| Script | Função | Travas |
|---|---|---|
| `comum.py` | janela registrada, constantes da V2, verificação do hash | — |
| `coletar_etapa_a.py` | coleta Coinbase ETH-USD M1 paginada, CSV + manifesto SHA-256 | sem `--confirmo-autorizacao-kaua` recusa; `--dry-run` sem rede; sem parâmetro de janela; recusa sobrescrever manifesto; retomada idempotente por chunk com SHA conferido; parada imediata em 429 |
| `validar_etapa_a.py` | completude ≥ 99,9%, lacunas, duplicados, alinhamento, OHLC, volume zero | confere SHA do CSV contra o manifesto; recusa sobrescrever relatório divergente |
| `analisar_etapa_a.py` | sinais, EV, bootstrap blocos 7d, R1, binomial secundário, Brier, metades, tercis, baselines, sensibilidades, portão | verifica hash + manifesto; recusa sobrescrever resultados; p-valores no ledger append-only; simulações reduzidas só com `--sintetico` |
| `teste_sintetico.py` | exercita tudo com série sintética local | nenhuma rede, nenhum dado real |

Teste sintético executado nesta preparação: **todos passaram**
(hash, validação aprova/reprova, análise, portão nos três
desfechos, travas do coletor). Plano da coleta em `--dry-run`:
**3.510 requisições**, 1.052.940 minutos de
2023-11-04T19:00:00Z (aquecimento) a 2025-11-05T00:00:00Z
(exclusivo).

Interpretações travadas antes da coleta, sem alterar a V2 (leitura
conservadora onde a V2 não detalha a mecânica):

- Lacuna **ou candle de volume zero** na janela trailing de 300
  candles ou no trecho decisão→expiração descarta o sinal da grade
  afetada, com contagem por motivo.
- `n_eff` primário = `binary.stats.effective_n_from_entry_times`
  sobre entradas decisivas (método congelado, usado na Fase 4);
  `n/1,11` reportado ao lado.
- Série do R1 = sinais primários negociados, `min_shift = 3`
  (como em `binary.validation`).
- Brier descritivo com probabilidade bruta `0,5 + 0,25·força`
  (declaração da Fase 4).
- Completude < 99,9% ⇒ inconclusivo por dados **sem calcular
  p-valores**.

## 4. Checklist operacional (dia da autorização)

Pré-condição: autorização explícita do Kauã para a Etapa A.

```bash
cd ~/workspace/orion
git status            # branch fase4-motor-binario, árvore limpa
python3 scripts/fase5/teste_sintetico.py          # sanidade, sem rede
python3 scripts/fase5/coletar_etapa_a.py --dry-run  # conferir o plano
python3 scripts/fase5/coletar_etapa_a.py --confirmo-autorizacao-kaua
python3 scripts/fase5/validar_etapa_a.py
python3 scripts/fase5/analisar_etapa_a.py
```

1. **Coleta** (≈ 40–90 min estimados: 3.510 requisições sequenciais,
   latência mediana medida na Fase 4 de 0,81 s + pausa de 0,15 s).
   Artefatos em `storage/fase5/etapa_a/`: `raw/chunk_*.json`,
   `progresso_coleta.json`, `ETH-USD_1m.csv`, `manifesto.json`.
   Se parar (429/rede/HTTP): progresso fica salvo; retomar é rodar o
   mesmo comando — chunks íntegros não são recoletados. Parada e
   retomada ficam registradas no manifesto.
2. **Validação**: `qualidade.json`. Completude < 99,9% ⇒ Etapa A
   inconclusiva por dados, sem troca de janela (V2 §6.1); reportar e
   parar.
3. **Análise**: `resultados.json`, `sinais.csv`, p-valores anexados
   a `pvalues.jsonl` (ledger). Reexecução é recusada pelos scripts;
   qualquer reexecução exige decisão registrada.
4. **Reporte** ao Kauã/Atlas: veredito do portão com EV, IC95, p_R1,
   n_eff, concentração por metade, qualidade dos dados e manifesto.
   Desfechos: `continua` ⇒ Etapa B aguarda autorização própria;
   `refutado` ⇒ hipótese encerrada em referência; `inconclusivo`
   ⇒ default é parar, continuar exige decisão explícita registrada
   (V2 §6.1).

## 5. Impedimentos materiais

**Nenhum impedimento bloqueante identificado.** Pontos operacionais
que a execução precisa absorver, já tratados no desenho preparado:

- **Duração da coleta** (~1 h sequencial): é custo de calendário,
  não risco; a paginação de 300 candles/requisição e a pausa de
  0,15 s mantêm ~1 requisição/s, ritmo já usado sem 429 na Fase 4.
  Se 429 ocorrer, a parada imediata e a retomada idempotente estão
  implementadas; o que não se faz é acelerar ou trocar de fonte.
- **Completude histórica**: se a Coinbase tiver lacunas > 0,1% na
  janela 2023–2025, a Etapa A termina inconclusiva por dados pelo
  critério fechado — resultado legítimo do desenho, sem troca de
  janela nem interpolação.
- **Volume zero**: frequência desconhecida na janela; a regra
  travada descarta grades afetadas e conta os descartes. Se for
  frequente, reduz n de sinais — visível no relatório, sem ajuste
  posterior de regra.

Etapa C segue bloqueada até esclarecimento formal claro da Olymp
Trade (solicitação enviada pelo próprio Kauã) e autorização
específica. Holdout protegido intocado. **Aguardando autorização
explícita do Kauã para qualquer coleta ou execução.**
