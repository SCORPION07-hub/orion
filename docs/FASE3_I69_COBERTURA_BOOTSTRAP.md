# I-69 — Cobertura do bootstrap do spot por simulação controlada

**Item:** I-69 (Wave 4). **Decisão:** D-X19 (estudo de cobertura por
simulação controlada). **Script:**
`scripts/estudo_cobertura_bootstrap.py`. **Data da execução:**
11/12/2026. **Ambiente:** `python3` do sistema (Python 3.12.3,
numpy 1.26.4, pandas 2.1.4).

## Pergunta

O IC de 90% de `strategies.bootstrap.block_bootstrap_expectancy` —
o bootstrap do spot, usado pelo lab — cobre o valor verdadeiro em
~90% das repetições? A auditoria testou a hipótese S4 sem falha
catastrófica, mas a cobertura nunca havia sido demonstrada.

## Método

Simulação controlada, sem dados reais, sem holdout, sem banco.
Para cada cenário (distribuição conhecida, média verdadeira
conhecida), 200 repetições: geram-se os trades, calcula-se o IC
com o próprio `block_bootstrap_expectancy` (sem reimplementação —
o bootstrap medido é o do spot) e conta-se se o IC contém a média
verdadeira. Parâmetros: IC 90%, 1.000 reamostragens por IC, semente
fixa `20261211` (determinístico — re-execução reproduz os números
abaixo exatamente; conferido para `normal_positiva` e
`assimetrica` em processo separado).

Cenários (5 trades/mês, salvo indicação):

| Cenário | Distribuição | Verdade | Meses |
|---|---|---|---|
| `normal_positiva` | N(0,01; 0,05) | +0,010 | 24 |
| `normal_zero` | N(0; 0,05) | 0,000 | 24 |
| `normal_negativa` | N(−0,01; 0,05) | −0,010 | 24 |
| `assimetrica` | 90% N(−0,02; 0,03) + 10% N(+0,15; 0,05) | −0,003 | 24 |
| `poucos_meses_12` | N(0,01; 0,05), 10 trades/mês | +0,010 | 12 |

## Resultado medido

| Cenário | Cobertura (n=200) | Erro-padrão | Largura média do IC |
|---|---:|---:|---:|
| `normal_positiva` | 0,875 | 0,021 | 0,0145 |
| `normal_zero` | 0,890 | 0,021 | 0,0146 |
| `normal_negativa` | 0,905 | 0,021 | 0,0144 |
| `assimetrica` | 0,840 | 0,021 | 0,0174 |
| `poucos_meses_12` | 0,830 | 0,021 | 0,0143 |
| **Global (n=1000)** | **0,868** | **0,0095** | — |

Nominal: 0,900.

## Leitura honesta

- A cobertura medida é **próxima do nominal, mas levemente abaixo**:
  global 0,868 contra 0,900 nominal — 3,2 pontos percentuais
  abaixo, ~3,4 erros-padrão (EP global 0,0095). É subcobertura
  modesta, não falha catastrófica — consistente com a hipótese S4
  da auditoria (sem falha catastrófica), agora quantificada.
- Por cenário: os três normais com 24 meses ficam entre 0,875 e
  0,905 (cada um a no máximo ~1,2 EP do nominal — indistinguíveis
  de 0,90 nessa amostra). Os dois piores são os casos difíceis:
  `assimetrica` (0,840; ~2,8 EP abaixo) e `poucos_meses_12`
  (0,830; ~3,3 EP abaixo) — a fronteira de validade do bootstrap
  (MIN_MONTHS = 12) e a cauda pesada são onde o IC mais
  subcobre. Isso é o comportamento esperado de um bootstrap em
  blocos com poucos blocos (12–24 meses), não um bug localizado.
- **O que isto NÃO mostra:** não mostra que o IC é "certo" nem
  que é "errado" — mostra a calibração medida nestas condições
  (retornos iid por mês, 5–10 trades/mês, 1.000 reamostragens).
  Retornos reais têm dependência serial e heterocedasticidade que
  esta simulação não modela; a cobertura em dados reais pode ser
  pior. Nenhuma decisão de aprovação deve se apoiar neste número
  isolado — ele fecha o item "cobertura não demonstrada" com um
  número medido, não com uma alegação de validade geral.
- **Implicação prática:** o IC de 90% do spot é aproximadamente
  calibrado e levemente anticonservador. Quem o lê como "90%"
  exato está otimista em ~3 pontos percentuais — e mais otimista
  ainda (até ~7 pontos) na fronteira de 12 meses e sob assimetria.

## Limites do estudo

- 1.000 reamostragens por IC (o default do spot é 10.000): o
  ruído de Monte Carlo dos quantis é de segunda ordem frente à
  questão da cobertura, mas os números exatos dependem desta
  escolha — declarada aqui, não escondida.
- 200 repetições por cenário: EP ~0,021 por cenário; diferenças
  menores que ~4 pontos percentuais por cenário não são
  distinguíveis de ruído.
- Distribuições simuladas (iid dentro do mês, meses
  independentes): não reproduzem dependência serial, regimes nem
  caudas reais de mercado.
