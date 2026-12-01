# 04 — Autoauditoria

- Data: 2026-12-01.
- Critérios: limitadores L1 a L6 e critérios com pesos do enunciado do projeto final, conforme o pedido desta etapa (`docs/prompts.md`).
- Estado auditado: commit `210ac1f` (`docs: README completo de entrega`), árvore de trabalho limpa, 119 commits.
- Método: só leitura. Comandos usados: `git log` (inclusive `--all -p`), `git grep`, `git show`, `pytest --collect-only -q` (677 testes coletados) e leitura de arquivos. O bucket não foi acessado, e o `.env` não foi lido.
- Situações: **atende**, **atende parcialmente** e **não atende**. A auditoria não dá nota, só a situação de cada item.

## 1. Limitadores

| # | O que o critério pede | Evidência no repositório | Situação | Ação sugerida |
|---|---|---|---|---|
| L1 | O pipeline roda pelo README | Os comandos do `README.md` são os mesmos do workflow e da spec. Em 2026-12-01 rodaram de verdade: `python3.14 -m venv` (no scratchpad), `pip install -r requirements.txt`, os três `--help` e as três camadas de teste (650, 7 e 20 passed), com a saída em `docs/prompts.md` (etapa "README de entrega"). Coleta, silver e gold reais não rodaram pelo README nesta auditoria, mas os mesmos comandos rodam todo dia no Actions: execuções #41 a #55 com os três jobs em sucesso (`docs/evidencias/T-45_gold_workflow.md`) | atende | Nenhuma |
| L2 | Nenhum segredo versionado | `git log --all -- .env '.env.*'`: só o `.env.example`, em `15fb9ca` e `f087cac`, com `S3_ACCESS_KEY=` e `S3_SECRET_KEY=` vazios. `git log --all -p` com oito padrões nas linhas adicionadas (chave AWS `AKIA…`, atribuição de secret/access key com valor, senha com valor, URL com usuário e senha, `Authorization`/`Bearer`, assinatura AWS4, chave privada PEM, token do GitHub): nenhuma ocorrência. Hosts que aparecem no histórico: fontes públicas, domínios de teste (`.invalid`, `.example`) e os dois endpoints do lake (o antigo e o atual), só no `.env.example` público e sem credencial. Cassetes: `Set-Cookie`, `Authorization` e `Cookie` filtrados (`tests/contrato/conftest.py`); os `X-Amz-Cf-*` dos cassetes do TCGCSV são cabeçalhos de resposta do CDN, não credenciais. `.gitignore` com `.env`, `.env.*` e `!.env.example`; `test_evidencia_sem_segredos` e o teste de cassete sem segredos estão na suíte | atende | Nenhuma |
| L3 | Silver no contrato comum da turma | Caminhos, colunas e tipos do contrato no RF-13 a RF-18 e em `src/silver/contrato.py`; verificação antes de publicar (RF-23); `test_describe_dos_parquet_publicados_bate_com_contrato` (integração). Na gold real, a silver da 24325 foi lida junto com a de três colegas (24269, 24380, 24541), todas aprovadas e sem nenhum motivo (`docs/evidencias/T-44_primeira_gold.md`). Ainda como hipótese na spec: rótulo `fonte = "tcgcsv"`, rótulos das carteiras e `retorno_acumulado` como fração, "a confirmar com o contrato da turma" | atende | Confirmar com a turma os três rótulos em hipótese, ou mantê-los declarados como hipótese na entrega |
| L4 | Nenhum dado inventado | **Lacuna:** 20/11 sem partição no raw nem na silver e sem linha na `fato_preco_diario` (`docs/evidencias/lacuna_2026-11-20.md`, README). **Preço zero:** 0 zeros nas 13 partições reais, e os nulos de `direct_low_price` batem com o raw (`docs/evidencias/RF-19_precos_nulos.md`). **PTAX posterior:** junção ASOF só com boletim anterior ou igual (RF-35), `test_boletim_posterior_nunca_usado` e `test_20_11_2026_usa_ptax_de_19_11_e_cdi_zero`. **Pontos de atenção (regras da spec, declaradas, não invenção):** (a) o preço carregado do RF-46 existe só no cálculo da carteira, é marcado no painel e não vai para a silver nem para a fato (`test_carteira_nao_altera_silver_nem_fato_preco_diario`); (b) `cdi_taxa_dia` é zero em dia sem taxa, inclusive em "taxa ainda não publicada" (RF-33), o que, num dia útil cujo CDI ainda não saiu, subestima o rendimento da carteira "cdi" naquele dia em vez de deixá-lo nulo | atende | Explicar na apresentação o caso (b) do CDI não publicado como regra da spec, e não como dado da fonte; se quiser, declarar no ATAM (seção 10) |
| L5 | Nenhum código sem spec prévia | Os 43 commits `feat` e `fix` citam RF e tarefa que já existiam em `specs/spec.md` e `specs/tasks.md` no commit anterior, e nenhum altera a spec junto com o código. Os adendos aparecem em commits `docs` anteriores aos de código (por exemplo, `deb26f9` antes de `77c5269`, e `a107852` antes de `cf6d243`). Os casos duvidosos estão listados abaixo | atende parcialmente | Ver casos duvidosos |
| L6 | Saber explicar o projeto | `README.md` (arquitetura, regra de D, execução, limitações); `docs/02_atam.md` (8 cenários reais, riscos, trade-offs e limitações); ADRs 0001 a 0005 (estrela, carteiras selado, cesta_raras e propria, taxa de 15%); `specs/plan.md` (C4 e escolhas técnicas); `docs/03_rastreabilidade.md`; motivo de cada adendo escrito na própria spec | atende | Ensaiar a explicação de três pontos que o professor tende a perguntar: a nova D (instante − 20 h), as carteiras "selado" e "cesta_raras" 100% em caixa e a conversão das coleções dos colegas pela PTAX desta coleção |

### 1.1 Casos duvidosos do L5
1. **`2f90b0d` — `fix(T-54): datas, moedas e cores do dashboard no padrao brasileiro [RF-38, RF-42, RF-46]`.** Os requisitos citados existiam, mas as regras de apresentação (datas DD/MM/AAAA, vírgula decimal, cores sem repetição na P4) não entraram na spec por adendo. Elas ficaram registradas só como nota da T-54 ("correção de apresentação aprovada pela aluna, sem mudar consulta nem regra") e em `docs/prompts.md`. Defesa possível: não muda regra de dado. Risco: é código com comportamento novo sem texto na spec.
2. **`chore(T-00)` (`15fb9ca`, `f087cac`) sem `## T-00` em `specs/tasks.md`.** O AGENTS.md cita T-00 como tarefa de método ou infraestrutura, mas ela não está na lista de tarefas. Não é código de pipeline (esqueleto e endpoint do `.env.example`).
3. **Commits `docs:` sem tarefa** (por exemplo, `210ac1f` README, `d0c07b4` rastreabilidade, `e32d9ca` ATAM). A convenção permite isso para método e documentação; registrado só por completude.

## 2. Critérios com pesos

### 2.1 Coleta e camada bruta (20%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| Coleta diária automatizada | `.github/workflows/coleta.yml` com quatro crons e `workflow_dispatch`; `test_workflow.py` (10 testes); execuções #41 a #55 em sucesso (`T-45_gold_workflow.md`); primeira noite com gravação e `ja_existia` (`T-09_primeira_execucao.md`, `T-10_workflow.md`) | atende | Nenhuma |
| Raw imutável | RF-05, RF-06 e RF-26; `test_segunda_gravacao_vira_ja_existia_sem_alterar_objeto` e `test_coleta_completa_duas_vezes_com_minio` (integração); guarda de chave só com `group_id=24325` (RNF-04) | atende | Nenhuma |
| Série contínua | 13 partições de preço de 17/11 a 30/11/2026, sem 20/11 (`RF-19_precos_nulos.md`); nova D protege contra atraso do agendador (adendo de 2026-11-19, cenário C1 do ATAM) | atende | Manter as execuções até a entrega; conferir se D = 2026-12-01 em diante for gravada |
| Lacunas declaradas | README "Lacunas da série"; `lacuna_2026-11-20.md`; lacuna visível nos gráficos (prints da T-54) | atende | Se surgir outra lacuna antes da entrega, incluí-la no README com evidência |
| PTAX e CDI | RF-03, RF-04, RF-08 (PTAX vazia sem erro); cassetes `test_contrato_ptax_dia_util`, `test_contrato_ptax_sabado_sem_boletim` e `test_contrato_cdi_janela` | atende | Nenhuma |

### 2.2 Lakehouse e modelagem (20%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| Silver Parquet validada com Pydantic | RF-20; `src/silver/modelos.py` (API v2); `test_silver_modelos.py` (40 testes) | atende | Nenhuma |
| Quarentena | RF-21; `test_silver_quarentena.py` (17 testes); `test_quarentena_lida_do_minio_com_entrada_original_e_motivo` (integração) | atende | Nenhuma |
| Contrato comum | Ver L3 | atende | Ver L3 |
| Gold em estrela no DuckDB | ADR 0001; RF-29 a RF-34; quatro dimensões e duas fatos em `gold/group_id=24325/`; `test_describe_dos_parquet_publicados_bate_com_contrato_da_gold` (integração); `T-44_primeira_gold.md` | atende | Nenhuma |
| Reprocessamento | RF-24 e RF-50; `test_reprocessamento_duas_vezes_mesmas_linhas` e `test_gold_duas_vezes_mesmas_linhas` (integração), `test_raw_silver_e_quarentena_intocados`; execução real em `T-26_primeira_silver.md` e `T-44_primeira_gold.md` | atende | Nenhuma |

### 2.3 Dashboard, perguntas e desafio (20%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| P1 a P5 | RF-39 a RF-43; `test_painel_p1.py` a `test_painel_p5.py` (51 testes); seções em `dashboard/app.py`; prints da T-54 (seção 3 de `docs/03_rastreabilidade.md`) | atende | Nenhuma |
| Reais com opção em dólar | RF-38; `test_chave_dolar_e_reais_com_ptax_aplicada`; print 1.2/05 | atende | As carteiras e o placar ficam sempre em reais por decisão da spec; dizer isso na apresentação |
| Imagem e link das cartas | `test_carta_citada_com_imagem_e_link` (P1 e P5); prints 1.1/03. Limite: algumas cartas não têm imagem na fonte | atende | Nenhuma |
| Desafio das cinco carteiras | RF-44 a RF-47; ADRs 0002 a 0005; `test_gold_carteira_*` (69 testes); `test_painel_carteira.py`. "selado" e "cesta_raras" ficaram 100% em caixa pela regra literal (ADRs 0002 e 0003, ATAM seção 10) | atende parcialmente | O cálculo segue a regra, mas duas das cinco carteiras não compraram nada, o que esvazia a comparação selado × cartas. A decisão da aluna (2026-12-01) é manter, como limitação declarada; preparar a justificativa para a apresentação |
| `gold_turma/carteira` no contrato | RF-48; `test_describe_do_carteira_publicado_bate_com_contrato` (integração); placar com três coleções da turma (print 1.2/04) | atende | Confirmar os rótulos das carteiras com a turma (ver L3) |

### 2.4 Artefatos SDD e ATAM (15%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| Persona | `docs/00_persona.md` (P-01 a P-03). Frequência de uso de P-01 e P-03 como lacuna | atende | Nenhuma |
| Objetivos | `docs/01_objetivos_negocio.md` (OBJ-01 a OBJ-09). OBJ-01 e OBJ-03 a OBJ-09 sem meta numérica | atende parcialmente | Declarar, na apresentação, que as metas não foram definidas; ou acrescentar metas com fonte, num adendo |
| Spec | `specs/spec.md` v3 (RF-01 a RF-50, RNF-01 a RNF-07), com adendos datados e motivo | atende | Nenhuma |
| Plano | `specs/plan.md` com C4 das três camadas e escolhas técnicas | atende | Nenhuma |
| Tarefas | `specs/tasks.md` (T-01 a T-54, todas concluídas) com tabelas de rastreabilidade | atende | Ver ações 3 e 5 (T-00 e linha do RF-36) |
| ADRs | `docs/adr/0001` a `0005`; `test_adr.py` (7 testes) | atende | Nenhuma |
| ATAM | `docs/02_atam.md` com 8 cenários reais, pontos de sensibilidade, trade-offs, riscos, não riscos e limitações | atende | Nenhuma |

### 2.5 Testes e rastreabilidade (15%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| Unidade | 650 testes, sem rede nem Docker | atende | Nenhuma |
| Contrato | 7 testes com cassetes VCR sem segredos | atende | Nenhuma |
| Integração | 20 testes com MinIO em Testcontainers (gravador, silver, gold) | atende | Nenhuma |
| Matriz requisito → teste | `docs/03_rastreabilidade.md` (57 requisitos, só o RF-25 sem teste, por ter sido substituído). Desatualizações: o cabeçalho ainda diz "670 testes coletados", e a seção 4.6 já diz 677; a tabela de `specs/tasks.md` (linha do RF-36) não traz os três testes do adendo de 2026-12-01, que estão na matriz e na nota da T-46 | atende parcialmente | Atualizar o cabeçalho da matriz para 677 e a linha do RF-36 em `specs/tasks.md` |

### 2.6 Operação, README e prompts (10%)

| Item | Evidência | Situação | Ação sugerida |
|---|---|---|---|
| Agendamento | Quatro crons e três jobs com dependências; disparo manual com `forcar_falha` (`T-10_workflow.md`). **Pendência registrada:** o comentário do bloco `schedule` em `.github/workflows/coleta.yml` ainda diz "todos na janela de 20:00 a 02:59 UTC do RF-25", mas o RF-25 foi substituído no adendo de 2026-11-19. A docstring de `test_workflow.py` já diz que a janela foi substituída | atende parcialmente | Corrigir o comentário do workflow num commit `ci`, sem mudar os crons |
| Logs | Linhas JSON na saída padrão, capturadas pelo Actions (RF-10, RF-22, RF-50); cópias em `docs/evidencias/` | atende | Nenhuma |
| Evidências | 10 arquivos em `docs/evidencias/` e 20 prints da T-54, com `test_evidencias.py` (15 testes, inclusive varredura de segredos) | atende | Nenhuma |
| README | `README.md` completo (`210ac1f`), com comandos conferidos | atende | Nenhuma |
| Registro de prompts com decisões humanas | `docs/prompts.md`: 110 campos "Decisão humana", nenhum vazio (ver seção 3) | atende | Acrescentar a decisão desta etapa |

## 3. Buscas pedidas

### 3.1 "Decisão humana" vazia em `docs/prompts.md`
- 110 campos `### Decisão humana`, todos com texto. Nenhuma entrada sem decisão.
- Três títulos `## ` sem campo de decisão logo abaixo (linhas 145, 305 e 1435) são falsos positivos: são `## OBJ-01`, `## T-04` e `## T-17` dentro de blocos de prompt literal, e as etapas que os contêm têm decisão.
- Duas etapas têm dois campos (linhas 5935 e 6470), um por ciclo de prompt; é o formato esperado.

### 3.2 Mentoria de 05/12/2026 tratada como futuro
- Fora de `docs/prompts.md`: nenhuma menção a "mentoria", "mentor", "05/12" ou "2026-12-05" (`git grep`).
- Dentro de `docs/prompts.md` (registro histórico): as entradas de 26/11 (linhas 4517 a 4649) falam da mentoria no futuro; a entrada de 01/12 (linha 6663) registra o cancelamento e a decisão de manter a regra literal. Por ser registro histórico, nada a corrigir.

### 3.3 Pendência já registrada
- Comentário do `.github/workflows/coleta.yml` que cita a janela do RF-25 (seção 2.6, Agendamento).

## 4. Ações, em ordem de prioridade

1. **Corrigir o comentário do `coleta.yml`** que cita a janela do RF-25 (commit `ci`, sem mudar os crons). É a única afirmação desatualizada num arquivo que roda.
2. **Decidir sobre o `2f90b0d` (L5):** registrar as regras de apresentação da T-54 num adendo ao RF-38, ou deixar declarado na rastreabilidade que foram correções só de apresentação, aprovadas na T-54, sem adendo.
3. **Atualizar a rastreabilidade:** cabeçalho de `docs/03_rastreabilidade.md` com 677 testes e linha do RF-36 em `specs/tasks.md` com os três testes do adendo de 2026-12-01.
4. **Explicar o CDI zero em "taxa ainda não publicada"** (L4, ponto b): declarar no ATAM como limitação, ou ao menos preparar a explicação.
5. **Registrar a T-00 em `specs/tasks.md`** ou dizer, na rastreabilidade, que T-00 é o rótulo dos commits de infraestrutura sem tarefa.
6. **Preparar a apresentação (L6):** nova D, carteiras em caixa, conversão das coleções dos colegas pela PTAX desta coleção e rótulos do contrato ainda em hipótese.
7. **Antes da entrega:** conferir se surgiu nova lacuna depois de 30/11 e, se sim, declará-la no README com evidência.

## 5. Decisões da aluna sobre as ações (2026-12-01)

Relatório aprovado, inclusive a classificação do CDI zero (L4, ponto b) como regra declarada da spec, e não como dado inventado. As ações abaixo foram decididas nesta etapa e serão feitas em etapas próprias; nenhuma delas foi executada junto com este relatório.

| Ação | Decisão | Situação em 2026-12-01 |
|---|---|---|
| 1. Comentário do `coleta.yml` | Corrigir o comentário que cita a janela do RF-25 | **Feita.** O comentário do bloco `schedule` passou a citar a regra da data D (instante − 20 h, RF-05, T-28); crons e demais linhas sem mudança; `pytest tests/unidade/test_workflow.py -q`: 10 passed. A linha 1 do workflow ainda lista o RF-25 entre os requisitos do arquivo, sem citar a janela, e não foi alterada |
| 2. Commit `2f90b0d` (L5) | Declarar em `docs/03_rastreabilidade.md` que foi só correção de apresentação, sem mudança de regra nem de número; sem adendo na spec | **Feita.** Item novo na seção 4.6 de `docs/03_rastreabilidade.md` |
| 3. Rastreabilidade | Atualizar o cabeçalho de `docs/03_rastreabilidade.md` para 677 testes e a linha do RF-36 em `specs/tasks.md` com os três testes do adendo de 2026-12-01 | **Feita.** Cabeçalho com 677 testes; linha do RF-36 da tabela da v3 em `specs/tasks.md` com os três testes |
| 4. CDI zero antes da publicação da taxa | Declarar nas limitações do ATAM (`docs/02_atam.md`, seção 10) | **Feita.** Item novo na seção 10 de `docs/02_atam.md`, com a correção no reprocessamento seguinte (RF-04, RF-18, RF-33, RF-50) |
| 5. T-00 | Explicar em `docs/03_rastreabilidade.md` que T-00 é o rótulo dos commits de infraestrutura feitos antes da numeração das tarefas, como a troca do endpoint do lake | **Feita.** Item novo na seção 4.6 de `docs/03_rastreabilidade.md`, com os oito commits T-00: sete de 09/11 a 11/11, antes da numeração das tarefas, e a troca do endpoint (`f087cac`, 17/11), já depois da numeração, como mudança de infraestrutura fora de qualquer tarefa |
| 6. Preparação da apresentação | Sem ação | Sem ação |
| 7. Lacunas depois de 30/11 | Conferir na véspera da entrega | Pendente, na véspera da entrega |

Depois das ações 1 a 5, `pytest -q`: 677 passed.
