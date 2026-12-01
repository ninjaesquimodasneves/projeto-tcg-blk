# Evidência T-45 — Job gold no GitHub Actions

- Tarefa: T-45 (`specs/tasks.md`). Requisitos: RF-50, RNF-07.
- Fonte: logs reais do GitHub Actions, lidos em 2026-12-01 só com comandos de leitura do `gh`: `gh run list --workflow coleta.yml`, `gh run view <id> --json number,event,createdAt,jobs` e `gh run view <id> --log`. Nenhum workflow foi disparado nesta etapa.
- Segredos: o GitHub mascara os valores dos secrets com `***` e os trechos abaixo mantêm assim. `S3_REGION`, `BUCKET`, `GROUP_ID`, `SIGLA` e `USER_AGENT` são os valores públicos escritos no próprio `.github/workflows/coleta.yml`, como em `docs/evidencias/T-10_workflow.md`.
- Edição: os trechos são cópia literal do passo 5 do job gold, "Gerar a gold e a carteira" (nome lido em `gh run view <id> --json jobs`). Como na T-10, o `gh` mostra "UNKNOWN STEP" no lugar do nome do passo; foram removidos os dois primeiros campos de cada linha (job e passo) e os códigos de cor ANSI.

## 1. Execuções com o job gold

O job gold entrou no workflow com o commit `8a2b74c` (T-45). A execução #40 (commit `4b45679`) ainda tinha só os jobs coleta e silver. Todas as execuções da #41 à #55 têm os três jobs. Duração de cada job = `completedAt − startedAt` de `gh run view <id> --json jobs`.

| # | Evento | Criada em (UTC) | coleta | silver | gold |
|---|---|---|---|---|---|
| 41 | manual (workflow_dispatch) | 2026-11-27 14:04:54 | sucesso (22 s) | sucesso (36 s) | sucesso (29 s) |
| 42 | agendado (schedule) | 2026-11-28 03:18:55 | sucesso (49 s) | sucesso (50 s) | sucesso (42 s) |
| 43 | agendado (schedule) | 2026-11-28 04:17:15 | sucesso (35 s) | sucesso (56 s) | sucesso (45 s) |
| 44 | agendado (schedule) | 2026-11-28 07:50:53 | sucesso (30 s) | sucesso (55 s) | sucesso (47 s) |
| 45 | agendado (schedule) | 2026-11-28 09:26:52 | sucesso (33 s) | sucesso (38 s) | sucesso (43 s) |
| 46 | agendado (schedule) | 2026-11-29 02:03:48 | sucesso (34 s) | sucesso (43 s) | sucesso (48 s) |
| 47 | agendado (schedule) | 2026-11-29 03:18:45 | sucesso (27 s) | sucesso (48 s) | sucesso (51 s) |
| 48 | agendado (schedule) | 2026-11-29 07:29:12 | sucesso (31 s) | sucesso (53 s) | sucesso (42 s) |
| 49 | agendado (schedule) | 2026-11-29 09:26:34 | sucesso (31 s) | sucesso (42 s) | sucesso (46 s) |
| 50 | agendado (schedule) | 2026-11-30 02:43:05 | sucesso (39 s) | sucesso (42 s) | sucesso (47 s) |
| 51 | agendado (schedule) | 2026-11-30 03:43:43 | sucesso (37 s) | sucesso (44 s) | sucesso (43 s) |
| 52 | agendado (schedule) | 2026-11-30 08:25:34 | sucesso (33 s) | sucesso (51 s) | sucesso (45 s) |
| 53 | agendado (schedule) | 2026-11-30 10:35:35 | sucesso (41 s) | sucesso (47 s) | sucesso (46 s) |
| 54 | agendado (schedule) | 2026-12-01 09:56:06 | sucesso (42 s) | sucesso (59 s) | sucesso (54 s) |
| 55 | agendado (schedule) | 2026-12-01 11:14:00 | sucesso (27 s) | sucesso (43 s) | sucesso (63 s) |

- Primeira execução com os três jobs: **#41** (manual, 27/11/2026 14:04:54 UTC, commit `8a2b74c`).
- Execução agendada mais recente que gravou um dia novo: **#54** (01/12/2026 09:56:06 UTC, commit `98dfb9a`). O resumo do coletor dela registra D = 2026-11-30 com 4 gravado; a #55, seguinte, registrou 4 ja_existia para a mesma D.

Resumo do coletor (job coleta) das duas execuções, literal:

```text
#41 2026-11-27T14:05:15.9544614Z {"tipo": "resumo", "data": "2026-11-26", "coletado_em": "2026-11-27T14:05:14+00:00", "gravado": 0, "ja_existia": 4, "erro": 0, "fontes_com_erro": [], "codigo_saida": 0}
#54 2026-12-01T09:56:49.8081766Z {"tipo": "resumo", "data": "2026-11-30", "coletado_em": "2026-12-01T09:56:43+00:00", "gravado": 4, "ja_existia": 0, "erro": 0, "fontes_com_erro": [], "codigo_saida": 0}
```

## 2. Passo "Gerar a gold e a carteira" da #41 (run id 46012670044)

```text
2026-11-27T14:06:12.8017483Z ##[group]Run PYTHONPATH=src python -m gold
2026-11-27T14:06:12.8017802Z PYTHONPATH=src python -m gold
2026-11-27T14:06:12.8050819Z shell: /usr/bin/bash --noprofile --norc -e -o pipefail {0}
2026-11-27T14:06:12.8051129Z env:
2026-11-27T14:06:12.8051372Z   pythonLocation: /opt/hostedtoolcache/Python/3.14.10/x64
2026-11-27T14:06:12.8051746Z   PKG_CONFIG_PATH: /opt/hostedtoolcache/Python/3.14.10/x64/lib/pkgconfig
2026-11-27T14:06:12.8052272Z   Python_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-11-27T14:06:12.8052599Z   Python2_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-11-27T14:06:12.8052913Z   Python3_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-11-27T14:06:12.8053232Z   LD_LIBRARY_PATH: /opt/hostedtoolcache/Python/3.14.10/x64/lib
2026-11-27T14:06:12.8053771Z   S3_ENDPOINT_URL: ***
2026-11-27T14:06:12.8054008Z   S3_ACCESS_KEY: ***
2026-11-27T14:06:12.8054217Z   S3_SECRET_KEY: ***
2026-11-27T14:06:12.8054398Z   S3_REGION: us-east-1
2026-11-27T14:06:12.8054615Z   BUCKET: tcg
2026-11-27T14:06:12.8054794Z   GROUP_ID: 24325
2026-11-27T14:06:12.8054977Z   SIGLA: BLK
2026-11-27T14:06:12.8055158Z   USER_AGENT: colecao-blk/1.0
2026-11-27T14:06:12.8055366Z ##[endgroup]
2026-11-27T14:06:25.0799398Z {"tipo": "colecao", "group_id": 24269, "situacao": "aprovada", "motivos": []}
2026-11-27T14:06:25.0800016Z {"tipo": "colecao", "group_id": 24325, "situacao": "aprovada", "motivos": []}
2026-11-27T14:06:25.0800611Z {"tipo": "colecao", "group_id": 24380, "situacao": "aprovada", "motivos": []}
2026-11-27T14:06:25.0801103Z {"tipo": "colecao", "group_id": 24541, "situacao": "aprovada", "motivos": []}
2026-11-27T14:06:25.0801635Z {"tipo": "colecao", "group_id": 24688, "situacao": "aprovada", "motivos": []}
2026-11-27T14:06:25.0802190Z {"tipo": "tabela", "tabela": "dim_colecao", "linhas": 5, "linhas_publicadas": 5}
2026-11-27T14:06:25.0802794Z {"tipo": "tabela", "tabela": "dim_produto", "linhas": 1635, "linhas_publicadas": 1635}
2026-11-27T14:06:25.0803414Z {"tipo": "tabela", "tabela": "dim_data", "linhas": 24, "linhas_publicadas": 24}
2026-11-27T14:06:25.0804018Z {"tipo": "tabela", "tabela": "dim_acabamento", "linhas": 3, "linhas_publicadas": 3}
2026-11-27T14:06:25.0804654Z {"tipo": "tabela", "tabela": "fato_cambio_diario", "linhas": 24, "linhas_publicadas": 24}
2026-11-27T14:06:25.0805334Z {"tipo": "tabela", "tabela": "fato_preco_diario", "linhas": 16919, "linhas_publicadas": 16919}
2026-11-27T14:06:25.0805998Z {"tipo": "tabela", "tabela": "carteira", "linhas": 100, "linhas_publicadas": 100}
2026-11-27T14:06:25.0806569Z {"tipo": "verificacao", "aprovado": true, "divergencias": []}
2026-11-27T14:06:25.0807618Z {"tipo": "resumo", "gerado_em": "2026-11-27T14:06:13+00:00", "publicado": true, "objetos_publicados": 7, "objetos_apagados": 0, "erro": null, "codigo_saida": 0}
```

- Coleções aprovadas: 24269, 24325, 24380, 24541 e 24688; nenhuma fora do contrato.
- Linhas por tabela: dim_colecao 5, dim_produto 1.635, dim_data 24, dim_acabamento 3, fato_cambio_diario 24, fato_preco_diario 16.919, carteira 100; linhas publicadas iguais às geradas.
- Verificação aprovada, sem divergências; 7 objetos publicados, 0 apagados, código de saída 0.

## 3. Passo "Gerar a gold e a carteira" da #54 (run id 46621494723)

```text
2026-12-01T09:58:23.8491872Z ##[group]Run PYTHONPATH=src python -m gold
2026-12-01T09:58:23.8492118Z PYTHONPATH=src python -m gold
2026-12-01T09:58:23.8524937Z shell: /usr/bin/bash --noprofile --norc -e -o pipefail {0}
2026-12-01T09:58:23.8525156Z env:
2026-12-01T09:58:23.8525339Z   pythonLocation: /opt/hostedtoolcache/Python/3.14.10/x64
2026-12-01T09:58:23.8525608Z   PKG_CONFIG_PATH: /opt/hostedtoolcache/Python/3.14.10/x64/lib/pkgconfig
2026-12-01T09:58:23.8526006Z   Python_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-12-01T09:58:23.8526244Z   Python2_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-12-01T09:58:23.8526485Z   Python3_ROOT_DIR: /opt/hostedtoolcache/Python/3.14.10/x64
2026-12-01T09:58:23.8526747Z   LD_LIBRARY_PATH: /opt/hostedtoolcache/Python/3.14.10/x64/lib
2026-12-01T09:58:23.8527268Z   S3_ENDPOINT_URL: ***
2026-12-01T09:58:23.8527455Z   S3_ACCESS_KEY: ***
2026-12-01T09:58:23.8527609Z   S3_SECRET_KEY: ***
2026-12-01T09:58:23.8527745Z   S3_REGION: us-east-1
2026-12-01T09:58:23.8527919Z   BUCKET: tcg
2026-12-01T09:58:23.8528048Z   GROUP_ID: 24325
2026-12-01T09:58:23.8528181Z   SIGLA: BLK
2026-12-01T09:58:23.8528316Z   USER_AGENT: colecao-blk/1.0
2026-12-01T09:58:23.8528473Z ##[endgroup]
2026-12-01T09:58:48.0036328Z {"tipo": "colecao", "group_id": 23237, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0036882Z {"tipo": "colecao", "group_id": 23821, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0037280Z {"tipo": "colecao", "group_id": 24269, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0037680Z {"tipo": "colecao", "group_id": 24325, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0038009Z {"tipo": "colecao", "group_id": 24380, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0038338Z {"tipo": "colecao", "group_id": 24541, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0038762Z {"tipo": "colecao", "group_id": 24688, "situacao": "aprovada", "motivos": []}
2026-12-01T09:58:48.0039179Z {"tipo": "tabela", "tabela": "dim_colecao", "linhas": 7, "linhas_publicadas": 7}
2026-12-01T09:58:48.0039591Z {"tipo": "tabela", "tabela": "dim_produto", "linhas": 2263, "linhas_publicadas": 2263}
2026-12-01T09:58:48.0040023Z {"tipo": "tabela", "tabela": "dim_data", "linhas": 29, "linhas_publicadas": 29}
2026-12-01T09:58:48.0040442Z {"tipo": "tabela", "tabela": "dim_acabamento", "linhas": 3, "linhas_publicadas": 3}
2026-12-01T09:58:48.0040867Z {"tipo": "tabela", "tabela": "fato_cambio_diario", "linhas": 29, "linhas_publicadas": 29}
2026-12-01T09:58:48.0041336Z {"tipo": "tabela", "tabela": "fato_preco_diario", "linhas": 38815, "linhas_publicadas": 38815}
2026-12-01T09:58:48.0041776Z {"tipo": "tabela", "tabela": "carteira", "linhas": 140, "linhas_publicadas": 140}
2026-12-01T09:58:48.0042168Z {"tipo": "verificacao", "aprovado": true, "divergencias": []}
2026-12-01T09:58:48.0042742Z {"tipo": "resumo", "gerado_em": "2026-12-01T09:58:24+00:00", "publicado": true, "objetos_publicados": 7, "objetos_apagados": 0, "erro": null, "codigo_saida": 0}
```

- Coleções aprovadas: 23237, 23821, 24269, 24325, 24380, 24541 e 24688; nenhuma fora do contrato.
- Linhas por tabela: dim_colecao 7, dim_produto 2.263, dim_data 29, dim_acabamento 3, fato_cambio_diario 29, fato_preco_diario 38.815, carteira 140; linhas publicadas iguais às geradas.
- Verificação aprovada, sem divergências; 7 objetos publicados, 0 apagados, código de saída 0.

## 4. Tempo do job gold contra `timeout-minutes: 15`

- Passo "Gerar a gold e a carteira": 13 s na #41 (14:06:12 a 14:06:25 UTC) e 25 s na #54 (09:58:23 a 09:58:48 UTC), pelos tempos do passo em `gh run view <id> --json jobs`.
- Job gold inteiro, nas 15 execuções da #41 à #55: de 29 s (#41) a 63 s (#55).
- O maior tempo observado (63 s) é cerca de 7% dos 15 minutos do `timeout-minutes` do job gold. O valor de 15 minutos continua "hipótese, validação pendente" no workflow; estas medidas são as primeiras do job no Actions.

## 5. Conferência de segredos

Este arquivo não contém valores de `S3_ENDPOINT_URL`, `S3_ACCESS_KEY` nem `S3_SECRET_KEY` (mascarados pelo GitHub com `***`), nem cabeçalhos HTTP ou assinaturas.
