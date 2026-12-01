# projeto-tcg-blk

Projeto acadêmico de MBA. Ele acompanha, dia a dia, o preço das cartas e dos produtos selados da coleção Pokémon TCG **SV: Black Bolt** e responde, em reais, se esses itens valorizaram de verdade ou se foi só o dólar que subiu. Também compara o resultado com as coleções dos colegas da turma e com três alternativas simples: deixar o dinheiro em dólar, deixá-lo no CDI ou comprar selados ou cartas raras.

A fonte só publica o preço do dia. A série histórica existe porque o projeto grava todo dia a resposta original da fonte. Um dia não coletado não se recupera e fica declarado como lacuna, nunca preenchido.

## Perguntas que o projeto responde

| Pergunta | O que mostra | Requisito |
|---|---|---|
| P1 | Cartas que mais valorizaram e desvalorizaram em reais, separando o efeito da carta, o efeito do câmbio e o efeito cruzado | RF-37, RF-39 |
| P2 | Selados contra cartas de raridade "Double Rare em diante", em índice base 100 | RF-40 |
| P3 | Valor da coleção em base 100 contra as coleções da turma e contra a PTAX | RF-41 |
| P4 | Concentração do valor por raridade e quantas cartas somam 80% do valor | RF-42 |
| P5 | Retorno acumulado contra volatilidade das cartas da turma | RF-43 |
| Desafio da carteira | R$ 1.000 em 17/11/2026 em cinco carteiras ("selado", "cesta_raras", "propria", "dolar" e "cdi"), avaliadas todo dia pelo valor de venda, e o placar da turma | RF-44 a RF-49 |

Quem usa e por quê: `docs/00_persona.md` e `docs/01_objetivos_negocio.md`.

## Coleção

| Campo | Valor |
|---|---|
| Coleção | SV: Black Bolt |
| Sigla | BLK |
| groupId (TCGCSV) | 24325 |
| Lançamento | 18/07/2025 |
| Responsável | Gabriel_Cabral |
| Primeiro dia de coleta | 17/11/2026 |

Origem: enunciado do projeto; primeiro dia de coleta em `docs/evidencias/T-09_primeira_execucao.md`.

## Arquitetura

- **Fontes:** TCGCSV (produtos e preços da coleção 24325, em dólar), PTAX do dólar e CDI, ambos do Banco Central.
- **raw:** a resposta original de cada fonte, byte a byte, no lake da turma (RustFS compatível com S3, bucket `tcg`). É imutável: se a chave já existe, nada é gravado e o log registra `ja_existia`.
- **silver:** cinco tabelas em Parquet no contrato comum da turma (`colecao`, `produto`, `preco_diario`, `cambio_diario` e `cdi_diario`), validadas com Pydantic v2. Registros inválidos vão para a quarentena.
- **gold:** esquema estrela no DuckDB (`dim_colecao`, `dim_produto`, `dim_data`, `dim_acabamento`, `fato_cambio_diario` e `fato_preco_diario`, com preço em reais pela PTAX), lido da silver de todas as coleções da turma. Junto vem o `carteira.parquet` do desafio. Decisão em `docs/adr/0001-gold-modelagem-estrela.md`.
- **Dashboard:** Streamlit, só leitura da gold publicada.

```mermaid
flowchart LR
    TCGCSV[TCGCSV<br>produtos e preços] --> RAW
    PTAX[BCB PTAX] --> RAW
    CDI[BCB CDI] --> RAW
    RAW[raw/<br>resposta original, imutável] --> SILVER[silver/<br>contrato da turma, Parquet]
    SILVER --> Q[quarentena/<br>registros inválidos]
    SILVER --> GOLD[gold/<br>estrela no DuckDB]
    TURMA[silver dos colegas<br>só leitura] --> GOLD
    GOLD --> CART[gold_turma/carteira/]
    GOLD --> DASH[Dashboard Streamlit]
    CART --> DASH
    PLACAR[gold_turma/carteira dos colegas<br>só leitura] --> DASH
```

Chaves no lake (D = data da coleta, AAAA-MM-DD). Este projeto só escreve em chaves com `group_id=24325`; o resto do bucket é só leitura.

| Camada | Chave |
|---|---|
| raw | `raw/tcgplayer/group_id=24325/data=D/products.json` e `.../prices.json` |
| raw | `raw/bcb_ptax/group_id=24325/data=D/cotacao.json` |
| raw | `raw/bcb_cdi/group_id=24325/data=D/cdi.json` |
| silver | `silver/colecao/group_id=24325/colecao.parquet`, `silver/produto/group_id=24325/produto.parquet`, `silver/cambio_diario/group_id=24325/cambio.parquet`, `silver/cdi_diario/group_id=24325/cdi.parquet` |
| silver | `silver/preco_diario/group_id=24325/data=D/preco.parquet` |
| quarentena | `quarentena/<tabela>/group_id=24325/data=D/registros.jsonl` |
| gold | `gold/group_id=24325/<tabela>.parquet` (seis tabelas) |
| carteira | `gold_turma/carteira/group_id=24325/carteira.parquet` |

Diagramas C4 completos em `specs/plan.md`.

## Pré-requisitos

- Python 3.14 (o workflow usa `python-version: "3.14"`; o ambiente local foi conferido com 3.14.2).
- Docker, só para os testes de integração (Testcontainers com MinIO local).
- Acesso ao lake da turma (endpoint e credenciais fornecidos na disciplina), só para rodar as etapas reais e o dashboard. Os testes não usam o lake.

## Instalação

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

As versões estão fixadas em `requirements.txt`.

## Configuração

Copie o modelo e preencha as credenciais:

```bash
cp .env.example .env
```

| Variável | Conteúdo |
|---|---|
| `S3_ENDPOINT_URL` | Endpoint do lake da turma (o valor público já está no `.env.example`) |
| `S3_ACCESS_KEY` | Chave de acesso ao lake (preencher; nunca commitar) |
| `S3_SECRET_KEY` | Chave secreta do lake (preencher; nunca commitar) |
| `S3_REGION` | `us-east-1` |
| `BUCKET` | `tcg` |
| `GROUP_ID` | `24325` |
| `SIGLA` | `BLK` |
| `USER_AGENT` | `colecao-blk/1.0` (User-Agent próprio nas chamadas ao TCGCSV) |

O `.env` está no `.gitignore`. Os comandos carregam o `.env` só se ele existir e nunca sobrescrevem uma variável que já está no ambiente.

No GitHub Actions, as credenciais vêm de três secrets do repositório: `S3_ENDPOINT_URL`, `S3_ACCESS_KEY` e `S3_SECRET_KEY`. As demais variáveis estão escritas no próprio workflow, com os valores públicos do `.env.example`.

## Como rodar cada etapa à mão

As três etapas gravam no lake da turma. Rode da raiz do repositório, com o `.venv` ativo e o `.env` preenchido.

```bash
PYTHONPATH=src python -m coleta
PYTHONPATH=src python -m silver
PYTHONPATH=src python -m gold
```

Nenhum dos três aceita parâmetros; `--help` só mostra o uso e sai sem ler o `.env` nem acessar o lake.

| Comando | O que lê | O que grava |
|---|---|---|
| `python -m coleta` | TCGCSV, PTAX e CDI | As quatro chaves do raw de D. Antes de cada busca consulta a chave; se ela já existe, não busca nem grava e registra `ja_existia` (RF-06, RF-26) |
| `python -m silver` | Todo o raw da 24325 | Reconstrói as cinco tabelas da silver e a quarentena da 24325 |
| `python -m gold` | A silver de todas as coleções da turma (só leitura) | Reconstrói as seis tabelas da gold e o `carteira.parquet` |

**Data D:** D é a data UTC de (instante da coleta − 20 h). O TCGCSV atualiza por volta das 20h UTC (horário aproximado, sem medida no projeto). Assim, uma coleta entre 20:00 UTC do dia X e 19:59 UTC do dia X+1 grava sempre D = X, mesmo se atrasar. Rodar de novo no mesmo dia é permitido: a segunda execução encontra as chaves e registra `ja_existia`, sem sobrescrever nada.

Cada comando escreve o log em linhas JSON na saída padrão, sem cabeçalhos HTTP nem credenciais, e termina com código 0 em sucesso e diferente de zero em falha (RF-10, RF-11, RF-22, RF-50).

## Agendamento no GitHub Actions

O workflow `.github/workflows/coleta.yml` (nome `coleta`) roda quatro vezes por noite:

| cron (UTC) | Horário de São Paulo |
|---|---|
| `17 21 * * *` | 18h17 |
| `47 22 * * *` | 19h47 |
| `17 0 * * *` | 21h17 |
| `47 1 * * *` | 22h47 |

Os horários são hipótese, validação pendente (RF-12). A primeira execução da noite grava; as seguintes registram `ja_existia`.

Três jobs, cada um com `timeout-minutes: 15`:

1. **coleta:** `PYTHONPATH=src python -m coleta`.
2. **silver:** `PYTHONPATH=src python -m silver`, depois da coleta, mesmo se ela falhar.
3. **gold:** `PYTHONPATH=src python -m gold`, depois da silver, só se a silver terminar com sucesso.

Uma falha deixa vermelho só o job que falhou.

Disparo manual: aba **Actions** → workflow **coleta** → **Run workflow**. A opção `forcar_falha` esvazia a `SIGLA` para o coletor falhar na configuração, antes de qualquer chamada HTTP ou S3. Ela serve para conferir que a falha aparece em vermelho (RF-11; evidência em `docs/evidencias/T-10_workflow.md`).

## Dashboard

Só local, com as credenciais do ambiente; lê a gold publicada só com leitura:

```bash
PYTHONPATH=src streamlit run dashboard/app.py
```

| Seção | O que mostra |
|---|---|
| Topo | Título, data de lançamento e dias até o último dia coletado, e o aviso "Limites do dado" |
| Barra lateral | Chave reais/dólar (reais por padrão) e filtro de preço mínimo em US$ no primeiro dia |
| Série base | Preço médio diário dos pares da coleção, com dia sem preço como lacuna |
| P1 | Dois rankings de 10 cartas pela variação em reais, com imagem, link e os três efeitos (em dólar, sem a decomposição) |
| P2 | Selados contra cartas Double Rare em diante, em base 100 |
| P3 | Valor da coleção em base 100 por coleção da turma, com a PTAX |
| P4 | Participação de cada raridade no valor e cartas que somam 80% |
| P5 | Dispersão de retorno acumulado contra volatilidade das cartas da turma |
| Carteiras de R$ 1.000 | As cinco carteiras, sempre em reais, com taxa de venda de 0% ou 15% |
| Placar da turma | Carteiras dos colegas lidas de `gold_turma/carteira/` |

A conferência visual sobre a gold real está em `docs/evidencias/T-54_conferencia_dashboard.md`, com os prints em `docs/evidencias/T-54_dashboard/`.

## Testes

Nenhum teste acessa o bucket real da turma. Os 677 testes ficam em três camadas, separadas por marcador do `pytest.ini`:

| Camada | Comando | Testes | O que usa |
|---|---|---|---|
| Unidade | `pytest -m "not integracao and not vcr" -q` | 650 | Sem rede e sem Docker |
| Contrato | `pytest -m vcr -q` | 7 | Cassetes VCR gravados, sem segredos |
| Integração | `pytest -m integracao -q` | 20 | MinIO local em Testcontainers (exige Docker) |

Rode com o `.venv` ativo, da raiz do repositório. `pytest -q` roda tudo.

## Reprocessamento

A silver e a gold são reconstruídas inteiras a cada execução, sempre a partir da camada anterior: a silver só do raw, a gold só da silver. As duas seguem a mesma ordem: gerar tudo, verificar o contrato, publicar as chaves novas e só então apagar as chaves antigas que não foram regravadas. Rodar duas vezes seguidas sobre os mesmos dados produz as mesmas linhas (RF-24, RF-50). Nenhuma delas escreve ou apaga nada em `raw/`, e a gold também não toca em `silver/` nem em `quarentena/`. Para reprocessar, basta rodar `python -m silver` e depois `python -m gold`.

## Lacunas da série

Dias sem coleta não são preenchidos com nenhum dado (nem interpolação, nem cópia do dia anterior, nem valor estimado). Conforme o enunciado, a lacuna é declarada, nunca inventada.

| Data (D) | Motivo | Evidência |
|---|---|---|
| 2026-11-20 | Todas as execuções que rodaram dentro do prazo de coleta do dia 20 (de 20/11 20:00 UTC a 21/11 19:59 UTC) falharam com o lake da turma inacessível; a última foi a #15, às 08:45 UTC de 21/11. A execução seguinte, a #16, rodou às 01:17 UTC de 22/11, já depois do prazo, e gravou o dia 21. Não há registro de quando o lake voltou. | Execução #11 do workflow `coleta` (20/11, 09:11 UTC) terminou com erro de SSL `TLSV1_ALERT_INTERNAL_ERROR`, conferido no log; a #15 (21/11, 08:45 UTC) também terminou com falha; nenhuma execução gravou a partição `data=2026-11-20`, ausente na listagem do raw em 23/11 ([`docs/evidencias/lacuna_2026-11-20.md`](docs/evidencias/lacuna_2026-11-20.md)). |

Até D = 2026-11-30, a silver real tem 13 partições de preço, de 17/11 a 30/11/2026, e a única ausente é a de 20/11 (`docs/evidencias/RF-19_precos_nulos.md`). Nenhuma outra lacuna está registrada.

## Limitações conhecidas

Da seção 10 de `docs/02_atam.md`:

- O horário de atualização do TCGCSV (por volta das 20h UTC) é aproximado e não foi medido no projeto.
- A taxa de venda de 15% é hipótese, validação pendente (ADR 0004); o painel mostra também 0%.
- O mínimo de 5 retornos diários na P5 é hipótese, validação pendente (RF-43).
- O dashboard roda só localmente, com as credenciais do ambiente.
- A lacuna de 20/11/2026 é permanente.
- Nas datas de colegas anteriores a 17/11/2026, o preço em reais fica nulo, porque não há PTAX desta coleção antes disso (ADR 0001).
- As carteiras "selado" e "cesta_raras" ficaram 100% em caixa, rendendo CDI. Pela regra literal das unidades inteiras, os itens escolhidos custavam mais que o orçamento nos preços reais de 17/11 (ADRs 0002 e 0003).
- O filtro de preço mínimo usa ponto decimal; as carteiras e o placar ficam sempre em reais; algumas cartas não têm imagem na fonte.
- Outras hipóteses sem validação: janela do CDI de 10 dias, 5 tentativas, timeouts de 10 s e 30 s, horários do cron, rótulo "tcgcsv", série pelo prefixo "SV"/"ME", rótulos das carteiras, cache de 1 h do dashboard e `timeout-minutes: 15`.
- Os objetivos OBJ-01 e OBJ-03 a OBJ-09 não têm meta numérica.

## Mapa da documentação

| Etapa do SDD | Arquivo |
|---|---|
| Persona | [`docs/00_persona.md`](docs/00_persona.md) |
| Objetivos de negócio | [`docs/01_objetivos_negocio.md`](docs/01_objetivos_negocio.md) |
| Spec (requisitos RF e RNF) | [`specs/spec.md`](specs/spec.md) |
| Plano (C4 e escolhas técnicas) | [`specs/plan.md`](specs/plan.md) |
| Tarefas (T-01 a T-54) | [`specs/tasks.md`](specs/tasks.md) |
| Decisões de arquitetura | [`docs/adr/`](docs/adr/) |
| Avaliação ATAM | [`docs/02_atam.md`](docs/02_atam.md) |
| Rastreabilidade | [`docs/03_rastreabilidade.md`](docs/03_rastreabilidade.md) |
| Evidências de execuções reais | [`docs/evidencias/`](docs/evidencias/) |
| Registro de prompts | [`docs/prompts.md`](docs/prompts.md) |
| Regras do agente | [`AGENTS.md`](AGENTS.md) |

## Uso de IA

O projeto foi feito pelo método Spec-Driven Development (persona → objetivos → spec → plano → tarefas → implementação → validação ATAM), com o Claude Code como agente de código. As regras do agente estão em `AGENTS.md`: nenhum código sem requisito e tarefa commitados, uma tarefa por vez, plano aprovado antes de editar e parada ao fim de cada etapa. Cada prompt, a observação do agente, a saída dos testes e a decisão humana de cada etapa estão em `docs/prompts.md`. As decisões são da aluna; o agente não preenche o campo de decisão.
