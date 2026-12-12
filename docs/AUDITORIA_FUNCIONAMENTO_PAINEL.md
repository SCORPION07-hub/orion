# Auditoria de funcionamento do painel ORION no computador do proprietário

Data: 11/12/2026. Branch auditada: `fase6-integracao`, HEAD `97c85c6`
(publicada no GitHub como snapshot; clone limpo no PC do Kauã).
Natureza: investigação técnica **sem alterações de código**. Nenhum dado
apagado, nenhum banco recriado, histórico intacto, estratégias intactas,
nenhuma operação ativada, holdout não acessado. Correções aguardam
autorização do Atlas.

Método: leitura do código do painel página a página; conferência do que
foi publicado (`git ls-files`, 379 arquivos); reprodução do clone limpo
em ambiente isolado (`git archive HEAD`, sem `storage/` de dados) com
execução da camada de dados, das 9 páginas via AppTest do Streamlit e do
CLI `python -m sistema status`; contraste com o estado real nesta VM
(banco somente leitura).

## Conclusão executiva

O diagnóstico do Atlas está correto nos sintomas, mas a causa raiz
principal **não é falha de integração dos módulos**: é que as páginas
clássicas da Central de Controle (Visão Geral, Mercado, Inteligência e
Sinais, Estratégias, Aprendizado, Gestão de Risco, Auditoria, Sobre)
foram construídas em 10/12/2026 para ler **arquivos de dados locais desta
VM** — o banco de memória SQLite e as séries históricas em
`storage/history/` — e esses dados **não foram publicados no GitHub, por
desenho de segurança** (`.gitignore`: `storage/*`, `*.sqlite`, `*.csv`).
No clone limpo do proprietário, as fontes simplesmente não existem, e as
páginas exibem vazio/"Dados indisponíveis" sem explicar que a causa é a
ausência dos dados locais, não um defeito do sistema.

A página nova **Sistema Integrado** (Fase 6) é a única conectada ao
sistema integrado (`sistema/` + `binary/`): no clone limpo ela funciona,
com registry próprio começando vazio (0 registros, cadeia íntegra) e
busca de candles reais da Coinbase sob demanda.

Sobre essa causa principal se somam defeitos reais de comunicação e
rótulos desatualizados das páginas clássicas (textos fixos de 10/12/2026
que ignoram as Fases 4, 5 e 6), detalhados abaixo. Nenhum deles é
corrupção de dados: o banco real nesta VM está íntegro (18 tabelas,
44 aprendizados, 15 experimentos, 779 trades, seletor 7/7 ficar_de_fora)
e o painel **não cria nem lê outro banco** — ele aponta para o caminho
correto e, sem o arquivo, retorna vazio sem escrever nada (comprovado na
reprodução: `storage/` permaneceu sem nenhum arquivo novo).

Classificação usada: **[DADO]** dado ausente por não publicação ·
**[CONFIG]** configuração ausente no PC do proprietário · **[CÓDIGO]**
defeito de código/comunicação · **[CORRETO]** comportamento correto mal
comunicado.

---

## 1. Banco indisponível, 0 tabelas, 0 linhas — [DADO] + [CÓDIGO] menor

Causa raiz comprovada: `dashboard/data_access.py:36-37` define
`DB_PATH = REPO_ROOT / "storage" / "memory" / "orion_memory.sqlite"`,
com `REPO_ROOT` derivado da localização do arquivo (caminho absoluto,
independente do diretório de execução). `_connect()` (linhas 64-71)
retorna `None` se o arquivo não existe e, se existe, abre por URI
`mode=ro` (somente leitura). `_table_counts()` devolve `{}` e
`get_overview()` monta `db_tables=0`, `db_rows=0`,
`db_integrity=None`. A Visão Geral (`dashboard/app.py:96-102`) exibe
"Dados indisponíveis · 0 tabelas · 0 linhas".

O banco real (9,1 MB, 18 tabelas) vive só nesta VM:
`.gitignore` exclui `storage/*` e `*.sqlite`; o push publicou 379
arquivos de código/docs/testes e **nenhum** `.sqlite` (os únicos CSV
publicados são `docs/fase5_analise/cobertura.csv` e `poder_ev.csv`).

Gravidade: **crítico para a experiência do proprietário** (a tela
principal nasce vazia), **não é defeito de integridade**. O defeito de
código associado é menor: a página não distingue "banco ausente neste
clone" de "banco vazio/corrompido" e não orienta como obter os dados.

## 2. Banco correto ou outro banco? — correto, sem criação [CORRETO]

Comprovado na reprodução em clone limpo: `DB_PATH` resolve para dentro
do clone, `exists=False`, nenhuma função cria arquivo (o `storage/` do
clone terminou a reprodução contendo apenas os `.gitkeep` de
`storage/forward/`). Caminhos do painel clássico são absolutos a partir
de `__file__`; não há dependência do diretório de execução.

Exceção menor fora do painel clássico: `sistema/config.py:52` define
`data_dir = Path("storage/sistema")` **relativo**; a página Sistema
Integrado ancora na raiz do repo (`dashboard/pages/9_Sistema_Integrado.py:46-50`),
mas o CLI (`sistema/cli.py`) usa o caminho como está — rodar o CLI de
outro diretório criaria/lêria um registry em outro lugar. [CÓDIGO]
menor, sem efeito nas capturas (o proprietário rodou da raiz).

## 3. Nenhuma série em storage/history/, sem ativos, sem cotações ao vivo — [DADO] + [CORRETO]

`get_market_assets()` (`data_access.py:448-478`) descobre ativos por
glob `storage/history/*/*.csv`; `_history_csvs()` retorna `[]` se o
diretório não existe. Nesta VM há 7 séries (coinbase BTC 1h/1d, ETH 1d;
brapi PETR4/VALE3 1d etc.); no clone, nenhuma — `*.csv` e
`storage/history/` estão no `.gitignore` e nada foi publicado. A página
Mercado (`pages/2_Mercado.py:54-57`) então exibe "nenhum ativo
monitorado foi retornado".

Cotações ao vivo: as páginas clássicas **nunca tiveram** cotação ao
vivo — a página Mercado declara "Somente leitura — nenhuma cotação ao
vivo" (`2_Mercado.py:37`) e lê só CSV histórico. A integração FMP
existe apenas no worktree `dashboard-fmp`, **não** nesta branch (grep
por `fmp` em `dashboard/` e `sistema/`: zero ocorrências) — logo não é
"chave ausente no PC dele" [CONFIG] não se aplica; a funcionalidade não
está no código publicado. Cotação real existe na página Sistema
Integrado: botão de análise busca candles M1 assentados da Coinbase
(API pública, sem chave) e registra a decisão de simulação
(`9_Sistema_Integrado.py:161-186`).

Gravidade: **importante** (página Mercado inteira vazia no clone);
causa é dado não publicado + expectativa de "ao vivo" que o painel
clássico nunca prometeu no código, mas também não explicou ao
proprietário.

## 4. Core e data "parados" — heurística de presença de dados [CÓDIGO]

`get_module_status()` (`data_access.py:210-276`) não mede processo
nenhum: `core` é "operacional" se houver tabelas no banco, senão
"parado" com detalhe "Banco indisponível."; `data` é "operacional" se
houver séries em `storage/history/`, senão "parado". Os demais estados
são **rótulos fixos no código**: indicators/strategies/learning/dashboard
sempre "operacional", risk sempre "não operacional" (ver item 7). Ou
seja: "parado" significa "a fonte de dados local não existe neste
clone", não que os módulos estejam quebrados — mas a tela comunica como
se fosse estado de execução. No clone reproduzido: core=parado,
data=parado, exatamente como nas capturas.

Gravidade: **importante** (comunicação falsa de estado). Correção
exige trocar a heurística por medição real ou rotular honestamente
("sem dados locais neste clone").

## 5. Versões dos módulos e "motor binário não construído / V2.2" — [CÓDIGO] texto desatualizado

Imports: `dashboard/app.py` importa `dashboard.data_access` com raiz do
repo em `sys.path` (correto). As páginas clássicas fazem
`import data_access` (módulo top-level), que só funciona porque o
Streamlit coloca o diretório do script principal (`dashboard/`) no
`sys.path`; o fallback insere a **raiz do repo**, onde `data_access.py`
não existe — fora do multipage, a página quebraria. Fragilidade menor,
sem efeito nas capturas (todas as páginas carregaram; AppTest no clone
limpo: 9/9 páginas sem exceção).

O texto da página Inteligência e Sinais é de 10/12/2026 e está
**factualmente desatualizado**: `pages/3_Inteligencia_Sinais.py:37-45`
afirma "não existe motor de sinais em operação… a construção do motor
binário (B0) não foi autorizada — existe apenas a especificação V2.2,
aguardando revisão do Atlas". Isso era verdade em 10/12; depois disso o
motor foi construído (Fase 4, pacote `binary/`), validado (Fase 5,
INCONCLUSIVA) e integrado (Fase 6, `sistema/` + página Sistema
Integrado). O mesmo vale para `pages/8_Sobre.py:83` ("em especificação
— B0 não autorizada") e para o bloco "Estado do projeto (10/12/2026)".
A página clássica não lê `binary/` nem `sistema/`; quem lê é só a
página 9. Não há divergência de versão de módulo importado — há duas
gerações de painel convivendo sem ponte de comunicação entre elas.

Gravidade: **importante**. É o item que mais induz a conclusão errada
de "módulos não integrados": a integração existe (Fase 6), mas as
páginas antigas continuam descrevendo o projeto de 10/12.

## 6. Aprendizado: 0 registrados vs 14 comprometidos — fontes diferentes [DADO] + [CÓDIGO]

Os dois números vêm de fontes distintas e nenhum está "errado" na
origem:

- "0 aprendizados registrados" é contagem viva da tabela `learnings`
  do banco (`data_access.py:257` e `get_learnings()`), que no clone não
  existe → 0. Nesta VM são **44** aprendizados.
- "14 aprendizados comprometidos em aberto" é o achado **B5** da
  auditoria de consolidação de 10/12/2026, gravado como **texto/valor
  fixo** em vários lugares: `get_module_status()` (detalhe de
  learning), `get_audit_summary()` (`b5_open: 14`, linhas 513-529),
  alertas da Visão Geral (`app.py:197-200`), página Aprendizado
  (`5_Aprendizado.py:111,137,146-147`) e página Auditoria (tabela fixa
  dos 112 problemas). Os 14 são um subconjunto dos 44 que afirmam
  vantagem sem IC positivo, com errata nunca executada.

A divergência aparente (0 vs 14) nasce de misturar contador vivo de um
banco ausente com constante histórica, sem a tela explicar isso.
Gravidade: **importante** para confiança nos números; a correção é
rotular fonte e data de cada contador e, sem banco, suprimir ou
contextualizar a constante.

## 7. Autorizações/fases desatualizadas; seletor e risco — mistura de [CÓDIGO] e [CORRETO]

Textos fixos desatualizados comprovados:

- `get_test_status()` e página Auditoria: "580 testes" (auditoria de
  10/12). Suíte atual: 1.306 testes (Fase 6). [CÓDIGO] menor.
- `get_audit_summary()`: 112 problemas, 52 decisões pendentes, 20
  upgrades não iniciados — retrato de 10/12 exibido como estado atual;
  desde então houve correção total da Fase 3, Fases 4–6 e decisões
  ratificadas. [CÓDIGO] importante.
- Risco: `get_module_status()` e `pages/6_Gestao_Risco.py` exibem
  "SEM PROTEÇÃO ATIVA — Etapa 5 de risco implementada mas não
  integrada (I-09)". Isso descreve o módulo spot `risk/` em relação ao
  motor spot; **omite** que o sistema binário integrado tem risco
  obrigatório no pipeline (`binary/risk.py` + `sistema/pipeline.py`,
  capaz de bloquear decisão, provado na Fase 6). Para operações reais
  continua verdade que não há proteção ativa — porque não há operação
  real nem autorização —, mas a tela sugere ausência total de controle
  de risco no sistema atual. [CÓDIGO] importante de comunicação;
  [CORRETO] quanto a não operar.
- Seletor: `selector_status` é fixo `"parado"` (`data_access.py:190`)
  e o card da Visão Geral fixa o subtítulo "7/7 ficar_de_fora"
  (`app.py:106-108`) mesmo quando o banco está ausente (detalhe vira
  "Seletor 0/0 ficar_de_fora"). O comportamento em si é **correto e
  desejado**: nenhuma estratégia aprovada, seletor manda ficar de fora
  — resultado científico, não defeito. O defeito é rotular como
  "parado" e fixar 7/7 sem banco. [CORRETO] + [CÓDIGO] menor.
- Nenhuma página clássica menciona Fase 5 encerrada INCONCLUSIVA nem
  Fase 6 concluída (só a página 9 e o snapshot do `sistema/`).

## 8. Erros de terminal — nenhum erro de execução reproduzido

Reprodução em clone limpo equivalente: as 9 páginas executaram sem
exceção (AppTest), a camada de dados retornou vazios sem levantar erro
e `python -m sistema status` respondeu normalmente (registry 0
registros, cadeia íntegra, módulos do sistema reportados). Os únicos
avisos no terminal foram os `missing ScriptRunContext` do modo bare do
AppTest, artefato do método de teste, não do painel. Ou seja: **o
painel não está quebrando** — ele carrega e exibe fielmente a ausência
das fontes locais, com os rótulos desatualizados descritos. Erros que o
proprietário viu antes (Python 3.13 compilando pandas/numpy) eram de
instalação e já foram resolvidos com Python 3.12; não são defeito do
painel.

## Dependências entre as falhas

Causa-mãe única dos sintomas 1–4 e parte do 6: **dados locais não
publicados** (banco + `storage/history/` + `storage/reports/` fora do
Git por `.gitignore`). Dela derivam: 0 tabelas/linhas, core/data
"parados", página Mercado vazia, contadores zerados. Causa independente
dos sintomas 5–7: **páginas clássicas congeladas em 10/12/2026** com
textos e constantes da época, sem atualização nas Fases 4–6 nem ponte
para a página Sistema Integrado. Não há evidência de corrupção, de
banco errado, de módulo quebrado ou de perda de dados.

## Plano de correção proposto (aguardando autorização do Atlas)

Ordem recomendada, da maior para a menor alavancagem:

1. **Decidir a política de dados do clone** (decisão Atlas/Kauã, não
   técnica): (a) pacote de dados de demonstração versionado e rotulado
   (banco/CSV de exemplo, sem holdout, sem registry operacional), ou
   (b) instrução oficial de como o proprietário obtém os dados reais
   (cópia manual segura), ou (c) páginas clássicas assumirem
   explicitamente "requer dados locais da VM; neste clone estão
   ausentes". Sem essa decisão, qualquer correção de tela é cosmética.
2. **Comunicação honesta de ausência**: distinguir banco/CSV ausente de
   vazio/corrompido em `data_access.py` e nas páginas, com orientação
   do que fazer. Testes: clone limpo exibe a mensagem de ausência;
   banco presente exibe contadores reais; nenhum arquivo é criado.
3. **Atualizar ou aposentar os textos de 10/12**: página Inteligência
   e Sinais apontando para o motor construído e para a página Sistema
   Integrado; Sobre e Auditoria com estado atual ou rotulados como
   retrato histórico datado; constantes (580 testes, 112 problemas,
   52 decisões, B5=14) com fonte+data ou leitura viva. Testes: busca
   por textos obsoletos ("B0 não autorizada", "580 testes") retorna
   zero fora de contexto histórico rotulado.
4. **Estado de módulos medido ou rotulado**: trocar heurística
   presença-de-dado por estado real ou renomear para "sem dados
   locais"; risco exibindo os dois fatos (spot não integrado; risco
   obrigatório ativo no sistema de simulação; nenhuma operação real).
   Testes: clone limpo e VM produzem estados coerentes e distintos.
5. **Seletor**: status derivado das recomendações (sem banco:
   "indisponível neste clone"), sem subtítulo fixo 7/7. Teste: 0/0 não
   exibe 7/7.
6. **Robustez menor**: imports das páginas clássicas uniformizados
   (`dashboard.data_access`), `data_dir` do CLI ancorado na raiz.
   Testes: página executada fora do multipage; CLI de outro diretório
   lê o mesmo registry.

Nenhum item exige tocar em estratégias, histórico, banco real ou
holdout. Itens 2–6 são só painel/documentação; o item 1 é a decisão que
destrava o restante.

## Veredito da auditoria

Integridade do ORION: **preservada**. O que o proprietário viu é um
painel de duas gerações rodando sobre um clone sem os dados locais: as
páginas clássicas vazias por ausência de fonte (esperado pelo desenho
de publicação, mal comunicado) e com textos de 10/12/2026 que não
refletem as Fases 4–6; a página Sistema Integrado funcional. Não há
defeito crítico de código nem perda de dados. Há um defeito importante
de comunicação/produto: entregar ao proprietário um clone cuja tela
principal nasce vazia e desatualizada, sem explicação. Correções
aguardam autorização do Atlas, na ordem acima.
