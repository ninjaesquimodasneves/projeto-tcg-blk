# 02 — Avaliação ATAM da arquitetura

- Data: 2026-12-01. Etapa final do SDD (`AGENTS.md`): persona → objetivos → spec → plano → tarefas → implementação → **validação ATAM**.
- Escopo avaliado: coleta (RF-01 a RF-12, RF-25 e RF-26), silver (RF-13 a RF-24), gold, carteira e dashboard (RF-27 a RF-50) e RNF-01 a RNF-07 de `specs/spec.md` v3, com a arquitetura de `specs/plan.md` e as ADRs 0001 a 0005.
- Fontes: só o repositório (`docs/00_persona.md`, `docs/01_objetivos_negocio.md`, `specs/spec.md`, `specs/plan.md`, `specs/tasks.md`, `docs/adr/`, `docs/evidencias/`, `README.md`, `docs/prompts.md`) e o `git log`. A estrutura segue o método ATAM da disciplina, com as seções definidas pela aluna nesta etapa.
- Convenção: número sem fonte citada é "hipótese, validação pendente". As prioridades da árvore de utilidade são avaliação desta etapa: A (alta), M (média) e B (baixa), em importância para o negócio e em dificuldade de atender.

## 1. Drivers de negócio

### 1.1 Personas (`docs/00_persona.md`)
| Persona | Decisão que toma | O que a arquitetura precisa garantir |
|---|---|---|
| P-01 Colecionador | Comprar, manter ou vender carta ou selado; deixar o dinheiro em cartas, dólar ou CDI | Preço em reais separando efeito da carta e do câmbio, imagem e link da carta, comparação com dólar e CDI |
| P-02 Operadora do pipeline (a aluna) | Rodar a coleta de novo, investigar a fonte ou declarar a lacuna | Saber por dia e por fonte o que foi gravado, o que já existia e o que falhou; nunca perder nem sobrescrever o raw |
| P-03 Colegas da turma | Concluir se a coleção deles rendeu mais ou menos que a BLK | Silver e carteira no contrato comum, com os mesmos campos, tipos, moeda e datas |

### 1.2 Objetivos (`docs/01_objetivos_negocio.md`)
OBJ-01 série diária contínua; OBJ-02 lacunas declaradas, nunca inventadas; OBJ-03 preço em reais com efeito da carta e do dólar; OBJ-04 selado contra avulso e imagem; OBJ-05 comparação com a turma; OBJ-06 dados legíveis pelos colegas; OBJ-07 carteira de R$ 1.000 contra dólar e CDI; OBJ-08 concentração por raridade; OBJ-09 retorno contra risco. As metas numéricas de OBJ-01 e OBJ-03 a OBJ-09 continuam "hipótese, validação pendente".

### 1.3 Drivers e restrições
- A fonte só devolve o preço do dia: dia não coletado não se recupera (enunciado).
- Patrimônio medido em reais, preços em dólar: câmbio e carta precisam ser separados.
- Lake compartilhado: dado fora do contrato prejudica os colegas; escrita só em prefixos com `group_id=24325`.
- Repositório público, sem segredos; agendamento no GitHub Actions; TCGCSV com User-Agent próprio, pausa ≥ 100 ms e ≤ 10.000 requisições por dia.
- Entrega em 12/12/2026.

## 2. Árvore de utilidade

| Atributo | Refinamento | Folha (cenário) | Importância | Dificuldade |
|---|---|---|---|---|
| Continuidade da série | Atraso do agendador | C1 — execução atrasada horas ainda grava a D correta | A | M |
| | Indisponibilidade do lake | C2 — lake fora do ar no prazo de D vira lacuna declarada | A | A |
| Correção do dado | Câmbio sem informação do futuro | C6 — preço em reais só com PTAX de D ou anterior; sem PTAX anterior fica nulo | A | M |
| | Regras literais da carteira | C8 — composição só com d0, unidades inteiras, sobra em caixa | M | M |
| Idempotência | Reexecução | C7 — qualquer etapa rodada de novo dá o mesmo resultado, sem sobrescrever o raw | A | M |
| Isolamento da coleção no lake compartilhado | Escrita restrita | C7 e C4 — nenhuma escrita fora de `group_id=24325`, leitura dos colegas só com list e get | A | B |
| Compatibilidade com a turma | Contrato comum | C4 — colega fora do contrato ou desatualizado sai com aviso, sem derrubar a gold nem o placar | A | A |
| | Tipos do contrato | C5 — group_id INTEGER do arquivo, nunca BIGINT do caminho | A | M |
| Segurança de segredos | Repositório público | C3 — cabeçalho sensível nos cassetes barrado por teste antes do commit | A | B |
| Rastreabilidade | Do dado à fonte | C2 e C7 — log por fonte e por tabela, metadados e sha256 no raw, chave_raw na silver | M | B |
| | Do requisito ao teste | Todos — RF → tarefa → teste em `specs/tasks.md`, prompts em `docs/prompts.md` | M | B |
| Testabilidade | Sem rede nem bucket real | Todos — unidade sem rede, contrato com VCR, integração com MinIO em Testcontainers | M | M |

Folhas com importância A e dificuldade A (C2 e C4) são as que mais pesam nos riscos da seção 6.

## 3. Cenários de qualidade

### C1 — Atraso de 5 a 8 h do agendador do GitHub Actions (17 e 18/11/2026)
| Campo | Conteúdo |
|---|---|
| Estímulo | Execuções agendadas começam horas depois do horário (`17 21 * * *` começou às 02:54 UTC de 18/11; em 18/11 as execuções rodaram de 02:33 a 09:29 UTC de 19/11) |
| Fonte | Agendador do GitHub Actions |
| Ambiente | Operação normal, coleta diária, primeiros dias da série |
| Artefato | Coletor (`src/coleta`), cálculo de D, workflow `coleta.yml` |
| Resposta | Na T-13, quatro horários na noite (21:17, 22:47, 00:17 e 01:47 UTC) e `head` antes do GET (RF-12, RF-26). Com a janela de 20:00 a 02:59 UTC (RF-25) ainda perdendo execuções, a T-28 trocou a regra: D = data UTC de (instante − 20 h), e a execução grava sob a D correta em qualquer horário até as 20h UTC do dia seguinte (RF-05) |
| Medida | Nenhum dia perdido por atraso: depois da T-28, a #9 (03:45 UTC de 20/11) e a #10 (07:18 UTC) calcularam D = 19/11 e registraram quatro ja_existia com `tentativas` 0, sem "fora da janela" |
| Requisitos | RF-05, RF-12, RF-25 (substituído), RF-26, RF-11, RNF-01 |
| Evidência | `docs/evidencias/T-10_workflow.md` (tabela das 24 execuções e seção 5); spec, "Fatos" de 17 e 18/11 |
| Commits | `49a4c3e` (T-13), `7d92b9d` e `f748112` (T-28) |

### C2 — Lake da turma fora do ar em 20 e 21/11/2026
| Campo | Conteúdo |
|---|---|
| Estímulo | O bucket fica inacessível (erro de SSL `TLSV1_ALERT_INTERNAL_ERROR` na #11) durante todo o prazo de D = 20/11 |
| Fonte | RustFS da turma (infraestrutura externa) |
| Ambiente | Operação normal; a fonte TCGCSV disponível |
| Artefato | Coletor, raw, e por consequência silver, gold, carteira e dashboard |
| Resposta | As execuções #11 a #15 terminam com falha e código diferente de zero, visíveis no Actions; nenhum dado é inventado; a lacuna é declarada no README; a gold não tem linha de preço em 20/11 (RF-34); o dashboard mostra o vazio sem interpolar (RF-38); a carteira usa o preço carregado com marca (RF-46) |
| Medida | 1 dia perdido (20/11) de 17/11 a 22/11; 0 dias preenchidos com dado inventado; 20/11 aparece como "None" nas tabelas e como lacuna nos gráficos; o losango marca 20/11 na carteira "propria" |
| Requisitos | RF-11, RF-19, RF-34, RF-38, RF-46, OBJ-02 |
| Evidência | `docs/evidencias/lacuna_2026-11-20.md`, `README.md` (Lacunas da série), `docs/evidencias/T-10_workflow.md`, `docs/evidencias/T-54_conferencia_dashboard.md` (prints 1.1/01, 1.1/02, 1.1/12, 1.2/01) |
| Commits | `3687602` e `5f03def` (README), `843c449` (T-52, marca do preço carregado), `30c34b0` (T-54) |
| Observação | Não há registro de quando o lake voltou (README). A arquitetura não tem como recuperar o dia: é o limite do driver "a fonte só devolve o preço do dia" |

### C3 — Set-Cookie do Banco Central nos cassetes (T-12)
| Campo | Conteúdo |
|---|---|
| Estímulo | Gravação dos cassetes VCR das fontes públicas |
| Fonte | Respostas do servidor do BCB (PTAX de dia útil e CDI) com cabeçalho `Set-Cookie` |
| Ambiente | Desenvolvimento, antes do commit, repositório público |
| Artefato | Cassetes em `tests/contrato/cassettes/` e configuração do VCR (`tests/contrato/conftest.py`) |
| Resposta | `test_cassetes_sem_authorization` falhou e mostrou que `filter_headers` do vcrpy só limpa a requisição; entrou `before_record_response` que remove `set-cookie` das respostas e o cabeçalho foi retirado dos dois cassetes, sem nova requisição |
| Medida | 0 cassetes com `authorization`, `cookie` ou `set-cookie` no commit; corpo, status e demais cabeçalhos iguais (conferência registrada) |
| Requisitos | RNF-03 |
| Evidência | `docs/prompts.md`, entrada de 2026-11-17 da T-12; `tests/contrato/test_fontes.py`; `tests/unidade/test_evidencias.py` para as evidências |
| Commit | `a286ae1` (T-12) |

### C4 — Silver de colega fora do contrato ou desatualizada
| Campo | Conteúdo |
|---|---|
| Estímulo | (a) arquivo de colega com coluna faltando, tipo errado, grão quebrado, group_id divergente ou ilegível; (b) carteira de colega parada em data antiga (DRI até 15/11/2026; MEG até 27/11/2026) |
| Fonte | Colegas da turma (P-03) |
| Ambiente | Geração diária da gold e abertura do dashboard |
| Artefato | Leitor da silver da turma (`src/gold/leitura.py`), placar (`src/painel`) |
| Resposta | (a) a coleção sai inteira da gold com "alerta: colecao fora do contrato" e código 0; se for a 24325, nada é publicado e o código é 1 (RF-28). (b) Na primeira conferência visual, o placar ficou vazio ("Placar sem dia em comum"); o quarto adendo de 2026-11-30 ao RF-49 passou a comparar no dia mais recente presente na 24325 e em pelo menos uma outra carteira, e as demais saem com aviso do último dia |
| Medida | (a) Testada com dados sintéticos (T-29, T-53); na gold real, nenhuma coleção ficou fora do contrato (T-44: 24269, 24325, 24380 e 24541 aprovadas). (b) Placar com tabela em 30/11/2026, DRI e MEG fora com aviso (print 1.2/04) |
| Requisitos | RF-27, RF-28, RF-49, RF-50, RNF-06 |
| Evidência | `docs/evidencias/T-30_raridades_e_turma.md`, `docs/evidencias/T-44_primeira_gold.md` (seção 4.1), `docs/evidencias/T-54_conferencia_dashboard.md` (prints 1.1/14 e 1.2/04) |
| Commits | `e72d901` e `5996902` (T-29), `42c359a` e `b2f0136` (T-53), `deb26f9` e `77c5269` (correção do placar) |

### C5 — group_id lido como BIGINT pelo particionamento hive
| Campo | Conteúdo |
|---|---|
| Estímulo | Leitura de Parquet num caminho com `group_id=<id>/` com a detecção de partição ligada |
| Fonte | Comportamento padrão do DuckDB |
| Ambiente | Desenvolvimento da silver (T-22); depois, leitura da silver de todas as coleções (T-29) |
| Artefato | Verificador do contrato (`src/silver/parquet.py`) e leitor da turma (`src/gold/leitura.py`) |
| Resposta | Achado na T-22: o DuckDB troca a coluna INTEGER do arquivo pela do caminho, como BIGINT. Toda leitura passa a usar `hive_partitioning = false`; na T-29, o group_id do arquivo precisa ser INTEGER e igual ao do caminho, senão o arquivo está fora do contrato |
| Medida | `test_group_id_integer_vindo_do_arquivo_com_hive_desligado` e `test_group_id_do_arquivo_diferente_do_caminho_fora_do_contrato` passam; o placar repete a regra (`test_group_id_do_arquivo_com_hive_desligado`, T-53) |
| Requisitos | RF-23, RF-27, RF-28, RF-49 |
| Evidência | Nota da T-22 em `specs/tasks.md`; spec, "Fatos (v3)"; ADR 0001 (Contexto) |
| Commits | `2f5f2ec` (T-22), `e72d901` e `5996902` (T-29) |

### C6 — Datas de colegas anteriores à primeira PTAX desta coleção
| Campo | Conteúdo |
|---|---|
| Estímulo | Coleções de colegas com preços antes de 17/11/2026, primeiro boletim da silver da 24325 |
| Fonte | Colegas que começaram a coletar antes (DRI desde 03/11; ASC em 14 e 15/11) |
| Ambiente | Geração da gold com a PTAX só desta coleção (suposição da spec v3) |
| Artefato | fato_cambio_diario e fato_preco_diario (ASOF JOIN com data_ptax ≤ data) |
| Resposta | Sem PTAX anterior, o preço em reais fica nulo, nunca com PTAX posterior (RF-33, RF-34, RF-35). O dashboard trata o nulo: P3 mostra a DRI como "fora do padrão: nenhum preço em reais"; P4 avisa "sem preço em reais no último dia"; P5 calcula na moeda escolhida e a DRI só entra em dólar (adendo de 2026-11-30 ao RF-43) |
| Medida | T-44: 5.785 linhas da 24269 (todas as datas, 03/11 a 15/11) e 1.316 da 24541 com preço em reais nulo; data_ptax de 20/11, 21/11 e 22/11 = 2026-11-19 (nunca posterior) |
| Requisitos | RF-33, RF-34, RF-35, RF-41, RF-42, RF-43 |
| Evidência | ADR 0001 (Riscos), `docs/evidencias/T-44_primeira_gold.md`, `docs/evidencias/T-54_conferencia_dashboard.md` (prints 1.1/05, 1.1/07, 1.2/06) |
| Commits | `be60cfb` (ADR 0001), `4b45679` (T-44), `d838195` e `4f48765` (T-51) |

### C7 — Reexecução de qualquer etapa
| Campo | Conteúdo |
|---|---|
| Estímulo | A mesma etapa roda duas ou mais vezes sobre os mesmos dados (quatro horários por noite, disparo manual, reprocessamento) |
| Fonte | Agendador ou operadora (P-02) |
| Ambiente | Operação normal |
| Artefato | Coletor, `python -m silver`, `python -m gold` |
| Resposta | Coleta: `head` antes do GET; chave existente vira ja_existia, sem GET nem put (RF-06, RF-26). Silver e gold: reconstrução completa na ordem gerar, verificar, publicar e só então apagar; linhas ordenadas pelas chaves (RF-24, RF-50). Guardas de chave recusam qualquer escrita fora de `group_id=24325` e qualquer escrita em `raw/` (RNF-04, RNF-05, RNF-07) |
| Medida | T-09: 2ª execução com 4 ja_existia e código 0. T-10: #9 e #10 com `tentativas` 0. T-26: duas silver reais com as mesmas contagens; raw com as mesmas 20 chaves e ETags. T-44: duas gold reais com o mesmo sha256 nas sete chaves publicadas; raw, silver, quarentena e as chaves dos outros group_id inalteradas |
| Requisitos | RF-06, RF-24, RF-26, RF-50, RNF-04, RNF-05, RNF-06, RNF-07 |
| Evidência | `docs/evidencias/T-09_primeira_execucao.md`, `docs/evidencias/T-10_workflow.md`, `docs/evidencias/T-26_primeira_silver.md`, `docs/evidencias/T-44_primeira_gold.md` |
| Commits | `0d4c53e` (T-11), `5551f05` (T-23), `c989ec1` (T-25), `badce3c` (T-38), `d7ce75f` (T-09), `ec6538b` (T-26), `4b45679` (T-44) |

### C8 — Carteiras "selado" e "cesta_raras" em caixa pela regra das unidades inteiras
| Campo | Conteúdo |
|---|---|
| Estímulo | Preços reais de d0 = 17/11/2026 acima do orçamento de cada compra |
| Fonte | Dados da fonte (TCGCSV) e regra literal do RF-44 |
| Ambiente | Primeiro cálculo da carteira |
| Artefato | Carteira (`src/gold/carteira.py`), ADRs 0002 e 0003 |
| Resposta | O selado escolhido (630687, R$ 1.503,95) e as 10 cartas da cesta (R$ 245,81 a R$ 3.477,66) custam mais que R$ 1.000 e R$ 100; as duas carteiras ficam 100% em caixa rendendo CDI e repetem a carteira "cdi". O dashboard mostra uma nota fixa explicando isso (RF-47) |
| Medida | Placar de 30/11/2026: selado, cesta_raras e cdi com 0,36% (print 1.2/04); composição em d0 conferida na T-44 |
| Requisitos | RF-44, RF-45, RF-47 |
| Evidência | ADR 0002, ADR 0003, `docs/evidencias/T-44_primeira_gold.md`, `docs/evidencias/T-54_conferencia_dashboard.md` (prints 1.1/14 e 1.2/04) |
| Commits | `0d47def` (ADRs 0002 a 0005), `1f2e3eb` (T-40), `843c449` (T-52) |
| Observação | Decisão da aluna em 2026-12-01: a regra literal fica mantida para a entrega, como limitação conhecida e justificada; é a regra do enunciado, e o resultado em caixa é consequência dos preços reais de 17/11 (ADRs 0002 e 0003) |

## 4. Abordagens arquiteturais e decisões ligadas aos cenários

| Decisão | Origem | Cenários |
|---|---|---|
| Raw imutável: bytes da resposta, `head` antes do GET e do put, metadados ASCII com sha256 | plan v1; RF-05 a RF-07, RF-26 | C1, C7 |
| D = data UTC de (instante − 20 h), sem parâmetro de data na CLI | plan v1 (substituiu a janela); T-28 | C1, C2 |
| Quatro crons espaçados e `concurrency` no workflow | plan v1; T-13 | C1, C7 |
| Camadas raw → silver → gold em comandos e jobs separados (`needs`; silver com `if: always()`; gold só com a silver em sucesso) | plan v2 e v3; T-27, T-45 | C2, C7 |
| Contrato num dicionário único e verificação por DESCRIBE antes de publicar | plan v2 e v3; RF-23, RF-27 | C4, C5 |
| `hive_partitioning = false` em toda leitura | plan v3; ADR 0001 | C5 |
| Coleção de colega fora do contrato sai inteira, com alerta e código 0 | plan v3; RF-28 | C4 |
| Reprocessamento completo na ordem gerar, verificar, publicar, apagar | plan v2 e v3; RF-24, RF-50 | C7 |
| Guardas `chave_permitida`, `chave_silver_permitida`, `chave_gold_permitida` dentro das únicas funções de put e delete | plan v1 a v3; RNF-04, RNF-05, RNF-07 | C7 |
| Esquema estrela, um Parquet por tabela, PTAX por ASOF JOIN só desta coleção | ADR 0001 | C6 |
| Nulo fica nulo; dia sem coleta não gera linha; preço carregado só em memória na carteira | RF-19, RF-34, RF-46; ADR 0001 | C2, C6 |
| Carteira em funções puras, composição só com d0 | plan v3; ADRs 0002, 0003, 0005 | C8 |
| Taxa de venda como parâmetro, resultados com 0% e 15% | ADR 0004 | C8 |
| Segredos só por ambiente; VCR com filtros; varredura das evidências | plan v1; RNF-03 | C3 |
| Testes sem rede: unidade com dependências falsas, contrato com VCR, integração com MinIO | plan v1 a v3 | Todos |
| Dashboard Streamlit só local, consultas puras em `src/painel/consultas.py`, leitura só com get | plan v3 | C2, C4, C6 |

## 5. Pontos de sensibilidade
- **Deslocamento de 20 h na definição de D.** O valor certo de D depende do horário real de atualização do TCGCSV (C1).
- **`hive_partitioning`.** Um único parâmetro decide se o group_id vem do arquivo ou do caminho; ligado, esconde um arquivo fora do contrato (C5).
- **PTAX só da 24325.** O preço em reais de todas as coleções depende do primeiro boletim desta coleção (C6).
- **d0 = menor data da fato_preco_diario da 24325.** A composição das cinco carteiras e o resultado da "propria" dependem de um único dia de preço (C8).
- **Orçamento por compra (R$ 1.000 e R$ 100) contra o preço dos produtos.** Decide se "selado" e "cesta_raras" têm alguma exposição (C8).
- **Regra do dia comparado do placar.** A regra de 2026-11-30 decide quais carteiras entram (C4).
- **Taxa de venda.** Muda o resultado só da "propria", a única com produto (ADR 0004).
- **Mínimo de 5 retornos diários na P5.** Decide quais coleções aparecem (MEW e PBL ficaram sem nenhuma carta; print 1.2/06).

## 6. Pontos de troca (trade-offs)
| Troca | Ganha | Perde | Cenários |
|---|---|---|---|
| Nova D com gravação em qualquer horário | Nenhum dia perdido por atraso do agendador | Se o TCGCSV atrasar a atualização, uma execução entre 20:00 UTC e o horário real grava o dado anterior sob a nova D, e o raw imutável não deixa corrigir | C1 |
| Reprocessamento completo da silver e da gold | Idempotência simples e testável | Custo cresce com dias e coleções; silver mista possível entre uma falha de put e a próxima execução (RF-24) | C7 |
| Colega fora do contrato sai inteiro | A gold e o placar nunca caem por erro de terceiro | P3, P4, P5 e o placar ficam com menos coleções | C4 |
| PTAX só desta coleção | Uma conversão única e comparável | Datas de colegas antes de 17/11 sem preço em reais | C6 |
| Regra literal do RF-44 | Reprodutível, sem informação do futuro | Duas carteiras sem exposição a produto | C8 |
| Gold só com a silver em sucesso | Gold nunca lê silver mista | Um dia de falha da silver deixa a gold do dia anterior | C7 |
| Dashboard só local | Segredos não vão para serviço externo | P-01 e P-03 não têm acesso sem a máquina da aluna | — |
| Integridade por teste, não por restrição do banco | Parquet legível por qualquer ferramenta | A integridade só é garantida enquanto os testes rodam | C7 |

## 7. Riscos
- **R1 — Atualização do TCGCSV fora das 20h UTC.** O horário é "por volta das 20h UTC" (enunciado); a spec registra a lacuna para este ATAM. Não há evidência de atraso da fonte nem medida no repositório. Relacionado a C1.
- **R2 — Lake da turma indisponível por mais de um dia.** Cada dia sem lake vira lacuna permanente; não há armazenamento local de contingência. Ocorreu em 20/11 (C2).
- **R3 — Atraso do agendador maior que o prazo de D.** A nova D cobre atrasos até as 20h UTC do dia seguinte; os atrasos registrados foram de 5 a 8 h (spec, "Fatos"). Atraso maior não foi observado (C1).
- **R4 — Contrato da turma ou dados dos colegas mudando perto da entrega.** Uma mudança tira a coleção inteira (C4).
- **R5 — Colegas parados.** DRI e MEG já ficaram fora do placar por falta de linha no dia comparado (C4).
- **R6 — Carteiras sem exposição.** "selado" e "cesta_raras" não medem produto algum; a regra literal fica mantida para a entrega por decisão da aluna em 2026-12-01, e a comparação de selado e cartas com dólar e CDI fica só com a carteira "propria" (C8).
- **R7 — Viés de retrospectiva da carteira "propria".** A ADR 0005 foi registrada em 25/11/2026 com os preços de 17/11 a 25/11 já visíveis.
- **R8 — Tempo do reprocessamento completo.** `timeout-minutes: 15` dos jobs silver e gold é hipótese, validação pendente; a geração real da silver levou cerca de 20 s (T-26, nota da T-27). O job gold no Actions levou de 29 s a 63 s nas execuções #41 a #55, contra o timeout de 15 minutos (`docs/evidencias/T-45_gold_workflow.md`).
- **R9 — Corrida entre `head` e `put`.** Mitigada pelo `concurrency` do workflow; uma execução local simultânea ao Actions não é protegida. Put condicional no RustFS é hipótese, validação pendente (plan v1).

## 8. Não-riscos
- **Sobrescrita do raw:** recusada por `head` e conferida no bucket real (T-09) e no MinIO (T-11); chaves e sha256 do raw iguais depois da silver e da gold (T-26, T-44).
- **Escrita em prefixo de colega:** guardas dentro das únicas funções de put e delete; chaves dos outros group_id inalteradas na T-44.
- **PTAX posterior ao preço:** ASOF JOIN com data_ptax ≤ data; 20/11 a 22/11 usam a PTAX de 19/11 na gold real (T-44).
- **Lacuna preenchida:** nulo continua nulo e o dia sem coleta não gera linha; 20/11 vazio na gold e no dashboard (T-54).
- **Segredos nas evidências e cassetes:** `test_evidencia_sem_segredos` e `test_cassetes_sem_authorization` estão na suíte de testes; os 20 prints da T-54 foram conferidos à mão.
- **Tipos do contrato da silver da turma:** DESCRIBE por arquivo e group_id INTEGER do arquivo (C5).

## 9. Temas de risco
- **T1 — Dependência de infraestrutura e horário externos (R1, R2, R3, R9).** A continuidade depende do lake da turma, do agendador do GitHub e do horário do TCGCSV, nenhum sob controle da aluna. A arquitetura não inventa dado, mas também não recupera um dia perdido.
- **T2 — Dependência dos colegas (R4, R5).** A comparação com a turma (P3 a P5 e o placar) depende de dados que a coleção não controla; a arquitetura protege a gold, mas a resposta fica parcial.
- **T3 — Hipóteses sem fonte que mudam resultados (R6, R7, taxa de venda, mínimo de 5 retornos).** As regras estão em ADR e na spec e são parâmetros, mas o resultado da carteira e da P5 depende delas.

## 10. Limitações conhecidas para a entrega
- Atualização do TCGCSV por volta das 20h UTC: horário aproximado, sem medida no projeto (spec, "Lacunas").
- Taxa de venda de 15%: hipótese, validação pendente (ADR 0004); o painel mostra também 0%.
- Mínimo de 5 retornos diários na P5: hipótese, validação pendente (RF-43).
- Dashboard só local (`PYTHONPATH=src streamlit run dashboard/app.py`), com as credenciais do ambiente (plan v3).
- Lacuna de 20/11/2026 permanente (README).
- CDI do dia zero antes da publicação da taxa: num dia útil cujo CDI o Banco Central ainda não publicou na hora da coleta, `cdi_taxa_dia` fica zero na `fato_cambio_diario` (RF-33), e a carteira "cdi" e a sobra em caixa das outras carteiras não rendem nesse dia. O valor é corrigido no reprocessamento seguinte: a próxima coleta traz a taxa na janela de 10 dias do CDI (RF-04), a silver usa a ocorrência do raw mais recente (RF-18), e a gold é reconstruída inteira (RF-50). Classificado como regra declarada da spec, e não como dado inventado, na autoauditoria (`docs/04_autoauditoria.md`, L4).
- Preço em reais nulo nas datas de colegas antes de 17/11/2026 (ADR 0001, T-44).
- "selado" e "cesta_raras" 100% em caixa, rendendo CDI: regra literal do enunciado mantida por decisão da aluna em 2026-12-01; o resultado é consequência dos preços reais de 17/11 (ADRs 0002 e 0003).
- Campo do filtro de preço mínimo com ponto decimal, carteiras e placar sempre em reais e imagens ausentes em algumas cartas na fonte (`docs/evidencias/T-54_conferencia_dashboard.md`).
- Outras hipóteses da spec sem validação: janela do CDI de 10 dias, 5 tentativas, timeouts de 10 s e 30 s, horários do cron, rótulo "tcgcsv", série pelo prefixo "SV"/"ME", rótulos das carteiras, ttl de 1 h do cache do dashboard, `timeout-minutes: 15`.
- Metas numéricas dos objetivos OBJ-01 e OBJ-03 a OBJ-09: não definidas (`docs/01_objetivos_negocio.md`).

## 11. Evidências não encontradas
- A estrutura segue o método ATAM da disciplina, com as seções definidas pela aluna nesta etapa.
- Medida do horário real de atualização do TCGCSV: não encontrada.
- Horário em que o lake voltou em 21 ou 22/11: não registrado (README).
- Tempo de execução do job gold no Actions: encontrado depois desta avaliação. Em 2026-12-01, `docs/evidencias/T-45_gold_workflow.md` registrou de 29 s a 63 s nas execuções #41 a #55, contra o timeout de 15 minutos.
- Silver de colega realmente fora do contrato no bucket: não ocorreu; a regra só foi exercitada com dados sintéticos.
