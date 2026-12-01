# Registro de prompts

## 2026-11-09 — Etapa: regras do agente (AGENTS.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que prepara as regras de trabalho de um agente de código para um projeto acadêmico de MBA. Nesta etapa você só escreve regras; não escreve código nem executa comandos que alterem o bucket.

[R] Pedido
Crie o arquivo AGENTS.md na raiz deste repositório. O projeto coleta diariamente produtos e preços da coleção Pokémon TCG "SV: Black Bolt" (sigla BLK, groupId 24325) pelo TCGCSV, a PTAX do dólar e o CDI do Banco Central, grava a resposta original no RustFS da turma (compatível com S3, bucket tcg), monta silver em Parquet validada com Pydantic, gold em esquema estrela no DuckDB e um dashboard em Streamlit. O método é Spec-Driven Development: persona, objetivos, spec, plano, tarefas, implementação e validação ATAM.

[E] Exemplos
Seções esperadas: Escopo; Fontes de verdade; Comandos permitidos; Segredos; Lake da turma; Gates por etapa; Convenção de commits; Registro de prompts.
Exemplo de regra: "Nunca leia, imprima ou copie o conteúdo do arquivo .env; use apenas os nomes das variáveis listados em .env.example."

[A] Ajustes
- Segredos: proibido ler ou imprimir .env; credenciais só por variável de ambiente; nenhuma chave em código, teste, log, cassete ou commit; o repositório é público.
- Lake: só escrever em prefixos com group_id=24325; outros prefixos são somente leitura; nenhum objeto em raw/ pode ser sobrescrito ou apagado.
- Coleta: User-Agent próprio, pausa mínima de 100 ms entre chamadas ao TCGCSV, no máximo uma coleta por dia.
- Método: nenhum código sem requisito em specs/spec.md e tarefa em specs/tasks.md com commit anterior; uma tarefa por vez; mostrar o plano e esperar confirmação antes de editar; parar ao fim de cada etapa.
- Números sem fonte são marcados "hipótese, validação pendente".
- Commits no formato tipo(T-xx): descrição [RF-yy].
- Pydantic somente na API v2.
- Não crie nem altere nenhum outro arquivo.

[T] Tipo de saída
Somente o arquivo AGENTS.md, em Markdown, com no máximo 80 linhas. Mostre o conteúdo antes de gravar.

[E] Extras
Leia .env.example (só os nomes das variáveis) e .gitignore. Se faltar informação, pergunte. Pare ao final.
```

### Prompt 2 (literal)

```text
Mantenha o rascunho com estes ajustes e depois grave só o AGENTS.md:

Ajustes:
A. Em "Lake da turma", troque "falhe se já existir" por: "se a chave já existir, não grave e registre ja_existia no log, sem erro". Rodar a coleta de novo no mesmo dia é permitido e esperado; o que não pode é sobrescrever. Remova o trecho "se já houver raw do dia, não coletar de novo".
B. Troque "Testes não acessam o bucket real nem a rede: use cassetes sem segredos ou mocks" por: "Testes de unidade não acessam rede nem Docker; testes de contrato usam cassetes VCR sem segredos; testes de integração usam Testcontainers (MinIO local); nenhum teste acessa o bucket real da turma."
C. Acrescente em "Lake da turma": "Coleta do TCGCSV depois das 20h UTC, quando a fonte atualiza."

Respostas:
1. Tarefas de método ou infraestrutura (T-00) podem omitir o [RF-yy]; tarefas de implementação sempre citam o RF.
2. pip com requirements.txt e ambiente .venv. Sem linter por enquanto.
3. Layout exato das chaves no bucket tcg (D = data da coleta, AAAA-MM-DD):
   raw/tcgplayer/group_id=24325/data=D/products.json
   raw/tcgplayer/group_id=24325/data=D/prices.json
   raw/bcb_ptax/group_id=24325/data=D/cotacao.json
   raw/bcb_cdi/group_id=24325/data=D/cdi.json
   silver/<tabela>/group_id=24325/... (contrato comum da turma, definido na spec)
   gold/group_id=24325/
   gold_turma/carteira/group_id=24325/carteira.parquet
   quarentena/ para registros inválidos
4. O agente acrescenta em docs/prompts.md, ao fim de cada etapa, o prompt recebido (literal), a data e os arquivos gerados; eu completo com a minha decisão. Nesta etapa, pode registrar este prompt e o anterior.
```

### Arquivos gerados
- `AGENTS.md`
- `docs/prompts.md` (esta entrada)

### Decisão humana
Rascunho revisado; pedi ajustes A (não falhar se a chave existir), B (regra de testes com VCR e Testcontainers) e C (coleta após 20h UTC) e respondi às 4 perguntas.
Aprovado. Mantida a quarentena com group_id=24325.
## 2026-11-09 — Etapa: persona (docs/00_persona.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um analista de requisitos de dados. Nesta etapa você só descreve pessoas e problemas. Não propõe tecnologia, não escreve código e não executa comandos.

[R] Pedido
Crie docs/00_persona.md com as personas do projeto. Contexto (origem: enunciado do projeto da disciplina): um colecionador que mora no Brasil compra cartas avulsas e produtos selados (booster box, elite trainer box, booster bundle, blisters) do Pokémon TCG para guardar como ativo e quer saber onde o dinheiro dele rende mais. Os preços estão em dólar no TCGplayer; ele mede o patrimônio em reais. Ele quer ver o preço ao longo do tempo, reconhecer a carta pela imagem, comparar selado com avulso, comparar a coleção dele (SV: Black Bolt) com as dos colegas da turma e saber se uma carteira de cartas teria ganhado de deixar o dinheiro em dólar ou no CDI.
Crie no máximo três personas:
P-01 o colecionador (usuário do dado);
P-02 quem opera o pipeline e responde quando a coleta falha;
P-03 os colegas da turma, que leem a silver desta coleção para as perguntas comparativas.
Para cada uma: quem é, decisão que toma, pergunta típica, frequência de uso, o que precisa do dado, dor atual, consequência de dado errado ou ausente.

[E] Exemplos
Linha bem escrita:
| Dor atual | Não sabe se a carta que subiu 3% em reais subiu de verdade ou se foi só o dólar que subiu. |
Linha mal escrita (não faça assim):
| Dor atual | Precisa de uma solução de dados escalável. |

[A] Ajustes
- Use só as informações deste prompt e do AGENTS.md.
- Não invente números (frequência, valores, prazos). Onde faltar, escreva "hipótese, validação pendente".
- Não cite ferramentas (RustFS, DuckDB, Streamlit) nas linhas de dor e de necessidade; a persona fala do problema dela.
- Termine com uma seção "Fatos, lacunas e suposições" (cada fato com a origem) e uma seção "Perguntas abertas".
- Não crie nem altere outros arquivos, exceto acrescentar este prompt ao docs/prompts.md conforme o AGENTS.md.

[T] Tipo de saída
Somente docs/00_persona.md, em Markdown, até uma página. Mostre o conteúdo antes de gravar e espere minha confirmação.

[E] Extras
Se faltar informação para alguma linha, pergunte antes de supor. Pare ao final.
```

### Prompt 2 (literal)

```text
Ajustes antes de gravar:

1. O projeto é individual, não em grupo (origem: enunciado). Corrija:
   - P-02 "Quem é": "A própria aluna, responsável individual pelo projeto, que roda a coleta diária e responde quando ela falha."
   - P-03 "Quem é": "Colegas da turma, cada um responsável por outra coleção, que leem a silver desta coleção e o resultado da carteira para as perguntas comparativas."
   - Remova a suposição "P-02 é alguém do próprio grupo".

2. Respostas às perguntas abertas (todas com origem: enunciado do projeto):
   - Pergunta 1: continua lacuna, mantenha como hipótese.
   - Pergunta 2: P-02 é a própria aluna (projeto individual). Vira fato.
   - Pergunta 3: a fonte devolve só o preço do dia; a série histórica é formada pela gravação diária, e um dia não coletado não se recupera. Dia sem coleta fica como lacuna declarada, nunca preenchido com dado inventado. Vira fato, e tire o "(hipótese, validação pendente)" da consequência da P-02.
   - Pergunta 4: sim, os colegas também leem gold_turma/carteira, que alimenta o placar da turma. Vira fato e entra em "O que precisa do dado" da P-03.
   - Pergunta 5: a carteira é definida pelo enunciado: R$ 1.000 no primeiro dia de coleta, comparando cinco carteiras (selado, cesta de raras, uma regra própria, dólar parado e CDI), avaliadas todo dia pelo que o colecionador receberia vendendo tudo. Troque a suposição sobre a carteira por esse fato, sem entrar em detalhes de cálculo (isso vai para a spec).

3. Na P-02, "O que precisa do dado": acrescente "saber quais dias ficaram sem coleta, para declará-los no README".

Mantenha só a pergunta 1 em "Perguntas abertas". Depois grave docs/00_persona.md, acrescente o prompt em docs/prompts.md e pare.
```

### Arquivos gerados
- `docs/00_persona.md`
- `docs/prompts.md` (esta entrada)

### Decisão humana
Corrigido para projeto individual; respondidas as perguntas 2 a 5 com base no enunciado; frequência da P-01 mantida como hipótese.

## 2026-11-09 — Etapa: objetivos de negócio (docs/01_objetivos_negocio.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um gerente de produto de dados. Transforma a dor das personas em objetivos mensuráveis, sem inventar metas. Não escreve requisitos técnicos nem código.

[R] Pedido
Leia docs/00_persona.md e crie docs/01_objetivos_negocio.md com: objetivos (OBJ-xx), cada um ligado a uma persona, com métrica, como medir e meta; drivers de negócio; restrições com origem; fora do escopo; fatos, lacunas e suposições.
Cubra no mínimo: série diária contínua de preços da coleção; preço em reais com separação do efeito da carta e do efeito do dólar; comparação entre selado e avulso; comparação com as coleções da turma; dados desta coleção legíveis pelos colegas; o desafio da carteira de R$ 1.000 contra dólar e CDI.

[E] Exemplos
## OBJ-01 Série diária contínua
- Persona: P-01, P-02
- Métrica: dias com coleta gravada / dias desde o primeiro dia de coleta
- Como medir: listagem das datas em raw/tcgplayer/group_id=24325/
- Meta: hipótese, validação pendente
- Origem: persona P-02, enunciado

[A] Ajustes
- Restrições obrigatórias, com origem "enunciado do projeto": fonte principal TCGCSV com User-Agent próprio, pausa de pelo menos 100 ms e no máximo 10.000 requisições por dia; PTAX e CDI das APIs públicas do Banco Central; lake no RustFS da turma, escrita só nos prefixos com group_id=24325; silver no contrato comum da turma; repositório público, sem segredos versionados; agendamento no GitHub Actions ou Railway; entrega em 12/12/2026.
- Fora do escopo, com origem: previsão de preço e recomendação de compra; preço por condição da carta; frete, taxas reais do marketplace e IOF; scraping do PriceCharting; streaming com fila.
- Toda meta sem fonte é "hipótese, validação pendente".
- Não altere docs/00_persona.md.

[T] Tipo de saída
Somente docs/01_objetivos_negocio.md, em Markdown, até 90 linhas. Mostre o conteúdo antes de gravar e espere minha confirmação.

[E] Extras
Leia AGENTS.md e docs/00_persona.md. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Pontos 1 e 2: mantenha como está (OBJ-02 fica; imagem junto do OBJ-04).

Correções antes de gravar (origem: enunciado do projeto):

A. PTAX em fim de semana e feriado vira fato: a PTAX só existe em dia útil; o preço do dia D usa o boletim de fechamento da PTAX do próprio dia D ou, se ele não existir, o do dia útil anterior mais próximo; nunca uma cotação posterior ao dia do preço. Troque a suposição por esse fato.

B. Remova a suposição "o valor de venda é o preço de referência, sem descontos" e a lacuna "qual preço representa o que o colecionador receberia". Fato no lugar: o valor de liquidação usa o market_price, desconta uma taxa de venda parametrizável (15% como hipótese declarada em ADR), converte para reais pela PTAX de compra e soma a sobra em caixa, que rende CDI; as compras usam a PTAX de venda e unidades inteiras. Detalhes do cálculo ficam para a spec. Ajuste o fora do escopo para "frete, IOF e o percentual real de taxa do marketplace (a taxa entra só como parâmetro)".

C. Cada objetivo deve citar qual das cinco perguntas do dashboard atende. As perguntas são:
   P1 cartas que mais valorizaram e desvalorizaram em reais, com efeito da carta e do câmbio;
   P2 selado contra avulsas (índice base 100);
   P3 qual coleção da turma valorizou mais;
   P4 onde está concentrado o valor de cada coleção (participação por raridade e número de cartas que somam 80% do valor);
   P5 retorno contra risco (volatilidade) das cartas da turma.
   Ligue OBJ-03 a P1, OBJ-04 a P2, OBJ-05 a P3, e crie:
   OBJ-08 Concentração de valor por raridade (P-01, P-03; atende P4);
   OBJ-09 Retorno contra risco das cartas da turma (P-01, P-03; atende P5).
   Metas como hipótese. Pode passar de 90 linhas, até 110.

Depois grave docs/01_objetivos_negocio.md, acrescente o prompt em docs/prompts.md e pare.
```

### Arquivos gerados
- `docs/01_objetivos_negocio.md`
- `docs/prompts.md` (esta entrada)

### Decisão humana
Corrigidos PTAX em dia não útil e valor de liquidação conforme o enunciado; criados OBJ-08 e OBJ-09 para as perguntas 4 e 5.

## 2026-11-09 — Etapa: spec v1, coleta diária e camada bruta (specs/spec.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de requisitos de dados. Escreve requisitos verificáveis, cada um com critério de aceite Dado/Quando/Então que um teste ou comando confirma. Não escreve código.

[R] Pedido
Crie specs/spec.md, versão 1, cobrindo só a coleta diária e a camada bruta. Deixe uma seção "Próximas versões" listando o que vem depois (silver, gold, conversão para reais, dashboard, carteira, testes de integração), sem detalhar.
Cubra no mínimo, cada item com origem (OBJ-xx ou restrição):
- coleta de produtos e preços da coleção (groupId 24325) no TCGCSV: https://tcgcsv.com/tcgplayer/3/24325/products e https://tcgcsv.com/tcgplayer/3/24325/prices;
- coleta da PTAX do dólar do dia: https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaDia(moeda=@moeda,dataCotacao=@dataCotacao)?@moeda='USD'&@dataCotacao='MM-DD-AAAA'&$format=json, que devolve todos os boletins do dia;
- coleta do CDI (série SGS 12): https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados?formato=json&dataInicial=DD/MM/AAAA&dataFinal=DD/MM/AAAA, consultando uma janela de dias, porque a taxa de um dia útil só aparece na manhã seguinte;
- gravação da resposta original, byte a byte, nas chaves:
  raw/tcgplayer/group_id=24325/data=D/products.json
  raw/tcgplayer/group_id=24325/data=D/prices.json
  raw/bcb_ptax/group_id=24325/data=D/cotacao.json
  raw/bcb_cdi/group_id=24325/data=D/cdi.json
  com D = data da coleta no fuso America/Sao_Paulo;
- recusa de sobrescrita: se a chave já existir, não grava e registra ja_existia, sem erro;
- metadados ASCII em cada objeto: fonte-url, coletado-em (UTC), sha256 dos bytes gravados, versao-coletor, group-id;
- User-Agent próprio, pausa mínima de 100 ms entre chamadas, timeout explícito de conexão e leitura;
- repetição só para timeout, erro de conexão, 408, 429 e 5xx, com espera crescente com jitter, respeitando Retry-After e com limite de tentativas; 4xx não se repete;
- PTAX vazia (fim de semana ou feriado) é gravada mesmo assim e registrada no log como "sem boletim", sem erro;
- log por execução com, para cada fonte: URL, status HTTP, tentativas, bytes, sha256 e resultado (gravado, ja_existia, erro);
- código de saída diferente de zero se alguma fonte terminar em erro;
- execução agendada uma vez por dia depois das 20h UTC (GitHub Actions), também disparável à mão;
- credenciais só por variável de ambiente; nenhum segredo em código, log ou commit;
- escrita somente em chaves com group_id=24325.

[E] Exemplos
### RF-03 Recusa de sobrescrita no bruto
Origem: OBJ-01, OBJ-02, restrição "raw/ nunca sobrescrito"
- Dado que raw/tcgplayer/group_id=24325/data=2026-11-10/prices.json já existe no bucket
- Quando o coletor roda de novo no mesmo dia
- Então nenhum put é feito nessa chave, o log registra ja_existia para prices e a execução termina com código 0
Verificação: teste de integração com MinIO em Testcontainers; e, no bucket real, rodar a coleta duas vezes e listar a chave.

[A] Ajustes
- Numere RF-01, RF-02... e RNF-01, RNF-02...; preserve os IDs P-xx e OBJ-xx.
- Números sem fonte (tamanho da janela do CDI, limite de tentativas, timeouts, teto da espera) entram como "hipótese, validação pendente", com um valor inicial sugerido.
- Não escolha bibliotecas nem descreva módulos; isso é do plano.
- Termine com uma tabela de rastreabilidade requisito → OBJ e uma seção "Fatos, lacunas e suposições".

[T] Tipo de saída
Somente specs/spec.md, em Markdown, até 160 linhas. Mostre primeiro a lista de requisitos (só títulos), espere minha confirmação, depois o arquivo completo.

[E] Extras
Leia AGENTS.md, docs/00_persona.md e docs/01_objetivos_negocio.md. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Lista aprovada. Respostas:
1. Mantenha a sua numeração (recusa de sobrescrita = RF-06). O RF-03 do exemplo era só ilustração do formato.
2. Valores iniciais aprovados, todos como "hipótese, validação pendente": janela do CDI de 10 dias corridos até D; até 5 tentativas; timeout de conexão 10 s e de leitura 30 s; teto de espera 60 s.
3. Sim, a PTAX usa a própria data D (fuso America/Sao_Paulo) como dataCotacao. Registre como fato que o boletim de fechamento sai por volta das 13h de Brasília (origem: enunciado), então a coleta depois das 20h UTC já o encontra nos dias úteis.

Pode mostrar o specs/spec.md completo.
```

### Prompt 3 (literal)

```text
Aprovado, com dois ajustes:
1. Mantenha os testes de integração com Testcontainers nos RF-05, RF-06, RF-07 e RNF-04, como está.
2. RF-08: acrescente que, se D cair de segunda a sexta e a lista de boletins vier vazia, o log marca também "alerta: dia útil sem boletim" para conferência manual (pode ser feriado ou erro no formato da data; origem: Aula 03, em que data em formato ISO devolveu 200 com lista vazia). Continua sem contar como erro no RF-11.
3. Na rastreabilidade, ligue o RNF-04 também ao OBJ-06.

Depois grave specs/spec.md, acrescente o prompt em docs/prompts.md e pare.
```

### Arquivos gerados
- `specs/spec.md`
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovada a v1 da spec da coleta; acrescentado alerta de dia útil sem boletim no RF-08; RNF-04 ligado ao OBJ-06./
## 2026-11-11 — Etapa: plano e tarefas v1 da coleta (specs/plan.md, specs/tasks.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é arquiteto de software de dados e líder técnico. Justifica cada escolha técnica com um requisito e quebra o trabalho em tarefas pequenas, cada uma provada por um teste. Não escreve código nesta etapa.

[R] Pedido
Crie dois arquivos, versão 1, cobrindo só a coleta e a camada bruta de specs/spec.md:
1. specs/plan.md com:
   - diagrama C4 de contexto em Mermaid: colecionador, aluna operadora, coletor, TCGCSV, APIs do Banco Central (PTAX e CDI), RustFS da turma, GitHub Actions, colegas da turma (sistemas externos que leem o lake);
   - diagrama C4 de contêineres e componentes em Mermaid: módulos em src/coleta/ (config, urls, cliente HTTP, gravador do raw, orquestrador/CLI) e o workflow do GitHub Actions;
   - tabela de escolhas técnicas: escolha, alternativa descartada, requisito que justifica. Escolhas já decididas: Python com .venv e requirements.txt; requests para HTTP; boto3 com endpoint do .env, região us-east-1 e addressing_style path; python-dotenv só para desenvolvimento local; pytest; vcrpy com pytest-recording para os testes de contrato; testcontainers para MinIO nos testes de integração, imagem coollabsio/minio:RELEASE.2025-10-15T17-29-55Z; GitHub Actions com schedule e workflow_dispatch;
   - onde o log fica (saída padrão, capturada pelo GitHub Actions, e cópia em docs/evidencias/ para execuções relevantes).
2. specs/tasks.md com tarefas T-01, T-02... em ordem, cada uma com: requisitos atendidos, arquivos, teste que a prova (nome), comando de verificação, dependências. Sugestão de sequência:
   T-01 estrutura do pacote, requirements.txt, pytest.ini com marcadores integracao e vcr, teste trivial;
   T-02 configuração e montagem de URLs e datas (D em America/Sao_Paulo, PTAX em MM-DD-AAAA, janela do CDI);
   T-03 cliente HTTP: User-Agent, pausa, timeouts, retry com jitter e Retry-After;
   T-04 gravador do raw: verificação de group_id, head antes do put, ja_existia, metadados ASCII, sha256;
   T-05 teste de integração do gravador com Testcontainers, incluindo a recusa de sobrescrita;
   T-06 orquestrador: chama as quatro fontes, PTAX vazia e alerta de dia útil, log, código de saída;
   T-07 testes de contrato com cassetes VCR das quatro fontes;
   T-08 primeira execução real contra o bucket e evidência em docs/evidencias/;
   T-09 workflow do GitHub Actions com schedule depois das 20h UTC, workflow_dispatch e secrets.
   Ajuste a sequência se encontrar motivo, explicando.

[E] Exemplos
## T-04 Gravador do raw com recusa de sobrescrita
- Requisitos: RF-05, RF-06, RF-07, RNF-04
- Arquivos: src/coleta/gravador.py, tests/unidade/test_gravador.py
- Teste: test_chave_existente_vira_ja_existia (cliente S3 falso: head encontra a chave, nenhum put é chamado)
- Comando: pytest tests/unidade/test_gravador.py -q
- Depende de: T-01

[A] Ajustes
- Toda escolha do plano aponta para um RF ou RNF existente; nada sem requisito.
- Testes de unidade sem rede e sem Docker; integração marcada com integracao.
- Cada tarefa cabe em cerca de 30 minutos; cada RF e RNF da v1 aparece em pelo menos uma tarefa (tabela final requisito → tarefa → teste).
- Os nomes dos diagramas são os mesmos do texto; Mermaid sem ponto e vírgula nos rótulos.
- Não escreva código.

[T] Tipo de saída
specs/plan.md (até 120 linhas) e specs/tasks.md (até 150 linhas). Mostre primeiro a lista de tarefas (só títulos e requisitos) e a tabela de escolhas, espere minha confirmação, depois os arquivos completos.

[E] Extras
Leia AGENTS.md, docs/ e specs/spec.md. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Lista e tabela aprovadas. Respostas:
1. Python 3.14 no .venv e no Actions.
2. Cron "17 21 * * *" (minuto quebrado para evitar o atraso do GitHub em hora cheia), mais workflow_dispatch.
3. Concordo: sem parâmetro --data.

Ajuste de ordem, por prazo (a série de preços só começa no primeiro dia coletado e hoje é 11/11): mova a integração com Testcontainers e os testes de contrato com VCR para depois do workflow. Nova ordem:
T-01 estrutura; T-02 configuração; T-03 URLs, chaves e datas; T-04 cliente HTTP; T-05 repetição; T-06 gravador do raw (S3 falso); T-07 classificação da PTAX; T-08 orquestrador e CLI; T-09 primeira execução real e evidência; T-10 workflow do GitHub Actions; T-11 integração com Testcontainers; T-12 testes de contrato com VCR.
Cada tarefa continua com o seu teste de unidade. Registre essa decisão no plan.md, com o motivo.

Pode escrever specs/plan.md e specs/tasks.md, acrescentar o prompt em docs/prompts.md e parar.
```

### Arquivos gerados
- `specs/plan.md`
- `specs/tasks.md`
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovados o plano e as tarefas v1 da coleta. Python 3.14 no .venv e no Actions; cron 17 21 * * * (minuto quebrado) mais workflow_dispatch; CLI sem parâmetro --data. Ordem das tarefas ajustada por prazo: integração com Testcontainers (T-11) e contrato com VCR (T-12) depois do workflow, para a coleta começar em 11/11; testes de unidade mantidos em cada tarefa.
## 2026-11-11 — Etapa: implementação da T-01 (estrutura do pacote e pytest)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-01 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos que vai criar ou alterar, pacotes do requirements.txt com versões fixadas e o comando de verificação; espere minha confirmação;
2. escreva primeiro o teste da tarefa, rode e mostre a saída;
3. crie o restante dos arquivos da tarefa e instale as dependências no .venv com pip install -r requirements.txt;
4. rode a verificação da tarefa e mostre a saída real;
5. marque a tarefa como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição.

[E] Exemplos
Saída esperada no fim:
  Comando: pytest -q
  Resultado: 1 passed
  Arquivos: requirements.txt, pytest.ini, src/coleta/__init__.py, tests/unidade/test_estrutura.py, specs/tasks.md, docs/prompts.md
  Commit proposto: chore(T-01): estrutura do pacote e configuracao do pytest

[A] Ajustes
- Faça só a T-01; não adiante nenhuma outra tarefa.
- Use o .venv do projeto; não instale nada fora dele.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push; eu faço o commit.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir, com um ajuste no requirements.txt: troque "testcontainers==4.15.0" por "testcontainers[minio]==4.15.0" (o MinioContainer usa o cliente minio, instalado por esse extra; origem: Aula 07). O resto do plano está aprovado.
```

### Arquivos gerados
- `requirements.txt`
- `pytest.ini`
- `src/coleta/__init__.py`
- `tests/unidade/test_pacote.py`
- `specs/tasks.md` (T-01 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado; ajustado testcontainers para testcontainers[minio]==4.15.0. A primeira execução falhou por falta do pytest no .venv, não pela ausência do pacote coleta; depois da instalação, 1 passed.
## 2026-11-11 — Etapa: implementação da T-02 (configuração lida do ambiente)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-02 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-02 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Saída esperada no fim:
  Antes:  pytest tests/unidade/test_config.py -q -> falha com ImportError (config ainda não existe)
  Depois: pytest -q -> N passed
  Commit proposto: feat(T-02): configuracao lida do ambiente [RNF-03, RF-07]

[A] Ajustes
- Faça só a T-02; não adiante nenhuma outra tarefa.
- Configuração só por variáveis de ambiente, com os nomes do .env.example; python-dotenv só carrega o .env local se ele existir.
- Nos testes, use valores falsos com monkeypatch; nunca leia nem imprima o .env real.
- Nenhum segredo em código, teste, log ou mensagem de erro (uma variável ausente aparece pelo nome, nunca pelo valor).
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir. Plano aprovado, incluindo os dois testes extras.
```

### Arquivos gerados
- `src/coleta/config.py`
- `tests/unidade/test_config.py`
- `specs/tasks.md` (T-02 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com dois testes extras (repr sem chaves e .env local só se existir). Testes falharam antes pelo motivo esperado e passaram depois; nenhum valor do .env lido ou impresso.
## 2026-11-11 — Etapa: implementação da T-03 (URLs, chaves e datas)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-03 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-03 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir:
  instante 2026-11-11T21:17:00Z -> D = 2026-11-11 (America/Sao_Paulo)
  instante 2026-11-12T02:30:00Z -> D = 2026-11-11 (ainda dia 11 em São Paulo)
  D = 2026-11-11 -> PTAX dataCotacao '11-11-2026'; CDI dataInicial 01/11/2026 e dataFinal 11/11/2026
  D = 2026-11-11 -> raw/tcgplayer/group_id=24325/data=2026-11-11/prices.json
Commit proposto: feat(T-03): urls, chaves e datas da coleta [RF-01, RF-02, RF-03, RF-04, RF-05, RNF-04]

[A] Ajustes
- Faça só a T-03; não adiante nenhuma outra tarefa.
- O cálculo de D recebe o instante como parâmetro; nenhum teste depende do relógio real.
- Use zoneinfo para America/Sao_Paulo.
- As URLs seguem exatamente o formato da spec (aspas simples e $format=json na PTAX; DD/MM/AAAA no CDI); teste a URL final como texto.
- Toda chave montada contém group_id=24325; nada fora desse prefixo.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir. Plano aprovado, incluindo os dois testes extras.
```

### Arquivos gerados
- `src/coleta/urls.py`
- `tests/unidade/test_urls.py`
- `specs/tasks.md` (T-03 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com dois testes extras (instante sem fuso e fonte desconhecida recusados). Testes de datas com instante fixo (inclusive a virada de dia UTC x São Paulo), URLs e chaves conferidos como texto; falharam antes pelo motivo esperado e passaram depois.
## 2026-11-11 — Etapa: implementação da T-04 (cliente HTTP com User-Agent, pausa e timeouts)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-04 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-04 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir:
  toda requisição sai com o User-Agent da configuração;
  toda requisição usa timeout (10, 30);
  duas chamadas seguidas ao TCGCSV: a segunda espera o que falta para completar 100 ms desde a primeira (relógio e sleep falsos);
  a resposta devolvida guarda os bytes do corpo sem decodificar.
Commit proposto: feat(T-04): cliente http com user-agent, pausa e timeouts [RNF-01, RNF-02]

[A] Ajustes
- Faça só a T-04; a repetição com jitter e Retry-After é da T-05, não adiante.
- Relógio monotônico e função de espera injetáveis, para os testes não dependerem do tempo real.
- Sem rede nos testes: use uma sessão ou adaptador falso.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir. Plano aprovado, incluindo o teste extra.
```

### Arquivos gerados
- `src/coleta/cliente_http.py`
- `tests/unidade/test_cliente_http.py`
- `specs/tasks.md` (T-04 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com teste extra de corpo em bytes sem decodificar. Pausa de 100 ms aplicada só ao TCGCSV; timeout e erro de conexão viram FalhaTransitoria, tratada na T-05. Testes sem rede, com relógio e espera falsos; falharam antes pelo motivo esperado e passaram depois.
## 2026-11-11 — Etapa: implementação da T-05 (repetição com jitter e Retry-After)

### Prompt 1 (literal, completado)

Nota: o prompt chegou cortado depois de "- Não declare sucesso sem". O trecho final, a partir de "mostrar a saída do comando.", foi completado pela aluna no Prompt 2 e está reproduzido aqui.

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-05 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-05 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir:
  503 e depois 200 -> devolve o 200 com tentativas = 2;
  429 com Retry-After: 2 -> a espera usada é 2 s, e não o valor sorteado;
  Retry-After maior que 60 -> a espera fica limitada a 60 s;
  404 -> não repete, tentativas = 1, resultado de erro;
  FalhaTransitoria (timeout) nas 5 tentativas -> erro final com tentativas = 5;
  a espera da tentativa k é sorteada entre 0 e min(60, base * 2**k) (full jitter), com sorteio injetável.
Commit proposto: feat(T-05): repeticao com jitter e retry-after [RF-09]

[A] Ajustes
- Faça só a T-05; não adiante o gravador nem o orquestrador.
- Repete só timeout, erro de conexão, 408, 429 e 5xx; qualquer outro 4xx não se repete.
- Limite de 5 tentativas e teto de espera de 60 s, ambos marcados no código como "hipótese, validação pendente".
- O número de tentativas de cada chamada precisa ficar disponível para o log do RF-10.
- Espera e sorteio injetáveis; nenhum teste espera tempo real nem depende de sorte.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/coleta/cliente_http.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir. Respostas:
1. Suas suposições sobre o fim do prompt estão certas. O trecho que faltou era:
"- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/coleta/cliente_http.py antes de começar. Pare ao final da tarefa."
Registre em docs/prompts.md o prompt completo, com esse trecho, e uma nota de que ele chegou cortado e foi completado nesta mensagem.
2. O cliente_http.py fica sem mudanças: a repetição envolve o get por fora. Atualize a lista de arquivos da T-05 em specs/tasks.md para refletir isso.
3. Plano aprovado, incluindo os dois testes extras e BASE_ESPERA_S = 1 como hipótese.
```

### Arquivos gerados
- `src/coleta/repeticao.py`
- `tests/unidade/test_repeticao.py`
- `specs/tasks.md` (T-05 marcada como concluída; lista de arquivos sem `cliente_http.py`)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com testes extras de full jitter e Retry-After em data HTTP. Repetição em módulo próprio, sem alterar o cliente HTTP; tasks.md atualizado. Base de espera de 1 s, teto de 60 s e 5 tentativas como hipóteses. Prompt chegou cortado e foi completado. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-17 — Etapa: implementação da T-06 (gravador do raw com recusa de sobrescrita)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-06 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-06 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir (cliente S3 falso em memória):
  chave nova -> head devolve 404, put é chamado uma vez com os bytes exatos, resultado "gravado";
  chave existente -> head encontra o objeto, nenhum put é chamado, resultado "ja_existia", sem exceção;
  chave sem group_id=24325 -> recusada antes de qualquer chamada ao S3;
  metadados do put: fonte-url, coletado-em (UTC, ISO 8601), sha256 dos bytes gravados, versao-coletor e group-id = 24325, todos em ASCII;
  metadado com caractere não ASCII -> recusado antes do put;
  erro do head diferente de 404 (por exemplo 403) -> vira erro, sem put.
Commit proposto: feat(T-06): gravador do raw com recusa de sobrescrita [RF-05, RF-06, RF-07, RNF-04]

[A] Ajustes
- Faça só a T-06; a integração com MinIO em Testcontainers é a T-11, não adiante.
- O gravador recebe o cliente S3 por parâmetro (injeção), para os testes usarem o falso.
- Inclua uma função que cria o cliente boto3 real a partir da Config (endpoint, chaves, região us-east-1, addressing_style path), sem chamá-la nos testes de rede.
- O sha256 é calculado sobre os mesmos bytes enviados no put; nada de decodificar ou reserializar.
- O resultado de cada gravação traz chave, bytes, sha256 e status (gravado, ja_existia ou erro), para o log do RF-10.
- Nenhum comando grava no bucket real nesta tarefa. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/coleta/config.py e src/coleta/urls.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Respostas:
1. Sim: nos casos de erro, devolva status="erro" com a mensagem em erro, sem levantar exceção. O orquestrador da T-08 decide o código de saída a partir disso.
2. Mantenha o padrão das tarefas anteriores. A saída dos testes de unidade é reproduzível com pytest e fica registrada no docs/prompts.md. A pasta docs/evidencias/ é para execuções reais contra o bucket e o GitHub Actions, a partir da T-09, como diz o specs/plan.md. Não crie evidência nesta tarefa.
Pode seguir.
```

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gravador.py -q`):

```text
E   ModuleNotFoundError: No module named 'coleta.gravador'
1 error in 0.27s
```

Depois: `tests/unidade/test_gravador.py` com 11 passed in 0.38s; `.venv/bin/pytest -q` com 35 passed in 0.73s.

### Arquivos gerados
- `src/coleta/gravador.py`
- `tests/unidade/test_gravador.py`
- `specs/tasks.md` (T-06 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Gravador com cliente S3 injetado: recusa chave sem group_id=24325 (inclusive 243250) antes de chamar o S3, head antes do put, ja_existia sem erro, metadados ASCII com sha256 dos bytes gravados; erro do head diferente de 404 não grava. Erros devolvidos como status="erro", sem exceção. Evidência em docs/evidencias/ só para execuções reais (T-09 em diante). Testes com S3 falso, sem rede; falharam antes pelo motivo esperado e passaram depois.
## 2026-11-17 — Etapa: ajuste da spec antes da T-07 (RF-08, formato inesperado da PTAX)

Contexto: ao planejar a T-07, o agente apontou que o caso "formato inesperado" (pedido no prompt da T-07) não estava coberto pela spec. Seguindo a ordem do método (spec antes do código), a aluna pediu primeiro a mudança da spec. O prompt da T-07 será registrado na entrada da implementação.

### Prompt (literal)

```text
Nem (a) nem (b): vamos manter a ordem do método, com a spec antes do código.
Primeiro, edite apenas specs/spec.md: acrescente ao RF-08 um segundo critério de aceite:
- Dado que a resposta da PTAX não é JSON válido, não é um objeto ou não tem a chave "value" como lista
- Quando o coletor classifica a resposta
- Então ela é gravada mesmo assim (RF-05), o log registra "formato inesperado" e essa fonte conta como erro no RF-11
Verificação: teste de unidade da classificação.
Acrescente essa mudança em docs/prompts.md e pare, sem criar nenhum arquivo de código. Eu faço o commit da spec e depois peço a implementação.
O resto do plano da T-07 está aprovado, incluindo as datas parametrizadas.
```

### Arquivos gerados
- `specs/spec.md` (RF-08 com o segundo critério de aceite: formato inesperado conta como erro no RF-11)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Classificação da PTAX como função pura: com boletim, sem boletim (fim de semana) e sem boletim com alerta de dia útil, nenhum contando como erro; corpo sem JSON ou sem "value" vira formato inesperado e conta como erro. Testes sem rede; falharam antes pelo motivo esperado e passaram depois.
## 2026-11-17 — Etapa: implementação da T-07 (classificação da PTAX)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-07 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-07 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir (função pura, recebe os bytes da resposta e a data D):
  corpo com "value" contendo boletins -> "com boletim", sem alerta;
  corpo com "value": [] e D = 2026-11-14 (sábado) -> "sem boletim", sem alerta;
  corpo com "value": [] e D = 2026-11-17 (terça) -> "sem boletim" e "alerta: dia útil sem boletim";
  corpo que não é JSON ou sem a chave "value" -> classificação "formato inesperado", tratada como erro da fonte.
Commit proposto: feat(T-07): classificacao da ptax sem boletim [RF-08]

[A] Ajustes
- Faça só a T-07; o orquestrador é a T-08, não adiante.
- Função pura: sem rede, sem relógio real, sem S3.
- "sem boletim" e o alerta de dia útil não contam como erro (RF-08); só "formato inesperado" conta como erro.
- A função não decide gravar ou não: a resposta é gravada em todos os casos pelo orquestrador.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

Nota: entre o Prompt 1 e o Prompt 2, a spec foi ajustada (RF-08, formato inesperado) em etapa própria, registrada na entrada anterior.

### Prompt 2 (literal)

```text
Spec commitada. Pode implementar a T-07 conforme o plano aprovado.
```

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_ptax.py -q`):

```text
E   ModuleNotFoundError: No module named 'coleta.ptax'
1 error in 0.14s
```

Depois: `tests/unidade/test_ptax.py` com 13 passed in 0.02s; `.venv/bin/pytest -q` com 48 passed in 0.41s.

### Arquivos gerados
- `src/coleta/ptax.py`
- `tests/unidade/test_ptax.py`
- `specs/tasks.md` (T-07 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Lacuna da spec (formato inesperado) resolvida atualizando o RF-08 em commit anterior ao código. Classificação da PTAX como função pura: com boletim, sem boletim e sem boletim com alerta de dia útil, sem erro; formato inesperado conta como erro. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-17 — Etapa: implementação da T-08 (orquestrador e CLI)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-08 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, o comando que roda o coletor de verdade e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-08 como concluída em specs/tasks.md, acrescente na tabela de rastreabilidade do tasks.md o teste test_formato_inesperado_vira_erro na linha do RF-08, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit no formato tipo(T-xx): descrição [RF-yy].

[E] Exemplos
Casos que os testes precisam cobrir (cliente HTTP, S3 e relógio falsos):
  as quatro fontes com 200 e chaves novas -> quatro "gravado", código de saída 0;
  rodar de novo com as chaves já existentes -> quatro "ja_existia", nenhum put, código 0;
  PTAX com lista vazia num sábado -> gravada, marca "sem boletim", código 0;
  uma fonte com 404 -> nada gravado para ela, as outras seguem, código diferente de 0;
  PTAX em formato inesperado -> gravada, marca "formato inesperado", código diferente de 0;
  o log tem uma linha por fonte com URL, status HTTP, tentativas, bytes, sha256, resultado e marcas, mais uma linha de resumo, sem nenhum valor de credencial.
Commit proposto: feat(T-08): orquestrador e cli da coleta [RF-01, RF-02, RF-03, RF-04, RF-08, RF-10, RF-11]

[A] Ajustes
- Faça só a T-08; a primeira execução real é a T-09, não rode o coletor contra o bucket.
- O instante da coleta é lido uma única vez no início, em UTC, e passado adiante; nos testes ele é injetado.
- Uma fonte que falha não impede as outras.
- Resposta com erro HTTP não é gravada; PTAX vazia ou em formato inesperado é gravada.
- Sem parâmetro de data na linha de comando (decisão registrada no plano).
- O .env local só é carregado se existir; no GitHub Actions valem as variáveis de ambiente.
- Diga no plano o comando exato para rodar o coletor de verdade (por exemplo com PYTHONPATH=src), que a T-09 vai usar.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou, o comando de execução real e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e os módulos em src/coleta/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado, incluindo os testes extras 5, 8, 9 e 10. Concordo em não colocar a trava das 20h UTC no orquestrador: o agendamento (RF-12) e a operação manual da T-09 garantem o horário. Pode seguir.
```

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_orquestrador.py -q`):

```text
E   ModuleNotFoundError: No module named 'coleta.orquestrador'
1 error in 0.37s
```

Depois: `tests/unidade/test_orquestrador.py` com 11 passed in 0.40s; `pytest -m "not integracao and not vcr" -q` com 59 passed in 0.38s; `.venv/bin/pytest -q` com 59 passed in 0.40s. A CLI foi conferida só com `--help` (código 0) e `--data 2026-11-10` (recusado, código 2), sem executar a coleta.

Comando de execução real (para a T-09): `PYTHONPATH=src .venv/bin/python -m coleta`

### Arquivos gerados
- `src/coleta/orquestrador.py`
- `src/coleta/__main__.py`
- `tests/unidade/test_orquestrador.py`
- `specs/tasks.md` (T-08 marcada como concluída; `test_formato_inesperado_vira_erro` na linha do RF-08 da rastreabilidade)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com testes extras de PTAX em formato inesperado, instante único em UTC, configuração ausente sem chamadas e recusa de --data. Sem trava de horário no código: a coleta depois das 20h UTC é garantida pelo agendamento e pela operação manual. Log JSON por fonte e resumo sem credenciais. Testes com HTTP, S3 e relógio falsos; falharam antes pelo motivo esperado e passaram depois.

## 2026-11-17 — Etapa: implementação da T-11 (integração do gravador com Testcontainers)

Antecipação: a T-11 foi feita antes da T-09 (primeira execução real) e da T-10 (workflow), ao contrário da ordem registrada em `specs/plan.md` ("Decisão de ordem das tarefas"). Ela não depende dessas duas tarefas e não toca no bucket da turma: usa só um MinIO local em contêiner, com credenciais geradas no próprio teste. Com isso, o risco aceito no plano ("até a T-11, o comportamento contra um S3 real só é provado pela T-09") deixa de valer antes da primeira gravação real.

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa de integração com Testcontainers de specs/tasks.md (a tarefa do gravador com MinIO). Ela está sendo feita antes da primeira execução real e do workflow porque não depende deles e não toca no bucket da turma; registre essa antecipação na entrada de docs/prompts.md. Siga esta ordem:
1. confirme que o Docker responde (docker version) e mostre o plano: arquivos, fixtures, testes e comando de verificação; espere minha confirmação;
2. escreva os testes e rode;
3. ajuste o mínimo necessário (fixture, conftest) para os testes passarem; se algum teste revelar defeito no código de produção, pare e me mostre antes de corrigir;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a tarefa como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir, contra um MinIO real em contêiner, com bucket tcg criado no próprio teste:
  chave nova -> "gravado"; o objeto lido de volta tem o mesmo sha256 dos bytes enviados;
  a mesma chave de novo -> "ja_existia"; o objeto continua igual (mesmo conteúdo e mesmo ETag);
  metadados lidos com head_object: fonte-url, coletado-em, sha256, versao-coletor e group-id=24325;
  chave sem group_id=24325 -> recusada, e a listagem do bucket não mostra nada fora de group_id=24325;
  coleta completa duas vezes com o orquestrador (HTTP falso, MinIO real): 4 objetos depois da primeira, os mesmos 4 depois da segunda, código 0 nas duas.
Commit proposto: test(T-11): integracao do gravador com minio em testcontainers [RF-05, RF-06, RF-07, RNF-04]

[A] Ajustes
- Imagem coollabsio/minio:RELEASE.2025-10-15T17-29-55Z, com MINIO_ROOT_USER e MINIO_ROOT_PASSWORD iguais ao access key e secret key do contêiner (origem: Aula 07).
- Importe de testcontainers.community.minio se existir; senão, do caminho antigo.
- Fixture de escopo session em tests/integracao/conftest.py; cada teste usa um prefixo ou bucket próprio para não interferir no outro.
- Marque os testes com @pytest.mark.integracao e pule com motivo explícito se o Docker não responder.
- Credenciais só do contêiner de teste; nada do .env e nada do bucket da turma.
- Não rode o coletor real. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e os módulos em src/coleta/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode seguir. Plano aprovado, incluindo o teste 5 da coleta completa.
```

### Saída dos testes
`docker version`: cliente e servidor 29.9.2 (API 1.56).

Verificação da tarefa (`.venv/bin/pytest -m integracao -q -rs`):

```text
.....                                                                    [100%]
5 passed, 59 deselected in 13.12s
```

Sem Docker (`DOCKER_HOST` inválido), os 5 testes são pulados com motivo explícito: `Docker indisponivel (DockerException); testes de integracao pulados` (5 skipped).

Suíte inteira (`.venv/bin/pytest -q`): 64 passed in 3.11s.

Nenhum teste revelou defeito no código de produção; `src/` não foi alterado.

### Arquivos gerados
- `tests/integracao/conftest.py`
- `tests/integracao/test_gravador_minio.py`
- `specs/tasks.md` (T-11 marcada como concluída; teste da coleta completa na tarefa e na rastreabilidade do RF-06)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com teste extra da coleta completa duas vezes via orquestrador e criar_cliente_s3 real. Tarefa de integração antecipada para antes da primeira execução real e do workflow, por não depender deles nem tocar no bucket da turma. Gravador testado contra MinIO real em Testcontainers: gravado, ja_existia sem alterar conteúdo nem ETag, metadados conferidos com head_object e nada fora de group_id=24325. Credenciais do contêiner geradas na hora; nenhum valor do .env usado.
## 2026-11-17 — Etapa: implementação da T-12 (testes de contrato com cassetes VCR)

Antecipação: a T-12 foi feita antes da T-09 (primeira execução real) e da T-10 (workflow), ao contrário da ordem registrada em `specs/plan.md` ("Decisão de ordem das tarefas"). Ela só lê das fontes públicas (5 GETs, gravados uma única vez) e não toca no bucket da turma; o coletor não foi executado.

Filtro de Set-Cookie: o teste `test_cassetes_sem_authorization` falhou na gravação e revelou que o `filter_headers` do vcrpy só limpa cabeçalhos da requisição. Os cassetes da PTAX de dia útil e do CDI guardaram `Set-Cookie` do servidor do BCB nas respostas. A correção foi feita sem regravar: um `before_record_response` que remove `set-cookie` passou a valer para gravações futuras, e só esse cabeçalho foi retirado dos 2 cassetes já gravados (via `vcr.serialize`), com conferência de que corpo, status, demais cabeçalhos e URIs ficaram iguais.

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que escreve testes de contrato com respostas HTTP gravadas. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a T-12 de specs/tasks.md: testes de contrato com cassetes VCR das quatro fontes. Ela está sendo feita antes da primeira execução real e do workflow porque só lê das fontes públicas e não toca no bucket; registre isso na entrada de docs/prompts.md. Siga esta ordem:
1. mostre o plano: arquivos, testes, configuração do VCR, datas escolhidas para a PTAX e o CDI e comandos; espere minha confirmação;
2. escreva os testes;
3. grave os cassetes uma única vez com pytest --record-mode=once (é a única etapa com rede);
4. revise os cassetes gravados procurando qualquer credencial, cookie ou cabeçalho sensível e me mostre o resultado da busca;
5. rode os testes de contrato sem rede (--block-network) e o pytest inteiro e mostre a saída real;
6. marque a T-12 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  products da coleção 24325: a resposta é JSON e cada produto tem productId, name, imageUrl e url;
  prices da coleção 24325: cada linha tem productId, subTypeName e marketPrice (que pode ser nulo);
  PTAX de um dia útil passado (escolha uma data fixa): lista "value" com boletins e um tipoBoletim de fechamento; classificar_ptax devolve "com boletim";
  PTAX de 2026-11-14 (sábado): lista vazia; classificar_ptax devolve "sem boletim" sem alerta;
  CDI de uma janela fixa passada: lista de objetos com "data" e "valor";
  teste que avisa se aparecer um campo novo nos produtos ou nos preços, sem quebrar a coleta.
Commit proposto: test(T-12): contrato das quatro fontes com cassetes vcr [RF-01, RF-02, RF-03, RF-04, RF-08]

[A] Ajustes
- As chamadas usam o mesmo cliente HTTP do coletor (User-Agent, pausa, timeouts), com datas fixas passadas nas URLs do BCB.
- Configuração do VCR: filter_headers para authorization, cookie e set-cookie; decode_compressed_response=True; cassetes em tests/contrato/cassettes/.
- Marque os testes com @pytest.mark.vcr; depois de gravados, eles rodam com --block-network.
- Antes de qualquer chamada de rede, mostre quantas requisições serão feitas.
- Nada grava no bucket; não rode o coletor. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os testes, os cassetes, a saída da busca por segredos e do pytest e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e os módulos em src/coleta/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Decisões:
1. Use o sábado 2026-11-14 e corrija o tasks.md nesta tarefa.
2. O User-Agent não é segredo: o valor colecao-blk/1.0 está no .env.example, que é público e você pode ler. Use esse valor na gravação e deixe o cabeçalho User-Agent como está no cassete, sem substituição. Continue filtrando authorization, cookie e set-cookie.
Pode seguir.
```

### Prompt 3 (literal)

```text
Opção A aprovada: acrescente o before_record_response que remove set-cookie das respostas e retire só esse cabeçalho dos 2 cassetes já gravados, sem nova requisição de rede. Depois siga os passos 1 a 3 e mostre de novo a busca por segredos nos 5 cassetes, o --block-network e o pytest inteiro.
Registre em docs/prompts.md que o filtro de set-cookie das respostas foi descoberto pelo teste test_cassetes_sem_authorization e corrigido sem regravar.
```

### Saída dos testes
Gravação única (`.venv/bin/pytest tests/contrato -m vcr --record-mode=once -q`), 5 GETs:

```text
......F                                                                  [100%]
>               assert "set-cookie" not in {h.lower() for h in resposta["headers"]}
E               AssertionError: assert 'set-cookie' not in {'connection', 'content-language', 'content-type', 'date', 'expires', 'odata-version', ...}
1 failed, 6 passed in 2.02s
```

Busca por segredos depois da correção (`grep -cinE "authorization|cookie|akia|secret|token|password"`): 0 ocorrências nos 5 cassetes. Restam só `X-Amz-Cf-Id`, `X-Amz-Cf-Pop` e `x-amz-server-side-encryption` nas respostas do TCGCSV, que são cabeçalhos do CDN da fonte, não credenciais. O User-Agent gravado é `colecao-blk/1.0` (valor público de `.env.example`).

Contrato sem rede (`.venv/bin/pytest tests/contrato -m vcr --record-mode=none --block-network -q -rw`): 7 passed in 0.32s, sem aviso de campo novo.

Suíte inteira (`.venv/bin/pytest -q`): 71 passed in 3.53s.

Nenhum teste revelou defeito no código de produção; `src/` não foi alterado.

### Arquivos gerados
- `tests/contrato/conftest.py`
- `tests/contrato/test_fontes.py`
- `tests/contrato/cassettes/` (5 cassetes: products, prices, PTAX de 2026-11-13, PTAX de 2026-11-14 e CDI de 03/11 a 13/11/2026)
- `specs/tasks.md` (T-12 marcada como concluída; sábado corrigido para 2026-11-14; teste de campos novos na tarefa e na rastreabilidade do RF-01 e do RF-02)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Tarefa antecipada para antes da primeira execução real e do workflow, por só ler das fontes públicas e não tocar no bucket. Cinco cassetes gravados uma única vez (products, prices, PTAX de 13/11, PTAX do sábado 14/11 e CDI de 03 a 13/11); sábado corrigido para 14/11 no tasks.md. O teste de segredos detectou Set-Cookie do BCB em duas respostas; escolhida a opção A: filtro before_record_response para gravações futuras e remoção só desse cabeçalho nos dois cassetes, sem regravar. User-Agent público do .env.example mantido. Testes de contrato rodam sem rede.
## 2026-11-17 — Ajuste do AGENTS.md (gate de conclusão de tarefa)

Motivo: alinhar o AGENTS.md à decisão já registrada no `specs/plan.md` (a cópia em `docs/evidencias/` fica só para as execuções relevantes) e aplicada nas tarefas T-06, T-11 e T-12, que registraram a saída real dos testes nesta página.

### Prompt (literal)

```text
Edite apenas o AGENTS.md, na seção "Gates por etapa": troque a exigência de evidência em docs/evidencias/ ao concluir cada tarefa por:
"Ao concluir: testes passando, saída real dos testes registrada em docs/prompts.md, commit da tarefa, e então pare. A pasta docs/evidencias/ guarda só execuções reais (coleta contra o bucket da turma, GitHub Actions, reprocessamento), sempre sem credenciais."
Motivo (registre em docs/prompts.md): alinhar o AGENTS.md à decisão já registrada no specs/plan.md e aplicada nas tarefas T-06, T-11 e T-12. Não altere nenhum outro arquivo e pare.
```

### Arquivos gerados
- `AGENTS.md` (seção "Gates por etapa", item "Ao concluir")
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovado. AGENTS.md alinhado ao specs/plan.md: saída dos testes registrada em docs/prompts.md; docs/evidencias/ reservada a execuções reais, sem credenciais.
## 2026-11-17 — Etapa: implementação da T-09 (primeira execução real e evidência)

### Prompt (literal)

```text
[C] Personagem
Você é um engenheiro de dados que opera o coletor com cuidado. Executa uma única tarefa, prova o resultado com a saída real do terminal e para.

[R] Pedido
Execute somente a tarefa T-09 de specs/tasks.md: a primeira execução real do coletor contra o bucket da turma. Eu autorizo explicitamente, nesta tarefa, os comandos que gravam no bucket via coletor. Siga esta ordem:
1. confirme que o horário atual em UTC é posterior a 20h; se não for, pare e me avise;
2. rode o coletor com PYTHONPATH=src .venv/bin/python -m coleta e mostre o log completo e o código de saída;
3. rode o coletor uma segunda vez e mostre que as quatro fontes viram ja_existia e o código de saída é 0;
4. liste, só lendo, as chaves gravadas em raw/*/group_id=24325/data=D/ com tamanho e metadados de uma delas;
5. salve as saídas dos passos 2 a 4 em docs/evidencias/T-09_primeira_execucao.md, sem nenhum valor de credencial;
6. marque a T-09 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Resultado esperado:
  1ª execução: products, prices, ptax e cdi com resultado "gravado", código 0
  2ª execução: as quatro com "ja_existia", nenhum put, código 0
  Listagem: 4 objetos em data=D, todos com group_id=24325
Commit proposto: docs(T-09): primeira coleta real e evidencia [RF-05, RF-06, RF-10, RNF-01]

[A] Ajustes
- Não leia nem imprima o .env; o próprio coletor carrega as variáveis.
- Não altere nenhum código; se algo falhar, pare, mostre o log e explique, sem tentar corrigir.
- Nenhuma gravação fora de group_id=24325; nenhuma remoção de objeto.
- Antes de salvar a evidência, confira que nenhum valor de credencial aparece nela.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O arquivo de evidência, as saídas reais e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/plan.md e specs/tasks.md antes de começar. Pare ao final da tarefa.
```

### Saída da execução

- `date -u`: `Tue Nov 17 20:39:19 UTC 2026` (depois das 20h UTC).
- 1ª execução (20:39:28Z): 4 gravado, 0 ja_existia, 0 erro, código de saída 0.
- 2ª execução (20:39:38Z): 0 gravado, 4 ja_existia, 0 erro, código de saída 0. O `LastModified` dos objetos (20:39:32 a 20:39:34) é anterior ao início da 2ª execução, então não houve sobrescrita.
- Listagem somente leitura (`list_objects_v2` e `head_object`, script fora do repositório): 4 objetos em `data=2026-11-17`, todos com `group_id=24325`. Tamanhos iguais aos bytes do log; metadado `Sha256` de prices.json igual ao sha256 do log.
- Log completo em `docs/evidencias/T-09_primeira_execucao.md`.

Conferência de segredos na evidência:
- `grep -inE "authorization|signature|x-amz-credential|akia|password|token|access_key"` encontra só a frase que descreve a conferência.
- Comparação em Python com os valores carregados do ambiente, imprimindo só verdadeiro ou falso: `S3_ACCESS_KEY`, `S3_SECRET_KEY` e `S3_ENDPOINT_URL` não aparecem. `BUCKET` aparece só porque o nome público do bucket (`tcg`, já no AGENTS.md) é trecho de `tcgcsv.com` e `tcgplayer`.

Pendência: `tests/unidade/test_evidencias.py` (test_evidencia_sem_segredos), citado na T-09, não existe no repositório. O prompt proibia alterar código, então o teste não foi criado nem executado. A conferência de segredos foi feita à mão, como descrito acima.

### Arquivos gerados
- `docs/evidencias/T-09_primeira_execucao.md`
- `specs/tasks.md` (T-09 marcada como concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Primeira coleta real aprovada: às 20:39 UTC de 17/11, as quatro fontes gravadas com código 0; a segunda execução deu ja_existia nas quatro, sem regravar. Listagem e sha256 conferidos; evidência salva sem credenciais. O teste test_evidencias.py citado no tasks.md não foi criado nesta tarefa (pedido sem alteração de código) e passa para a T-10. Registrado como melhoria futura que a reexecução busca as fontes antes de checar o bucket (8 chamadas no dia, dentro do limite).
## 2026-11-17 — Etapa: implementação da T-10 (workflow do GitHub Actions) e teste pendente da T-09

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que configura pipelines agendados no GitHub Actions com cuidado com segredos. Executa uma única tarefa e para.

[R] Pedido
Implemente somente a T-10 de specs/tasks.md: o workflow .github/workflows/coleta.yml. Inclua também nesta tarefa o tests/unidade/test_evidencias.py que ficou pendente da T-09 (registre isso em specs/tasks.md e em docs/prompts.md). Siga esta ordem:
1. mostre o plano, o conteúdo completo do workflow e os testes de test_evidencias.py; espere minha confirmação;
2. escreva test_evidencias.py e rode;
3. crie o workflow;
4. valide o YAML localmente (por exemplo, carregando com Python) e rode o pytest inteiro, mostrando a saída real;
5. marque a T-10 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Elementos esperados no workflow:
  on: schedule com cron "17 21 * * *" e workflow_dispatch;
  concurrency com um grupo fixo e cancel-in-progress: false;
  permissions: contents: read;
  actions/checkout e actions/setup-python com Python 3.14;
  pip install -r requirements.txt;
  passo que roda PYTHONPATH=src python -m coleta;
  S3_ENDPOINT_URL, S3_ACCESS_KEY e S3_SECRET_KEY vindos de secrets (já cadastrados no repositório com esses nomes);
  S3_REGION, BUCKET, GROUP_ID, SIGLA e USER_AGENT como env no próprio workflow, com os valores do .env.example.
test_evidencias.py: varre os arquivos de docs/evidencias/ e falha se encontrar padrões de credencial (chave de acesso, segredo, cabeçalho Authorization, URL com usuário e senha), sem nunca imprimir o valor encontrado.
Commit proposto: ci(T-10): coleta diaria agendada no github actions [RF-11, RF-12, RNF-03]

[A] Ajustes
- Não rode o coletor contra o bucket e não dispare o workflow; eu disparo pela interface do GitHub depois do push.
- Nenhum valor de segredo no workflow; só referências a secrets.
- O job fica vermelho quando o coletor sai com código diferente de zero (RF-11).
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Não declare sucesso sem mostrar a saída dos comandos.

[T] Tipo de saída
O workflow, os testes, a saída da validação e do pytest e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, .env.example, requirements.txt, specs/plan.md, specs/tasks.md e docs/evidencias/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado, incluindo o ponto 1: marque a T-10 como concluída com a evidência do Actions pendente até o push e os disparos; a evidência entra depois num commit docs(T-10). Mantenha S3_ENDPOINT_URL vindo de secret e as versões das actions por tag maior. Pode seguir com os passos 2 a 5.
```

### Saída dos testes

`.venv/bin/pytest tests/unidade/test_evidencias.py -v`: 15 passed in 0.05s (varredura de `docs/evidencias/` sem achados, os 7 padrões reconhecidos em exemplos sintéticos, achado sem o valor e 5 textos legítimos sem falso positivo).

Validação do YAML com `yaml.safe_load` (PyYAML que já está no `.venv` como dependência do vcrpy; usado só nesta validação). Código de saída 0:

```text
name: coleta
on.schedule: [{'cron': '17 21 * * *'}]
on.workflow_dispatch.inputs: ['forcar_falha']
concurrency: {'group': 'coleta-blk', 'cancel-in-progress': False}
permissions: {'contents': 'read'}
passo: Checkout | actions/checkout@v5
passo: Python 3.14 | actions/setup-python@v6
passo: Instalar dependencias | python -m pip install -r requirements.txt
passo: Rodar o coletor | PYTHONPATH=src python -m coleta
env do coletor: {'S3_ENDPOINT_URL': '<referencia a secret>', 'S3_ACCESS_KEY': '<referencia a secret>', 'S3_SECRET_KEY': '<referencia a secret>', 'S3_REGION': 'us-east-1', 'BUCKET': 'tcg', 'GROUP_ID': '24325', 'SIGLA': 'BLK', 'USER_AGENT': 'colecao-blk/1.0', 'FORCAR_FALHA': '${{ inputs.forcar_falha }}'}
```

Suíte inteira (`.venv/bin/pytest -q`): 90 passed in 10.68s.

Não houve execução do coletor contra o bucket nem disparo do workflow nesta etapa. A falha forçada (`forcar_falha`) não foi testada localmente; ela depende do `ErroConfiguracao` já coberto por test_variavel_ausente_falha_sem_mostrar_valores e será comprovada no Actions.

### Arquivos gerados
- `.github/workflows/coleta.yml`
- `tests/unidade/test_workflow.py`
- `tests/unidade/test_evidencias.py` (pendente da T-09)
- `specs/tasks.md` (T-10 concluída com evidência do Actions pendente; nota na T-09; opção `forcar_falha`; rastreabilidade do RF-11)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Workflow com cron 17 21 * * *, workflow_dispatch com opção forcar_falha (esvazia SIGLA, valor público) para provar o RF-11, concurrency sem cancelamento, permissions contents read e Python 3.14. Credenciais só via secrets; valores públicos do .env.example no próprio workflow. Incluído o test_evidencias.py pendente da T-09. Evidência das execuções reais do Actions fica para um commit seguinte, depois dos disparos.
## 2026-11-18 — Etapa: spec v2 (camada silver)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de requisitos de dados. Escreve requisitos verificáveis, cada um com critério de aceite Dado/Quando/Então que um teste ou comando confirma. Não escreve código.

[R] Pedido
Atualize specs/spec.md para a versão 2, acrescentando a camada silver sem alterar os requisitos da v1 (preserve RF-01 a RF-12 e RNF-01 a RNF-04; continue a numeração). Atualize também a seção "Próximas versões" (gold, conversão para reais, dashboard, carteira ficam para a v3).
A silver é derivada do raw, segue o contrato comum da turma (origem: enunciado do projeto) e é lida pelos colegas. Cubra no mínimo:
- tabela colecao, em silver/colecao/group_id=24325/colecao.parquet: group_id INTEGER, nome VARCHAR, sigla VARCHAR, data_lancamento DATE, responsavel VARCHAR; valores: 24325, "SV: Black Bolt", "BLK", 2025-07-18, "Gabriel_Cabral";
- tabela produto, em silver/produto/group_id=24325/produto.parquet: product_id INTEGER, group_id INTEGER, nome VARCHAR, tipo_produto VARCHAR ("carta" ou "selado"), raridade VARCHAR, numero VARCHAR, image_url VARCHAR, url VARCHAR;
- tabela preco_diario, em silver/preco_diario/group_id=24325/data=D/preco.parquet: data DATE, product_id INTEGER, group_id INTEGER, acabamento VARCHAR, market_price DOUBLE, low_price DOUBLE, mid_price DOUBLE, high_price DOUBLE, moeda VARCHAR ("USD"), fonte VARCHAR, chave_raw VARCHAR; um registro por produto e acabamento (subTypeName do TCGCSV) por dia;
- tabela cambio_diario, em silver/cambio_diario/group_id=24325/cambio.parquet: data DATE, cotacao_compra DOUBLE, cotacao_venda DOUBLE, data_hora_cotacao TIMESTAMP, boletim VARCHAR ("Fechamento"), chave_raw VARCHAR; uma linha por dia útil com boletim de fechamento, montada a partir de todos os raw da PTAX;
- tabela cdi_diario, em silver/cdi_diario/group_id=24325/cdi.parquet: data DATE, taxa_dia DOUBLE (% ao dia, como publicada), chave_raw VARCHAR; uma linha por dia útil, sem duplicata entre as janelas sobrepostas dos raw do CDI;
- nomes e tipos das colunas mínimas são fixos; colunas extras são permitidas;
- preço ausente fica nulo, nunca zero;
- validação de cada registro por um modelo Pydantic v2 por tabela;
- registros inválidos vão para quarentena/<tabela>/group_id=24325/data=D/ com a entrada original e o motivo, e a contagem aparece no log;
- reprocessamento: um único comando apaga e reconstrói toda a silver da coleção a partir do raw; rodar duas vezes produz as mesmas linhas, sem duplicata (a silver pode ser sobrescrita; o raw nunca);
- verificação do contrato: antes de publicar, o esquema lido do Parquet (por exemplo com DESCRIBE no DuckDB) é comparado com o contrato e, se divergir, nada é publicado;
- a silver dos colegas é só lida, nunca escrita.

[E] Exemplos
### RF-13 Tabela preco_diario no contrato comum
Origem: OBJ-01, OBJ-03, OBJ-06, restrição "silver no contrato comum da turma"
- Dado o raw de products.json e prices.json de D = 2026-11-17
- Quando a silver é gerada
- Então existe silver/preco_diario/group_id=24325/data=2026-11-17/preco.parquet com exatamente as colunas mínimas do contrato, nos tipos do contrato, uma linha por product_id e acabamento, moeda "USD" e chave_raw apontando para o arquivo de prices do dia
Verificação: teste de unidade da transformação com o cassete de prices; DESCRIBE no Parquet gerado comparado com o contrato.

[A] Ajustes
- Numere a partir de RF-13 e RNF-05; cada requisito tem origem (OBJ-xx ou restrição).
- A regra para tipo_produto (carta ou selado) entra como "hipótese, validação pendente", com uma proposta inicial baseada nos campos de extendedData, a ser conferida nos dados reais.
- Produtos com raridade "Code Card" ficam na silver; a exclusão deles das perguntas é assunto da v3.
- Não escolha bibliotecas nem descreva módulos; isso é do plano.
- Atualize a tabela de rastreabilidade e a seção "Fatos, lacunas e suposições".

[T] Tipo de saída
Somente specs/spec.md. Mostre primeiro a lista dos novos requisitos (só títulos), espere minha confirmação, depois o arquivo completo das seções novas e alteradas.

[E] Extras
Leia AGENTS.md, docs/00_persona.md, docs/01_objetivos_negocio.md, specs/spec.md e os cassetes em tests/contrato/cassettes/ (para conhecer os campos reais de products e prices, sem copiar valores). Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Lista aprovada. Decisões:
a) Tabela produto: junte todos os products.json do raw e fique com a versão do raw mais recente de cada product_id, mantendo também produtos que deixaram de aparecer nos dias mais recentes (a série de preços antigos precisa encontrar o produto).
b) Preço sem produto correspondente vai para a quarentena com o motivo "produto desconhecido". Aprovado.
c) CDI repetido em vários raw: chave_raw do raw mais recente e alerta no log se o valor divergir, como hipótese. Aprovado.
d) Mantenha a sua numeração (preco_diario = RF-16).
Sobre o boletim: aceite tanto "Fechamento PTAX" quanto "Fechamento" no filtro (a Aula 03 mostrou que o rótulo muda conforme o recurso da API) e grave sempre "Fechamento".
Regra de tipo_produto como você propôs, marcada como hipótese, validação pendente. directLowPrice pode entrar como coluna extra opcional, nula quando ausente.
Pode escrever as seções novas e alteradas.
```

### Arquivos gerados
- `specs/spec.md` (versão 2: RF-13 a RF-24, RNF-05 e RNF-06; cabeçalho, "Próximas versões", rastreabilidade e "Fatos, lacunas e suposições" atualizados; RF-01 a RF-12 e RNF-01 a RNF-04 sem alteração)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovada a spec v2 da silver (RF-13 a RF-24, RNF-05 e RNF-06). Produto: versão mais recente de cada product_id, mantendo os que sumiram; preço sem produto, duplicata, tipo_produto indefinido e preço negativo vão para a quarentena; CDI repetido usa o raw mais recente, com alerta se divergir; boletim aceita "Fechamento PTAX" e "Fechamento" e grava "Fechamento"; regra de tipo_produto e rótulo fonte = "tcgcsv" como hipóteses; directLowPrice como coluna extra opcional. Reprocessamento reconstrói silver e quarentena, verificando o contrato antes de qualquer remoção.
## 2026-11-18 — Etapa: adendo da spec (proteção contra atraso do agendador: RF-12 alterado, RF-25, RF-26 e T-13)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de requisitos de dados. Escreve requisitos verificáveis com critério Dado/Quando/Então. Não escreve código.

[R] Pedido
Atualize specs/spec.md e specs/tasks.md para proteger a coleta contra atrasos do agendador.
Fato (origem: aba Actions do repositório): a execução agendada de 17/11, marcada para 21:17 UTC, começou às 02:54 UTC de 18/11 (23:54 em São Paulo), com quase 6 horas de atraso. Se o atraso passar da meia-noite de São Paulo, a coleta grava os preços do dia anterior com a data D seguinte, e a execução correta da noite encontra a chave ocupada.
1. Altere o RF-12: o agendamento roda em vários horários na mesma noite, todos entre 20h e 3h UTC (proposta: 21:17, 22:47, 00:17 e 01:47 UTC); a primeira execução grava e as seguintes registram ja_existia.
2. Crie o RF-25 Janela de coleta: o coletor só busca e grava se o instante da coleta estiver entre 20:00 UTC e 02:59 UTC (17h às 23h59 em São Paulo, depois da atualização do TCGCSV e antes da virada de D); fora da janela, não faz nenhuma chamada HTTP nem S3, registra "fora da janela" no log e sai com código 0. Inclua no RF-25 que a execução manual também respeita a janela.
3. Em specs/tasks.md, acrescente a T-13 (implementação do RF-25 no orquestrador, com testes de unidade nas bordas da janela, e os novos horários no workflow), registrando o motivo.
4. Atualize a rastreabilidade e a seção "Fatos, lacunas e suposições" (o atraso observado entra como fato; a escolha dos horários, como hipótese, validação pendente).

[E] Exemplos
Casos de borda que o RF-25 precisa citar:
  19:59 UTC -> fora da janela; 20:00 UTC -> dentro;
  02:59 UTC -> dentro (ainda 23:59 em São Paulo); 03:00 UTC -> fora (já é o dia seguinte em São Paulo).

[A] Ajustes
- Não altere os demais requisitos.
- Não escreva código nem altere o workflow nesta etapa.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Somente specs/spec.md e specs/tasks.md. Mostre as seções alteradas e novas antes de gravar e espere minha confirmação.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e .github/workflows/coleta.yml. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Respostas:
1. Aceito o RF-26: dentro da janela, o coletor faz o head da chave de cada fonte antes do GET; se a chave existe, não faz a chamada HTTP e registra ja_existia, com status, bytes e sha256 vazios no log. A implementação entra na T-13. Acrescente o RF-26 à spec, à rastreabilidade e aos testes da T-13 (por exemplo: test_chave_existente_nao_faz_get).
2. Confirmo a cláusula da configuração antes da janela no RF-25.
3. Atualize também o specs/plan.md agora (horários do cron, janela e head antes do GET), para os documentos não se contradizerem antes do código.
4. Mantenha o título do tasks.md e só acrescente a T-13.
Pode gravar spec.md, tasks.md e plan.md, acrescentar o prompt em docs/prompts.md e parar. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-12 alterado; RF-25 e RF-26 novos; rastreabilidade; fatos e hipótese dos horários; a suposição da v1 sobre D no mesmo dia civil em UTC foi substituída por fato)
- `specs/tasks.md` (T-13 com motivo; rastreabilidade do RF-12, RF-25 e RF-26)
- `specs/plan.md` (diagramas, quatro crons, janela no orquestrador, head antes do GET, notas)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovados o RF-12 alterado (quatro horários entre 20h e 3h UTC), o RF-25 (janela de coleta de 20:00 a 02:59 UTC, com a configuração lida antes da janela) e o novo RF-26 (head da chave antes do GET, sem chamada HTTP quando a chave existe). Motivo: atraso de quase 6 h na execução agendada de 17/11. Plano atualizado junto, antes do código; implementação na T-13.
## 2026-11-18 — Etapa: implementação da T-13 (janela de coleta, head antes do GET e horários múltiplos)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-13 de specs/tasks.md (RF-12, RF-25, RF-26). Siga esta ordem:
1. mostre o plano: arquivos, mudanças no orquestrador e no workflow, testes novos e alterados e comandos de verificação; espere minha confirmação;
2. escreva primeiro os testes novos, rode e mostre que falham pelo motivo esperado (comportamento ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem, sem quebrar os testes existentes;
4. rode a verificação da tarefa, os testes de integração e o pytest inteiro e mostre a saída real;
5. marque a T-13 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Comportamento esperado:
  instante 19:59 UTC -> "fora da janela", nenhuma chamada HTTP nem S3, código 0;
  instante 20:00 UTC e 02:59 UTC -> coleta normal, com D no fuso de São Paulo;
  instante 03:00 UTC -> "fora da janela", código 0;
  configuração inválida às 15:00 UTC -> código diferente de zero, sem chamadas (a falha forçada do RF-11 continua funcionando a qualquer hora);
  chave já existente dentro da janela -> head encontra a chave, nenhum GET, resultado ja_existia;
  workflow com os quatro crons 17 21, 47 22, 17 0 e 47 1, todos em UTC, mais workflow_dispatch.
Commit proposto: feat(T-13): janela de coleta, head antes do get e horarios multiplos [RF-12, RF-25, RF-26]

[A] Ajustes
- Faça só a T-13.
- O head do gravador antes do put continua existindo (proteção dupla contra sobrescrita).
- Os testes de integração com Testcontainers precisam continuar passando; ajuste o relógio dos testes existentes para dentro da janela, se for preciso.
- Não rode o coletor contra o bucket e não dispare o workflow.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos alterados, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, .github/workflows/coleta.yml, os módulos em src/coleta/ e os testes em tests/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2

Aprovação do plano pela interface do modo de plano, sem texto adicional.

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_orquestrador.py tests/unidade/test_workflow.py -q --tb=line`): 8 failed, 16 passed in 0.27s. Todas as falhas são de asserção sobre comportamento ausente (nenhum ImportError):

```text
FAILED tests/unidade/test_orquestrador.py::test_saida_diferente_de_zero_com_erro_em_uma_fonte   (0 heads de prices; esperado 1)
FAILED tests/unidade/test_orquestrador.py::test_19h59_utc_fora_da_janela_sem_http_nem_s3        (4 GETs; esperado nenhum)
FAILED tests/unidade/test_orquestrador.py::test_03h00_utc_fora_da_janela_sem_http_nem_s3        (4 GETs; esperado nenhum)
FAILED tests/unidade/test_orquestrador.py::test_fora_da_janela_loga_e_sai_com_zero              (resumo de coleta; esperado "fora da janela")
FAILED tests/unidade/test_orquestrador.py::test_chave_existente_nao_faz_get                     (4 GETs; esperado nenhum)
FAILED tests/unidade/test_orquestrador.py::test_chave_ausente_faz_get_e_grava                   (1 head por fonte; esperado 2)
FAILED tests/unidade/test_orquestrador.py::test_falha_no_head_vira_erro_sem_get                 (4 GETs; esperado nenhum)
FAILED tests/unidade/test_workflow.py::test_workflow_tem_quatro_crons_entre_20h_e_3h_utc        (só o cron 17 21)
```

Os testes test_20h00_utc_dentro_da_janela, test_02h59_utc_dentro_da_janela_com_d_do_dia_anterior_em_utc e test_config_invalida_fora_da_janela_sai_com_erro já passavam antes: são testes de regressão do comportamento que precisa continuar valendo.

Depois da implementação:

```text
pytest tests/unidade/test_orquestrador.py tests/unidade/test_gravador.py tests/unidade/test_workflow.py -q
35 passed in 0.56s
pytest -m "not integracao and not vcr" -q
87 passed, 12 deselected in 1.26s
pytest -m integracao -q
5 passed, 94 deselected in 10.34s
pytest -q
99 passed in 3.46s
```

O teste de integração test_coleta_completa_duas_vezes_com_minio usa 21:17 UTC, já dentro da janela, e passou sem ajuste de relógio; na segunda execução não há GET e as 4 fontes ficam ja_existia.

### Arquivos gerados
- `src/coleta/gravador.py` (`consultar_chave`, reaproveitada no head antes do put)
- `src/coleta/orquestrador.py` (`dentro_da_janela`, checagem da janela depois da config e antes de criar clientes, head antes do GET)
- `.github/workflows/coleta.yml` (quatro crons: 17 21, 47 22, 17 0 e 47 1 UTC)
- `tests/unidade/test_orquestrador.py` (9 testes novos, `erro_head` no S3Falso, ajuste em test_saida_diferente_de_zero_com_erro_em_uma_fonte)
- `tests/unidade/test_workflow.py` (test_workflow_tem_quatro_crons_entre_20h_e_3h_utc no lugar de test_workflow_tem_cron_17_21_e_dispatch)
- `specs/tasks.md` (T-13 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado em modo plan e executado com aprovação manual. Janela de 20:00 a 02:59 UTC no orquestrador, com configuração lida antes; consultar_chave reaproveitada pelo gravador; head antes do GET sem chamada HTTP quando a chave existe, mantendo o head antes do put (proteção dupla); quatro crons no workflow. Testes novos falharam antes pelo motivo esperado e passaram depois; integração e suíte inteira passando.
## 2026-11-18 — Etapa: plano e tarefas da camada silver (T-14 a T-27)

### Prompt 1 (literal)

```text
[C] Personagem
Você é arquiteto de software de dados e líder técnico. Justifica cada escolha técnica com um requisito e quebra o trabalho em tarefas pequenas, cada uma provada por um teste. Não escreve código nesta etapa.

[R] Pedido
Atualize specs/plan.md e specs/tasks.md para cobrir a camada silver da spec v2 (RF-13 a RF-24, RNF-05 e RNF-06), sem alterar o que já existe da coleta.
1. No specs/plan.md, acrescente:
   - diagrama C4 de contêineres e componentes em Mermaid da silver: leitura do raw (só leitura), transformações por tabela, validação Pydantic, quarentena, escrita do Parquet, verificação do contrato, publicação e CLI;
   - tabela de escolhas técnicas (escolha, alternativa descartada, requisito). Escolhas já decididas: Pydantic v2 para os modelos; DuckDB para escrever o Parquet localmente e ler o esquema com DESCRIBE (o mesmo motor da gold, Aula 04); boto3 para ler o raw e para publicar, de modo que a guarda de chaves do RNF-05 roda antes de cada put ou delete; arquivos da quarentena em JSON Lines com nome determinístico por tabela e data, para o reprocessamento sobrescrever sem duplicar;
   - onde a silver roda: comando próprio (por exemplo, python -m silver), separado do coletor, e um passo no workflow depois da coleta, que não pode fazer a coleta falhar nem gravar no raw (a decisão de rodar no workflow é uma tarefa própria no fim);
   - resposta às lacunas da spec v2 (nome e formato dos arquivos da quarentena; silver junto ou separada da coleta).
2. No specs/tasks.md, acrescente as tarefas da silver a partir da T-14, em ordem, cada uma com requisitos, arquivos, teste que a prova, comando e dependências. Sugestão de sequência:
   T-14 dependências novas (pydantic, duckdb) e modelos Pydantic das cinco tabelas;
   T-15 leitura do raw da coleção (listar e baixar, só leitura);
   T-16 tabela produto e regra de tipo_produto;
   T-17 tabela preco_diario, com preço nulo e quarentena de produto desconhecido e duplicata;
   T-18 tabela cambio_diario;
   T-19 tabela cdi_diario, com alerta de divergência;
   T-20 tabela colecao;
   T-21 quarentena em JSON Lines;
   T-22 escrita do Parquet e verificação do contrato;
   T-23 publicação com guarda do RNF-05 e reprocessamento completo;
   T-24 CLI e log da silver;
   T-25 integração com Testcontainers (idempotência e silver de outro group_id intocada);
   T-26 primeira geração real, conferência manual dos selados e evidência;
   T-27 passo da silver no workflow.
   Ajuste a sequência se encontrar motivo, explicando.

[E] Exemplos
## T-17 Tabela preco_diario
- Requisitos: RF-16, RF-19, RF-21
- Arquivos: src/silver/preco_diario.py, tests/unidade/test_silver_preco_diario.py
- Teste: test_preco_nulo_continua_nulo; test_produto_desconhecido_vai_para_quarentena; test_duplicata_vai_para_quarentena
- Comando: pytest tests/unidade/test_silver_preco_diario.py -q
- Depende de: T-14, T-16

[A] Ajustes
- Toda escolha do plano aponta para um RF ou RNF existente; nada sem requisito.
- Testes de unidade sem rede e sem Docker; os cassetes de products, prices, PTAX e CDI podem servir de entrada.
- Cada tarefa cabe em cerca de 30 minutos; cada requisito da v2 aparece em pelo menos uma tarefa (tabela final requisito → tarefa → teste).
- Os nomes dos diagramas são os mesmos do texto; Mermaid sem ponto e vírgula nos rótulos.
- Não escreva código.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Somente specs/plan.md e specs/tasks.md. Mostre primeiro a lista de tarefas (títulos e requisitos) e a tabela de escolhas, espere minha confirmação, depois grave.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, requirements.txt e os cassetes em tests/contrato/cassettes/. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Lista e tabela aprovadas, incluindo os ajustes na T-14 e o uso dos cassetes como entrada dos testes.
Conflito RF-21 x RF-24: aprovada a sua proposta. gerado_em continua sendo a data real da geração, e a comparação de idempotência considera todos os campos da quarentena, exceto gerado_em. Registre essa regra no plano, no teste da T-25 e acrescente uma nota no RF-24 de specs/spec.md esclarecendo isso, para a spec não contradizer o teste.
Pode gravar specs/plan.md, specs/tasks.md e a nota em specs/spec.md, acrescentar o prompt em docs/prompts.md e parar. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/plan.md` (seção "Camada silver (spec v2)": diagrama C4, escolhas técnicas, onde a silver roda, lacunas e ordem das tarefas)
- `specs/tasks.md` (T-14 a T-27 e rastreabilidade da silver)
- `specs/spec.md` (nota no RF-24 sobre gerado_em na comparação de idempotência)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovados o plano e as tarefas da silver (T-14 a T-27). Contrato num dicionário único usado na criação e na verificação; DuckDB grava o Parquet localmente; boto3 lê o raw e publica, com a guarda do RNF-05 antes de cada put e delete; quarentena em registros.jsonl por tabela e data; gerar e verificar tudo antes de apagar; job silver separado no workflow. Conflito RF-21 x RF-24 resolvido: gerado_em é a data real da geração e fica fora da comparação de idempotência, com nota no RF-24.
## 2026-11-18 — Etapa: implementação da T-14 (dependências, contrato e modelos Pydantic da silver)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-14 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: dependências novas com versões fixadas, arquivos, o dicionário do contrato, os modelos, a estrutura de registro rejeitado e o comando de verificação; espere minha confirmação;
2. instale as dependências novas no .venv e confirme que importam no Python 3.14;
3. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (módulo ainda inexistente, e não falta de dependência);
4. implemente o mínimo para os testes passarem;
5. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
6. marque a T-14 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  o contrato tem exatamente as cinco tabelas e as colunas mínimas com os tipos da spec v2;
  para cada modelo: um registro válido passa e um inválido é recusado por cada regra do RF-20 (chave nula, group_id diferente de 24325, moeda diferente de "USD", boletim diferente de "Fechamento", tipo_produto fora de carta/selado, preço negativo);
  preço nulo é aceito (RF-19);
  o registro rejeitado guarda a entrada original, o motivo e a chave do raw.
Commit proposto: feat(T-14): contrato e modelos pydantic da silver [RF-20, RF-23]

[A] Ajustes
- Faça só a T-14; nenhuma transformação de dados nesta tarefa.
- Pydantic somente na API v2 (BaseModel, Field, field_validator, model_validator, ConfigDict, model_validate, model_dump); nada de validator, parse_obj ou .dict().
- Se o duckdb ou o pydantic não instalarem no Python 3.14, pare e me mostre o erro antes de tentar outra versão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e requirements.txt antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado, com as três decisões: duckdb==1.5.6 por compatibilidade com o Python 3.14, image_url e url anuláveis e strict=True nos modelos. Pode seguir.
```

### Saída dos testes

Instalação (`.venv/bin/pip install -q -r requirements.txt`) e importação: `3.14.2 2.14.3 1.5.6` (Python, pydantic, duckdb). A duckdb 2.0.0 não foi usada por não ter wheel para Python 3.14 (só cp311 e cp312 no PyPI).

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_modelos.py -q`):

```text
tests/unidade/test_silver_modelos.py:10: in <module>
    from silver.contrato import CHAVES, COLUNAS_EXTRAS, CONTRATO
E   ModuleNotFoundError: No module named 'silver'
ERROR tests/unidade/test_silver_modelos.py
1 error in 0.17s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_modelos.py -q
40 passed in 0.18s
.venv/bin/pytest -q
139 passed in 4.01s
```

Busca por API v1 do Pydantic (`parse_obj`, `@validator`, `.dict(`) em `src/silver` e no teste: nenhuma ocorrência.

### Arquivos gerados
- `requirements.txt` (pydantic==2.14.3, duckdb==1.5.6)
- `src/silver/__init__.py`
- `src/silver/contrato.py` (CONTRATO, COLUNAS_EXTRAS, CHAVES)
- `src/silver/modelos.py` (cinco modelos Pydantic v2, Rejeitado, validar)
- `tests/unidade/test_silver_modelos.py`
- `specs/tasks.md` (T-14 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. pydantic==2.14.3 e duckdb==1.5.6 (a 2.0.0 não tem wheel para Python 3.14). Contrato da turma num dicionário único com as cinco tabelas, colunas extras e chaves; um modelo Pydantic v2 por tabela com strict=True e extra="forbid", cobrindo as regras do RF-20; image_url e url anuláveis; preço nulo aceito. Registro rejeitado com entrada original, motivo determinístico e chave do raw. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: implementação da T-15 (leitura do raw da coleção, só leitura)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-15 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, o helper que lê o corpo dos cassetes para os testes e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-15 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso em memória):
  com raw de 17/11 e 18/11 para as quatro fontes, a leitura devolve, por fonte, a lista de (D, chave, bytes) em ordem de data;
  objetos de outro group_id (por exemplo raw/tcgplayer/group_id=24269/...) nunca são listados nem baixados;
  nenhuma chamada de put, delete ou copy é feita pela leitura;
  listagem com mais de uma página (continuation token) é lida por inteiro;
  chave fora do padrão data=AAAA-MM-DD é ignorada e aparece no log como aviso;
  o helper dos testes devolve o corpo dos cassetes de products, prices, PTAX e CDI como bytes, sem rede.
Commit proposto: feat(T-15): leitura do raw da colecao [RNF-06, RF-14, RF-17, RF-18]

[A] Ajustes
- Faça só a T-15; nenhuma transformação de dados.
- A leitura usa só os prefixos raw/<fonte>/group_id=24325/ e reaproveita carregar_config e criar_cliente_s3 do pacote coleta.
- Bytes lidos sem decodificar.
- Sem rede nos testes. Não leia nem imprima o .env. Não acesse o bucket real.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/coleta/ e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Pode seguir.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_raw.py -q`):

```text
tests/unidade/test_silver_raw.py:14: in <module>
    from silver.raw import ErroLeituraRaw, ObjetoRaw, cliente_de_leitura, ler_colecao, ler_fonte, listar_chaves
E   ModuleNotFoundError: No module named 'silver.raw'
ERROR tests/unidade/test_silver_raw.py
1 error in 0.20s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_raw.py -q
10 passed in 1.09s
.venv/bin/pytest -q
149 passed in 4.83s
```

### Arquivos gerados
- `src/silver/raw.py` (ObjetoRaw, ErroLeituraRaw, prefixo_raw, listar_chaves, ler_fonte, ler_colecao, cliente_de_leitura)
- `tests/unidade/cassetes.py` (helper corpo_do_cassete, sem rede)
- `tests/unidade/test_silver_raw.py`
- `specs/tasks.md` (T-15 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Leitura do raw só nos prefixos raw/<fonte>/group_id=24325/, com paginação completa, bytes sem decodificar e nenhuma escrita; objetos de outros group_id nunca listados nem baixados; chaves fora do padrão ignoradas com aviso. Helper de testes lê os corpos dos cassetes sem rede. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: ajuste da spec antes da T-16 (novos critérios do RF-14 e motivos do RF-21)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-16 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, como cada campo do products.json vira coluna da tabela produto, a regra de tipo_produto e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-16 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  com o cassete de products como entrada: uma linha por product_id, todos validados pelo modelo Produto, nenhum rejeitado inesperado;
  extendedData com Number, Rarity e Card Type -> tipo_produto "carta", com raridade e numero preenchidos;
  extendedData só com Rarity (Code Card) -> "carta", com numero nulo;
  extendedData sem Rarity nem Number -> "selado", com raridade e numero nulos;
  extendedData com Number e sem Rarity -> rejeitado com o motivo "tipo_produto indefinido";
  dois raw sintéticos de datas diferentes: produto alterado fica com a versão mais recente; produto ausente no raw mais recente continua com a versão do último raw em que apareceu;
  a saída vem ordenada por product_id;
  cada rejeitado guarda a entrada original, o motivo e a chave do raw de origem.
Commit proposto: feat(T-16): tabela produto e regra de tipo_produto [RF-14, RF-15, RF-21]

[A] Ajustes
- Faça só a T-16; a gravação da quarentena é da T-21 e a escrita do Parquet é da T-22.
- A transformação recebe os objetos do raw (saída da T-15) e devolve os registros válidos e os rejeitados; é função pura, sem S3.
- Conversões de tipo explícitas antes do modelo (strict=True).
- A regra de tipo_produto continua marcada como "hipótese, validação pendente" no código.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou, quantas cartas e quantos selados saíram do cassete e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Decisões: 1) aprovada, siga o RF-14 ao pé da letra; 3) aprovada.
Sobre a decisão 2 e o caso do raw com formato inesperado: são regras novas, que ainda não estão na spec. Antes do código, edite apenas specs/spec.md e acrescente ao RF-14 três critérios:
- produto com o mesmo productId duas vezes no mesmo raw: as duas ocorrências vão para a quarentena com o motivo "duplicata";
- raw de products que não é JSON válido ou não tem "results" como lista: vira um único registro na quarentena com o motivo "formato inesperado", com o corpo do raw como entrada;
- se a versão mais recente de um produto for inválida, ela vai para a quarentena e não se volta para uma versão antiga; os preços desse produto seguem a regra "produto desconhecido" do RF-16.
Atualize também a lista de motivos do RF-21. Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Eu faço o commit da spec e depois peço a implementação. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-14: três critérios novos e verificação ampliada; RF-21: motivo "formato inesperado" e referência ao RF-14 na lista de motivos)
- `docs/prompts.md` (esta entrada)

A implementação da T-16 fica para depois do commit da spec; o plano da T-16 já mostrado continua valendo, com as decisões 1 e 3 aprovadas e a 2 coberta pelo novo critério do RF-14.

### Decisão humana
Regras novas encontradas no plano da T-16 (duplicata no mesmo raw, raw com formato inesperado e versão mais recente inválida) acrescentadas ao RF-14 e ao RF-21 antes do código, mantendo a ordem spec antes de implementação.
## 2026-11-18 — Etapa: implementação da T-16 (tabela produto e regra de tipo_produto)

O prompt 1 desta etapa está registrado na entrada anterior ("ajuste da spec antes da T-16").

### Prompt 3 (literal)

```text
Spec commitada. Pode implementar a T-16 conforme o plano aprovado, com as três regras novas do RF-14.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_produto.py -q`):

```text
tests/unidade/test_silver_produto.py:13: in <module>
    from silver.modelos import Produto, Rejeitado, Resultado
E   ImportError: cannot import name 'Resultado' from 'silver.modelos'
ERROR tests/unidade/test_silver_produto.py
1 error in 0.31s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_produto.py -q
27 passed in 1.22s
.venv/bin/pytest -q
176 passed in 5.86s
```

Com o cassete de products como entrada: 358 produtos, 331 cartas (7 delas Code Cards, com numero nulo), 27 selados e nenhum rejeitado.

### Arquivos gerados
- `src/silver/produto.py` (tipo_produto, transformar_produtos)
- `src/silver/modelos.py` (dataclass Resultado)
- `tests/unidade/test_silver_produto.py`
- `specs/tasks.md` (T-16 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Tabela produto como função pura sobre o raw: versão mais recente de cada product_id, mantendo os que sumiram, sem voltar para versão antiga se a mais recente for inválida; tipo_produto "carta" com Rarity e "selado" sem Rarity nem Number (hipótese); Number sem Rarity, duplicata e formato inesperado vão para rejeitados. Cassete: 331 cartas (7 Code Cards) e 27 selados. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: ajuste da spec antes da T-17 (formato inesperado geral, precedência dos motivos e contagem de duplicata)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-17 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, como cada campo do prices.json vira coluna da preco_diario e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec (por exemplo, raw de prices em formato inesperado), liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-17 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  com os cassetes de products e prices como entrada: uma linha por product_id e acabamento, data = D do raw, moeda "USD", fonte "tcgcsv", chave_raw = chave do prices.json do dia;
  marketPrice, lowPrice, midPrice, highPrice e directLowPrice nulos ou ausentes continuam nulos, nunca zero (RF-19);
  preço inteiro na fonte vira float explicitamente antes do modelo;
  preço de product_id que não existe na tabela produto -> rejeitado com o motivo "produto desconhecido";
  segundo registro com o mesmo product_id e acabamento no mesmo D -> rejeitado com o motivo "duplicata", conforme o RF-16;
  preço negativo -> rejeitado pelo modelo;
  raw de dois dias diferentes geram linhas separadas por D;
  saída ordenada por data, product_id e acabamento.
Commit proposto: feat(T-17): tabela preco_diario [RF-16, RF-19, RF-21]

[A] Ajustes
- Faça só a T-17; a gravação da quarentena é da T-21 e a escrita do Parquet é da T-22.
- Função pura sobre os objetos do raw (T-15) e os produtos válidos (T-16), sem S3.
- Siga o RF-16 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou, quantas linhas de preço e quantos rejeitados saíram do cassete e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-17 aprovado. As três regras fora da spec também estão aprovadas. Antes do código, edite apenas specs/spec.md:
- No RF-21, acrescente uma regra geral: qualquer raw da coleção (products, prices, PTAX ou CDI) que não seja JSON válido ou não tenha a estrutura esperada (results como lista no TCGCSV, value como lista na PTAX, lista de objetos no CDI) vira um único registro na quarentena com o motivo "formato inesperado", com o corpo do raw como entrada, e os demais raw seguem normalmente. Ajuste o RF-14 para citar essa regra geral, em vez de repeti-la.
- No RF-21, acrescente a precedência dos motivos quando houver mais de um: primeiro "duplicata", depois "produto desconhecido", depois as recusas do modelo (RF-20).
- No RF-16, acrescente que, na contagem de duplicata, o primeiro registro do par (product_id, acabamento) no dia conta mesmo que seja inválido; o segundo e os seguintes são "duplicata".
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-14 cita a regra geral; RF-16 com a contagem de duplicata; RF-21 com a regra geral de formato inesperado, a precedência dos motivos e a verificação ampliada)
- `docs/prompts.md` (esta entrada)

A implementação da T-17 fica para depois do commit da spec; o plano já mostrado continua valendo, com as regras 1 a 3 agora na spec.

### Decisão humana
Regras encontradas no plano da T-17 escritas na spec antes do código: formato inesperado como regra geral do RF-21 para as quatro fontes (já cobrindo câmbio e CDI), precedência dos motivos (duplicata, produto desconhecido, modelo) e contagem de duplicata a partir do primeiro registro, mesmo inválido.
## 2026-11-18 — Etapa: implementação da T-17 (tabela preco_diario)

Os prompts 1 e 2 desta etapa estão registrados na entrada anterior ("ajuste da spec antes da T-17").

### Prompt 3 (literal)

```text
Spec commitada. Pode implementar a T-17 conforme o plano aprovado, incluindo as três regras agora escritas na spec.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_preco_diario.py -q`):

```text
tests/unidade/test_silver_preco_diario.py:13: in <module>
    from silver.preco_diario import transformar_precos
E   ModuleNotFoundError: No module named 'silver.preco_diario'
ERROR tests/unidade/test_silver_preco_diario.py
1 error in 0.34s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_preco_diario.py tests/unidade/test_silver_produto.py -q
50 passed in 2.04s
.venv/bin/pytest tests/unidade/test_silver_preco_diario.py -q
23 passed in 1.12s
.venv/bin/pytest -q
199 passed in 6.42s
```

Com os cassetes de products e prices como entrada: 437 linhas de preço, 0 rejeitados; directLowPrice nulo em 247 linhas e nenhum preço nulo virou zero.

### Arquivos gerados
- `src/silver/preco_diario.py` (transformar_precos)
- `src/silver/conversao.py` (inteiro, decimal, results_do_tcgcsv, corpo_como_texto)
- `src/silver/produto.py` (passa a usar as conversões de `conversao.py`, sem mudança de comportamento)
- `tests/unidade/test_silver_preco_diario.py`
- `specs/tasks.md` (T-17 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. preco_diario como função pura sobre o raw de prices e os produtos válidos: uma linha por product_id e acabamento por D, moeda USD, fonte tcgcsv, preços nulos continuam nulos e inteiros viram float de forma explícita; produto desconhecido e duplicata (a partir do segundo registro) vão para rejeitados, com a precedência da spec. Conversões movidas para silver/conversao.py sem mudar o comportamento. Cassete: 437 linhas e nenhum rejeitado. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: ajuste da spec antes da T-18 (duplicata no câmbio, item fora do formato e precedência completa)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-18 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, como cada campo da PTAX vira coluna da cambio_diario e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec (por exemplo, a mesma data de fechamento aparecendo em dois raw diferentes), liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-18 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  cassete da PTAX de dia útil (13/11) -> uma linha, boletim "Fechamento", cotacao_compra e cotacao_venda como float, data_hora_cotacao como datetime e data igual à data dessa cotação;
  boletins de abertura e intermediários são descartados, sem ir para a quarentena, e contados para o log;
  rótulo "Fechamento" (sem "PTAX") também é aceito e gravado como "Fechamento";
  cassete do sábado (14/11, lista vazia) -> nenhuma linha e nenhum rejeitado;
  raw em formato inesperado -> um único rejeitado "formato inesperado", e os outros raw seguem (regra geral do RF-21);
  raw de vários dias -> uma linha por dia útil, ordenada por data;
  chave_raw aponta para o cotacao.json de origem.
Commit proposto: feat(T-18): tabela cambio_diario [RF-17, RF-21]

[A] Ajustes
- Faça só a T-18; a gravação da quarentena é da T-21 e a escrita do Parquet é da T-22.
- Função pura sobre os objetos do raw da PTAX (T-15), sem S3.
- Conversões explícitas antes do modelo (strict=True); reaproveite silver/conversao.py.
- Siga o RF-17 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou, quantas linhas e quantos descartados saíram dos cassetes e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-18 aprovado, e as duas regras também. Antes do código, edite apenas specs/spec.md:
- No RF-17, acrescente: se a mesma data de fechamento aparecer em mais de um boletim (no mesmo raw ou em raw diferentes), o primeiro pela ordem (data do raw, posição no raw) fica e os seguintes vão para a quarentena com o motivo "duplicata", com a precedência do RF-21.
- No RF-21, generalize a regra de formato inesperado também para os itens: um item da lista de qualquer fonte (results do TCGCSV, value da PTAX, lista do CDI) que não seja um objeto vai para a quarentena com o motivo "formato inesperado", com o próprio item como entrada, e o resto do raw segue.
- No RF-21, complete a precedência dos motivos: "duplicata", depois "produto desconhecido" ou "tipo_produto indefinido" (cada um só existe na sua tabela), depois as recusas do modelo (RF-20).
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-17: duplicata de data de fechamento; RF-21: item que não é objeto vira "formato inesperado" e precedência completa dos motivos)
- `docs/prompts.md` (esta entrada)

Observação do agente: a regra do item que não é objeto vale também para products e prices, já implementados na T-16 e na T-17. Hoje esse item vai para o modelo como objeto vazio e é recusado com o motivo do modelo (por exemplo, "product_id: int_type"), não "formato inesperado". O ajuste do código da T-16 e da T-17 fica pendente de decisão.

### Decisão humana
Regras encontradas no plano da T-18 escritas na spec antes do código: duplicata de data de fechamento (fica o primeiro), item que não é objeto vira formato inesperado em qualquer fonte, e precedência completa dos motivos incluindo tipo_produto indefinido. Generalizadas para cobrir também o CDI da T-19.
## 2026-11-18 — Etapa: implementação da T-18 (tabela cambio_diario)

Os prompts 1 e 2 desta etapa estão registrados na entrada anterior ("ajuste da spec antes da T-18").

### Prompt 3 (literal)

```text
Spec commitada. Pode implementar a T-18 conforme o plano aprovado, incluindo as duas regras agora escritas na spec.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_cambio_diario.py -q`):

```text
tests/unidade/test_silver_cambio_diario.py:12: in <module>
    from silver.cambio_diario import transformar_cambio
E   ModuleNotFoundError: No module named 'silver.cambio_diario'
ERROR tests/unidade/test_silver_cambio_diario.py
1 error in 0.22s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_cambio_diario.py -q
24 passed in 0.40s
.venv/bin/pytest -q
223 passed in 7.24s
```

Cassete de dia útil (13/11/2026): 1 linha (boletim "Fechamento"), 4 descartados (abertura e 3 intermediários), 0 rejeitados. Cassete de sábado (14/11/2026): 0 linhas, 0 descartados, 0 rejeitados.

### Arquivos gerados
- `src/silver/cambio_diario.py` (transformar_cambio)
- `src/silver/conversao.py` (data_hora, value_da_ptax; leitura do JSON compartilhada com results_do_tcgcsv)
- `src/silver/modelos.py` (Resultado.descartados, padrão 0)
- `tests/unidade/test_silver_cambio_diario.py`
- `specs/tasks.md` (T-18 concluída)
- `docs/prompts.md` (esta entrada)

Pendências da decisão humana (apontadas na etapa anterior, sem mudança nesta tarefa): o item que não é objeto em products e prices (T-16 e T-17) ainda vai para o modelo em vez de "formato inesperado"; e a regra geral do RF-21 ainda diz "lista de objetos no CDI".

### Decisão humana
Plano aprovado. cambio_diario como função pura sobre os raw da PTAX: só boletins de fechamento ("Fechamento PTAX" ou "Fechamento"), gravados como "Fechamento"; demais boletins descartados e contados; lista vazia não gera linha; data e data_hora_cotacao convertidas explicitamente, sem fuso, como a fonte publica. Resultado ganhou a contagem de descartados para o log. Cassetes: 1 linha e 4 descartados no dia útil, nada no sábado. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: ajuste da spec (raw do CDI no formato inesperado do RF-21)

### Prompt (literal)

```text
Decisão 2: aprovada. Edite apenas specs/spec.md: na regra geral de formato inesperado do RF-21, troque "lista de objetos no CDI" por "lista no CDI", deixando claro que o raw do CDI só é inválido quando o topo não for uma lista; itens que não são objetos seguem a regra de item. Acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-21: "lista no CDI"; o raw do CDI só é inválido quando o topo não é uma lista, e itens que não são objetos seguem a regra de item)
- `docs/prompts.md` (esta entrada)

Pendente de decisão humana: o ajuste de products e prices (T-16 e T-17) para a regra do item que não é objeto.

### Decisão humana
Aprovado: o raw do CDI só é inválido quando o topo não é uma lista; itens que não são objetos seguem a regra de item do RF-21.
## 2026-11-18 — Etapa: correção de products e prices (item que não é objeto, RF-21)

### Prompt (literal)

```text
Decisão 1: corrija em uma tarefa de correção separada, sem mexer no cambio_diario nem adiantar a T-19. Em silver/produto.py e silver/preco_diario.py, um item de results que não seja objeto passa a ir para a quarentena com o motivo "formato inesperado" e o próprio item como entrada, sem entrar na contagem de duplicata, e o resto do raw segue (RF-21). Escreva primeiro um teste em cada transformação, mostre que falha, corrija, rode os testes da silver e o pytest inteiro e mostre a saída real. Registre em docs/prompts.md e em specs/tasks.md (nota nas T-16 e T-17). Proponha a mensagem de commit e pare. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da correção (`.venv/bin/pytest tests/unidade/test_silver_produto.py tests/unidade/test_silver_preco_diario.py -q -k "nao_e_objeto" --tb=line`): 8 failed, 50 deselected in 0.48s. Os 8 falham por asserção sobre o Rejeitado (comportamento antigo), por exemplo:

```text
At index 0 diff: Rejeitado(tabela='preco_diario', motivo='produto desconhecido', ..., entrada=[1, 2]) != Rejeitado(tabela='preco_diario', motivo='formato inesperado', ..., entrada=[1, 2])
```

Depois da correção:

```text
.venv/bin/pytest tests/unidade/test_silver_produto.py tests/unidade/test_silver_preco_diario.py -q
58 passed in 2.53s
.venv/bin/pytest tests/unidade -q -k silver
132 passed, 87 deselected in 3.04s
.venv/bin/pytest -q
231 passed in 7.15s
```

### Arquivos gerados
- `src/silver/produto.py` (item que não é objeto vira "formato inesperado" antes de qualquer outra regra)
- `src/silver/preco_diario.py` (idem, fora da contagem de duplicata)
- `tests/unidade/test_silver_produto.py` e `tests/unidade/test_silver_preco_diario.py` (um teste parametrizado em cada)
- `specs/tasks.md` (nota nas T-16 e T-17)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Correção aprovada em commit próprio, com a regra do RF-21 já commitada antes: em products e prices, item que não é objeto vai para a quarentena como formato inesperado, fora da contagem de duplicata. Testes falharam antes e passaram depois.
## 2026-11-18 — Etapa: ajuste da spec antes da T-19 (repetição de datas e alerta do CDI)

### Prompt 1 (literal, como recebido; o texto chegou cortado na seção [T])

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-19 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, como cada campo do CDI vira coluna da cdi_diario, como o alerta de divergência chega ao log e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-19 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  cassete do CDI (janela de 03/11 a 13/11) -> uma linha por dia útil publicado, data convertida de DD/MM/AAAA para date, taxa_dia convertida de texto para float sem mudança de unidade;
  dois raw sintéticos com janelas sobrepostas -> nenhuma data repetida, e a chave_raw de cada data aponta para o raw de data mais recente que a contém;
  a mesma data com valores diferentes em dois raw -> alerta "alerta: cdi divergente" com a data, disponível para o log do RF-22;
  topo do raw que não é lista -> um único rejeitado "formato inesperado"; item que não é objeto -> rejeitado "formato inesperado" só para aquele item, e o resto segue (RF-21);
  valor que não converte para número -> recusado pelo modelo;
  saída ordenada por data.
Commit proposto: feat(T-19): tabela cdi_diario [RF-18, RF-21]

[A] Ajustes
- Faça só a T-19; a gravação da quarentena é da T-21 e a escrita do Parquet é da T-22.
- Função pura sobre os objetos do raw do CDI (T-15), sem S3.
- Conversões explícitas antes do modelo (strict=True); reaproveite silver/conversao.py.
- Siga o RF-18 e o RF-21 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um
```

### Prompt 2 (literal)

```text
Plano da T-19 aprovado, e as quatro regras também. Antes do código, edite apenas specs/spec.md, no RF-18:
1. quando a mesma data aparece em vários raw, o valor da linha também vem do raw de data mais recente; as ocorrências dos raw mais antigos não vão para a quarentena e só servem para a comparação do alerta;
2. se a ocorrência mais recente for inválida, ela vai para a quarentena e não se volta para uma mais antiga (mesma regra do RF-14);
3. o alerta de divergência compara os números já convertidos, só entre ocorrências válidas;
4. a mesma data duas vezes no mesmo raw: a primeira conta e as seguintes vão para a quarentena como "duplicata", com a precedência do RF-21; repetição entre raw diferentes não é duplicata.
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (RF-18: valor do raw mais recente, sem volta para ocorrência antiga, comparação do alerta entre números válidos e duplicata só dentro do mesmo raw)
- `docs/prompts.md` (esta entrada)

A implementação da T-19 fica para depois do commit da spec; o plano já mostrado continua valendo.

### Decisão humana
Regras encontradas no plano da T-19 escritas no RF-18 antes do código: valor vem do raw mais recente, sem voltar para ocorrência antiga se a mais recente for inválida; alerta de divergência compara números convertidos de ocorrências válidas; data repetida no mesmo raw é duplicata, e entre raw diferentes é sobreposição de janelas.
## 2026-11-18 — Etapa: implementação da T-19 (tabela cdi_diario com alerta de divergência)

Os prompts 1 e 2 desta etapa estão registrados na entrada anterior ("ajuste da spec antes da T-19").

### Prompt 3 (literal)

```text
Spec commitada. Pode implementar a T-19 conforme o plano aprovado, incluindo as quatro regras agora escritas no RF-18. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou, quantas linhas saíram do cassete e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_cdi_diario.py -q`):

```text
tests/unidade/test_silver_cdi_diario.py:12: in <module>
    from silver.cdi_diario import transformar_cdi
E   ModuleNotFoundError: No module named 'silver.cdi_diario'
ERROR tests/unidade/test_silver_cdi_diario.py
1 error in 0.21s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_cdi_diario.py -q
33 passed in 0.40s
.venv/bin/pytest tests/unidade -q -k silver
165 passed, 87 deselected in 3.06s
.venv/bin/pytest -q
264 passed in 6.80s
```

Cassete do CDI (janela de 03/11 a 13/11/2026): 9 linhas (dias úteis), 0 rejeitados, 0 alertas.

### Arquivos gerados
- `src/silver/cdi_diario.py` (transformar_cdi)
- `src/silver/conversao.py` (numero_de_texto, data_brasileira, lista_do_cdi)
- `src/silver/modelos.py` (dataclass Alerta e Resultado.alertas, padrão vazio)
- `tests/unidade/test_silver_cdi_diario.py`
- `specs/tasks.md` (T-19 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. cdi_diario como função pura sobre os raw do CDI: data de DD/MM/AAAA para date e valor de texto para float sem mudar a unidade; uma linha por data, com valor e chave_raw do raw mais recente; alerta "cdi divergente" comparando valores convertidos de ocorrências válidas; topo que não é lista e item que não é objeto viram formato inesperado; data repetida no mesmo raw é duplicata. Resultado ganhou a lista de alertas para o log. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-18 — Etapa: implementação da T-20 (tabela colecao)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-20 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, função, de onde vem cada valor da linha e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-20 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  a transformação devolve exatamente uma linha, validada pelo modelo Colecao, com group_id 24325, nome "SV: Black Bolt", sigla "BLK", data_lancamento 2025-07-18 (date) e responsavel "Gabriel_Cabral", como no RF-13;
  a função não depende do raw nem de S3;
  se a configuração tiver GROUP_ID ou SIGLA diferentes do RF-13, a linha não é gerada silenciosamente errada (o comportamento esperado vai no plano).
Commit proposto: feat(T-20): tabela colecao [RF-13]

[A] Ajustes
- Faça só a T-20; a escrita do Parquet é da T-22.
- Função pura, sem rede e sem S3.
- Siga o RF-13 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-20 aprovado. Regra 1 recusada: a silver não usa a SIGLA da configuração, então uma SIGLA diferente não afeta nenhum dado; o teste test_colecao_nao_le_a_configuracao já cobre isso. Registre essa decisão em docs/prompts.md. Pode implementar a T-20 sem regras novas. Não rode git add, git commit nem git push.
```

Decisão registrada a pedido: a regra proposta pelo agente (conferir no comando da silver se a SIGLA da configuração é "BLK" e parar se divergir) foi recusada. A silver não usa a SIGLA da configuração; os valores da colecao são fixos do RF-13, e test_colecao_nao_le_a_configuracao cobre o caso de GROUP_ID e SIGLA diferentes no ambiente.

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_colecao.py -q`):

```text
    from silver.colecao import transformar_colecao
E   ModuleNotFoundError: No module named 'silver.colecao'
ERROR tests/unidade/test_silver_colecao.py
1 error in 0.32s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_colecao.py -q
5 passed in 0.29s
.venv/bin/pytest -q
269 passed in 7.55s
```

### Arquivos gerados
- `src/silver/colecao.py` (transformar_colecao)
- `tests/unidade/test_silver_colecao.py`
- `specs/tasks.md` (T-20 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Tabela colecao como função pura com os valores fixos do RF-13 e group_id da mesma fonte do coletor; recusa do modelo vira erro de código, sem quarentena, já que os valores são fixos. Regra extra sobre a SIGLA da configuração recusada: a silver não usa essa variável, e o teste com configuração divergente prova que a linha sai igual. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-19 — Etapa: nova definição de D na spec (RF-25 substituído, T-28)

### Prompt 1 (literal)

```text
Antes de responder sobre a T-21, vamos tratar uma mudança mais urgente na coleta. A T-21 fica pausada.

[C] Personagem
Você é um engenheiro de requisitos de dados. Escreve requisitos verificáveis com critério Dado/Quando/Então. Não escreve código.

[R] Pedido
Atualize specs/spec.md, specs/tasks.md e specs/plan.md para mudar a definição da data D da coleta.
Fatos (origem: aba Actions do repositório): nas noites de 17/11 e 18/11, todas as execuções agendadas atrasaram de 5 a 8 horas; em 18/11, só a primeira entrou na janela, com 27 minutos de folga (rodou às 02:33 UTC); as seguintes rodaram depois das 03:00 UTC e registraram "fora da janela". Se todas atrasarem além da janela, o dia se perde.
Mudança:
1. A data D passa a ser a data da última atualização do TCGCSV: D = data UTC de (instante da coleta − 20 horas). Origem: o TCGCSV atualiza por volta das 20h UTC (enunciado). Atualize a convenção de D no topo da spec e os requisitos que a usam (RF-03, RF-04, RF-05 e o que mais citar a data da coleta em São Paulo).
2. Com isso, uma execução em qualquer horário grava o dado sob a D correta: antes das 20h UTC do dia seguinte, a fonte ainda traz o dado de D, e a chave de D já existe ou é gravada.
3. O RF-25 (janela de coleta) é substituído: marque-o como "substituído pela nova definição de D", sem apagar o texto, explicando o motivo. A configuração continua sendo lida antes de qualquer chamada.
4. Registre como fato que a nova regra é compatível com os dias já gravados: as execuções que gravaram 17/11 e 18/11 (entre 20:00 e 02:59 UTC) produzem a mesma D pelas duas definições.
5. O RF-12 continua com os quatro horários; o texto deixa de citar a janela.
6. Em specs/tasks.md, acrescente a T-28 (implementação da nova D no cálculo da data, remoção da checagem de janela no orquestrador, atualização dos testes de borda para a nova regra), com o motivo, e marque na T-13 que a janela foi substituída pela T-28.
7. Atualize o specs/plan.md onde ele cita a janela.

[E] Exemplos
Casos que a spec precisa citar:
  2026-11-18T21:17 UTC -> D = 2026-11-18;
  2026-11-19T02:33 UTC -> D = 2026-11-18;
  2026-11-19T09:29 UTC -> D = 2026-11-18 (execução atrasada: registra ja_existia, sem dado novo);
  2026-11-19T19:59 UTC -> D = 2026-11-18;
  2026-11-19T20:00 UTC -> D = 2026-11-19.

[A] Ajustes
- Não altere os demais requisitos além do necessário para a nova D.
- Não escreva código nem altere o workflow nesta etapa.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Somente specs/spec.md, specs/tasks.md e specs/plan.md. Mostre as seções alteradas e novas antes de gravar e espere minha confirmação.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/coleta/urls.py e src/coleta/orquestrador.py. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Seções aprovadas. Decisões:
1. Ajuste o AGENTS.md: troque "coleta do TCGCSV depois das 20h UTC" por "cada D é coletada depois da atualização do TCGCSV por volta das 20h UTC daquele dia (D = data UTC de instante − 20 h; ver spec)". Não altere mais nada no AGENTS.md.
2. Registre como lacuna na spec: o horário de atualização do TCGCSV é aproximado; se em algum dia ela atrasar, uma execução entre 20:00 UTC e o horário real gravaria o dado anterior sob a nova D. Risco a avaliar no ATAM.
Pode gravar spec.md, tasks.md, plan.md e AGENTS.md, acrescentar o prompt em docs/prompts.md e parar. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `specs/spec.md` (convenção de D; adendo de 2026-11-19; RF-03, RF-04, RF-05 com os cinco casos, RF-06, RF-11 com a leitura da configuração antes de qualquer chamada, RF-12 e RF-26 ajustados; RF-25 marcado como substituído, com o texto mantido; fatos dos atrasos de 17/11 e 18/11 e da compatibilidade das duas regras; lacuna do horário aproximado de atualização do TCGCSV)
- `specs/tasks.md` (nota na T-13; nova T-28; rastreabilidade de RF-03, RF-04, RF-05, RF-11, RF-25 e RF-26)
- `specs/plan.md` (componentes Orquestrador e URLs, escolhas técnicas de D e da CLI, checagem da janela marcada como substituída, notas sobre os horários e as execuções atrasadas)
- `AGENTS.md` (regra do horário de coleta do TCGCSV reescrita em termos de D)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovada a nova definição de D (data UTC de instante − 20 h), substituindo a janela do RF-25, após atrasos de 5 a 8 h nas execuções de 17 e 18/11. Compatível com os dias já gravados. AGENTS.md ajustado para a nova regra; atraso eventual da atualização do TCGCSV registrado como lacuna para o ATAM. Implementação na T-28, antes da T-21.
## 2026-11-19 — Etapa: implementação da T-28 (nova D e remoção da janela)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-28 de specs/tasks.md (nova definição de D e remoção da janela). Siga esta ordem:
1. mostre o plano: arquivos, mudanças em urls.py e orquestrador.py, testes novos, testes removidos ou substituídos e comandos de verificação; espere minha confirmação;
2. escreva primeiro os testes novos, rode e mostre que falham pelo motivo esperado (comportamento ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem, removendo a checagem de janela;
4. rode a verificação da tarefa, os testes de integração e o pytest inteiro e mostre a saída real;
5. marque a T-28 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Comportamento esperado:
  2026-11-18T21:17 UTC -> D = 2026-11-18;
  2026-11-19T02:33 UTC -> D = 2026-11-18;
  2026-11-19T09:29 UTC -> D = 2026-11-18, e com as chaves já existentes: ja_existia, nenhum GET, código 0;
  2026-11-19T19:59 UTC sem chave -> grava sob D = 2026-11-18;
  2026-11-19T20:00 UTC -> D = 2026-11-19;
  instante sem fuso -> recusado;
  configuração inválida em qualquer horário -> código diferente de zero, sem chamadas HTTP nem S3;
  nenhum log de "fora da janela" em nenhum horário.
Commit proposto: feat(T-28): data D pela ultima atualizacao do tcgcsv [RF-05, RF-11, RF-25, RF-26]

[A] Ajustes
- Faça só a T-28; não altere o workflow nem nada da silver.
- O head antes do GET (RF-26) e o head antes do put continuam como estão.
- Os testes de integração com Testcontainers precisam continuar passando.
- Não rode o coletor contra o bucket e não dispare o workflow.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos alterados, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/coleta/ e os testes em tests/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Acrescente só uma coisa: atualize a docstring de tests/unidade/test_workflow.py para não citar o RF-25 como vigente (mencione que ele foi substituído pela nova D da T-28), sem mudar nenhum teste desse arquivo. Pode seguir.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_urls.py tests/unidade/test_orquestrador.py -q`, resumo):

```text
E       assert datetime.date(2026, 11, 19) == datetime.date(2026, 11, 18)
E        +  where datetime.date(2026, 11, 19) = data_coleta(datetime.datetime(2026, 11, 19, 9, 29, tzinfo=datetime.timezone.utc))
E       assert datetime.date(2026, 11, 19) == datetime.date(2026, 11, 18)
E        +  where datetime.date(2026, 11, 19) = data_coleta(datetime.datetime(2026, 11, 19, 19, 59, 59, tzinfo=datetime.timezone.utc))
E       AssertionError: assert [] == ['raw/tcgplay...-18/cdi.json']
E         Right contains 4 more items, first extra item: 'raw/tcgplayer/group_id=24325/data=2026-11-18/products.json'
E       assert 0 == 4
E        +  where 0 = len([])
FAILED tests/unidade/test_urls.py::test_d_2026_11_19t09h29_utc_e_18 - assert ...
FAILED tests/unidade/test_urls.py::test_d_2026_11_19t19h59_utc_e_18 - assert ...
FAILED tests/unidade/test_orquestrador.py::test_execucao_atrasada_com_chave_existente_registra_ja_existia_sem_get
FAILED tests/unidade/test_orquestrador.py::test_execucao_19h59_utc_sem_chave_grava_na_d_anterior
4 failed, 27 passed in 1.75s
```

Os testes novos que já passavam antes (21:17, 02:33 e 20:00 UTC, compatibilidade com a regra antiga e configuração inválida) cobrem instantes em que as duas regras coincidem e servem de proteção contra regressão.

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_urls.py tests/unidade/test_orquestrador.py -q
31 passed in 0.33s
.venv/bin/pytest -m "not integracao and not vcr" -q
261 passed, 12 deselected in 4.91s
.venv/bin/pytest -m integracao -q
5 passed, 268 deselected in 11.68s
.venv/bin/pytest -q
273 passed in 5.82s
```

### Arquivos gerados
- `src/coleta/urls.py` (`data_coleta` = data UTC de instante − 20 h; constante `ATRASO_ATUALIZACAO_TCGCSV`; sem `zoneinfo`)
- `src/coleta/orquestrador.py` (sem `dentro_da_janela`, constantes `JANELA_*` e ramo "fora da janela"; docstring e descrição da CLI)
- `tests/unidade/test_urls.py` (cinco casos de D e compatibilidade; sai test_data_d_em_sao_paulo; test_instante_sem_fuso_recusado renomeado)
- `tests/unidade/test_orquestrador.py` (saem os seis testes de janela; entram execução atrasada, 19:59 UTC sem chave e configuração inválida em três horários)
- `tests/unidade/test_workflow.py` (só docstrings)
- `specs/tasks.md` (T-28 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado em modo plan, com aprovação manual das edições. D = data UTC de (instante − 20 h) em urls.py; janela e ramo "fora da janela" removidos do orquestrador; heads antes do GET e do put mantidos. Testes dos cinco casos de D, da compatibilidade com a regra antiga minuto a minuto entre 20:00 e 02:59 UTC, da execução atrasada com ja_existia e da configuração inválida em qualquer horário. Docstring do test_workflow.py atualizada. Testes novos falharam antes pelo motivo esperado; integração e suíte inteira passando.
## 2026-11-19 — Etapa: implementação da T-21 (quarentena em JSON Lines)

### Prompt 1 (literal)

```text
Voltando à T-21, que estava pausada. Plano aprovado. Sobre as regras fora da spec:
1 a 3 (chave_raw sem data, tabela desconhecida, gerado_em sem fuso): aprovadas como proteções contra erro de programação, com ValueError; não são regras de dado e não exigem mudança na spec. Registre essa justificativa em docs/prompts.md.
4 (NaN e Infinity): aprovada a proposta de preservar como veio (allow_nan=True), porque o RF-21 exige a entrada original sem alteração; registre no código um comentário explicando que o arquivo pode não ser JSON estrito por esse motivo.
Releia rapidamente src/silver/ antes de começar, porque a T-28 mudou o pacote coleta (não a silver). Pode implementar a T-21. Não rode git add, git commit nem git push.
```

Nota do agente: o plano original da T-21 tinha sido apresentado numa sessão anterior e não estava disponível nesta. O agente parou e ofereceu duas opções; a escolhida foi refazer o plano a partir do prompt original (Prompt 2).

### Prompt 2 (literal)

```text
Opção 2: refaça o plano, a partir do prompt original abaixo, já incorporando as decisões sobre as regras 1 a 4. Mostre o plano e espere minha confirmação antes de implementar.

[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-21 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, o formato exato de cada linha do registros.jsonl, como a chave de cada arquivo é montada e o comando de verificação; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-21 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  rejeitados de várias tabelas e datas viram um arquivo por tabela e por D, na chave quarentena/<tabela>/group_id=24325/data=D/registros.jsonl, com D tirado da chave_raw;
  cada linha traz motivo, chave_raw, gerado_em e a entrada original sem alteração;
  entrada que é texto (o corpo de um raw em formato inesperado) e entrada que é objeto são serializadas sem perder conteúdo, inclusive acentos;
  duas execuções com os mesmos rejeitados e o mesmo gerado_em produzem bytes idênticos; com gerado_em diferente, só esse campo muda (idempotência do RF-24);
  as linhas saem em ordem determinística;
  sem rejeitados, nenhum arquivo é gerado;
  a contagem por tabela e por motivo fica disponível para o log do RF-22.
Commit proposto: feat(T-21): quarentena em json lines [RF-21]

[A] Ajustes
- Faça só a T-21; gravar no bucket é da T-23.
- Função pura que devolve o conteúdo de cada arquivo em bytes, por chave, sem S3.
- gerado_em recebido por parâmetro, para os testes não dependerem do relógio.
- Toda chave gerada começa com quarentena/ e contém group_id=24325.
- Decisões já tomadas: chave_raw sem segmento data=AAAA-MM-DD válido, tabela fora de {produto, preco_diario, cambio_diario, cdi_diario} e gerado_em sem fuso lançam ValueError, como proteção contra erro de programação (não são regras de dado e não mudam a spec); NaN e Infinity na entrada são preservados (allow_nan=True), porque o RF-21 exige a entrada original sem alteração, com um comentário no código avisando que o arquivo pode não ser JSON estrito por esse motivo.
- Siga o RF-21 e o RF-24 ao pé da letra; outras regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 3 (literal)

```text
Plano aprovado. Pode seguir.
```

### Justificativa das regras fora da spec (registrada a pedido)
- Regras 1 a 3: chave_raw sem segmento data=AAAA-MM-DD válido, tabela fora de {produto, preco_diario, cambio_diario, cdi_diario} e gerado_em sem fuso lançam ValueError. São proteções contra erro de programação, não regras de dado: os Rejeitado vêm das transformações com chave_raw montada pelo leitor do raw (T-15), tabela fixa em cada módulo e gerado_em passado pelo comando da silver. Por isso não exigem mudança na spec.
- Regra 4: NaN e Infinity na entrada são preservados (json.dumps com allow_nan=True), porque o RF-21 exige a entrada original sem alteração. O comentário em `src/silver/quarentena.py` avisa que, por esse motivo, o arquivo pode não ser JSON estrito.

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_quarentena.py -q`):

```text
    from silver.quarentena import (
E   ModuleNotFoundError: No module named 'silver.quarentena'
ERROR tests/unidade/test_silver_quarentena.py
1 error in 0.40s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_quarentena.py -q
17 passed in 0.29s
.venv/bin/pytest -m "not integracao and not vcr" -q
278 passed, 12 deselected in 3.15s
.venv/bin/pytest -q
290 passed in 5.46s
```

### Arquivos gerados
- `src/silver/quarentena.py` (data_da_chave_raw, chave_quarentena, linha_jsonl, montar_quarentena, contagem_por_motivo)
- `tests/unidade/test_silver_quarentena.py`
- `specs/tasks.md` (T-21 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Quarentena gerada como função pura: um registros.jsonl por tabela e D (tirado da chave_raw), linhas com motivo, chave_raw, gerado_em e entrada original, em ordem determinística; mesmos rejeitados e mesmo gerado_em dão bytes idênticos. Chaves sempre em quarentena/ com group_id=24325. Casos de chave_raw sem data, tabela desconhecida e gerado_em sem fuso tratados como erro de programação; NaN e Infinity preservados para manter a entrada original. Contagem por tabela e motivo para o log. Plano refeito numa sessão nova do Claude Code e conferido contra o anterior. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-19 — Etapa: ajuste da spec antes da T-22 (tabela sem linhas válidas, RF-23)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-22 de specs/tasks.md. Siga esta ordem:
1. mostre o plano: arquivos, funções, como o DuckDB cria cada tabela nos tipos do contrato e grava o Parquet localmente, como o esquema é lido de volta e comparado, a chave final de cada arquivo e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-22 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  as linhas válidas de cada tabela viram um Parquet local cujo esquema, lido de volta do próprio arquivo com DESCRIBE no DuckDB, tem exatamente as colunas mínimas do contrato, com nome e tipo exatos;
  a coluna extra direct_low_price aparece na preco_diario e é aceita;
  preço nulo continua nulo no Parquet (nunca zero);
  as linhas saem ordenadas pelas chaves de cada tabela;
  preco_diario gera um arquivo por D; as outras tabelas geram um arquivo só, nas chaves da spec v2;
  comparação de esquema: igual passa; coluna extra passa; coluna faltando falha; tipo diferente falha; o resultado diz a tabela e a coluna divergentes;
  se qualquer tabela divergir, a verificação reprova o conjunto inteiro (RF-23);
  tabela sem nenhuma linha válida: o comportamento esperado vai no plano.
Commit proposto: feat(T-22): escrita do parquet e verificacao do contrato [RF-23, RF-13, RF-14, RF-16, RF-17, RF-18]

[A] Ajustes
- Faça só a T-22; publicar e apagar no bucket é da T-23.
- Os arquivos vão para um diretório temporário recebido por parâmetro; sem S3.
- Os tipos vêm do dicionário do contrato da T-14, não de inferência.
- Toda chave final começa com silver/ e contém group_id=24325.
- Siga o RF-23 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-22 aprovado. Regra 2 aprovada como proteção contra erro de programação, sem mudar a spec. Regra 1 aprovada como você propôs, mas, por mudar o que os colegas encontram no lake, ela vai para a spec antes do código. Edite apenas specs/spec.md, no RF-23 (ou onde couber melhor, citando o RF-24):
- colecao, produto, cambio_diario e cdi_diario sem nenhuma linha válida geram o Parquet com o esquema do contrato e zero linhas, e esse arquivo passa pela verificação do RF-23;
- preco_diario não gera arquivo para uma D sem nenhuma linha válida, porque a partição data=D só existe com linhas;
- motivo: com o arquivo vazio, a tabela continua existindo no contrato para os colegas depois do reprocessamento do RF-24.
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Decisões registradas a pedido
- Regra 1 (tabela sem nenhuma linha válida): aprovada e levada à spec antes do código, no RF-23, citando o RF-24, porque muda o que os colegas encontram no lake.
- Regra 2 (ValueError para tabela fora do contrato, linha de outro modelo e chave fora de silver/ ou de group_id=24325): aprovada como proteção contra erro de programação, sem mudar a spec.

### Arquivos gerados
- `specs/spec.md` (RF-23: cenário de tabela sem linhas válidas, com o motivo e a verificação correspondente)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regra encontrada no plano da T-22 escrita na spec antes do código: tabelas sem linha válida geram Parquet vazio com o esquema do contrato (exceto preco_diario, que não gera partição sem linhas), para a tabela não sumir para os colegas depois do reprocessamento.
## 2026-11-19 — Etapa: implementação da T-22 (escrita do Parquet e verificação do contrato)

O prompt da T-22 e a decisão sobre as regras 1 e 2 estão na entrada "ajuste da spec antes da T-22", logo acima.

### Prompt (literal)

```text
Spec commitada. Pode implementar a T-22 conforme o plano aprovado, incluindo a regra 1 agora escrita na spec e as proteções da regra 2. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_parquet.py -q`):

```text
    from silver.parquet import (
E   ModuleNotFoundError: No module named 'silver.parquet'
ERROR tests/unidade/test_silver_parquet.py
1 error in 3.52s
```

Primeira execução depois da implementação (1 de no máximo 2 correções):

```text
E         Left contains one more item: Divergencia(tabela='produto', coluna='group_id', esperado='INTEGER', encontrado='BIGINT')
FAILED tests/unidade/test_silver_parquet.py::test_parquet_tem_os_tipos_do_contrato[colecao]
FAILED tests/unidade/test_silver_parquet.py::test_parquet_tem_os_tipos_do_contrato[produto]
FAILED tests/unidade/test_silver_parquet.py::test_parquet_tem_os_tipos_do_contrato[preco_diario]
FAILED tests/unidade/test_silver_parquet.py::test_coluna_extra_aceita - Asser...
FAILED tests/unidade/test_silver_parquet.py::test_uma_tabela_divergente_reprova_o_conjunto
FAILED tests/unidade/test_silver_parquet.py::test_tabela_vazia_gera_parquet_com_esquema_e_zero_linhas[colecao]
FAILED tests/unidade/test_silver_parquet.py::test_tabela_vazia_gera_parquet_com_esquema_e_zero_linhas[produto]
7 failed, 15 passed in 1.52s
```

Causa: o caminho local espelha a chave (`.../group_id=24325/...`), e o `read_parquet` do DuckDB detecta partição hive e troca a coluna group_id do arquivo pela da partição, com tipo BIGINT. Correção: ler o esquema do próprio arquivo com `hive_partitioning = false` (RF-23: esquema lido do próprio arquivo).

Depois da correção:

```text
.venv/bin/pytest tests/unidade/test_silver_parquet.py -q
22 passed in 1.48s
.venv/bin/pytest -m "not integracao and not vcr" -q
300 passed, 12 deselected in 4.68s
.venv/bin/pytest -q
312 passed in 7.11s
```

### Arquivos gerados
- `src/silver/parquet.py` (chave_silver, colunas, escrever_tabela, ler_esquema, comparar_esquema, verificar_contrato)
- `tests/unidade/test_silver_parquet.py`
- `specs/tasks.md` (T-22 concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Parquet gravado localmente pelo DuckDB com tabelas criadas nos tipos do contrato, sem inferência, e linhas ordenadas pelas chaves; preco_diario com um arquivo por D e as demais com um arquivo só, nas chaves da spec v2. Esquema lido do próprio arquivo com DESCRIBE e comparado ao contrato (coluna extra aceita, coluna faltando ou tipo diferente reprovam o conjunto inteiro). Tabelas sem linha válida geram Parquet vazio com o esquema, exceto preco_diario. Proteções contra erro de programação com ValueError. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-19 — Etapa: ajuste da spec antes da T-23 (ordem e falhas da publicação, RF-24 e RF-22)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes e trata operações destrutivas com cuidado. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-23 de specs/tasks.md (publicação com a guarda do RNF-05 e reprocessamento completo). Siga esta ordem:
1. mostre o plano: arquivos, funções, a ordem exata das operações (gerar, verificar, publicar, apagar), como a guarda é aplicada antes de cada put e cada delete, o que acontece em cada tipo de falha e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-23 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso em memória):
  ordem: tudo é gerado e verificado antes de qualquer put; só depois dos puts são apagados os objetos antigos de silver/*/group_id=24325/ e quarentena/*/group_id=24325/ que não foram regravados;
  verificação do contrato reprovada -> nenhum put e nenhum delete; a silver já publicada fica intacta;
  qualquer chave fora de silver/ ou quarentena/, ou sem group_id=24325, é recusada antes do put ou do delete (RNF-05);
  nenhum objeto de raw/ é escrito ou apagado; nenhum objeto de outro group_id é escrito ou apagado (RNF-06), mesmo que esteja no mesmo prefixo de tabela;
  rodar duas vezes sobre o mesmo raw deixa as mesmas chaves e as mesmas linhas;
  uma partição antiga de preco_diario que não foi regravada é apagada;
  falha num put no meio da publicação: o comportamento esperado vai no plano.
Commit proposto: feat(T-23): publicacao com guarda e reprocessamento completo [RF-24, RNF-05, RNF-06]

[A] Ajustes
- Faça só a T-23; o comando python -m silver e o log são da T-24.
- Use as funções das T-15 a T-22; nada de reimplementar transformação.
- Toda escrita e remoção passa por uma única função de put e uma única de delete, ambas com a guarda.
- Testes só com S3 falso; nenhum acesso ao bucket real nesta tarefa.
- Siga o RF-23, o RF-24, o RNF-05 e o RNF-06 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-23 aprovado, e as regras A, B, C e D também. Mas, antes do código, elas vão para a spec, porque mudam o comportamento no lake. Mude o plano para esta etapa apenas: editar specs/spec.md no RF-24 (e no RF-22, se couber):
A) falha num put no meio da publicação: para no put que falhou, não apaga nada e termina com erro informando a chave; a silver pode ficar mista até a próxima execução, que é idempotente e conserta;
B) falha num delete: para no primeiro delete que falhar e termina com erro; os objetos novos já estão publicados e os antigos restantes são apagados na próxima execução;
C) raw ilegível: nada é publicado nem apagado, e o código de saída é diferente de zero;
D) corrija a redação do RF-24 para a ordem: verificar o contrato, publicar as chaves novas e só então apagar os objetos antigos não regravados.
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Decisões registradas a pedido
- A, B e C: aprovadas e levadas à spec antes do código (RF-24, com o código de saída no RF-22), porque mudam o comportamento no lake.
- D: redação do RF-24 corrigida para a ordem gerar, verificar o contrato, publicar as chaves novas e só então apagar os objetos antigos não regravados.

### Arquivos gerados
- `specs/spec.md` (RF-24: ordem corrigida e cenários de raw ilegível, falha num put e falha num delete, com a verificação correspondente; RF-22: código de saída diferente de zero também quando um put ou um delete falha)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-23 escritas na spec antes do código: falha num put para sem apagar nada; falha num delete para e deixa os antigos para a próxima execução; raw ilegível não publica nem apaga; RF-24 corrigido para a ordem verificar, publicar e só então apagar.
## 2026-11-19 — Etapa: implementação da T-23 (publicação com guarda e reprocessamento completo)

O prompt da T-23 e as decisões A a D estão na entrada "ajuste da spec antes da T-23", logo acima.

### Prompt (literal)

```text
Spec commitada. Pode implementar a T-23 conforme o plano aprovado, com as regras A a D agora escritas no RF-22 e no RF-24 (incluindo a chave na mensagem de erro do caso B). Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da implementação (`.venv/bin/pytest tests/unidade/test_silver_publicador.py -q`):

```text
E   ModuleNotFoundError: No module named 'silver.reprocessamento'
ERROR tests/unidade/test_silver_publicador.py
1 error in 0.22s
```

Depois da implementação:

```text
.venv/bin/pytest tests/unidade/test_silver_publicador.py -q
21 passed in 55.34s
.venv/bin/pytest -m "not integracao and not vcr" -q
321 passed, 12 deselected in 65.19s (0:01:05)
.venv/bin/pytest -q
333 passed in 67.62s (0:01:07)
```

Tempo observado (`--durations=5`): cada reprocessamento sobre o raw dos cassetes leva cerca de 4,5 s; a gravação da preco_diario com `executemany` do DuckDB (T-22) leva cerca de 1,2 s para 437 linhas. Não foi alterado nesta tarefa (o arquivo é da T-22); fica como pendência para decisão.

### Arquivos gerados
- `src/silver/publicador.py` (chave_silver_permitida, publicar_objeto, apagar_objeto, listar_publicados, ErroChaveProibida, ErroPublicacao)
- `src/silver/reprocessamento.py` (gerar_silver, reprocessar, Geracao, Relatorio)
- `tests/unidade/test_silver_publicador.py`
- `specs/tasks.md` (T-23 concluída, com a pendência de tempo)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado em modo plan, com aprovação manual das edições. Publicação por uma única função de put e uma única de delete, ambas com a guarda do RNF-05; listagem só dos prefixos silver/ e quarentena/ com group_id=24325. Ordem: ler, gerar, verificar o contrato, conferir todas as chaves, publicar e só então apagar os antigos não regravados. Contrato reprovado ou raw ilegível não publicam nem apagam nada; falha num put para sem apagar; falha num delete para e deixa os antigos para a próxima execução. Raw e outros group_id intocados, comparados por sha256. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-20 — Etapa: melhoria de desempenho da T-22 (inserção em lote no DuckDB)

### Prompt (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que melhora desempenho sem mudar comportamento. Executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Faça a melhoria de desempenho registrada como pendência da T-22: em src/silver/parquet.py, troque o executemany do escrever_tabela por uma inserção em lote (por exemplo, um único INSERT com todas as linhas, ou outra forma do DuckDB que não infira tipos e mantenha os tipos do contrato), sem mudar nenhum resultado. Siga esta ordem:
1. mostre o plano e o tempo atual do pytest inteiro; espere minha confirmação;
2. implemente;
3. rode os testes de parquet, os do publicador e o pytest inteiro e mostre a saída real e o novo tempo;
4. remova a pendência de specs/tasks.md (com uma nota na T-22), acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Resultado esperado: mesmos testes passando (nenhum teste alterado), tempo do pytest inteiro bem abaixo dos 67 s atuais.
Commit proposto: refactor(T-22): insercao em lote no duckdb sem mudar o resultado [RF-23]

[A] Ajustes
- Nenhuma mudança de comportamento: os tipos continuam vindo do contrato, a ordem pelas chaves e os nulos continuam nulos.
- Não altere nenhum teste. Se algum teste precisar mudar, pare e explique.
- Não acesse o bucket real. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.

[T] Tipo de saída
O arquivo alterado, a saída do pytest com o tempo antes e depois e um resumo de até três linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/tasks.md e src/silver/parquet.py antes de começar. Pare ao final.
```

Prompts seguintes:

```text
Pode implementar.
```

```text
Opção 1. Mantenha a mudança atual e siga o passo 4, sem dar a lentidão como resolvida. Registre a pendência em specs/tasks.md com o seu diagnóstico (o DuckDB 1.5.6 tenta importar o pandas a cada parâmetro, e o pandas não está no .venv) e com esta próxima ação: medir de novo o tempo da suíte quando o pandas entrar no projeto como dependência do Streamlit, na tarefa do dashboard; só se a lentidão continuar, avaliar a opção 2 numa tarefa própria. Não instale o pandas agora. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da mudança:

```text
pytest -q
333 passed in 79.73s (0:01:19)
```

Depois da mudança:

```text
pytest tests/unidade/test_silver_parquet.py tests/unidade/test_silver_publicador.py -q
43 passed in 47.39s
pytest -q
333 passed in 58.64s
```

Diagnóstico (cProfile e contagem de imports com falha): o tempo restante está na conversão dos parâmetros Python; o DuckDB 1.5.6 tenta importar o pandas a cada parâmetro (4.088 imports com falha para 437 linhas, cerca de 0,33 s por tabela), e o pandas não está no `.venv`. A lentidão não foi dada como resolvida; a pendência está na T-22, em `specs/tasks.md`.

### Arquivos gerados
- `src/silver/parquet.py` (`_gravar`: um único INSERT com CAST para os tipos do contrato)
- `specs/tasks.md` (nota e pendência na T-22; nota da T-23 aponta para a T-22)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovada a inserção em lote com CAST para os tipos do contrato, sem alterar testes: a suíte caiu de 79,7 s para 58,6 s. Diagnóstico: a lentidão principal vem do DuckDB 1.5.6 tentando importar o pandas, ausente do .venv, a cada parâmetro. Pendência mantida: medir de novo quando o pandas entrar como dependência do Streamlit; opção de leitura por arquivo temporário só se a lentidão continuar.
## 2026-11-20 — Etapa: ajuste da spec antes da T-24 (códigos de saída, contagens e log da silver, RF-22)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-24 de specs/tasks.md (comando python -m silver e log da silver). Siga esta ordem:
1. mostre o plano: arquivos, funções, o formato de cada linha do log, os códigos de saída para cada caso e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-24 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso, relógio e diretório temporário injetados):
  o comando não aceita parâmetros (como o coletor);
  a configuração é lida antes de qualquer chamada; configuração inválida sai com código diferente de zero, sem chamadas ao S3;
  o log traz uma linha JSON por tabela com raw lidos, registros lidos, publicados, descartados e em quarentena, com a contagem por motivo, mais os alertas do CDI, o resultado da verificação do contrato e uma linha de resumo (RF-22);
  códigos de saída: 0 quando tudo é publicado; diferente de zero quando a verificação do contrato reprova, quando um raw não pode ser lido e quando um put ou um delete falha;
  registros em quarentena sozinhos não tornam o código diferente de zero (RF-21);
  nenhum valor de credencial no log, nem quando um put falha;
  gerado_em é lido uma única vez, em UTC.
Commit proposto: feat(T-24): comando e log da silver [RF-22, RF-24]

[A] Ajustes
- Faça só a T-24; a integração com MinIO é da T-25 e a primeira geração real é da T-26.
- Use reprocessar da T-23; nada de reimplementar a publicação.
- Reaproveite carregar_config, criar_cliente_s3 e o padrão de log do coletor.
- Testes só com S3 falso; nenhum acesso ao bucket real.
- Siga o RF-22 e o RF-24 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois, o comando para rodar a silver de verdade e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/coleta/ e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
O refactor da T-22 já foi commitado e enviado (3b39412); confira com git log e siga.
Regras 1 a 5 aprovadas como você propôs. Registre-as antes na spec, como adendo ao RF-22, num commit docs(T-24): configuração inválida sai com 2 sem chamada ao S3; chave proibida, falha na listagem e exceção inesperada saem com 1 sem publicar nem apagar; raw_lidos e registros_lidos por tabela como você definiu (colecao com 0 e 1; versões antigas de produto e ocorrências antigas do CDI fora da contagem); publicados por tabela conta só os puts que deram certo; com raw ilegível, o log tem só a linha de resumo com o erro. Edite apenas specs/spec.md, acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Decisões registradas a pedido
- Regras 1 a 5 do plano da T-24 aprovadas e levadas à spec antes do código, como adendo de 2026-11-20 ao RF-22.
- 1: configuração inválida sai com código 2, sem chamada ao S3.
- 2: chave proibida pela guarda, falha na listagem e exceção inesperada saem com código 1, sem publicar nem apagar.
- 3: raw_lidos e registros_lidos por tabela; colecao com 0 raw e 1 registro; versões antigas de produto e ocorrências antigas do CDI fora da contagem.
- 4: publicados por tabela conta só as linhas dos arquivos cujo put deu certo.
- 5: com raw ilegível, o log tem só a linha de resumo com o erro.

### Arquivos gerados
- `specs/spec.md` (RF-22: adendo de 2026-11-20 com as regras 1 a 5, motivo e verificação ampliada; linha de escopo cita o adendo)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-24 escritas como adendo ao RF-22 antes do código: configuração inválida sai com 2 sem chamada ao S3; chave proibida, falha na listagem e exceção inesperada saem com 1 sem publicar nem apagar; definição de raw_lidos, registros_lidos e publicados por tabela; com raw ilegível, só a linha de resumo.
## 2026-11-20 — Etapa: implementação da T-24 (comando python -m silver e log da silver)

O prompt 1 da T-24 e as decisões das regras 1 a 5 estão na entrada "ajuste da spec antes da T-24", logo acima.

### Prompt (literal)

```text
Spec commitada (95f5dd8). Pode implementar a T-24 conforme o plano aprovado, com as regras 1 a 5 agora no RF-22. Ao final, mostre a saída do pytest antes e depois, o comando para rodar a silver de verdade e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Saída dos testes

Antes da implementação (`pytest tests/unidade/test_silver_cli.py -q`):

```text
tests/unidade/test_silver_cli.py:18: in <module>
    from silver.reprocessamento import main
E   ImportError: cannot import name 'main' from 'silver.reprocessamento' (/workspaces/projeto-tcg-blk/src/silver/reprocessamento.py)
ERROR tests/unidade/test_silver_cli.py
1 error in 0.63s
```

Depois da implementação:

```text
pytest tests/unidade/test_silver_cli.py -q
20 passed in 37.07s
pytest -m "not integracao and not vcr" -q
341 passed, 12 deselected in 96.39s (0:01:36)
pytest -q
353 passed in 98.10s (0:01:38)
```

Parâmetro recusado sem tocar em nada (`PYTHONPATH=src python -m silver --data 2026-11-17`):

```text
usage: python -m silver [-h]
python -m silver: error: unrecognized arguments: --data 2026-11-17
codigo: 2
```

### Arquivos gerados
- `src/silver/__main__.py` (novo: `python -m silver`, log na saída padrão como o coletor)
- `src/silver/reprocessamento.py` (main, linhas_log, códigos 0/1/2; parâmetros opcionais de observação em reprocessar)
- `tests/unidade/test_silver_cli.py` (novo, 20 testes com S3 falso)
- `specs/tasks.md` (T-24 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Comando python -m silver sem parâmetros, com a configuração lida antes de qualquer chamada e gerado_em lido uma vez em UTC; usa reprocessar da T-23, com dois observadores opcionais que não mudam a publicação. Log JSON com uma linha por tabela, alertas do CDI, resultado da verificação e resumo, sem credenciais. Códigos de saída conforme o adendo ao RF-22: 0 com tudo publicado (mesmo com quarentena), 1 nas falhas de contrato, leitura, publicação, guarda, listagem ou exceção inesperada, e 2 com configuração inválida. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-23 — Etapa: documentação (README: coleção e lacunas da série)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que documenta o projeto com precisão. Nesta etapa você só escreve documentação; não altera código.

[R] Pedido
Atualize o README.md com duas seções iniciais (o README completo, com instruções de execução, fica para o fim do projeto):
1. "Coleção": SV: Black Bolt, sigla BLK, groupId 24325, lançamento em 18/07/2025, responsável Gabriel_Cabral, primeiro dia de coleta 17/11/2026 (origem: enunciado e docs/evidencias/T-09_primeira_execucao.md).
2. "Lacunas da série": uma tabela com data, motivo e evidência. Primeira linha: 2026-11-20, sem coleta porque o lake da turma ficou fora do ar (erro TLSV1_ALERT_INTERNAL_ERROR no endpoint) de pelo menos 20/11 às 09:11 UTC até depois das 20:00 UTC de 21/11, prazo em que o dia 20 ainda poderia ser coletado pela regra da data D; evidência: execuções #11 a #15 do workflow coleta com erro de SSL e listagem do raw em 23/11 sem a partição data=2026-11-20. Registre que o dia não foi preenchido com nenhum dado (enunciado: lacuna declarada, nunca inventada).
Acrescente a listagem de 23/11 em docs/evidencias/lacuna_2026-11-20.md: as chaves de raw/tcgplayer/group_id=24325/ presentes (17, 18, 19, 21 e 22/11), sem nenhuma credencial.

[A] Ajustes
- Não altere nenhum outro arquivo além de README.md, docs/evidencias/lacuna_2026-11-20.md e docs/prompts.md.
- Não acesse o bucket; use os dados deste prompt.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Os dois arquivos, mostrados antes de gravar, e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, README.md e docs/evidencias/ antes de começar. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Pode gravar, com dois ajustes:
1. A saída real da listagem que rodei em 23/11 é literalmente esta, seguida da linha "conexao ok":
raw/tcgplayer/group_id=24325/data=2026-11-17/prices.json
raw/tcgplayer/group_id=24325/data=2026-11-17/products.json
raw/tcgplayer/group_id=24325/data=2026-11-18/prices.json
raw/tcgplayer/group_id=24325/data=2026-11-18/products.json
raw/tcgplayer/group_id=24325/data=2026-11-19/prices.json
raw/tcgplayer/group_id=24325/data=2026-11-19/products.json
raw/tcgplayer/group_id=24325/data=2026-11-21/prices.json
raw/tcgplayer/group_id=24325/data=2026-11-21/products.json
raw/tcgplayer/group_id=24325/data=2026-11-22/prices.json
raw/tcgplayer/group_id=24325/data=2026-11-22/products.json
Troque "transcrita, saída literal pendente" por "saída literal da listagem executada pela aluna em 2026-11-23".
2. Sobre as execuções, escreva só o que foi conferido: a #11 (20/11, 09:11 UTC) terminou com erro de SSL TLSV1_ALERT_INTERNAL_ERROR, conferido no log; a #15 (21/11, 08:45 UTC) também terminou com falha; nenhuma execução gravou a partição data=2026-11-20. Ajuste o README e a evidência com essa redação.
Mensagem de commit sem T-xx está certa. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `README.md` (seções "Coleção" e "Lacunas da série", com a lacuna de 2026-11-20)
- `docs/evidencias/lacuna_2026-11-20.md` (novo: janela de D, execuções #11 e #15, saída literal da listagem de 23/11)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovado. README passa a declarar a coleção (BLK, groupId 24325, primeiro dia de coleta 17/11/2026) e a lacuna de 20/11/2026, sem nenhum dado preenchido; listagem do raw de 23/11 salva como evidência literal.
## 2026-11-23 — Etapa: documentação (correção de redação do motivo da lacuna de 2026-11-20)

### Prompt (literal)

```text
Os arquivos já foram commitados (3687602). Faça só esta correção de redação, no README.md e em docs/evidencias/lacuna_2026-11-20.md: troque o motivo por "todas as execuções que rodaram dentro do prazo de coleta do dia 20 (de 20/11 20:00 UTC a 21/11 19:59 UTC) falharam com o lake da turma inacessível; a última foi a #15, às 08:45 UTC de 21/11. A execução seguinte, a #16, rodou às 01:17 UTC de 22/11, já depois do prazo, e gravou o dia 21. Não há registro de quando o lake voltou." Acrescente esta correção em docs/prompts.md. Não altere mais nada. Não rode git add, git commit nem git push.
```

### Arquivos gerados
- `README.md` (motivo da linha 2026-11-20 da tabela "Lacunas da série" substituído pela redação do prompt)
- `docs/evidencias/lacuna_2026-11-20.md` (linha "Motivo" substituída pela mesma redação)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Correção aprovada: o motivo da lacuna passa a dizer só o que foi registrado (falha em todas as execuções dentro do prazo do dia 20, a última às 08:45 UTC de 21/11, e próxima execução já depois do prazo), sem afirmar até quando o lake ficou fora.
## 2026-11-23 — Etapa: implementação da T-25 (integração da silver com MinIO em Testcontainers)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-25 de specs/tasks.md (integração da silver com Testcontainers). Siga esta ordem:
1. confirme que o Docker responde e mostre o plano: arquivos, fixtures (reaproveite as da T-11 em tests/integracao/conftest.py), testes e comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva os testes e rode;
3. ajuste o mínimo necessário nas fixtures para os testes passarem; se algum teste revelar defeito no código de produção, pare e me mostre antes de corrigir;
4. rode a verificação da tarefa, os testes de integração e o pytest inteiro e mostre a saída real;
5. marque a T-25 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir, contra um MinIO real em contêiner, com o raw dos cassetes gravado no próprio teste:
  python -m silver (main) rodado duas vezes: as mesmas chaves e as mesmas linhas em cada tabela; a quarentena igual, exceto gerado_em (RF-24);
  chaves e sha256 do raw iguais antes e depois das duas execuções (nada em raw/ é escrito ou apagado);
  silver sintética de outro group_id no mesmo prefixo de tabela intacta, comparada por chave e sha256 (RNF-06);
  contrato divergente forçado: nenhum objeto da silver alterado (RF-23);
  partição antiga de preco_diario sem raw correspondente é apagada na reexecução;
  o DESCRIBE de cada Parquet publicado, lido do MinIO, bate com o contrato.
Commit proposto: test(T-25): integracao da silver com minio em testcontainers [RF-21, RF-23, RF-24, RNF-05, RNF-06]

[A] Ajustes
- Faça só a T-25; a primeira geração real é da T-26.
- Imagem coollabsio/minio:RELEASE.2025-10-15T17-29-55Z, credenciais geradas na hora, como na T-11.
- Marque os testes com @pytest.mark.integracao e pule com motivo explícito se o Docker não responder.
- Nada do .env e nada do bucket da turma.
- Siga o RF-21, o RF-23, o RF-24, o RNF-05 e o RNF-06 ao pé da letra; regras novas só depois da minha decisão.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/silver/ e tests/integracao/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Prefiro testes separados: escreva os seis testes como estão na tabela e, ao marcar a T-25 como concluída, acrescente os dois nomes novos à linha "Teste:" da T-25 e às linhas de RF-23 e RF-24 da rastreabilidade. Pode seguir.
```

### Saída dos testes

Docker antes do plano (`docker version --format '{{.Server.Version}}'`):

```text
29.9.2-2
```

Verificação da tarefa:

```text
pytest tests/integracao/test_silver_minio.py -q
6 passed in 35.95s
pytest -m integracao -q
11 passed, 348 deselected in 31.96s
pytest -q
359 passed in 126.48s (0:02:06)
```

Nenhum teste falhou; as fixtures da T-11 e o código de produção não mudaram. "Regras fora da spec" do plano: nenhuma.

### Arquivos gerados
- `tests/integracao/test_silver_minio.py` (novo, 6 testes com `@pytest.mark.integracao`, MinIO em Testcontainers pelas fixtures da T-11)
- `specs/tasks.md` (T-25 concluída, com dois testes novos na linha "Teste:", nota e rastreabilidade de RF-23 e RF-24)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com os seis testes separados e os dois nomes novos acrescentados ao tasks.md e à rastreabilidade. Silver testada contra MinIO real com o raw dos cassetes gravado pelo gravador do coletor: duas execuções com as mesmas chaves e linhas (quarentena igual exceto gerado_em), raw intocado, silver de outro group_id intocada, contrato divergente sem alterar nada, partição antiga de preco_diario apagada e DESCRIBE de cada Parquet publicado igual ao contrato. Fixtures da T-11 reaproveitadas sem mudança.
## 2026-11-23 — Etapa: execução da T-26 (primeira geração real da silver)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que opera o pipeline com cuidado. Executa uma única tarefa, prova o resultado com a saída real do terminal e para.

[R] Pedido
Execute somente a tarefa T-26 de specs/tasks.md: a primeira geração real da silver no bucket da turma. Eu autorizo explicitamente, nesta tarefa, os comandos que gravam e apagam no bucket via python -m silver (só em silver/ e quarentena/ com group_id=24325). Siga esta ordem:
1. mostre o plano dos comandos e espere minha confirmação;
2. rode PYTHONPATH=src .venv/bin/python -m silver e mostre o log completo e o código de saída;
3. rode uma segunda vez e mostre que o resultado é o mesmo (mesmas contagens por tabela, código 0);
4. liste, só lendo, as chaves publicadas em silver/*/group_id=24325/ e quarentena/*/group_id=24325/;
5. baixe, só lendo, os Parquet publicados e mostre o DESCRIBE de cada um (com hive_partitioning desligado), comparando com o contrato;
6. para a conferência manual do RF-15, mostre a lista de todos os produtos com tipo_produto "selado" (product_id e nome) e a contagem de cartas, Code Cards e selados; não decida sozinho se a regra está certa, eu confiro;
7. salve as saídas dos passos 2 a 6 em docs/evidencias/T-26_primeira_silver.md, sem nenhum valor de credencial;
8. marque a T-26 como concluída em specs/tasks.md (com a conferência dos selados pendente da minha resposta), acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Resultado esperado: código 0 nas duas execuções; preco_diario com uma partição para cada data do raw (17, 18, 19, 21 e 22/11, sem 20/11); cambio_diario com os dias úteis do período; DESCRIBE igual ao contrato em todas as tabelas.
Commit proposto: docs(T-26): primeira silver real e evidencia [RF-13 a RF-24]

[A] Ajustes
- Não leia nem imprima o .env; o próprio comando carrega as variáveis.
- Não altere nenhum código; se algo falhar, pare, mostre o log e explique, sem tentar corrigir.
- Nenhuma gravação ou remoção fora de silver/ e quarentena/ com group_id=24325; nada em raw/.
- Antes de salvar a evidência, confira que nenhum valor de credencial aparece nela.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O arquivo de evidência, as saídas reais, a lista de selados para a minha conferência e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md e src/silver/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado, incluindo o passo 0. Use a mensagem de commit com os requisitos do tasks.md: docs(T-26): primeira silver real e evidencia [RF-15, RF-22, RF-24]. Pode seguir.
```

### Saída dos comandos

As saídas completas das duas execuções, da listagem, do DESCRIBE e da lista de selados estão em `docs/evidencias/T-26_primeira_silver.md`. Resumo das execuções:

```text
1ª: {"tipo": "resumo", "gerado_em": "2026-11-23T13:39:38+00:00", "publicado": true, "objetos_publicados": 9, "objetos_apagados": 0, "erro": null, "codigo_saida": 0}
2ª: {"tipo": "resumo", "gerado_em": "2026-11-23T13:40:01+00:00", "publicado": true, "objetos_publicados": 9, "objetos_apagados": 0, "erro": null, "codigo_saida": 0}
diff das linhas por tabela: linhas por tabela identicas
```

Conferência de segredos da evidência:

```text
grep -inE "authorization|signature|x-amz-credential|akia|secret|password|token|access_key|endpoint" docs/evidencias/T-26_primeira_silver.md
6:- Bucket: o bucket da turma (nome e endpoint omitidos; vêm de `BUCKET` e `S3_ENDPOINT_URL`).
320:Este arquivo não contém valores de ... (texto da própria conferência)
pytest tests/unidade/test_evidencias.py -q
15 passed in 0.04s
```

Comparação dos valores de configuração com o texto da evidência, num processo que imprime só booleanos (nenhum valor exibido): S3_ENDPOINT_URL, S3_ACCESS_KEY e S3_SECRET_KEY não aparecem; o valor de BUCKET é o nome público `tcg` do AGENTS.md e só aparece dentro de `tcgplayer`, nunca como palavra isolada.

### Arquivos gerados
- `docs/evidencias/T-26_primeira_silver.md` (novo: listagem antes, log das duas execuções, listagem depois, DESCRIBE, tabelas pequenas, contagem por tipo e lista dos 27 selados)
- `specs/tasks.md` (T-26 concluída, com a conferência dos selados pendente)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado, com os seis testes separados e os dois nomes novos acrescentados ao tasks.md e à rastreabilidade. Silver testada contra MinIO real com o raw dos cassetes gravado pelo gravador do coletor: duas execuções com as mesmas chaves e linhas (quarentena igual exceto gerado_em), raw intocado, silver de outro group_id intocada, contrato divergente sem alterar nada, partição antiga de preco_diario apagada e DESCRIBE de cada Parquet publicado igual ao contrato. Fixtures da T-11 reaproveitadas sem mudança.

## 2026-11-23 — Etapa: T-26, conferência do RF-15 e fatos da primeira silver

### Prompt (literal)

```text
Conferência do RF-15 feita: os 27 selados estão corretos (todos são produtos lacrados), e as 331 cartas, incluindo os 7 Code Cards, também. Regra de tipo_produto validada com dados reais em 23/11; registre isso na evidência e troque, na spec, o "hipótese, validação pendente" do RF-15 por "validada com os dados reais em 2026-11-23 (docs/evidencias/T-26_primeira_silver.md)".
Registre também na evidência e na seção de fatos da spec: 20/11 é feriado nacional (Dia da Consciência Negra, Lei 14.759/2023), então não há PTAX nem CDI nessa data, independentemente da lacuna de coleta; a lacuna de 20/11 afeta só os preços do TCGplayer.
Registre como fato na spec que a coleção não tem produto "Booster Box" na tabela produto; isso será tratado na spec v3, na carteira "selado".
Atualize a nota da T-26 em specs/tasks.md (conferência concluída). Não rode git add, git commit nem git push.
```

### Saída dos testes

```text
pytest tests/unidade/test_evidencias.py -q
15 passed in 0.04s
```

### Arquivos gerados
- `specs/spec.md` (RF-15: regra validada com os dados reais em 2026-11-23; em "Fatos, lacunas e suposições", a hipótese do tipo_produto vira fato e entram os fatos do feriado de 20/11 e da ausência de "Booster Box")
- `docs/evidencias/T-26_primeira_silver.md` (seções 5 e 6: feriado de 20/11, resultado da conferência dos selados e ausência de "Booster Box")
- `specs/tasks.md` (nota da T-26: conferência concluída)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Primeira silver real aprovada: duas execuções com código 0 e as mesmas contagens, raw intocado, DESCRIBE igual ao contrato nas cinco tabelas e nenhuma partição de preço em 20/11. Conferência manual do RF-15: os 27 selados e as 331 cartas (7 Code Cards) estão corretos; regra validada com dados reais. Registrado que 20/11 é feriado nacional (sem PTAX nem CDI) e que a coleção não tem booster box, a tratar na carteira da spec v3.
## 2026-11-23 — Etapa: implementação da T-27 (job silver no workflow)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que configura pipelines agendados no GitHub Actions com cuidado com segredos. Executa uma única tarefa e para.

[R] Pedido
Implemente somente a T-27 de specs/tasks.md: o job silver no workflow .github/workflows/coleta.yml. Siga esta ordem:
1. mostre o plano e o trecho completo do workflow que vai mudar. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes novos em tests/unidade/test_workflow.py, rode e mostre que falham pelo motivo esperado;
3. altere o workflow;
4. valide o YAML localmente e rode o pytest inteiro, mostrando a saída real;
5. marque a T-27 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Elementos esperados, conforme o specs/plan.md:
  um job silver separado do job coleta, com needs: coleta e if: always(), para que uma falha da coleta não impeça a silver e uma falha da silver não marque a coleta como falha;
  os mesmos secrets e os mesmos valores públicos do job coleta;
  passo que roda PYTHONPATH=src python -m silver;
  o job silver fica vermelho quando o comando sai com código diferente de zero;
  nada no job silver escreve em raw/ (a guarda do código já garante; o teste confere que o job não chama o coletor);
  quando a opção forcar_falha estiver marcada, o comportamento do job silver vai no plano.
Commit proposto: ci(T-27): silver no workflow depois da coleta [RF-22, RNF-05]

[A] Ajustes
- Faça só a T-27; não altere o job coleta além do necessário.
- Nenhum valor de segredo no workflow; só referências a secrets.
- Não rode o coletor nem a silver contra o bucket e não dispare o workflow.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Não declare sucesso sem mostrar a saída dos comandos.

[T] Tipo de saída
O trecho alterado do workflow, os testes, a saída da validação e do pytest e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, .github/workflows/coleta.yml e tests/unidade/test_workflow.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Decisões:
1. timeout-minutes: 15 no job silver, com o comentário "hipótese, validação pendente (a geração real da T-26 levou cerca de 20 s)".
2. Mantenha if: always().
3. Use o tipo ci: acrescente "ci" à lista de tipos de commit do AGENTS.md (seção de convenção de commits), registrando que ele já foi usado na T-10 e serve para mudanças no workflow. Não altere mais nada no AGENTS.md.
Validação só com yaml.safe_load e os testes; não instale nenhuma ferramenta nova. Pode seguir.
```

### Saída dos testes

Antes de alterar o workflow (`pytest tests/unidade/test_workflow.py -q`):

```text
E       KeyError: 'silver'
tests/unidade/test_workflow.py:84: KeyError
E       KeyError: 'silver'
tests/unidade/test_workflow.py:96: KeyError
FAILED tests/unidade/test_workflow.py::test_job_silver_depois_da_coleta_mesmo_com_falha
FAILED tests/unidade/test_workflow.py::test_job_silver_usa_secrets_e_nenhum_valor_literal
FAILED tests/unidade/test_workflow.py::test_job_silver_roda_python_m_silver
3 failed, 4 passed in 0.12s
```

(O primeiro falhou em `set(jobs) == {"coleta", "silver"}`, sem o job `silver`.)

Validação do YAML (`yaml.safe_load`) depois da alteração:

```text
yaml.safe_load: ok
gatilhos: ['schedule', 'workflow_dispatch']
job coleta: needs=None if=None timeout=15 passos=['Checkout', 'Python 3.14', 'Instalar dependencias', 'Rodar o coletor']
job silver: needs=coleta if=always() timeout=15 passos=['Checkout', 'Python 3.14', 'Instalar dependencias', 'Gerar a silver']
codigo: 0
```

Depois da alteração:

```text
pytest tests/unidade/test_workflow.py -q
7 passed in 0.08s
pytest -q
362 passed in 125.43s (0:02:05)
```

### Arquivos gerados
- `.github/workflows/coleta.yml` (job `silver` depois da coleta; cabeçalho com RF-22 e RNF-05; job coleta sem mudança)
- `tests/unidade/test_workflow.py` (três testes do job silver com `yaml.safe_load`; docstring cita a T-27; os quatro testes atuais sem mudança)
- `AGENTS.md` (tipo de commit `ci` na lista, já usado na T-10)
- `specs/tasks.md` (T-27 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Job silver separado no workflow, com needs: coleta e if: always(), os mesmos secrets e valores públicos do job coleta e o comando PYTHONPATH=src python -m silver; não lê a opção forcar_falha e não chama o coletor. Timeout de 15 minutos como hipótese. Tipo de commit ci acrescentado ao AGENTS.md, coerente com o commit da T-10. Testes novos falharam antes pelo motivo esperado e passaram depois.
## 2026-11-23 — Etapa: evidências do Actions da T-10 e da T-27

### Prompt (literal)

```text
[C] Personagem
Você é um engenheiro de dados que registra evidências de execuções reais com precisão. Nesta etapa você só lê logs e escreve documentação; não altera código.

[R] Pedido
Monte as evidências pendentes da T-10 e da T-27 a partir dos logs reais do GitHub Actions, usando só leitura com o gh CLI (por exemplo gh run list --workflow coleta.yml e gh run view <id> --log). Crie:
1. docs/evidencias/T-10_workflow.md com: a lista das execuções do workflow coleta (número, evento, data e hora, resultado); o log do passo "Rodar o coletor" da execução manual #1 (quatro ja_existia), da falha forçada #2 (código 2) e da primeira execução agendada que gravou um dia novo (#8, dia 19/11); e o resumo de uma execução agendada que deu ja_existia de madrugada sem "fora da janela" (#9 ou #10).
2. docs/evidencias/T-27_silver_workflow.md com o log da execução manual #24: os dois jobs (coleta com quatro ja_existia, silver com as cinco tabelas, a verificação aprovada e código 0).
Se o gh não estiver autenticado ou não conseguir ler algum log, pare e me diga qual, sem inventar conteúdo.
Remova a pendência de evidência da T-10 e da T-27 em specs/tasks.md.

[A] Ajustes
- Só comandos de leitura do gh; não dispare nenhum workflow.
- Antes de salvar, confira que nenhum valor de credencial aparece (o GitHub mascara os secrets com ***; mantenha assim) e rode pytest tests/unidade/test_evidencias.py -q.
- Não altere nenhum código. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Os dois arquivos de evidência, a saída do test_evidencias.py e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/tasks.md e docs/evidencias/ antes de começar. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Observação do agente
- Todos os logs pedidos foram lidos com `gh run view <id> --log` (#1, #2, #8, #9, #10, #24). Também foram lidos #3, #4 e #20 para conferência.
- A #8 não é a primeira execução agendada que gravou um dia novo: a #4 (2026-11-19 02:33 UTC) gravou o dia 18/11 (`"gravado": 4`). A evidência registra a #8 como a primeira com a nova definição de D (T-28) e cita o resumo literal da #4.
- Para a madrugada, foi usada a #9 (03:45 UTC), com o resumo da #10 em seguida.

### Saída dos testes

```text
pytest tests/unidade/test_evidencias.py -q
15 passed in 0.05s
```

### Arquivos gerados
- `docs/evidencias/T-10_workflow.md`
- `docs/evidencias/T-27_silver_workflow.md`
- `specs/tasks.md` (pendência de evidência da T-10 e da T-27 removida)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovado. Evidências da T-10 e da T-27 montadas a partir dos logs reais do GitHub Actions lidos com o gh CLI: execução manual, falha forçada, primeira gravação agendada de um dia novo (#4, dia 18/11, corrigindo o prompt, que citava a #8), primeira gravação depois da nova data D (#8), madrugada com ja_existia (#9 e #10) e a execução #24 com os jobs coleta e silver. Um commit só para as duas evidências. Nenhuma credencial nos arquivos.

## 2026-11-23 — Etapa: spec v3 (gold, dashboard e carteira)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de requisitos de dados. Escreve requisitos verificáveis, cada um com critério de aceite Dado/Quando/Então que um teste ou comando confirma. Não escreve código.

[R] Pedido
Atualize specs/spec.md para a versão 3, cobrindo o que a seção "Próximas versões" deixou para depois, sem alterar os requisitos existentes (continue a numeração a partir do último RF e RNF). Origem de todos os itens: enunciado do projeto (página de direcionamentos e Aula 08), salvo indicação.
1. Leitura da silver da turma: a gold lê a silver de todas as coleções do bucket (curinga em silver/<tabela>/*/...), só leitura; registre como fato o achado da T-22: ao ler caminhos com group_id=<id>/, o DuckDB cria group_id a partir do caminho como BIGINT; a leitura precisa declarar como trata isso e garantir os tipos do contrato. Uma silver de colega fora do contrato não pode derrubar a gold inteira: defina o comportamento.
2. Gold em esquema estrela no DuckDB, em gold/group_id=24325/: fato_preco_diario (grão: um produto, num acabamento, num dia; com market_price_brl, a cotação aplicada e data_ptax), fato_cambio_diario (um dia de calendário: PTAX aplicada, data do boletim de origem e CDI do dia, zero em dia sem taxa), dim_produto, dim_colecao (com série Scarlet & Violet ou Mega Evolution), dim_data e dim_acabamento. Dias desde o lançamento calculados na consulta, não guardados. Teste do grão.
3. Conversão para reais: o preço do dia D usa a PTAX de fechamento de D ou do dia útil anterior mais próximo, nunca uma posterior (ASOF JOIN); teste com a semana de 09/10 a 13/10/2026 (fim de semana e feriado de 12/10); 20/11 é feriado nacional.
4. Decomposição da variação em reais: (1 + r_brl) = (1 + r_usd) × (1 + r_cambio), em efeito da carta, efeito do câmbio e efeito cruzado.
5. Dashboard em Streamlit com as cinco perguntas, valores em reais e chave para ver em dólar, imagem das cartas citadas e link para a página do produto:
   P1 cartas que mais valorizaram e desvalorizaram desde o início da coleta, em reais, com a decomposição, só cartas acima de US$ 1 no primeiro dia, dois rankings de 10;
   P2 índice base 100: média dos selados contra a soma das cartas de raridade Double Rare em diante;
   P3 valor da coleção no dia em reais (um exemplar de cada carta) em base 100 por coleção da turma, com a PTAX em base 100;
   P4 participação de cada raridade no valor total no último dia e número de cartas que somam 80% do valor, por coleção;
   P5 retorno contra volatilidade (desvio-padrão dos retornos diários) das cartas da turma acima de US$ 5;
   filtros de preço mínimo em dólar; raridade Code Card fora de P1, P3 e P4; nulo não entra em média; lacunas aparecem como lacunas, sem interpolar; aviso sobre os limites do dado.
6. Desafio da carteira de R$ 1.000 no primeiro dia de coleta, avaliada todo dia pelo valor de liquidação: carteiras selado (booster box em unidades inteiras; esta coleção não tem booster box na tabela produto, então vale "o selado de maior preço com preço no primeiro dia", com a escolha registrada em ADR), cesta_raras (R$ 100 em cada uma das 10 cartas de maior market_price no primeiro dia, unidades inteiras), propria (regra registrada em ADR com commit anterior ao primeiro cálculo), dolar e cdi (juros compostos só em dia útil); compra pela PTAX de venda e liquidação pela PTAX de compra; taxa de venda como parâmetro (15% como hipótese em ADR), resultado com e sem taxa; sobra em caixa rende CDI; sem informação do futuro (a composição usa só o primeiro dia, com teste); preço ausente usa o último observado, marcado no painel, sem gravar nada na silver; métricas retorno acumulado, excesso sobre o CDI, perda máxima e dias com preço carregado.
7. Resultado diário das cinco carteiras em gold_turma/carteira/group_id=24325/carteira.parquet no contrato comum: data DATE, group_id INTEGER, carteira VARCHAR, valor_brl DOUBLE, retorno_acumulado DOUBLE, taxa_venda DOUBLE; placar da turma no dashboard.
8. Reprocessamento da gold a partir da silver com um comando, idempotente; escrita só em gold/ e gold_turma/ com group_id=24325.
9. Lacunas conhecidas da série (20/11 sem coleta) e o primeiro dia de coleta (17/11) como fatos.

[E] Exemplos
Use o formato dos requisitos existentes, com Origem, Dado/Quando/Então e Verificação.

[A] Ajustes
- Números sem fonte entram como "hipótese, validação pendente".
- Não escolha bibliotecas além do que o enunciado já fixa (DuckDB para a gold, Streamlit ou outra biblioteca Python para o dashboard); detalhes ficam para o plano.
- Atualize a rastreabilidade e a seção "Fatos, lacunas e suposições".
- Não escreva código. Não rode git add, git commit nem git push.

[T] Tipo de saída
Somente specs/spec.md. Mostre primeiro a lista dos novos requisitos (só títulos) e as decisões que precisam de mim, espere minha confirmação, depois as seções novas e alteradas.

[E] Extras
Leia AGENTS.md, docs/00_persona.md, docs/01_objetivos_negocio.md, specs/spec.md, specs/plan.md e docs/evidencias/T-26_primeira_silver.md. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
As evidências da T-10 e da T-27 já foram commitadas (668e164). Lista de requisitos aprovada. Decisões:
1. Aprovada: hive_partitioning desligado, DESCRIBE com tipos exatos e exclusão da coleção inteira fora do contrato, com alerta e código 0; silver desta coleção fora do contrato dá código diferente de zero.
2. Aprovada: fatos e dimensões em gold/group_id=24325/ com todas as coleções aprovadas, identificadas pelo group_id.
3. PTAX de venda no market_price_brl, como no exemplo do ASOF JOIN do enunciado.
4. Aprovada como você recomendou.
5. Leitura literal das unidades inteiras na cesta_raras, com a sobra em caixa rendendo CDI; Code Cards fora da cesta, porque o enunciado diz que não são colecionáveis. Registre em ADR.
6, 7 e 9: aprovadas como você recomendou.
8. Aprovada a lista como hipótese, validação pendente, a conferir contra os valores distintos de raridade na silver na primeira tarefa da gold; P2 só para a BLK.
Suposições aprovadas, com uma mudança no selado: como esta coleção não tem booster box e o selado de maior preço provavelmente é uma "Case" acima de R$ 1.000 (o que zeraria a carteira), a regra da carteira selado passa a ser "o selado de maior preço com preço no primeiro dia, excluindo os produtos de distribuidor cujo nome termina em Case ou Display", com a escolha registrada em ADR (o enunciado permite). Se mesmo assim custar mais de R$ 1.000, compra 0 unidades e fica em caixa, como você propôs.
Pode escrever as seções novas e alteradas. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os ADRs (carteira selado, cesta_raras, carteira propria e taxa de venda de 15%) foram registrados na spec como exigência anterior ao primeiro cálculo da carteira. Os arquivos em `docs/adr/` não foram criados nesta etapa, porque a saída pedida é só `specs/spec.md`.
- Interpretações registradas como suposição na spec: P1 só para a coleção 24325; PTAX e CDI da gold só da silver desta coleção; taxa de venda só sobre produtos (não sobre dólar nem caixa); P2 usa um exemplar de cada carta, como P3 e P4.

### Arquivos gerados
- `specs/spec.md` (versão 3: RF-27 a RF-50 e RNF-07; cabeçalho, RNF-06, "Próximas versões", rastreabilidade e "Fatos, lacunas e suposições" atualizados; requisitos anteriores sem mudança)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovada a spec v3 (RF-27 a RF-50 e RNF-07): leitura da silver da turma com tipos do contrato e exclusão de coleção fora do contrato; gold em estrela com todas as coleções aprovadas; conversão pela PTAX de venda via ASOF JOIN; decomposição carta x câmbio; dashboard com P1 a P5 e as regras gerais; carteira com cinco estratégias e contrato comum em gold_turma. Cesta_raras com unidades inteiras literais e se/m Code Cards; carteira selado sem produtos Case ou Display, por a coleção não ter booster box; escolhas a registrar em ADR. Lista de raridades da P2 como hipótese a validar na silver.

## 2026-11-23 — Etapa: plano e tarefas da gold, da carteira e do dashboard (T-29 a T-54)

### Prompt 1 (literal)

```text
[C] Personagem
Você é arquiteto de software de dados e líder técnico. Justifica cada escolha técnica com um requisito e quebra o trabalho em tarefas pequenas, cada uma provada por um teste. Não escreve código nesta etapa.

[R] Pedido
Atualize specs/plan.md e specs/tasks.md para cobrir a v3 da spec (RF-27 a RF-50 e RNF-07), sem alterar o que já existe.
1. No specs/plan.md, acrescente:
   - diagrama C4 de contêineres e componentes em Mermaid da gold, da carteira e do dashboard, com a silver dos colegas e o lake da turma como sistemas externos;
   - tabela de escolhas técnicas (escolha, alternativa descartada, requisito). Escolhas já decididas: a gold lê a silver de todas as coleções baixando os Parquet com boto3 (só leitura) e consultando localmente com DuckDB, com hive_partitioning desligado; a gold e a gold_turma são gravadas como Parquet localmente e publicadas com a mesma guarda e a mesma ordem da silver (verificar, publicar, apagar); comando próprio python -m gold, que também calcula a carteira; dashboard em Streamlit, que lê a gold publicada (com cache) e não grava nada no lake; um job gold no workflow, depois do job silver;
   - onde ficam as ADRs exigidas pela spec v3 (modelagem em estrela, carteira selado sem Case/Display, cesta_raras com unidades inteiras e sem Code Cards, taxa de venda de 15%, regra da carteira própria).
2. No specs/tasks.md, acrescente as tarefas a partir da T-29, em ordem, cada uma com requisitos, arquivos, teste que a prova, comando e dependências. Sugestão de sequência:
   T-29 leitura da silver da turma (download, DESCRIBE com tipos exatos, exclusão da coleção fora do contrato) e conferência da lista de raridades da P2 contra os valores distintos da silver;
   T-30 ADR da modelagem em estrela (documento, antes do código da gold);
   T-31 dimensões (dim_colecao, dim_produto, dim_data, dim_acabamento);
   T-32 fato_cambio_diario (PTAX aplicada por ASOF, CDI do dia);
   T-33 fato_preco_diario (market_price_brl, cotação aplicada, data_ptax, teste do grão e teste de 09/10 a 13/10/2026);
   T-34 decomposição da variação em reais (função pura);
   T-35 escrita, verificação, publicação da gold e comando python -m gold;
   T-36 integração da gold com Testcontainers;
   T-37 ADRs da carteira (selado, cesta_raras, taxa de venda e regra da carteira própria), com commit antes de qualquer cálculo;
   T-38 composição das cinco carteiras no primeiro dia, sem informação do futuro;
   T-39 valor de liquidação diário, CDI, preço carregado e métricas;
   T-40 publicação da gold_turma/carteira no contrato comum;
   T-41 base do dashboard: dependência streamlit, leitura da gold, chave reais/dólar, aviso dos limites do dado e nova medição do tempo da suíte (pendência da T-22);
   T-42 a T-46 perguntas P1 a P5;
   T-47 placar da turma;
   T-48 job gold no workflow;
   T-49 primeira gold real, primeira carteira e evidência.
   Ajuste a sequência se encontrar motivo, explicando.

[E] Exemplos
Use o formato das tarefas existentes, com Requisitos, Arquivos, Teste, Comando e Depende de.

[A] Ajustes
- Toda escolha do plano aponta para um RF ou RNF existente; nada sem requisito.
- Testes de unidade sem rede e sem Docker; integração com Testcontainers.
- Cada tarefa cabe em cerca de 30 minutos; cada requisito da v3 aparece em pelo menos uma tarefa (tabela final requisito → tarefa → teste).
- Mermaid sem ponto e vírgula nos rótulos; nomes iguais no diagrama e no texto.
- Não escreva código. Não rode git add, git commit nem git push.

[T] Tipo de saída
Somente specs/plan.md e specs/tasks.md. Mostre primeiro a lista de tarefas (títulos e requisitos) e a tabela de escolhas, espere minha confirmação, depois grave.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md e requirements.txt. Ao gravar, acrescente o prompt em docs/prompts.md. Pare ao final.
```

### Prompt 2 (literal)

```text
Lista de tarefas e tabela de escolhas aprovadas, incluindo os ajustes de sequência (T-29 a T-54). Decisões:
1. Dashboard só local, com streamlit run dashboard/app.py e as credenciais do ambiente.
2. dim_data da menor à maior data da preco_diario das coleções aprovadas.
3. A regra da carteira própria será decidida por mim na T-39; deixe o ADR 0005 previsto no plano, sem regra.
4. Sequência aprovada.
Pode gravar specs/plan.md e specs/tasks.md, com a tabela requisito → tarefa → teste, acrescentar o prompt em docs/prompts.md e parar. Não rode git add, git commit nem git push.
```

### Observação do agente
- Ajustes de sequência em relação à sugestão, aprovados no prompt 2:
  - a conferência das raridades virou a T-30, separada da leitura da silver (T-29);
  - escrita e publicação (T-36) ficaram separadas do comando e do log (T-37);
  - liquidação com CDI (T-41) ficou separada de preço carregado e métricas (T-42);
  - a primeira gold real (T-44) e o job no workflow (T-45) vieram para antes do dashboard;
  - entraram duas tarefas novas: o painel da carteira (T-52, RF-46 e RF-47) e a conferência visual do dashboard (T-54, RF-38 e RF-46).
- Escolhas do plano que não estavam no prompt:
  - um Parquet por tabela em gold/group_id=24325/;
  - a guarda própria chave_gold_permitida;
  - consultas do painel em src/painel/, testadas sem Streamlit, e AppTest para a página;
  - Altair com versão fixada;
  - o job gold só roda se a silver terminar com sucesso;
  - ttl de 1 h do cache (hipótese, validação pendente).
- O ADR 0005 está previsto sem regra. A regra fica para a aluna na T-39.

### Arquivos gerados
- `specs/plan.md` (seção "Gold, carteira e dashboard (spec v3)" acrescentada no fim; o conteúdo anterior não mudou)
- `specs/tasks.md` (T-29 a T-54 e a tabela de rastreabilidade da v3 acrescentadas no fim; o conteúdo anterior não mudou)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovados o plano e as tarefas da v3 (T-29 a T-54), com os ajustes de sequência propostos: conferência das raridades separada da leitura, publicação da gold em duas tarefas, carteira em três, gold real e workflow antes do dashboard, painel da carteira e conferência visual acrescentados. Silver da turma lida com boto3 e DuckDB local com hive_partitioning desligado; gold em Parquet por tabela com contrato próprio e publicação com guarda; dashboard Streamlit só local, lendo a gold publicada com cache. dim_data a partir de 17/11. Regra da carteira própria a decidir na T-39.

## 2026-11-23 — Etapa: adendo ao RF-27 e ao RF-28 (plano da T-29)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-29 de specs/tasks.md (leitura da silver da turma). Siga esta ordem:
1. mostre o plano: arquivos, funções, como os Parquet de cada coleção são listados e baixados (só leitura), como o DESCRIBE é feito com hive_partitioning desligado, como se confere que o group_id do arquivo é igual ao do caminho, o que acontece com uma coleção fora do contrato e com a própria coleção 24325 fora do contrato, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-29 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso em memória, com Parquet gerados pelas funções da silver):
  duas coleções no contrato são lidas, com group_id INTEGER vindo do arquivo, e não BIGINT do caminho;
  uma coleção com uma tabela fora do contrato (coluna faltando ou tipo diferente) sai inteira, com alerta, e as outras seguem;
  um arquivo cujo group_id interno é diferente do segmento group_id= do caminho é tratado como fora do contrato;
  se a coleção 24325 estiver fora do contrato, a leitura sinaliza erro (a gold não pode ser publicada);
  a leitura só chama list_objects_v2 e get_object; nenhum put, delete ou copy;
  prefixos fora de silver/ nunca são listados.
Commit proposto: feat(T-29): leitura da silver da turma com contrato [RF-27, RF-28, RNF-06]

[A] Ajustes
- Faça só a T-29; a conferência das raridades com o bucket real é a T-30.
- Reaproveite silver.contrato e as funções de leitura de esquema da T-22.
- Testes só com S3 falso; nenhum acesso ao bucket real.
- Siga o RF-27, o RF-28 e o RNF-06 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/silver/ e src/coleta/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-29 aprovado, e as cinco regras também, como você propôs. Antes do código, edite apenas specs/spec.md, como adendo ao RF-27 e ao RF-28:
1. chave fora do padrão (sem group_id=, com dois segmentos, com valor que não é inteiro simples ou com "..") é ignorada com "alerta: chave fora do padrao", sem tirar nenhuma coleção;
2. objeto que não termina em .parquet no prefixo de uma coleção é ignorado com o mesmo alerta, sem tirar a coleção;
3. a conferência de que o group_id do arquivo é igual ao do caminho vale só para colecao, produto e preco_diario, que têm essa coluna; em cambio_diario e cdi_diario a coleção é identificada só pelo caminho;
4. group_id nulo em qualquer linha conta como diferente do caminho (arquivo fora do contrato); arquivo com zero linhas passa;
5. falha na listagem do bucket faz a leitura inteira falhar, com o prefixo e a classe do erro, e o comando sai com código 1.
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-29 inteira. Nesta etapa saiu só o plano, com a seção "Regras fora da spec". O prompt 2 aprovou o plano e as cinco regras, e pediu que entrassem na spec antes do código.
- Adendo de 2026-11-23 no RF-27: regras 3, 4 e 5. Adendo no RF-28: regras 1 e 2. Cada requisito ganhou o motivo do adendo e os testes na Verificação. O cabeçalho da spec cita o adendo. Nenhuma outra linha mudou.
- A T-29 (testes e código) continua pendente e será implementada depois do commit deste adendo, conforme o gate do AGENTS.md (nenhum código sem requisito commitado antes).

### Arquivos gerados
- `specs/spec.md` (adendo de 2026-11-23 ao RF-27 e ao RF-28, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-29 escritas como adendo ao RF-27 e ao RF-28 antes do código: chave fora do padrão e objeto que não é Parquet ignorados com alerta; conferência do group_id só nas tabelas que têm a coluna; group_id nulo tira o arquivo do contrato e arquivo vazio passa; falha na listagem derruba a leitura com código 1.

## 2026-11-23 — Etapa: implementação da T-29 (leitura da silver da turma)

### Prompt (literal)

```text
Spec commitada (e72d901). Pode implementar a T-29 conforme o plano aprovado, com as cinco regras agora escritas no RF-27 e no RF-28. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

O pedido original da T-29 (prompt 1) e a aprovação do plano com as cinco regras (prompt 2) estão na entrada anterior, "adendo ao RF-27 e ao RF-28 (plano da T-29)".

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ModuleNotFoundError: No module named 'gold'`, porque o módulo ainda não existia. Não faltava nenhuma dependência: duckdb, boto3 e silver importaram normalmente.
- Os Parquet da 24325 são gerados com `silver.parquet.escrever_tabela`. Os das outras coleções e os casos fora do contrato são cópias feitas no DuckDB com `SELECT * REPLACE/EXCLUDE`, porque os modelos da silver só aceitam a 24325.
- A 24325 fora do contrato não lança exceção. `propria_aprovada` fica falso e as demais coleções continuam no resultado, para o log da T-37 mostrar todas.
- A falha na listagem lança `ErroListagemSilver`, com o prefixo e a classe do erro.
- O log de alertas usa uma linha JSON por alerta, no logger `gold`, e omite os campos vazios.
- Nenhum código da silver nem da coleta mudou. Nenhum acesso ao bucket real.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_leitura.py -q`):
```text
ImportError while importing test module '/workspaces/projeto-tcg-blk/tests/unidade/test_gold_leitura.py'.
tests/unidade/test_gold_leitura.py:17: in <module>
    from gold.leitura import ErroListagemSilver, ler_silver_da_turma
E   ModuleNotFoundError: No module named 'gold'
ERROR tests/unidade/test_gold_leitura.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 4.24s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_leitura.py -q`):
```text
.......................                                                  [100%]
23 passed in 8.78s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
385 passed in 120.43s (0:02:00)
```

### Arquivos gerados
- `src/gold/__init__.py`
- `src/gold/leitura.py`
- `tests/unidade/test_gold_leitura.py`
- `specs/tasks.md` (T-29 marcada como concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Leitura da silver de todas as coleções só com list e get, nos prefixos silver/<tabela>/, com DESCRIBE de cada arquivo em hive_partitioning desligado e comparação com o contrato da silver. Coleção com arquivo fora do contrato, ilegível ou com tabela faltando sai inteira, com alerta; a 24325 fora do contrato sinaliza erro para a gold não ser publicada. Regras do adendo ao RF-27 e ao RF-28 implementadas. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-23 — Etapa: T-30 (raridades da BLK e silver da turma conferidas no bucket real)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que confere dados reais antes de construir em cima deles. Nesta tarefa você só lê o bucket; não grava nada.

[R] Pedido
Execute somente a tarefa T-30 de specs/tasks.md. Siga esta ordem:
1. mostre o plano dos comandos (só leitura) e espere minha confirmação;
2. leia, só lendo, silver/produto/group_id=24325/produto.parquet e mostre os valores distintos de raridade com a contagem de produtos de cada uma, separando cartas de selados;
3. mostre a lista hipotética da P2 (Double Rare, Ultra Rare, Illustration Rare, Special Illustration Rare, Black White Rare) ao lado dos valores reais, marcando quais existem e quais não, e quais raridades reais ficariam de fora; não decida sozinho, eu confiro;
4. rode ler_silver_da_turma (T-29) contra o bucket real, só lendo, e mostre quais group_id foram aprovados, quais ficaram fora do contrato e por quê (alertas), sem copiar dados dos colegas além das chaves e dos motivos;
5. salve as saídas dos passos 2 a 4 em docs/evidencias/T-30_raridades_e_turma.md, sem nenhum valor de credencial;
6. marque a T-30 como concluída em specs/tasks.md (com a conferência da lista pendente da minha resposta), acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Saída esperada no passo 3, como tabela: raridade | existe na BLK | número de cartas | entra na P2 pela hipótese.
Commit proposto: docs(T-30): raridades da BLK e silver da turma conferidas [RF-40, RF-27, RF-28]

[A] Ajustes
- Só list_objects_v2, head_object e get_object; nenhum put, delete ou copy.
- Use as funções de configuração e de cliente S3 do projeto; não leia nem imprima o .env.
- Não altere nenhum código.
- Antes de salvar a evidência, rode pytest tests/unidade/test_evidencias.py -q.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O arquivo de evidência, as saídas reais e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md e src/gold/leitura.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Pode executar. Use o nome T-30_raridades_e_turma.md e atualize a linha "Arquivos" da T-30 no tasks.md.
```

### Prompt 3 (literal)

```text
Conferência da lista da P2 concluída: as cinco raridades (Double Rare, Ultra Rare, Illustration Rare, Special Illustration Rare e Black White Rare) estão corretas para "Double Rare em diante"; Common, Uncommon, Rare e Code Card ficam fora. Atualize o RF-40 em specs/spec.md, trocando "hipótese, validação pendente" por "validada com os dados reais em 2026-11-23 (docs/evidencias/T-30_raridades_e_turma.md)", registre a conferência na evidência e atualize a nota da T-30 em specs/tasks.md (conferência concluída). Não rode git add, git commit nem git push.
```

### Observação do agente
- O script de conferência ficou fora do repositório, no scratchpad da sessão. Ele usa `carregar_env_local`, `carregar_config` e `criar_cliente_s3` do projeto. O cliente vai envolvido num objeto que só repassa `list_objects_v2`, `head_object` e `get_object`. Nenhum valor do `.env` foi lido ou impresso pelo agente.
- Chamadas ao S3 na execução: 5 list, 1 head e 38 get. Código 0 e stderr vazio.
- As cinco raridades da hipótese existem na BLK. Illustration Rare tem 69 das 92 cartas da lista, um ponto a considerar na conferência da aluna.
- Três coleções da turma estão no bucket (24269, 24325 e 24541), todas aprovadas, sem alertas.
- Nenhum código mudou.
- Prompt 3: a aluna confirmou a lista da P2 sem mudanças. Para a spec não se contradizer, a linha de hipóteses da v3 em "Fatos, lacunas e suposições" também foi ajustada: a lista saiu das hipóteses e entrou como fato, com a mesma origem.
- O nome da evidência em `specs/tasks.md` foi atualizado de `T-30_raridades.md` para `T-30_raridades_e_turma.md`.

### Saída dos testes
Antes de salvar a evidência (`.venv/bin/pytest tests/unidade/test_evidencias.py -q`):
```text
15 passed in 0.03s
```
Depois de salvar:
```text
15 passed in 0.03s
```

### Arquivos gerados
- `docs/evidencias/T-30_raridades_e_turma.md`
- `specs/tasks.md` (T-30 concluída e conferência da lista registrada; linha "Arquivos" atualizada)
- `specs/spec.md` (RF-40: lista validada com os dados reais em 2026-11-23; a lista saiu das hipóteses e virou fato em "Fatos, lacunas e suposições")
- `docs/prompts.md` (esta entrada)

### Decisão humana
Conferência aprovada: as cinco raridades da hipótese existem na BLK e são as de Double Rare em diante; Common, Uncommon, Rare e Code Card ficam fora da P2. Lista validada no RF-40. A leitura da silver da turma contra o lake real aprovou as três coleções presentes (24269, 24325 e 24541), sem alertas.

## 2026-11-23 — Etapa: T-31 (ADR 0001, modelagem em estrela da gold)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um arquiteto de software de dados que registra decisões de forma honesta, com alternativas reais e custos. Nesta tarefa você só escreve documentação; não escreve código de produção.

[R] Pedido
Execute somente a tarefa T-31 de specs/tasks.md: escreva docs/adr/0001-gold-modelagem-estrela.md. Siga esta ordem:
1. mostre o rascunho completo da ADR e, se a T-31 prevê um teste (por exemplo test_adr_tem_secoes_e_cita_requisito), o plano desse teste; espere minha confirmação;
2. grave a ADR e, se previsto, escreva o teste, rode e mostre a saída real;
3. marque a T-31 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Seções esperadas (formato da Aula 01): Status; Contexto e forças; Requisitos e cenários relacionados; Alternativas consideradas; Decisão e tática; Consequências positivas e negativas; Riscos; Evidência necessária; Condição de revisão.
A ADR precisa citar as cinco perguntas do dashboard (P1 a P5) e o desafio da carteira, mostrando que cada uma é uma agregação de fato_preco_diario ou de fato_cambio_diario por alguma dimensão.
Alternativas a discutir, com o motivo de cada uma ter sido descartada: tabela larga única (preço já com todos os atributos do produto), uma tabela por coleção, arquivo .duckdb único em vez de Parquet por tabela, e consultar a silver diretamente sem gold.
Commit proposto: docs(T-31): adr da modelagem em estrela da gold [RF-29, RF-30, RF-31, RF-32, RF-33, RF-34, RF-36]

[A] Ajustes
- Use só fatos da spec, do plano e das evidências; números sem fonte marcados como "hipótese, validação pendente".
- Cite o achado do group_id BIGINT da T-22 e as três coleções aprovadas na T-30 onde forem pertinentes.
- Não escreva código da gold nesta tarefa.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
A ADR, a saída do teste (se houver) e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/evidencias/T-30_raridades_e_turma.md e docs/adr/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Rascunho da ADR 0001 e plano do teste aprovados, incluindo as nove seções no teste e a atualização da descrição em specs/tasks.md. Pode gravar e seguir.
```

### Observação do agente
- A ADR foi gravada igual ao rascunho aprovado.
- O teste exige as nove seções do formato da Aula 01 em todas as ADRs de `docs/adr/`. A descrição da T-31 em `specs/tasks.md` foi atualizada; antes citava só quatro seções.
- O risco "coleção de colega com datas anteriores a 17/11" se apoia na contagem de arquivos da T-30 (13 na 24269 contra 5 na 24325). As datas não foram lidas, por isso o risco está marcado como hipótese, validação pendente na T-44.
- Nenhum código de produção mudou.

### Saída dos testes
`.venv/bin/pytest tests/unidade/test_adr.py -v`:
```text
tests/unidade/test_adr.py::test_pasta_adr_nao_vazia PASSED               [ 33%]
tests/unidade/test_adr.py::test_adr_tem_secoes_e_cita_requisito[0001-gold-modelagem-estrela.md] PASSED [ 66%]
tests/unidade/test_adr.py::test_adr_0001_cita_p1_a_p5_a_carteira_e_as_quatro_alternativas PASSED [100%]

============================== 3 passed in 0.03s ===============================
```
`.venv/bin/pytest -m "not integracao and not vcr" -q`:
```text
370 passed, 18 deselected in 85.09s (0:01:25)
```

### Arquivos gerados
- `docs/adr/0001-gold-modelagem-estrela.md`
- `tests/unidade/test_adr.py`
- `specs/tasks.md` (T-31 concluída, descrição do teste com as nove seções e nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
ADR 0001 aprovada antes do código da gold: esquema estrela com dim_colecao, dim_produto, dim_data, dim_acabamento, fato_cambio_diario e fato_preco_diario, um Parquet por tabela; P1 a P5 e a carteira mostradas como agregações das duas fatos; quatro alternativas descartadas com motivo (tabela larga, tabela por coleção, arquivo .duckdb e silver direto). Risco das datas de colegas anteriores a 17/11 sem PTAX registrado para conferir na T-44. Teste exige as nove seções em toda ADR e as citações da ADR 0001.

## 2026-11-23 — Etapa: segundo adendo ao RF-28, RF-29 e RF-31 (plano da T-32)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-32 de specs/tasks.md (contrato da gold e as dimensões dim_colecao, dim_produto, dim_data e dim_acabamento), seguindo a ADR 0001. Siga esta ordem:
1. mostre o plano: arquivos, o dicionário do contrato da gold, as colunas e o grão de cada dimensão, de onde vem cada coluna, como a série é derivada e como dia_util é calculado, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-32 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (silver sintética de duas coleções em diretório temporário, lida pela função da T-29):
  dim_colecao: uma linha por group_id, com a série "Scarlet & Violet" para nome iniciado por "SV" e "Mega Evolution" para "ME";
  dim_produto: uma linha por (group_id, product_id), sem alterar os atributos da silver;
  dim_data: um dia de calendário, sem buraco, da menor à maior data da preco_diario das coleções aprovadas, com dia da semana, semana, mês e dia_util; teste com a semana de 09/10 a 13/10/2026 (sábado, domingo e o feriado de 12/10 sem dia_util);
  dim_acabamento: valores distintos da preco_diario, sem nulo;
  nenhuma coluna de dias desde o lançamento no contrato da gold (RF-36).
Commit proposto: feat(T-32): contrato da gold e dimensoes [RF-29, RF-30, RF-31, RF-32, RF-36]

[A] Ajustes
- Faça só a T-32; as fatos são da T-33 e da T-34, e a publicação da T-36.
- DuckDB em memória, com hive_partitioning desligado em toda leitura; tipos vindos do contrato da gold, não de inferência.
- Funções puras sobre arquivos locais, sem S3.
- Siga a spec e a ADR 0001 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md, src/silver/contrato.py e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Decisões:
1. Inclua a coluna semana INTEGER (semana ISO) na dim_data: o enunciado descreve a dim_data com "data, dia da semana, semana, mês". Acrescente ao RF-31.
2. Aprovada: grão quebrado na silver de um colega (colecao com zero ou mais de uma linha, produto com product_id repetido) tira a coleção inteira pela regra do RF-28, com "alerta: colecao fora do contrato" e motivo "grão quebrado", código 0; se for a 24325, nada é publicado.
3. Aprovada: prefixo "SV" e "ME" diferenciando maiúsculas; nome nulo dá série nula, com alerta.
4. Aprovada: sem nenhuma linha de preco_diario nas coleções aprovadas, a dim_data fica vazia, sem erro.
Antes do código, edite apenas specs/spec.md, como adendo ao RF-28, RF-29 e RF-31, acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-32 inteira. Nesta etapa saiu só o plano, com quatro "Regras fora da spec". O prompt 2 decidiu as quatro e pediu o adendo antes do código.
- Segundo adendo de 2026-11-23 na spec:
  - RF-28: grão quebrado (colecao com zero ou mais de uma linha, produto com product_id repetido) tira a coleção pela mesma regra, com o motivo "grão quebrado".
  - RF-29: o prefixo da série diferencia maiúsculas, e nome nulo dá série nula com alerta.
  - RF-31: coluna semana INTEGER (semana ISO 8601), intervalo da menor à maior data da preco_diario das coleções aprovadas e dim_data vazia sem preços.
  - Cada requisito ganhou o motivo e os testes na Verificação, e o cabeçalho cita o adendo.
- Também escrito no RF-31, como esclarecimento: "da menor à maior data das fatos" é o intervalo da preco_diario. Essa decisão da aluna já estava no plano v3 e na ADR 0001, mas não no requisito. Isso foi necessário para a regra 4 ter sentido.
- No RF-31 ficou registrado ainda que a semana ISO pode pertencer ao ano vizinho nos primeiros e últimos dias do ano, enquanto ano continua sendo o ano civil. Semanas conferidas: 09/10/2026 está na semana 41 e 13/10/2026 na semana 42.
- A T-32 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (segundo adendo de 2026-11-23 ao RF-28, RF-29 e RF-31, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-32 escritas na spec antes do código: coluna semana na dim_data, conforme o enunciado; grão quebrado na silver de colega tira a coleção inteira (RF-28); série por prefixo SV ou ME com maiúsculas e alerta para nome nulo; dim_data vazia sem erro quando não há preço.Regras encontradas no plano da T-32 escritas na spec antes do código: coluna semana na dim_data, conforme o enunciado; grão quebrado na silver de colega tira a coleção inteira (RF-28); série por prefixo SV ou ME com maiúsculas e alerta para nome nulo; dim_data vazia sem erro quando não há preço.

## 2026-11-23 — Etapa: implementação da T-32 (contrato da gold e dimensões)

### Prompt (literal)

```text
Spec commitada (e7c4a10). Pode implementar a T-32 conforme o plano aprovado, com as quatro regras agora escritas no RF-28, RF-29 e RF-31 (incluindo a coluna semana na dim_data e a conferência do grão quebrado antes de montar as dimensões). Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

O pedido original da T-32 (prompt 1) e as decisões sobre as quatro regras (prompt 2) estão na entrada anterior, "segundo adendo ao RF-28, RF-29 e RF-31 (plano da T-32)".

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ModuleNotFoundError: No module named 'gold.contrato'`. O helper `silver_turma`, o duckdb e o `gold.leitura` importaram normalmente.
- A silver sintética tem duas coleções: a 24325 ("SV: Black Bolt") e uma colega ("ME: Colega"). A colega tem preços em datas diferentes, um acabamento a mais, um acabamento nulo e uma PTAX própria em 10/10 e 12/10, que precisa ser ignorada no dia_util. A leitura passa por `ler_silver_da_turma` (T-29) com um S3 falso.
- `montar_dimensoes` cria as tabelas com CREATE TABLE nos tipos do contrato da gold e preenche com INSERT ... SELECT e CAST explícito. As fontes são lidas com `read_parquet([...], hive_partitioning = false, union_by_name = true)`.
- `conferir_grao` reaproveita o formato de alerta da T-29 (`_alertar` de `gold.leitura`). O código da T-29 não mudou.
- Ajuste depois da primeira execução verde: o `import duckdb` de `dimensoes.py` subiu para o topo do módulo. Os testes rodaram de novo.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_dimensoes.py -q`):
```text
tests/unidade/test_gold_dimensoes.py:14: in <module>
    from gold.contrato import CHAVES_GOLD, CONTRATO_GOLD
E   ModuleNotFoundError: No module named 'gold.contrato'
ERROR tests/unidade/test_gold_dimensoes.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.22s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_dimensoes.py -q`):
```text
13 passed in 6.13s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
401 passed in 116.98s (0:01:56)
```

### Arquivos gerados
- `src/gold/contrato.py`
- `src/gold/dimensoes.py`
- `tests/unidade/silver_turma.py`
- `tests/unidade/test_gold_dimensoes.py`
- `specs/tasks.md` (T-32 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Contrato da gold com as quatro dimensões; dim_colecao com série pelo prefixo SV ou ME e alerta para série nula; dim_produto sem alterar a silver; dim_data de calendário sem buraco da menor à maior data da preco_diario, com ano, mes, dia, semana ISO, dia da semana e dia_util pela cambio_diario da 24325; dim_acabamento distinta e sem nulo. Grão quebrado na silver de colega tira a coleção. Nenhuma coluna de dias desde o lançamento. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-23 — Etapa: T-33 (fato_cambio_diario)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-33 de specs/tasks.md (fato_cambio_diario), seguindo a ADR 0001. Siga esta ordem:
1. mostre o plano: arquivos, colunas e grão da fato, como o ASOF JOIN escolhe a PTAX (data_ptax menor ou igual à data, nunca posterior), de onde vem o CDI do dia e o que acontece em dia sem taxa, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-33 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir:
  uma linha por dia de calendário da dim_data;
  semana de 09/10 a 13/10/2026: sábado 10/10, domingo 11/10 e o feriado de 12/10 usam a PTAX de 09/10 (data_ptax = 09/10); 13/10 usa a do próprio dia;
  uma PTAX posterior nunca é usada, mesmo existindo (por exemplo, a de 13/10 nunca aparece em 12/10);
  ptax de compra e de venda aplicadas, com a data do boletim de origem;
  CDI do dia quando há taxa publicada e zero em dia sem taxa (fim de semana, feriado);
  dia anterior ao primeiro boletim disponível: o comportamento esperado vai no plano.
Commit proposto: feat(T-33): fato_cambio_diario com ptax por asof [RF-33, RF-35]

[A] Ajustes
- Faça só a T-33; a fato_preco_diario é da T-34.
- DuckDB em memória com ASOF JOIN; tipos vindos do contrato da gold.
- Use só a cambio_diario e a cdi_diario da 24325, como diz a ADR 0001.
- Siga a spec e a ADR 0001 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-33 aprovado. Pode seguir.
```

### Observação do agente
- O plano não precisou de nenhuma regra nova. O ASOF com data_ptax ≤ data, os nulos antes do primeiro boletim, o CDI zero em dia sem taxa e o uso só da silver da 24325 já estão no RF-33, no RF-35 e na ADR 0001.
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ModuleNotFoundError: No module named 'gold.fatos'`.
- Ajuste no código da T-32: `montar_dimensoes` criava uma tabela para cada entrada de `CONTRATO_GOLD`. Com a fato no contrato, passaria a criá-la também. Agora cria só as quatro dimensões (constante `DIMENSOES`). Os testes da T-32 continuam passando sem mudança.
- A colega dos testes tem uma PTAX própria em 10/10 e 12/10, com valores dez vezes maiores. Ela nunca aparece na fato, o que mostra que só a silver da 24325 é usada.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_fato_cambio.py -q`):
```text
tests/unidade/test_gold_fato_cambio.py:14: in <module>
    from gold.fatos import montar_fato_cambio
E   ModuleNotFoundError: No module named 'gold.fatos'
ERROR tests/unidade/test_gold_fato_cambio.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.70s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_fato_cambio.py -q`):
```text
7 passed in 3.60s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
408 passed in 136.97s (0:02:16)
```

### Arquivos gerados
- `src/gold/fatos.py`
- `src/gold/contrato.py` (fato_cambio_diario no contrato)
- `src/gold/dimensoes.py` (cria só as quatro dimensões)
- `tests/unidade/test_gold_fato_cambio.py`
- `specs/tasks.md` (T-33 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. fato_cambio_diario com uma linha por dia da dim_data; PTAX de compra e de venda por ASOF LEFT JOIN com data_ptax menor ou igual à data, nunca posterior, e data do boletim de origem; dia anterior ao primeiro boletim com PTAX nula; CDI do dia ou zero em dia sem taxa; só a silver da 24325. Testes com a semana de 09/10 a 13/10/2026 e com o feriado de 20/11/2026. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-25 — Etapa: adendo de 2026-11-25 ao RF-28 e RF-34 (plano da T-34)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-34 de specs/tasks.md (fato_preco_diario), seguindo a ADR 0001. Siga esta ordem:
1. mostre o plano: arquivos, colunas e grão da fato, de onde vem cada coluna, como o market_price_brl é calculado com a PTAX de venda aplicada da fato_cambio_diario (T-33), o que acontece com preço nulo e com dia sem PTAX, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-34 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (silver sintética de duas coleções, lida pela T-29, com as dimensões da T-32 e a fato_cambio_diario da T-33):
  grão: no máximo uma linha por (group_id, product_id, acabamento, data);
  integridade referencial: todo (group_id, product_id) existe na dim_produto e todo acabamento na dim_acabamento;
  semana de 09/10 a 13/10/2026: o preço de 13/10 usa a PTAX de 13/10, e um preço num dia sem boletim usa a do dia útil anterior, com data_ptax e a cotação aplicada visíveis na linha;
  market_price_brl = market_price em dólar × PTAX de venda aplicada; preço nulo continua nulo em dólar e em reais, nunca zero;
  dia sem coleta não gera linha (a lacuna continua lacuna);
  preço de colega numa data antes do primeiro boletim da 24325: o preço em reais fica nulo, sem inventar cotação.
Commit proposto: feat(T-34): fato_preco_diario com preco em reais [RF-34, RF-35]

[A] Ajustes
- Faça só a T-34; a decomposição é da T-35 e a publicação da T-36.
- DuckDB em memória; tipos vindos do contrato da gold; hive_partitioning desligado em toda leitura.
- Reaproveite o helper tests/unidade/silver_turma.py.
- Siga a spec e a ADR 0001 ao pé da letra; regras novas só depois da minha decisão.
- Sem rede nos testes. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-34 aprovado. R1, R2 e R3 também, como você recomendou: tratados como "grão quebrado" do RF-28. Antes do código, edite apenas specs/spec.md, estendendo o adendo de grão quebrado ao RF-28 e citando o RF-34:
- R1: linha repetida em (group_id, product_id, acabamento, data) na preco_diario;
- R2: acabamento nulo na preco_diario;
- R3: product_id da preco_diario que não existe na produto da mesma coleção.
Em qualquer dos três, a coleção sai inteira, com "alerta: colecao fora do contrato", a tabela preco_diario e o motivo, e o código continua 0; se for a 24325, nada é publicado e o código é diferente de zero.
Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Na implementação da T-34, essa conferência entra em conferir_grao, junto com a fato_preco_diario. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-34 inteira. Nesta etapa saiu só o plano, com três "Regras fora da spec" (R1 a R3). O prompt 2 aprovou o plano e as três regras e pediu o adendo antes do código.
- O plano liga a preco_diario das coleções aprovadas à fato_cambio_diario pela data (LEFT JOIN). A fato_cambio_diario já tem uma linha por dia do intervalo da preco_diario, com a PTAX escolhida por ASOF na T-33. Com isso, a escolha da PTAX não é refeita, e nenhuma regra nova foi necessária para a conversão, o preço nulo, o dia sem PTAX ou o dia sem coleta.
- Adendo de 2026-11-25 na spec:
  - RF-28: novo item com os três casos de grão quebrado na preco_diario, com o motivo da decisão. A Verificação ganhou os testes da colega com cada caso e da 24325.
  - RF-34: novo item dizendo que o grão e a integridade referencial são garantidos na entrada pelo RF-28, sem descartar linhas isoladamente.
  - O cabeçalho cita o adendo.
- O motivo do adendo cita o RF-16 (quarentena de produto desconhecido e de duplicata) e o RF-20 (acabamento obrigatório no modelo Pydantic). São eles que já garantem os três casos na silver desta coleção.
- A T-34 (testes e código, incluindo a extensão de `conferir_grao`) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (adendo de 2026-11-25 ao RF-28 e RF-34, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-34 escritas na spec antes do código: linha repetida no grão, acabamento nulo e product_id sem produto na preco_diario contam como grão quebrado (RF-28), tirando a coleção do colega com alerta ou impedindo a publicação se for a 24325. A conferência entra na implementação da T-34.

## 2026-11-25 — Etapa: implementação da T-34 (fato_preco_diario em reais)

O pedido original da T-34 (prompt 1) e as decisões sobre R1, R2 e R3 (prompt 2) estão na entrada anterior, "adendo de 2026-11-25 ao RF-28 e RF-34 (plano da T-34)".

### Prompt 3 (literal)

```text
Spec commitada (00e30ec). Pode implementar a T-34 conforme o plano aprovado, incluindo em conferir_grao a conferência de R1, R2 e R3 agora escrita no RF-28, com testes para os três casos (colega sai com alerta, 24325 impede a publicação). Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ImportError: cannot import name 'montar_fato_preco' from 'gold.fatos'`.
- `montar_fato_preco` liga a preco_diario das coleções aprovadas à fato_cambio_diario pela data (LEFT JOIN). A escolha da PTAX (data_ptax ≤ data, nunca posterior) vem do ASOF da T-33, que não é refeito.
- `conferir_grao` confere R1, R2 e R3 depois de colecao e produto. O alerta traz a tabela preco_diario e o detalhe "grão quebrado", o mesmo motivo do segundo adendo de 2026-11-23. Na 24325, `propria_aprovada` fica falso e `montar_dimensoes` levanta ValueError, então a gold não é montada nem publicada.
- Ajuste no teste da T-32: a fixture `colega_me` tinha uma linha com acabamento nulo, para mostrar que a dim_acabamento não tem nulo. Pelo adendo (R2), essa colega passaria a sair inteira. A linha foi retirada e os testes da T-32 não mudaram. O caso de acabamento nulo agora é coberto pelo teste da T-34.
- No teste de 09/10 a 13/10, a colega tem preços em 10/10 e 12/10 e uma PTAX própria dez vezes maior. A fato usa a PTAX de 09/10 da 24325 nos dois dias e nunca o boletim de 13/10. Ninguém coletou em 11/10, que tem linha na dim_data e na fato_cambio_diario, mas não na fato_preco_diario.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_fato_preco.py -q`):
```text
tests/unidade/test_gold_fato_preco.py:17: in <module>
    from gold.fatos import montar_fato_cambio, montar_fato_preco
E   ImportError: cannot import name 'montar_fato_preco' from 'gold.fatos' (/workspaces/projeto-tcg-blk/src/gold/fatos.py)
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_fato_preco.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 5.09s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_fato_preco.py -q`):
```text
13 passed in 5.86s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
421 passed in 130.70s (0:02:10)
```

### Arquivos gerados
- `src/gold/fatos.py` (montar_fato_preco)
- `src/gold/contrato.py` (fato_preco_diario no contrato)
- `src/gold/dimensoes.py` (conferir_grao com R1, R2 e R3 na preco_diario)
- `tests/unidade/test_gold_fato_preco.py`
- `tests/unidade/test_gold_dimensoes.py` (fixture colega_me sem acabamento nulo)
- `specs/tasks.md` (T-34 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. fato_preco_diario com uma linha por (group_id, product_id, acabamento, data), ligada à fato_cambio_diario pela data para reaproveitar a PTAX escolhida pelo ASOF da T-33; market_price_brl = market_price em dólar × PTAX de venda aplicada, com a cotação e a data_ptax visíveis; preço nulo continua nulo, dia sem coleta não gera linha e data antes do primeiro boletim fica sem preço em reais. Conferência de grão quebrado ampliada para R1, R2 e R3 da preco_diario. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-25 — Etapa: segundo adendo de 2026-11-25 ao RF-37 (plano da T-35)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-35 de specs/tasks.md (decomposição da variação em reais, RF-37), como função pura. Siga esta ordem:
1. mostre o plano: arquivo, assinatura da função, a fórmula, o que ela devolve e como trata preço inicial nulo ou zero e PTAX nula, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-35 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Fórmula do enunciado: (1 + r_brl) = (1 + r_usd) × (1 + r_cambio). Efeito da carta = r_usd; efeito do câmbio = r_cambio; efeito cruzado = r_usd × r_cambio; a soma dos três é r_brl.
Casos que os testes precisam cobrir:
  carta que sobe 10% em dólar com o dólar subindo 5%: r_brl = 15,5%, efeito cruzado = 0,5%, e a soma dos três efeitos é igual a r_brl;
  carta estável em dólar com o dólar caindo: toda a variação em reais é do câmbio;
  carta que cai em dólar enquanto o dólar sobe: os efeitos têm sinais opostos;
  o r_brl calculado pela decomposição bate com o calculado direto pelos preços em reais da fato_preco_diario;
  preço inicial nulo ou zero e PTAX nula: o comportamento esperado vai no plano.
Commit proposto: feat(T-35): decomposicao da variacao em reais [RF-37]

[A] Ajustes
- Faça só a T-35; os rankings da P1 são da T-47.
- Função pura em Python, sem S3, sem DuckDB obrigatório e sem rede.
- Siga o RF-37 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-35 aprovado, e o R1 também, como você recomendou: preço em dólar ou PTAX igual a zero em d0 não tem decomposição (devolve None, como o nulo); zero em d1 é uma variação válida de −100%. Antes do código, edite apenas specs/spec.md, como adendo de 2026-11-25 ao RF-37, acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-35 inteira. Nesta etapa saiu só o plano, com uma "Regra fora da spec" (R1: zero em d0). O prompt 2 aprovou o plano e a regra e pediu o adendo antes do código.
- O plano não precisou de outra regra. A fórmula, os três efeitos e o caso de nulo já estão no RF-37. O r_brl é a razão dos preços em reais (usd × ptax), a mesma conta do market_price_brl da fato_preco_diario (T-34).
- O adendo se chama "segundo adendo de 2026-11-25" porque o RF-28 e o RF-34 já receberam um adendo nesta data (commit 00e30ec).
- No RF-37 entraram três itens: a regra (zero em d0 sem decomposição, como o nulo; zero em d1 é −100%), o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- Conta conferida para zero em d1: r_usd = −1 dá r_brl = −1, e a soma dos efeitos fica −1 + r_cambio + (−1 × r_cambio) = −1, então a identidade continua valendo.
- A T-35 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (segundo adendo de 2026-11-25 ao RF-37, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regra encontrada no plano da T-35 escrita no RF-37 antes do código: preço em dólar ou PTAX igual a zero no primeiro dia não tem decomposição, como o nulo; zero no último dia é variação de −100%.

## 2026-11-25 — Etapa: implementação da T-35 (decomposição da variação em reais)

O pedido original da T-35 (prompt 1) e a decisão sobre o R1 (prompt 2) estão na entrada anterior, "segundo adendo de 2026-11-25 ao RF-37 (plano da T-35)".

### Prompt 3 (literal)

```text
Spec commitada (9271159). Pode implementar a T-35 conforme o plano aprovado, incluindo o R1 agora escrito no RF-37, com um teste para preço e PTAX zero em d0 e outro para zero em d1. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ModuleNotFoundError: No module named 'gold.decomposicao'`.
- `decompor` é uma função pura, sem S3, DuckDB ou rede. Ela devolve um dataclass imutável `Decomposicao`, ou None com preço ou PTAX nulo em d0 ou d1 ou igual a zero em d0. O r_brl é a razão dos preços em reais (usd × ptax), com a mesma conta do market_price_brl da T-34.
- Só o teste da soma usa DuckDB. Ele monta a gold sintética da 24325 (produto 1 Holofoil: US$ 10,00 com PTAX 5,31 em 09/10/2026 e US$ 11,00 com PTAX 5,41 em 13/10/2026) e compara a função com o r_brl calculado direto dos market_price_brl da fato, com diferença menor que 1e-9.
- Zero em d1, no preço ou na PTAX, dá r_brl = −100%, e a soma dos três efeitos também dá −100%.
- Nenhum arquivo de tarefa anterior mudou.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_decomposicao.py -q`):
```text
    from gold.decomposicao import Decomposicao, decompor
E   ModuleNotFoundError: No module named 'gold.decomposicao'
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_decomposicao.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.28s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_decomposicao.py -q`):
```text
13 passed in 0.73s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
434 passed in 121.47s (0:02:01)
```

### Arquivos gerados
- `src/gold/decomposicao.py`
- `tests/unidade/test_gold_decomposicao.py`
- `specs/tasks.md` (T-35 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Decomposição como função pura: (1 + r_brl) = (1 + r_usd) × (1 + r_cambio), com efeito da carta, do câmbio e cruzado somando r_brl; conferida contra o preço em reais da fato_preco_diario. Sem decomposição com valor nulo ou zero no primeiro dia; zero no último dia dá −100%. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-25 — Etapa: terceiro adendo de 2026-11-25 ao RF-50 (plano da T-36)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes e trata operações destrutivas com cuidado. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-36 de specs/tasks.md: escrita local do Parquet da gold, verificação do esquema contra o contrato da gold, guarda das chaves da gold e publicação na ordem verificar, publicar, apagar. Siga esta ordem:
1. mostre o plano: arquivos, funções, as chaves finais de cada tabela, como a guarda é aplicada antes de cada put e cada delete, a ordem das operações, o que acontece em cada tipo de falha e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-36 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso em memória):
  cada tabela da gold vira um Parquet em gold/group_id=24325/<tabela>.parquet, com DESCRIBE igual ao contrato da gold e linhas ordenadas pela chave do grão;
  verificação reprovada: nenhum put e nenhum delete;
  qualquer chave fora de gold/group_id=24325/ e gold_turma/carteira/group_id=24325/ é recusada antes do put ou do delete (RNF-07);
  nada em raw/, silver/ ou em outro group_id é escrito ou apagado;
  objeto antigo da gold que não foi regravado é apagado só depois dos puts;
  falha num put para sem apagar nada; falha num delete para e informa a chave (mesmas regras da silver).
Commit proposto: feat(T-36): escrita e publicacao da gold com guarda [RF-50, RNF-07]

[A] Ajustes
- Faça só a T-36; o comando python -m gold é da T-37 e a carteira da T-43.
- Reaproveite o padrão da silver (parquet.py e publicador.py) sem mudar o comportamento dela; se precisar extrair algo comum, explique no plano.
- Testes só com S3 falso; nenhum acesso ao bucket real.
- Siga o RF-50 e o RNF-07 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md, src/silver/parquet.py, src/silver/publicador.py e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-36 aprovado, e o R1 também, como você recomendou. Sobre a observação do carteira.parquet, siga o RF-50 ao pé da letra, sem adendo. Mude o plano para esta etapa apenas: editar specs/spec.md com o adendo de 2026-11-25 ao RF-50, deixando claro que "sem apagar nada" vale para configuração inválida, silver desta coleção fora do contrato, esquema divergente e falha num put; numa falha de delete, vale a regra do RF-24 (para no primeiro delete que falhar, informa a chave, os novos ficam publicados e os antigos restantes saem na próxima execução). Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-36 inteira. Nesta etapa saiu só o plano, com uma "Regra fora da spec" (R1). O prompt 2 aprovou o plano e o R1 e pediu o adendo antes do código.
- **R1:** a redação do RF-50 ("falha num put ou num delete, sem apagar nada nesses casos") contradizia a "mesma ordem do RF-24" citada no próprio requisito. Numa falha de delete, os deletes anteriores já aconteceram.
- O adendo se chama "terceiro adendo de 2026-11-25" porque o RF-28 e o RF-34 (commit 00e30ec) e o RF-37 (commit 9271159) já receberam adendos nesta data.
- No RF-50 entraram:
  - os casos em que nada é apagado (configuração inválida, silver desta coleção fora do contrato, esquema divergente e falha num put);
  - a regra do RF-24 para a falha num delete;
  - o motivo;
  - os testes na Verificação.

  O cabeçalho cita o adendo.
- O carteira.parquet segue o RF-50 ao pé da letra, sem adendo. A listagem de objetos antigos inclui `gold_turma/carteira/group_id=24325/` desde a T-36, embora o carteira.parquet só seja gerado na T-43.
- A T-36 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (terceiro adendo de 2026-11-25 ao RF-50, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Contradição encontrada no plano da T-36 corrigida no RF-50 antes do código: "sem apagar nada" vale para configuração inválida, silver fora do contrato, esquema divergente e falha num put; numa falha de delete, vale a regra do RF-24, como na silver.

## 2026-11-25 — Etapa: implementação da T-36 (escrita, verificação e publicação da gold)

O pedido original da T-36 (prompt 1) e a decisão sobre o R1 e o carteira.parquet (prompt 2) estão na entrada anterior, "terceiro adendo de 2026-11-25 ao RF-50 (plano da T-36)".

### Prompt 3 (literal)

```text
Spec commitada (b6fdaa8). Pode implementar a T-36 conforme o plano aprovado, com a regra de falha num delete agora escrita no RF-50. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução falharam na coleta com `ModuleNotFoundError: No module named 'gold.publicador'`, o primeiro import do arquivo; `gold.parquet` também não existia.
- **Primeira execução depois do código:** 19 testes passaram e 3 falharam. O erro estava nas expectativas de ordem dos testes, não no código: na ordenação de chaves, `gold/` vem antes de `gold_turma/`, porque `/` vem antes de `_`. Corrigi as expectativas, sem mudar o código (1ª das duas tentativas permitidas).
- **Teste de falha num delete:** agora quem falha é o segundo delete. Assim ele mostra o anterior já feito e os restantes ainda no bucket, como manda o terceiro adendo ao RF-50.
- **Escrita:** a fixture grava as linhas de cada tabela em ordem decrescente da chave. Isso prova que a ordem do Parquet vem do ORDER BY da escrita, e não da ordem de inserção.
- **Reaproveitamento da silver**, sem mudar nenhum arquivo dela: `ler_esquema`, `Divergencia` e `Verificacao` de `silver.parquet`, e `ErroPublicacao` de `silver.publicador`. A guarda da gold é própria (`chave_gold_permitida` e `ErroChaveGoldProibida`) e usa `chave_permitida` da coleta.
- **carteira.parquet:** pelo RF-50 ao pé da letra, um carteira.parquet já publicado e não regravado é apagado. O teste de ordem documenta isso.
- Nenhum teste acessa o bucket real.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_publicador.py -q`):
```text
    import gold.publicador as publicador
E   ModuleNotFoundError: No module named 'gold.publicador'
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_publicador.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.25s
```

Primeira execução depois do código (expectativa de ordem errada nos testes):
```text
FAILED tests/unidade/test_gold_publicador.py::test_listar_publicados_so_nos_prefixos_da_gold
FAILED tests/unidade/test_gold_publicador.py::test_ordem_verifica_publica_e_depois_apaga
FAILED tests/unidade/test_gold_publicador.py::test_falha_num_delete_para_e_informa_a_chave
3 failed, 19 passed in 4.05s
```

Depois da correção dos testes (`.venv/bin/pytest tests/unidade/test_gold_publicador.py -q`):
```text
22 passed in 3.55s
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
456 passed in 134.01s (0:02:14)
```

### Arquivos gerados
- `src/gold/parquet.py`
- `src/gold/publicador.py`
- `tests/unidade/test_gold_publicador.py`
- `specs/tasks.md` (T-36 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado em modo plan, com aprovação manual das edições. Gold escrita localmente em um Parquet por tabela, ordenado pela chave do grão, e verificada por DESCRIBE contra o contrato da gold. Publicação por uma única função de put e uma de delete, com a guarda restrita a gold/group_id=24325/ e gold_turma/carteira/group_id=24325/; ordem verificar, publicar e só então apagar; esquema divergente ou falha num put não apagam nada; falha num delete segue o RF-24. Reaproveita funções da silver sem alterá-la. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-25 — Etapa: quarto adendo de 2026-11-25 ao RF-50 (plano da T-37)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-37 de specs/tasks.md (comando python -m gold e log). Siga esta ordem:
1. mostre o plano: arquivos, funções, a sequência do comando (configuração, leitura da silver da turma, grão, dimensões, fatos, escrita, verificação e publicação), o formato de cada linha do log, os códigos de saída para cada caso e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-37 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (S3 falso, relógio e diretório temporário injetados):
  o comando não aceita parâmetros (como o coletor e a silver);
  a configuração é lida antes de qualquer chamada; configuração inválida sai com 2, sem chamadas ao S3;
  o log traz uma linha por coleção (aprovada ou fora do contrato, com o motivo), uma linha por tabela da gold com o número de linhas, os alertas (série indefinida, chave fora do padrão), o resultado da verificação e uma linha de resumo;
  código 0 quando a gold é publicada, mesmo com coleção de colega fora do contrato;
  código diferente de zero quando a 24325 está fora do contrato (nada publicado), quando a verificação reprova, quando a listagem falha e quando um put ou um delete falha;
  nenhum valor de credencial no log;
  o instante é lido uma única vez, em UTC.
Commit proposto: feat(T-37): comando e log da gold [RF-28, RF-50]

[A] Ajustes
- Faça só a T-37; a integração com MinIO é da T-38 e a carteira entra na T-43.
- Use as funções das T-29 a T-36; nada de reimplementar leitura, dimensões, fatos ou publicação.
- Siga o padrão do comando e do log da silver (T-24).
- Testes só com S3 falso; nenhum acesso ao bucket real.
- Siga o RF-28 e o RF-50 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois, o comando para rodar a gold de verdade e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, src/silver/reprocessamento.py e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-37 aprovado. As três regras também, iguais às da silver: 1) chave recusada pela guarda e exceção inesperada saem com 1, sem publicar nem apagar nada, e a exceção inesperada aparece no log só com a classe; 2) linhas_publicadas conta só as linhas dos arquivos cujo put deu certo; 3) opção (a): quando nada é gerado, o log tem só as linhas por coleção (quando houver) e o resumo. Antes do código, redija o adendo de 2026-11-25 ao RF-50 em specs/spec.md com essas três regras, acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-37 inteira. Nesta etapa saiu só o plano, com três "Regras fora da spec". O prompt 2 aprovou o plano e as três regras e pediu o adendo antes do código.
- O plano aprovado acrescenta a `publicar_gold` (T-36) dois parâmetros opcionais que só observam, `ao_verificar` e `ao_publicar`, como em `silver.reprocessamento.reprocessar`. Assim o comando registra a verificação e os puts feitos mesmo quando uma exceção interrompe a publicação. A ordem e as falhas da T-36 não mudam.
- Os alertas de coleção fora do contrato, chave fora do padrão e série indefinida já saem no logger `gold` pelas funções das T-29 e T-32. O comando não os repete.
- O adendo se chama "quarto adendo de 2026-11-25", porque o RF-28 e o RF-34, o RF-37 e o RF-50 (terceiro adendo, commit b6fdaa8) já receberam adendos nesta data.
- No RF-50 entraram:
  - chave recusada pela guarda do RNF-07 e exceção inesperada saem com código 1, sem publicar nem apagar nada, e a exceção aparece no log só com a classe;
  - "linhas publicadas" conta só os puts que deram certo (0 com o esquema divergente; só os puts anteriores à falha num put; todos numa falha de delete);
  - quando nada é gerado (configuração inválida, 24325 fora do contrato, falha na listagem da silver), o log traz só as linhas por coleção, quando houver, e o resumo;
  - o motivo e os testes na Verificação.

  O cabeçalho cita o adendo.
- A T-37 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (quarto adendo de 2026-11-25 ao RF-50, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-37 escritas no RF-50 antes do código, iguais às da silver: chave recusada pela guarda e exceção inesperada saem com 1 sem publicar nem apagar; linhas_publicadas conta só os puts que deram certo; quando nada é gerado, o log tem só as linhas por coleção e o resumo.

## 2026-11-25 — Etapa: implementação da T-37 (comando python -m gold e log)

O pedido original da T-37 (prompt 1) e a decisão sobre as três regras (prompt 2) estão na entrada anterior, "quarto adendo de 2026-11-25 ao RF-50 (plano da T-37)".

### Prompt 3 (literal)

```text
Spec commitada (5895bab). Pode implementar a T-37 conforme o plano aprovado, com as três regras agora escritas no RF-50. Ao final, mostre a saída do pytest antes e depois, o comando para rodar a gold de verdade e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Prompt 4 (literal)

```text
Confira se a suíte completa terminou, mostre a saída real e siga com o passo 5 da T-37.
```

### Observação do agente
- Os testes foram escritos antes do código. Na primeira execução, a coleta falhou com `ModuleNotFoundError: No module named 'gold.reprocessamento'`.
- **Primeira execução depois do código:** 17 testes passaram e 3 falharam. O código gravava a situação da coleção como "colecao fora do contrato" (a constante do alerta), e não como "fora do contrato", conforme o plano aprovado. Corrigi o código, sem mudar os testes (1ª das duas tentativas permitidas).
- **Reaproveitamento:** `src/gold/reprocessamento.py` só encadeia as funções das T-29 a T-36 e monta o log. Não reimplementa leitura, grão, dimensões, fatos, escrita nem publicação.
- **Mudança na T-36:** `publicar_gold` ganhou os observadores opcionais `ao_verificar` e `ao_publicar`, como o `reprocessar` da silver. A ordem e as falhas não mudaram, e os testes da T-36 continuam passando sem alteração.
- **Alertas:** os de coleção fora do contrato, chave fora do padrão e série indefinida saem pelas próprias funções das T-29 e T-32, no logger `gold`, e o comando não os repete.
- **Primeira tentativa da suíte completa:** foi interrompida pela aluna antes de terminar e não deixou saída. A segunda rodou até o fim (abaixo).
- Nenhum teste acessa o bucket real. A gold não foi rodada contra o bucket; a primeira execução real é a T-44.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_cli.py -q`):
```text
tests/unidade/test_gold_cli.py:16: in <module>
    import gold.reprocessamento as reprocessamento
E   ModuleNotFoundError: No module named 'gold.reprocessamento'
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_cli.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 3.23s
```

Primeira execução depois do código (situação da coleção com o rótulo errado no código):
```text
FAILED tests/unidade/test_gold_cli.py::test_log_por_colecao_aprovada_ou_fora_do_contrato
FAILED tests/unidade/test_gold_cli.py::test_saida_diferente_de_zero_com_24325_fora_do_contrato[tabela_ausente]
FAILED tests/unidade/test_gold_cli.py::test_saida_diferente_de_zero_com_24325_fora_do_contrato[grao_quebrado]
3 failed, 17 passed in 7.81s
```

Depois da correção (`.venv/bin/pytest tests/unidade/test_gold_cli.py -q && .venv/bin/pytest -m "not integracao and not vcr" -q`):
```text
20 passed in 6.01s
458 passed, 18 deselected in 127.98s (0:02:07)
```

Suíte inteira, com a integração (`.venv/bin/pytest -q`):
```text
476 passed in 154.88s (0:02:34)
```

### Arquivos gerados
- `src/gold/reprocessamento.py`
- `src/gold/__main__.py`
- `src/gold/publicador.py` (observadores opcionais em `publicar_gold`)
- `tests/unidade/test_gold_cli.py`
- `specs/tasks.md` (T-37 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Comando python -m gold sem parâmetros, com a configuração lida antes de qualquer chamada e o instante lido uma vez em UTC; usa as funções das T-29 a T-36, com dois observadores opcionais na publicação que não mudam a ordem nem as falhas. Log JSON com uma linha por coleção, uma por tabela, a verificação e o resumo, sem credenciais. Código 0 com a gold publicada, mesmo com colega fora do contrato; 1 com a 24325 fora do contrato, esquema divergente, falha na listagem, num put ou num delete, guarda ou exceção inesperada; 2 com configuração inválida. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-25 — Etapa: implementação da T-38 (integração da gold com Testcontainers)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-38 de specs/tasks.md (integração da gold com Testcontainers). Siga esta ordem:
1. confirme que o Docker responde e mostre o plano: arquivos, fixtures (reaproveite as de tests/integracao/conftest.py), testes e comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva os testes e rode;
3. ajuste o mínimo necessário nas fixtures para os testes passarem; se algum teste revelar defeito no código de produção, pare e me mostre antes de corrigir;
4. rode a verificação da tarefa, os testes de integração e o pytest inteiro e mostre a saída real;
5. marque a T-38 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir, contra um MinIO real em contêiner, com a silver de duas coleções gravada no próprio teste (pode gerar a silver com python -m silver a partir do raw dos cassetes, mais uma coleção sintética de colega):
  python -m gold (main) rodado duas vezes: as mesmas chaves e as mesmas linhas em cada tabela da gold;
  chaves e sha256 de raw/ e silver/ iguais antes e depois das duas execuções;
  gold sintética de outro group_id intacta (RNF-07);
  coleção de colega fora do contrato: a gold é publicada sem ela, com código 0;
  o DESCRIBE de cada Parquet da gold publicado, lido do MinIO com hive_partitioning desligado, bate com o contrato da gold.
Commit proposto: test(T-38): integracao da gold com minio em testcontainers [RF-27, RF-28, RF-50, RNF-06, RNF-07]

[A] Ajustes
- Faça só a T-38; a carteira é das T-39 a T-43.
- Imagem coollabsio/minio:RELEASE.2025-10-15T17-29-55Z, credenciais geradas na hora, como na T-11 e na T-25.
- Marque os testes com @pytest.mark.integracao e pule com motivo explícito se o Docker não responder.
- Nada do .env e nada do bucket da turma.
- Siga a spec ao pé da letra; regras novas só depois da minha decisão.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, src/gold/, tests/integracao/ e tests/unidade/silver_turma.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-38 aprovado, incluindo o sys.path.insert para importar o silver_turma e o sexto teste registrado na nota da tarefa. Pode seguir.
```

### Observação do agente
- O Docker respondeu (servidor 29.9.2). O plano não trouxe nenhuma regra fora da spec.
- **Montagem da silver:** feita no próprio teste, só no MinIO do contêiner:
  - raw dos cassetes gravado com `gravar_raw_base` (T-25);
  - silver da 24325 gerada por `python -m silver` (`main`);
  - colega 24326 copiada da 24325 com `colecao_de_colega` (`tests/unidade/silver_turma.py`, importado por `sys.path.insert`);
  - colega 24327 sem `cdi_diario`, fora do contrato;
  - gold sintética da 99999 em `gold/` e em `gold_turma/carteira/`.
- `python -m gold` (`main`) roda com o cliente boto3 real criado do ambiente do contêiner. O ambiente é um dicionário montado no teste, então o `.env` não é lido.
- Os seis testes passaram na primeira execução. Nenhum defeito apareceu no código de produção, e nenhuma fixture do `conftest.py` mudou.
- O sexto teste (`test_colega_fora_do_contrato_gold_publicada_sem_ela`) foi pedido no prompt 1 e está registrado na nota da T-38.
- Nenhum teste acessa o bucket da turma.

### Saída dos testes
Verificação da tarefa (`.venv/bin/pytest tests/integracao/test_gold_minio.py -q`):
```text
......                                                                   [100%]
6 passed in 27.31s
```

Testes de integração (`.venv/bin/pytest -m integracao -q`):
```text
17 passed, 465 deselected in 59.04s
```

Suíte inteira (`.venv/bin/pytest -q`):
```text
482 passed in 187.99s (0:03:07)
```

### Arquivos gerados
- `tests/integracao/test_gold_minio.py`
- `specs/tasks.md` (T-38 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Gold testada contra MinIO real, a partir da silver gerada pelo python -m silver com o raw dos cassetes e de duas coleções de colega (uma válida e uma sem cdi_diario): duas execuções com as mesmas chaves e linhas; raw, silver e quarentena intocados; colega fora do contrato excluída com código 0; só chaves de gold/group_id=24325/ alteradas, com a gold sintética de outro group_id intacta; DESCRIBE de cada Parquet publicado igual ao contrato da gold. Fixtures reaproveitadas sem mudança.

## 2026-11-25 — Etapa: T-39 (ADRs 0002 a 0005 da carteira)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um arquiteto de software de dados que registra decisões de forma honesta, com alternativas reais e custos. Nesta tarefa você só escreve documentação e lê dados; não escreve código de produção.

[R] Pedido
Execute somente a tarefa T-39 de specs/tasks.md: as ADRs 0002 a 0005 da carteira, com commit antes de qualquer cálculo. Siga esta ordem:
1. leia, só lendo, a silver real da 24325 (produto e preco_diario de 2026-11-17, com hive_partitioning desligado) e mostre:
   - os selados com market_price em 17/11, em ordem decrescente de preço, marcando os que terminam em Case ou Display;
   - qual produto a regra da carteira selado escolhe (o de maior preço sem Case nem Display) e quantas unidades inteiras R$ 1.000 compram pela PTAX de venda de 17/11;
   - o market_price do Black Bolt Elite Trainer Box (product_id 630686) em 17/11 e quantas unidades R$ 1.000 compram;
   - as 10 cartas de maior market_price em 17/11 sem Code Card e quantas unidades R$ 100 compram de cada;
   espere minha confirmação;
2. mostre os rascunhos completos das quatro ADRs e espere minha confirmação:
   - 0002 carteira selado: o selado de maior preço com preço em 17/11, excluindo os produtos cujo nome termina em Case ou Display (a coleção não tem booster box);
   - 0003 cesta_raras: R$ 100 em cada uma das 10 cartas de maior market_price em 17/11, em unidades inteiras, sem Code Cards, com a sobra em caixa rendendo CDI;
   - 0004 taxa de venda: 15% como hipótese, com resultado também sem taxa;
   - 0005 carteira própria, decisão da aluna: R$ 1.000 em unidades inteiras do Black Bolt Elite Trainer Box (product_id 630686, a versão de varejo, não a exclusiva do Pokémon Center), comprado pela PTAX de venda de 17/11, com a sobra em caixa rendendo CDI; motivo: é o selado de varejo mais comprado por colecionadores; se o 630686 não tiver preço em 17/11, a carteira fica toda em caixa rendendo CDI;
3. grave as ADRs, rode o teste das ADRs (test_adr.py) e mostre a saída real;
4. marque a T-39 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Cada ADR segue as nove seções da Aula 01, já exigidas pelo test_adr.py, e cita os RF da carteira (RF-44 a RF-47).
Commit proposto: docs(T-39): adrs da carteira [RF-44, RF-45]

[A] Ajustes
- Só leitura no bucket: list_objects_v2, head_object e get_object; nenhum put, delete ou copy. Use as funções de configuração e de cliente S3 do projeto.
- Se a regra da carteira selado escolher o mesmo produto 630686 da carteira própria, pare e me avise antes de escrever as ADRs.
- Nenhum código de cálculo da carteira nesta tarefa.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Os dados do passo 1, os rascunhos das ADRs, a saída do teste e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/ e tests/unidade/test_adr.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Confirmo a opção (a): regras literais nos rascunhos. Registre nas ADRs 0002 e 0003, em Consequências e Riscos, que com os preços reais de 17/11 as carteiras selado e cesta_raras ficam 100% em caixa rendendo CDI (o selado escolhido custa R$ 1.503,95; a carta mais barata do top 10 custa R$ 245,81), que isso foi consultado ao professor no canal da turma, e na Condição de revisão: "se o professor definir outra regra, a spec ganha um adendo e esta ADR é revista antes da entrega". Pode mostrar os rascunhos das quatro ADRs.
```

### Prompt 3 (literal)

```text
Rascunhos aprovados, com uma correção na ADR 0004: em Riscos, troque "(RF-52, a definir no dashboard)" por "(painel da carteira, tarefa T-52, RF-46 e RF-47)", porque não existe RF-52. Pode gravar as quatro ADRs, rodar o test_adr.py, marcar a T-39 e registrar o prompt. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Leitura do bucket:** a silver real da 24325 foi lida só com list e get, por um script de rascunho fora do repositório. O script usa `carregar_env_local`, `carregar_config` e `criar_cliente_s3` do projeto, e o cliente fica embrulhado num proxy que recusa qualquer operação além de list_objects_v2, head_object e get_object. Os arquivos lidos foram `silver/produto/group_id=24325/produto.parquet`, `silver/preco_diario/group_id=24325/data=2026-11-17/preco.parquet` e `silver/cambio_diario/group_id=24325/cambio.parquet`, todos com hive_partitioning desligado. Nada da configuração foi impresso, e nada foi escrito no bucket.
- **Dados de 17/11** (PTAX de venda de 5,7851):
  - o selado escolhido pela regra do RF-44 é o 630687 "Black Bolt Pokemon Center Elite Trainer Box (Exclusive)", a US$ 259,97, ou R$ 1.503,95: 0 unidades e R$ 1.000 em caixa;
  - o 630686 "Black Bolt Elite Trainer Box" custa US$ 151,99, ou R$ 879,28: 1 unidade e R$ 120,72 em caixa;
  - o top 10 de cartas sem Code Card vai de R$ 3.477,66 a R$ 245,81: 0 unidades em todas e R$ 1.000 em caixa.
- **Selado e própria:** a regra do selado não escolheu o 630686, então não foi preciso parar.
- **Decisão da aluna:** regras literais do RF-44 (opção (a)). As ADRs 0002 e 0003 registram que selado e cesta_raras ficam 100% em caixa e que isso foi consultado ao professor no canal da turma.
- Correção em 2026-11-26: o professor não foi consultado no canal da turma; a questão será levada à mentoria de 05/12/2026.
- **ADR 0005:** registra o viés de retrospectiva, porque a escolha foi feita em 25/11 com os preços de 17/11 a 25/11 visíveis.
- **Correção da aluna:** o rascunho da ADR 0004 citava um "RF-52" que não existe na spec. Foi trocado por "(painel da carteira, tarefa T-52, RF-46 e RF-47)", e a T-52 foi conferida em `specs/tasks.md`.
- Nenhum código de cálculo da carteira foi escrito, e `src/gold/carteira.py` não existe.

### Saída do teste
`.venv/bin/pytest tests/unidade/test_adr.py -q`:
```text
.......                                                                  [100%]
7 passed in 0.03s
```

### Arquivos gerados
- `docs/adr/0002-carteira-selado-sem-case-display.md`
- `docs/adr/0003-cesta-raras-unidades-inteiras-sem-code-cards.md`
- `docs/adr/0004-taxa-de-venda-15.md`
- `docs/adr/0005-carteira-propria.md`
- `specs/tasks.md` (T-39 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
ADRs 0002 a 0005 aprovadas antes de qualquer cálculo da carteira. Selado: maior selado com preço em d0 sem Case nem Display; cesta_raras: R$ 100 em cada um dos 10 pares mais caros sem Code Card, em unidades inteiras; taxa de venda de 15% como hipótese, com resultado também sem taxa; carteira própria, decisão da aluna: unidades inteiras do Black Bolt Elite Trainer Box de varejo (630686). Com os preços reais de 17/11, selado e cesta_raras ficam 100% em caixa pela regra literal; mantida a regra do enunciado, e a questão será levada ao professor na mentoria de 05/12/2026. Viés de retrospectiva da escolha da carteira própria registrado na ADR 0005.

## 2026-11-26 — Etapa: adendo de 2026-11-26 ao RF-44 (plano da T-40)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-40 de specs/tasks.md (composição das cinco carteiras em d0, sem informação do futuro), seguindo as ADRs 0002 a 0005. Siga esta ordem:
1. mostre o plano: arquivos, funções, a entrada (só as linhas de d0), o que cada carteira compra e como a sobra vai para o caixa, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec ou nas ADRs, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-40 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (preços sintéticos de d0, sem rede):
  selado: Case e Display excluídos, unidades inteiras pela PTAX de venda de d0, sobra em caixa, selado acima de R$ 1.000 com 0 unidades;
  cesta_raras: os 10 pares mais caros sem Code Card, R$ 100 em cada, unidades inteiras, carta acima de R$ 100 com 0 unidades;
  propria: unidades inteiras do 630686 e sobra em caixa; sem preço em d0, tudo em caixa;
  dolar: R$ 1.000 convertidos em dólar pela PTAX de venda de d0;
  cdi: R$ 1.000 em caixa;
  sem futuro: a função recebe só as linhas de d0, e mudar qualquer preço posterior a d0 não altera a composição;
  com os preços reais de 17/11 registrados nas ADRs (passados como dados no teste): selado e cesta_raras 100% em caixa, propria com 1 unidade e R$ 120,72 em caixa.
Commit proposto: feat(T-40): composicao das carteiras em d0 [RF-44]

[A] Ajustes
- Faça só a T-40; o valor diário é da T-41.
- Função pura em Python, sem S3 e sem rede.
- Siga o RF-44 e as ADRs 0002 a 0005 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0002 a 0005 e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-40 aprovado, e os itens 1 a 6 como você sugeriu: 1) reserva da cesta sem par vai inteira para o caixa; 2) nenhum selado elegível em d0 deixa R$ 1.000 em caixa; 3) 630686 com preço em mais de um acabamento usa o de maior preço, com desempate por acabamento crescente; 4) market_price_usd igual a zero em d0 conta como sem preço; 5) ptax_venda de d0 nula ou zero levanta erro sem compor nenhuma carteira; 6) comparação de "Case" e "Display" ao pé da letra (endswith, com maiúsculas). Antes do código, edite apenas specs/spec.md com o adendo de 2026-11-26 ao RF-44, citando as ADRs 0002, 0003 e 0005, acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-40 inteira, mas nesta etapa saiu só o plano. Ele trazia seis "Regras fora da spec", porque o RF-44 e as ADRs 0002, 0003 e 0005 não cobrem esses casos. O prompt 2 aprovou o plano e as seis regras e pediu o adendo antes do código.
- **Plano aprovado:**
  - `src/gold/carteira.py`, função pura, sem S3 e sem rede;
  - `PrecoD0`, sem campo de data;
  - `precos_de_d0(linhas, d0)`, que filtra as linhas de d0;
  - `compor_carteiras(precos_d0, ptax_venda_d0)`, que devolve as cinco composições, com itens (inclusive os de 0 unidades), caixa_brl e dólares;
  - `floor` sobre `Decimal(str(x))`, para que um custo de exatamente R$ 100 ou R$ 1.000 compre a unidade sem erro de ponto flutuante.
- **No RF-44 entraram, como "adendo de 2026-11-26":**
  - preço zero em d0 conta como sem preço;
  - PTAX de venda de d0 nula ou zero levanta erro, sem compor nenhuma carteira;
  - comparação literal de "Case" e "Display" (ADR 0002);
  - nenhum selado elegível deixa R$ 1.000 em caixa (ADR 0002);
  - reserva da cesta sem par vai inteira para o caixa (ADR 0003);
  - 630686 em mais de um acabamento usa o de maior preço, com desempate por acabamento crescente (ADR 0005);
  - o motivo e os testes na Verificação.

  O cabeçalho cita o adendo.
- As ADRs 0002, 0003 e 0005 não foram editadas: o adendo fica na spec e cita as ADRs.
- A T-40 (testes e código) continua pendente até o commit deste adendo. `src/gold/carteira.py` não existe.

### Arquivos gerados
- `specs/spec.md` (adendo de 2026-11-26 ao RF-44, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Casos-limite encontrados no plano da T-40 escritos no RF-44 antes de qualquer cálculo: reserva da cesta sem par e selado sem candidato vão para o caixa; acabamento de maior preço do 630686; preço zero conta como ausente; PTAX nula ou zero em d0 impede a composição; comparação de Case e Display ao pé da letra.
## 2026-11-26 — Etapa: correção de redação das ADRs 0002 e 0003 (mentoria de 05/12/2026)

### Prompt 1 (literal)

```text
Correção de redação, sem mudar nenhuma regra: a aluna não consultou o professor no canal da turma; ela vai levar a questão à mentoria de 05/12/2026. Nas ADRs 0002 e 0003, troque todas as menções a "consultado ao professor no canal da turma" e "resposta pendente" por "a questão será levada ao professor na mentoria de 05/12/2026". Na Evidência necessária, troque "Resposta do professor no canal da turma" por "Posição do professor na mentoria de 05/12/2026". Faça a mesma correção na "Decisão humana" da T-39 em docs/prompts.md, se ela citar o canal da turma. Rode o test_adr.py, acrescente esta correção em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- **ADRs 0002 e 0003, em Riscos:** "Isso foi consultado ao professor no canal da turma; a resposta está pendente." virou "A questão será levada ao professor na mentoria de 05/12/2026." Cada ADR tinha uma ocorrência.
- **ADRs 0002 e 0003, em Evidência necessária:** "Resposta do professor no canal da turma." virou "Posição do professor na mentoria de 05/12/2026."
- **Decisão humana da T-39:** "mantida a regra do enunciado e consultado o professor no canal da turma" virou "mantida a regra do enunciado, e a questão será levada ao professor na mentoria de 05/12/2026".
- Nenhuma regra mudou, e as Condições de revisão das ADRs continuam iguais.
- **Menções ao canal da turma que ficaram sem mudança, por estarem fora do pedido:**
  - o prompt 2 literal da T-39 em `docs/prompts.md`, que é registro literal e não se edita;
  - a "Observação do agente" da T-39 em `docs/prompts.md`;
  - a nota de 2026-11-25 da T-39 em `specs/tasks.md`.

  As duas últimas ficam para decisão da aluna.

### Saída do teste
`.venv/bin/pytest tests/unidade/test_adr.py -q`:
```text
.......                                                                  [100%]
7 passed in 0.02s
```

### Arquivos gerados
- `docs/adr/0002-carteira-selado-sem-case-display.md`
- `docs/adr/0003-cesta-raras-unidades-inteiras-sem-code-cards.md`
- `docs/prompts.md` (Decisão humana da T-39 e esta entrada)

### Decisão humana
Correção de redação aprovada: as ADRs 0002 e 0003 diziam que o professor tinha sido consultado no canal da turma, o que não aconteceu. Passam a dizer que a questão será levada à mentoria de 05/12/2026. Nenhuma regra mudou, e nenhum cálculo da carteira tinha sido feito.
## 2026-11-26 — Etapa: implementação da T-40 (composição das cinco carteiras em d0)

O pedido original da T-40 (prompt 1) e a decisão sobre as seis regras (prompt 2) estão na entrada "adendo de 2026-11-26 ao RF-44 (plano da T-40)".

### Prompt 3 (literal)

```text
Spec do adendo ao RF-44 commitada (19ef880) e correções de redação commitadas (f38e360 e 0ae06cd). Pode implementar a T-40 conforme o plano aprovado, incluindo os seis itens do adendo de 2026-11-26 ao RF-44, com um teste para cada. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Testes antes do código:** na primeira execução, a coleta falhou com `ModuleNotFoundError: No module named 'gold.carteira'`. Depois da implementação, todos passaram na primeira execução, sem nenhuma tentativa de correção.
- **`src/gold/carteira.py`** é uma função pura, sem S3, rede nem DuckDB, e tem estas partes:
  - `PrecoD0`, sem campo de data;
  - `precos_de_d0(linhas, d0)`;
  - `compor_carteiras(precos_d0, ptax_venda_d0)`, que devolve `Composicao(carteira, itens, caixa_brl, dolares)` das cinco carteiras;
  - `Item(product_id, acabamento, unidades, preco_usd_d0, custo_unitario_brl)`. Os pares com 0 unidades ficam listados.

  As contas usam `Decimal(str(x))`, e o custo de exatamente R$ 100 compra 1 unidade (teste com 12,5 × 8).
- **Seis itens do adendo de 2026-11-26, um teste para cada:**
  - preço zero como sem preço;
  - PTAX de d0 nula ou zero com `ValueError`, parametrizado com None, 0.0 e 0;
  - "case" minúsculo, espaço no fim e "ShowCase";
  - nenhum selado elegível;
  - cesta com menos de 10 pares;
  - 630686 em dois acabamentos, com desempate.
- **Preços reais de 17/11 no teste:**
  - os preços em USD do 630687 e do 630686 vêm das ADRs 0002 e 0005;
  - os do 630432, do 642546 e do 642541 foram recuperados dos valores em reais das ADRs (R$ / 5,7851, arredondado a centavos, que volta ao mesmo valor em R$);
  - os 8 pares entre o 1º e o 10º da cesta não estão nas ADRs e são sintéticos, entre os dois extremos.

  Resultado: selado e cesta_raras ficam com R$ 1.000 em caixa, e propria fica com 1 unidade e caixa de 1000 − 151,99 × 5,7851 = 120,7227 (R$ 120,72).
- **Commit da ADR 0005:** `git log --format="%h %ad" -- docs/adr/0005-carteira-propria.md src/gold/carteira.py` mostra só `0d47def Wed Nov 25 18:02:36 2026 +0000`, porque `src/gold/carteira.py` ainda não foi commitado. A ordem precisa ser conferida de novo depois do commit da T-40.
- Nenhum teste acessa rede, Docker nem o bucket real. O valor diário fica para a T-41.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_composicao.py -q`):
```text
tests/unidade/test_gold_carteira_composicao.py:11: in <module>
    from gold.carteira import CARTEIRAS, Composicao, Item, PrecoD0, compor_carteiras, precos_de_d0
E   ModuleNotFoundError: No module named 'gold.carteira'
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_carteira_composicao.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.37s
```

Depois da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_composicao.py -q`):
```text
.........................                                                [100%]
25 passed in 0.04s
```

Suíte completa (`.venv/bin/pytest -q`):
```text
511 passed in 173.78s (0:02:53)
```

### Arquivos gerados
- `src/gold/carteira.py`
- `tests/unidade/test_gold_carteira_composicao.py`
- `specs/tasks.md` (T-40 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Composição das cinco carteiras como função pura que recebe só as linhas de d0, sem campo de data: selado sem Case nem Display, cesta_raras com R$ 100 em cada um dos 10 pares mais caros sem Code Card, propria com o 630686, dolar pela PTAX de venda de d0 e cdi em caixa; unidades inteiras com a sobra em caixa. Casos-limite do adendo ao RF-44 testados. Teste "sem futuro" e teste com os preços reais de 17/11: selado e cesta_raras em caixa, propria com 1 unidade e R$ 120,72 em caixa. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-26 — Etapa: segundo adendo de 2026-11-26 ao RF-45 e ao RF-46 (plano da T-41)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-41 de specs/tasks.md (valor de liquidação diário, RF-45), seguindo as ADRs 0002 a 0005. Siga esta ordem:
1. mostre o plano: arquivos, funções, a fórmula do valor de liquidação, como o caixa rende CDI (juros compostos, só em dia útil, a partir de quando), como o dólar é avaliado, em que dias de calendário a carteira é avaliada e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec ou nas ADRs, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ou módulo ainda inexistente, e não falta de dependência);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-41 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Fórmula do RF-45: valor = soma de unidades × market_price_usd(D) × (1 − taxa_venda) × ptax_compra(D), mais o caixa rendendo CDI.
Casos que os testes precisam cobrir (dados sintéticos, sem rede):
  taxa_venda 0 e 0,15 em cada dia, com a taxa só sobre os produtos (nunca sobre o dólar nem sobre o caixa);
  liquidação pela PTAX de compra do dia (a da fato_cambio_diario, que no fim de semana e no feriado é a do dia útil anterior);
  caixa rendendo CDI em juros compostos só nos dias úteis;
  carteira cdi: R$ 1.000 corrigidos pelo CDI acumulado;
  carteira dolar: dólares de d0 vezes a PTAX de compra do dia;
  em d0, uma carteira com produto e taxa 15% já vale menos que R$ 1.000.
Commit proposto: feat(T-41): valor de liquidacao diario das carteiras [RF-45]

[A] Ajustes
- Faça só a T-41; preço carregado e métricas são da T-42.
- Função pura em Python, sem S3 e sem rede; reaproveite a composição da T-40.
- Siga o RF-45 e as ADRs ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0002 a 0005 e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-41 aprovado. Decisões: item 1 aprovado só como comportamento provisório, sem regra nova (o RF-46 já define o preço carregado; registre na nota da T-41 que a T-42 substitui o ValueError); item 4 aprovado como proteção contra erro de programação, sem regra nova. Itens 2 e 3 aprovados como regras: antes do código, edite apenas specs/spec.md com o adendo de 2026-11-26 ao RF-45 e ao RF-46: 2) item com 0 unidades não exige preço em D, contribui com 0 e não conta como preço carregado; 3) ptax_compra(D) nula levanta erro quando a carteira precisa dela (produto com unidades > 0 ou dolar); cdi e carteiras só com caixa não dependem da PTAX. Acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-41 inteira, mas nesta etapa saiu só o plano. Ele trazia quatro "Regras fora da spec". O prompt 2 aprovou o plano e:
  - itens 1 e 4 sem regra nova;
  - itens 2 e 3 como regras, a escrever na spec antes do código.
- **Plano aprovado:**
  - em `src/gold/carteira.py`, reaproveitando `Composicao` e `Item` da T-40: `DiaCambio(data, ptax_compra, cdi_taxa_dia)`, `fatores_cdi`, `valor_de_liquidacao`, `valores_diarios` e `ValorDiario(data, carteira, taxa_venda, valor_brl)`;
  - a constante `TAXAS_VENDA = (0.0, 0.15)` para quem chama, comentada como hipótese, validação pendente (ADR 0004); a taxa é parâmetro obrigatório das funções;
  - fator do CDI = Π (1 + cdi_taxa_dia / 100) nos dias depois de d0 até D, com fator 1 em d0;
  - teste novo em `tests/unidade/test_gold_carteira_valor.py`.
- O adendo se chama "segundo adendo de 2026-11-26", porque o RF-44 já recebeu um adendo nesta data (commit 19ef880).
- **No RF-45 entraram:**
  - item com 0 unidades não exige preço em D e contribui com 0;
  - ptax_compra(D) nula levanta erro quando há produto com unidades > 0 ou na carteira "dolar", e "cdi" e carteiras só com caixa são calculadas normalmente;
  - o motivo e os testes na Verificação.
- **No RF-46 entraram:**
  - item com 0 unidades sem preço em D não usa preço carregado nem conta como "preço carregado";
  - o motivo e o teste na Verificação, que é da T-42.

  O cabeçalho cita o adendo.
- **Fica sem regra nova, só na implementação:**
  - item 1: preço ausente em D de um item com unidades > 0 levanta `ValueError`. É um comportamento provisório, que a T-42 substitui pelo preço carregado do RF-46. Isso fica na nota da T-41 em `specs/tasks.md`, ao concluir a tarefa.
  - item 4: fato_cambio_diario que não começa em d0 ou com dia de calendário faltando levanta `ValueError`, como proteção contra erro de programação.
- A T-41 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (segundo adendo de 2026-11-26 ao RF-45 e ao RF-46, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-41 escritas no RF-45 e no RF-46 antes do código: item com 0 unidades não exige preço e não conta como preço carregado; PTAX de compra nula levanta erro só quando a carteira depende dela. O erro para preço ausente de item com unidades é provisório até a T-42.

## 2026-11-26 — Etapa: implementação da T-41 (valor de liquidação diário e CDI)

O pedido original da T-41 (prompt 1) e as decisões sobre os quatro itens (prompt 2) estão na entrada "segundo adendo de 2026-11-26 ao RF-45 e ao RF-46 (plano da T-41)".

### Prompt 3 (literal)

```text
Spec commitada (5da0fb2). Pode implementar a T-41 conforme o plano aprovado, com os itens 2 e 3 agora escritos no RF-45 e no RF-46, o item 1 como comportamento provisório (registrado na nota da T-41) e o item 4 como proteção. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Testes antes do código:** na primeira execução, a coleta falhou com `ImportError: cannot import name 'TAXAS_VENDA' from 'gold.carteira'`. Depois da implementação, todos passaram na primeira execução, sem nenhuma tentativa de correção.
- **`src/gold/carteira.py`**, reaproveitando `Composicao` e `Item` da T-40, ganhou:
  - `DiaCambio`, uma linha da fato_cambio_diario;
  - `ValorDiario`;
  - `fatores_cdi`: fator 1 em d0 e Π (1 + cdi_taxa_dia / 100) nos dias seguintes, sem a taxa de d0;
  - `valor_de_liquidacao`: fórmula do RF-45, com a taxa só sobre produtos;
  - `valores_diarios`: uma linha por dia, carteira e taxa_venda, ordenadas por data, carteira e taxa;
  - a constante `TAXAS_VENDA = (0.0, 0.15)`, para quem chama, com 0,15 como hipótese, validação pendente (ADR 0004).
  
  A taxa é parâmetro obrigatório das funções.
- **Segundo adendo de 2026-11-26:**
  - item com 0 unidades sem preço em D contribui com 0;
  - ptax_compra(D) nula levanta erro na propria, na cesta_raras com unidades e na dolar;
  - selado só com caixa e cdi são calculados com PTAX nula.
- **Item 1 (provisório, sem regra nova):** preço ausente ou nulo em D de item com unidades > 0 levanta `ValueError` com a carteira, o product_id e a data. A T-42 substitui esse erro pelo preço carregado do RF-46, como registrado na nota da T-41 em `specs/tasks.md`.
- **Item 4 (proteção, sem regra nova):** fato_cambio_diario vazia, que não começa em d0 ou com dia de calendário faltando levanta `ValueError`.
- **Escolha do último dia:** o último da fato_preco_diario da 24325, que fica para quem chama (T-43).
- Nenhum teste acessa rede, Docker nem o bucket real.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_valor.py -q`):
```text
tests/unidade/test_gold_carteira_valor.py:11: in <module>
    from gold.carteira import (
E   ImportError: cannot import name 'TAXAS_VENDA' from 'gold.carteira' (/workspaces/projeto-tcg-blk/src/gold/carteira.py)
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_carteira_valor.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.21s
```

Depois da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_valor.py -q`):
```text
....................                                                     [100%]
20 passed in 0.05s
```

Suíte completa (`.venv/bin/pytest -q`):
```text
531 passed in 186.56s (0:03:06)
```

### Arquivos gerados
- `src/gold/carteira.py`
- `tests/unidade/test_gold_carteira_valor.py`
- `specs/tasks.md` (T-41 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Valor de liquidação diário como função pura sobre a composição da T-40 e as linhas da fato_cambio_diario e da fato_preco_diario: produtos pelo preço do dia em dólar, com taxa de venda, pela PTAX de compra do dia; caixa rendendo CDI composto só nos dias com taxa; dolar pela PTAX de compra; cdi pelo CDI acumulado. Taxa como parâmetro, com resultados para 0 e 0,15. Item sem unidade não exige preço; PTAX nula só é erro quando a carteira depende dela; preço ausente de item com unidade fica como erro provisório até a T-42. Testes falharam antes pelo motivo esperado e passaram depois.Plano aprovado. Valor de liquidação diário como função pura sobre a composição da T-40 e as linhas da fato_cambio_diario e da fato_preco_diario: produtos pelo preço do dia em dólar, com taxa de venda, pela PTAX de compra do dia; caixa rendendo CDI composto só nos dias com taxa; dolar pela PTAX de compra; cdi pelo CDI acumulado. Taxa como parâmetro, com resultados para 0 e 0,15. Item sem unidade não exige preço; PTAX nula só é erro quando a carteira depende dela; preço ausente de item com unidade fica como erro provisório até a T-42. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-11-26 — Etapa: terceiro adendo de 2026-11-26 ao RF-47 (plano da T-42)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-42 de specs/tasks.md (preço carregado, RF-46, e métricas, RF-47), substituindo o erro provisório da T-41. Siga esta ordem:
1. mostre o plano: arquivos, funções, como o preço carregado é escolhido e marcado, as fórmulas de cada métrica (retorno acumulado, excesso sobre o CDI, perda máxima e dias com preço carregado) e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec ou nas ADRs, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado (função ainda inexistente, ou o erro provisório da T-41 onde agora se espera o preço carregado);
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-42 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (dados sintéticos, sem rede):
  produto da carteira sem preço num dia (como 20/11): usa o último preço observado antes desse dia, e o dia fica marcado como preço carregado;
  o preço carregado existe só no cálculo: nada é gravado na silver nem na fato_preco_diario;
  item com 0 unidades sem preço não conta como preço carregado (adendo ao RF-46);
  retorno acumulado = valor do dia / 1000 − 1;
  excesso sobre o CDI = retorno da carteira menos o da carteira cdi no mesmo dia;
  perda máxima = a maior queda do valor em relação ao maior valor anterior;
  dias com preço carregado contados por carteira e por taxa de venda.
Commit proposto: feat(T-42): preco carregado e metricas das carteiras [RF-46, RF-47]

[A] Ajustes
- Faça só a T-42; a publicação do carteira.parquet é da T-43 e o painel da T-52.
- Funções puras em Python, sem S3 e sem rede; reaproveite as funções das T-40 e T-41.
- Siga o RF-46, o RF-47 e as ADRs ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0002 a 0005 e src/gold/carteira.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-42 aprovado, incluindo a remoção do teste provisório da T-41. Item 1 aprovado: dias com preço carregado é a contagem acumulada de d0 até D, por carteira e taxa de venda, como a perda máxima. Antes do código, edite apenas specs/spec.md com o adendo de 2026-11-26 ao RF-47, acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-42 inteira, mas nesta etapa saiu só o plano. Ele trazia uma "Regra fora da spec": a janela da contagem de dias com preço carregado. O prompt 2 aprovou o plano e a regra e pediu o adendo antes do código.
- **Plano aprovado:**
  - **Em `src/gold/carteira.py`:**
    - `valores_diarios` resolve os preços antes de calcular, só para os itens com unidades > 0, usando o último `market_price_usd` não nulo observado antes de D, de d0 em diante, quando a linha não existe ou o preço é nulo;
    - `ValorDiario` ganha `carregados`, com os pares (product_id, acabamento), iguais nas duas taxas;
    - o dicionário de preços recebido não é alterado;
    - a nova função `metricas` devolve `Metrica(data, carteira, taxa_venda, valor_brl, retorno_acumulado, excesso_cdi, perda_maxima, dias_preco_carregado)`.
  - **Testes:**
    - teste novo em `tests/unidade/test_gold_carteira_metricas.py`;
    - remoção do teste provisório `test_preco_ausente_com_unidades_levanta_erro_provisorio` de `tests/unidade/test_gold_carteira_valor.py`.
- O adendo se chama "terceiro adendo de 2026-11-26", porque o RF-44 (19ef880) e o RF-45 e o RF-46 (5da0fb2) já receberam adendos nesta data.
- **No RF-47 entraram:**
  - dias com preço carregado é a contagem acumulada de d0 até D, por carteira e taxa_venda, como a perda máxima;
  - o motivo e o teste na Verificação.

  O cabeçalho cita o adendo.
- **Ficam sem regra nova, como proteção contra erro de programação:** `ValueError` quando não há nenhum preço observado antes de D (a composição saiu do preço de d0 da própria fato) e quando falta a carteira "cdi" nas métricas.
- A T-42 (testes e código) continua pendente até o commit deste adendo.

### Arquivos gerados
- `specs/spec.md` (terceiro adendo de 2026-11-26 ao RF-47, e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regra encontrada no plano da T-42 escrita no RF-47 antes do código: dias com preço carregado é a contagem acumulada de d0 até D, por carteira e taxa de venda.

## 2026-11-26 — Etapa: implementação da T-42 (preço carregado e métricas)

O pedido original da T-42 (prompt 1) e a decisão sobre a janela de dias com preço carregado (prompt 2) estão na entrada "terceiro adendo de 2026-11-26 ao RF-47 (plano da T-42)".

### Prompt 3 (literal)

```text
Spec commitada (244eb61). Pode implementar a T-42 conforme o plano aprovado, com a contagem acumulada de dias com preço carregado agora escrita no RF-47. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Testes antes do código:** na primeira execução, a coleta falhou com `ImportError: cannot import name 'Metrica' from 'gold.carteira'`.
- **Primeira execução depois do código:** 14 testes passaram e 1 falhou com `KeyError: (datetime.date(2026, 11, 17), 0.15)`. O erro era do teste `test_dias_com_preco_carregado`, que montava a carteira "propria" com taxa 0,15 sem a carteira "cdi" com taxa 0,15. Foi a 1ª das duas tentativas permitidas:
  - o teste ganhou a série da "cdi" com taxa 0,15;
  - o código passou a levantar `ValueError` com a data e a taxa quando falta a "cdi" daquele dia e taxa, em vez do `KeyError`;
  - `test_metricas_sem_carteira_cdi_levanta_erro` ganhou esse caso.
- **`src/gold/carteira.py`:**
  - `_resolver_precos` resolve os preços dos itens com unidades > 0. Quando a linha não existe ou o preço é nulo, usa o último preço não nulo observado antes de D, de d0 em diante, e marca o par;
  - `ValorDiario.carregados` guarda os pares marcados no dia e na carteira, iguais nas duas taxas;
  - `metricas` devolve `Metrica` com retorno acumulado, excesso sobre o CDI na mesma data e taxa, perda máxima até D e dias com preço carregado acumulados de d0 até D;
  - o dicionário de preços recebido não é alterado.
- **Erro provisório da T-41:** o `ValueError` provisório foi substituído pelo preço carregado, e `test_preco_ausente_com_unidades_levanta_erro_provisorio` saiu de `tests/unidade/test_gold_carteira_valor.py`. O `ValueError` só continua quando não há nenhum preço observado antes de D, como proteção.
- **Preço zero:** é preço observado (RF-20) e não é carregado.
- A conferência de que a silver e a fato_preco_diario não mudam (integração) é da T-43. Nenhum teste acessa rede, Docker nem o bucket real.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_metricas.py -q`):
```text
    from gold.carteira import (
E   ImportError: cannot import name 'Metrica' from 'gold.carteira' (/workspaces/projeto-tcg-blk/src/gold/carteira.py)
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_carteira_metricas.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.18s
```

Primeira execução depois do código:
```text
E           KeyError: (datetime.date(2026, 11, 17), 0.15)

src/gold/carteira.py:300: KeyError
=========================== short test summary info ============================
FAILED tests/unidade/test_gold_carteira_metricas.py::test_dias_com_preco_carregado
1 failed, 14 passed in 0.09s
```

Depois da correção (`.venv/bin/pytest tests/unidade/test_gold_carteira_metricas.py -q`):
```text
...............                                                          [100%]
15 passed in 0.08s
```

Suíte completa (`.venv/bin/pytest -q`):
```text
545 passed in 184.08s (0:03:04)
```

### Arquivos gerados
- `src/gold/carteira.py`
- `tests/unidade/test_gold_carteira_metricas.py`
- `tests/unidade/test_gold_carteira_valor.py` (teste provisório da T-41 removido)
- `specs/tasks.md` (T-42 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Preço carregado só no cálculo: produto da carteira sem preço no dia usa o último preço observado antes de D, marcado por carteira e dia, sem alterar a entrada nem gravar nada; item com 0 unidades não é marcado. Métricas por data, carteira e taxa de venda: retorno acumulado, excesso sobre o CDI, perda máxima como fração e dias com preço carregado acumulados até D. Teste provisório da T-41 removido por ter sido substituído. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-26 — Etapa: quarto adendo de 2026-11-26 ao RF-44 e ao RF-48 (plano da T-43)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que pratica desenvolvimento orientado a testes. Executa uma única tarefa, prova que ela funciona com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-43 de specs/tasks.md (gold_turma/carteira no contrato comum, dentro do python -m gold e da integração). Siga esta ordem:
1. mostre o plano: arquivos, funções, como as linhas do carteira.parquet são montadas a partir das funções das T-40 a T-42, o contrato do arquivo, onde a carteira entra na sequência do python -m gold, o que acontece no log e nos códigos de saída, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec ou nas ADRs, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa, os testes de integração e o pytest inteiro e mostre a saída real;
5. marque a T-43 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Contrato comum do enunciado: data DATE, group_id INTEGER, carteira VARCHAR, valor_brl DOUBLE, retorno_acumulado DOUBLE, taxa_venda DOUBLE; colunas extras permitidas.
Casos que os testes precisam cobrir:
  uma linha por data, carteira e taxa de venda, de d0 ao último dia, com as cinco carteiras;
  DESCRIBE do carteira.parquet igual ao contrato comum, com hive_partitioning desligado;
  publicado em gold_turma/carteira/group_id=24325/carteira.parquet pela mesma publicação da gold, com a guarda do RNF-07;
  o preço carregado não grava nada na silver nem na fato_preco_diario (conferência por sha256 na integração);
  python -m gold rodado duas vezes produz o mesmo carteira.parquet;
  a carteira de outro group_id em gold_turma/carteira/ fica intacta.
Commit proposto: feat(T-43): carteira no contrato comum da turma [RF-48, RF-50, RNF-07, RF-46]

[A] Ajustes
- Faça só a T-43; a primeira gold real é da T-44.
- Use as funções das T-40 a T-42 e a publicação da T-36; nada de reimplementar.
- Testes de unidade só com S3 falso; integração com Testcontainers (fixtures existentes); nenhum acesso ao bucket real.
- Siga o RF-48, o RF-50 e as ADRs ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/, src/gold/ e tests/integracao/test_gold_minio.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-43 aprovado. Decisões: 1) d0 = min(data) da fato_preco_diario da 24325, que é o primeiro dia de coleta; 2) o carteira.parquet inclui as colunas extras excesso_cdi, perda_maxima e dias_preco_carregado, além das seis do contrato comum, para o painel da T-52 não refazer as contas; 3) erro no cálculo da carteira é tratado como exceção inesperada do quarto adendo ao RF-50 (código 1, nada publicado nem apagado, log só com a classe); 4) corrija a lista de arquivos da T-43 em specs/tasks.md, incluindo src/gold/parquet.py e tests/unidade/test_gold_cli.py. Antes do código, edite apenas specs/spec.md (adendo de 2026-11-26 ao RF-44 e ao RF-48 com os itens 1 a 3) e specs/tasks.md (item 4), acrescente esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-43 inteira, mas nesta etapa saiu só o plano. O plano trazia quatro "Regras fora da spec": como achar d0, as colunas extras, o erro no cálculo da carteira e dois arquivos fora da lista da T-43. O prompt 2 aprovou o plano, decidiu as quatro e pediu a spec e as tarefas antes do código.
- **Plano aprovado:**
  - `CONTRATO_CARTEIRA` e a chave `gold_turma/carteira/group_id=24325/carteira.parquet` ficam em `src/gold/contrato.py`; `CONTRATO_GOLD` não muda;
  - `montar_carteira(con)` em `src/gold/reprocessamento.py` lê as fatos e a `dim_produto` já montadas em DuckDB e encadeia `precos_de_d0`, `compor_carteiras`, `valores_diarios` (com `TAXAS_VENDA`) e `metricas`, das T-40 a T-42, sem reimplementar nenhuma;
  - `escrever_carteira` em `src/gold/parquet.py` grava o arquivo ordenado por (data, carteira, taxa_venda), e `comparar_esquema_gold` passa a conhecer o contrato da carteira; assim o `publicar_gold` da T-36 verifica, publica e apaga na mesma ordem do RF-50;
  - no log, a carteira aparece como mais uma linha por tabela; os códigos de saída não mudam.
- O adendo se chama "quarto adendo de 2026-11-26", porque o RF-44 (19ef880), o RF-45 e o RF-46 (5da0fb2) e o RF-47 (244eb61) já receberam adendos nesta data.
- **No RF-44 entrou:** d0 é a menor data da fato_preco_diario da 24325, calculada na geração e não fixa no código, com o motivo e o teste na Verificação.
- **No RF-48 entraram:**
  - as colunas extras excesso_cdi DOUBLE, perda_maxima DOUBLE e dias_preco_carregado INTEGER, conferidas com DESCRIBE com tipos exatos;
  - o erro no cálculo da carteira tratado como exceção inesperada do RF-50 (código 1, nada publicado nem apagado, log só com a classe);
  - o motivo e os testes na Verificação.

  O cabeçalho cita o adendo.
- **Tipos das extras:** os tipos (DOUBLE, DOUBLE, INTEGER) e a conferência com tipos exatos das extras vêm dos tipos de `Metrica` (T-42). A decisão 2 não os citava; ficam escritos para a verificação do RF-48 ter um tipo a conferir. Confira se concorda.
- **Em `specs/tasks.md`:** a lista de arquivos da T-43 ganhou `src/gold/parquet.py` e `tests/unidade/test_gold_cli.py`, com uma nota que explica o motivo e cita o adendo.
- A T-43 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (quarto adendo de 2026-11-26 ao RF-44 e ao RF-48, e menção no cabeçalho)
- `specs/tasks.md` (lista de arquivos da T-43 e nota do plano)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-43 escritas na spec antes do código: d0 calculado como o primeiro dia de preço da 24325; carteira.parquet com as colunas extras excesso_cdi, perda_maxima e dias_preco_carregado para o painel; erro no cálculo da carteira tratado como exceção inesperada, sem publicar nada. Lista de arquivos da T-43 corrigida no tasks.md.
## 2026-11-26 — Etapa: implementação da T-43 (carteira no contrato comum)

O pedido original da T-43 (prompt 1) e as decisões 1 a 4 (prompt 2) estão na entrada "quarto adendo de 2026-11-26 ao RF-44 e ao RF-48 (plano da T-43)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (4bb77b4). Pode implementar a T-43 conforme o plano aprovado, com as decisões 1 a 4 agora escritas (d0 calculado, as três colunas extras no carteira.parquet e erro no cálculo como exceção inesperada). Ao final, mostre a saída do pytest antes e depois, incluindo os testes de integração, e um resumo de até cinco linhas com o que mudou e a mensagem de commit proposta. Não acesse o bucket real. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Testes antes do código:** a coleta falhou nos três arquivos com `ImportError: cannot import name 'CHAVE_CARTEIRA' from 'gold.contrato'`.
- **Depois do código:** todos passaram na primeira execução; nenhuma das duas tentativas de correção foi usada.
- **`src/gold/contrato.py`:** `CONTRATO_CARTEIRA` (seis colunas do contrato comum e as três extras do quarto adendo), `CHAVES_CARTEIRA` e `CHAVE_CARTEIRA`; o `CONTRATO_GOLD` não mudou.
- **`src/gold/parquet.py`:** `escrever_carteira` usa o mesmo COPY TO ordenado de `escrever_gold` (extraído para `_escrever`); `comparar_esquema_gold` procura o contrato em `CONTRATO_GOLD` ou `CONTRATO_CARTEIRA`. `publicar_gold` (T-36) não mudou.
- **`src/gold/reprocessamento.py`:** `montar_carteira` só lê as fatos e a dim_produto da conexão e encadeia `precos_de_d0`, `compor_carteiras`, `valores_diarios` e `metricas` (T-40 a T-42). d0 e último dia = menor e maior data da fato_preco_diario da 24325. Roda antes da escrita: erro no cálculo cai na exceção inesperada (código 1, nada gerado, publicado nem apagado, só a classe no log).
- **`tests/unidade/test_gold_cli.py`:** só `TABELAS`, `LINHAS_PROPRIA` (carteira com 50 linhas), as chaves dos puts e as contagens de 6 para 7 objetos.
- **Integração:** o teste do RF-46 grava no MinIO do contêiner um preco_diario da 24325 em 19/11, copiado do de 17/11, para 18/11 ficar sem coleta e a "propria" carregar o preço; compara o sha256 da silver antes e depois e o da fato_preco_diario publicada com o de uma montada só pelas funções das T-29 a T-36. O `test_chaves_alteradas_so_em_gold_group_id_24325` passou a aceitar os dois prefixos do RNF-07.
- Docker disponível: nenhum teste de integração foi pulado. Nenhum teste acessou rede externa nem o bucket real.

### Saída dos testes
Antes da implementação (`.venv/bin/pytest tests/unidade/test_gold_carteira_publicacao.py tests/unidade/test_gold_cli.py -q` e `.venv/bin/pytest -m integracao tests/integracao/test_gold_minio.py -q`):
```text
E   ImportError: cannot import name 'CHAVE_CARTEIRA' from 'gold.contrato' (/workspaces/projeto-tcg-blk/src/gold/contrato.py)
=========================== short test summary info ============================
ERROR tests/unidade/test_gold_carteira_publicacao.py
ERROR tests/unidade/test_gold_cli.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.81s

E   ImportError: cannot import name 'CHAVE_CARTEIRA' from 'gold.contrato' (/workspaces/projeto-tcg-blk/src/gold/contrato.py)
=========================== short test summary info ============================
ERROR tests/integracao/test_gold_minio.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.43s
```

Depois (`.venv/bin/pytest tests/unidade/test_gold_carteira_publicacao.py -q && .venv/bin/pytest -m integracao -q`):
```text
..........                                                               [100%]
10 passed in 5.10s
....................                                                     [100%]
20 passed, 538 deselected in 83.19s (0:01:23)
```

Integração da gold (`.venv/bin/pytest -m integracao tests/integracao/test_gold_minio.py -v`):
```text
tests/integracao/test_gold_minio.py::test_gold_duas_vezes_mesmas_linhas PASSED [ 11%]
tests/integracao/test_gold_minio.py::test_raw_silver_e_quarentena_intocados PASSED [ 22%]
tests/integracao/test_gold_minio.py::test_silver_de_duas_colecoes_lida_sem_escrita PASSED [ 33%]
tests/integracao/test_gold_minio.py::test_colega_fora_do_contrato_gold_publicada_sem_ela PASSED [ 44%]
tests/integracao/test_gold_minio.py::test_chaves_alteradas_so_em_gold_group_id_24325 PASSED [ 55%]
tests/integracao/test_gold_minio.py::test_describe_dos_parquet_publicados_bate_com_contrato_da_gold PASSED [ 66%]
tests/integracao/test_gold_minio.py::test_carteira_nao_altera_silver_nem_fato_preco_diario PASSED [ 77%]
tests/integracao/test_gold_minio.py::test_carteira_duas_vezes_mesmo_arquivo PASSED [ 88%]
tests/integracao/test_gold_minio.py::test_describe_do_carteira_publicado_bate_com_contrato PASSED [100%]
============================== 9 passed in 39.89s ==============================
```

Suíte completa (`.venv/bin/pytest -q`):
```text
558 passed in 210.47s (0:03:30)
```

### Arquivos gerados
- `src/gold/contrato.py`
- `src/gold/parquet.py`
- `src/gold/reprocessamento.py`
- `tests/unidade/test_gold_carteira_publicacao.py`
- `tests/unidade/test_gold_cli.py` (constantes da T-37 com a carteira)
- `tests/integracao/test_gold_minio.py`
- `specs/tasks.md` (T-43 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Carteira montada no python -m gold a partir das tabelas da gold e das funções das T-40 a T-42, com d0 calculado como o primeiro dia de preço da 24325; carteira.parquet com as seis colunas do contrato comum e as três colunas extras do painel, uma linha por data, carteira e taxa de venda, publicado em gold_turma/carteira/group_id=24325/ pela mesma publicação da gold, com a guarda do RNF-07. Integração confirma que o preço carregado não altera a silver nem a fato_preco_diario e que a carteira de outro group_id fica intacta. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-26 — Etapa: T-44 (primeira gold e primeira carteira reais)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que opera o pipeline com cuidado. Executa uma única tarefa, prova o resultado com a saída real do terminal e para.

[R] Pedido
Execute somente a tarefa T-44 de specs/tasks.md: a primeira geração real da gold e da carteira no bucket da turma. Eu autorizo explicitamente, nesta tarefa, os comandos que gravam e apagam no bucket via python -m gold (só em gold/group_id=24325/ e gold_turma/carteira/group_id=24325/). Siga esta ordem:
1. mostre o plano dos comandos e espere minha confirmação;
2. antes, só lendo, registre as chaves e o sha256 de raw/, silver/ e quarentena/ da 24325, e as chaves de gold/ e gold_turma/ de todos os group_id;
3. rode PYTHONPATH=src .venv/bin/python -m gold e mostre o log completo e o código de saída;
4. rode uma segunda vez e mostre que o resultado é o mesmo (mesmas contagens por tabela, código 0);
5. só lendo, confira e mostre:
   - quais coleções foram aprovadas e quais ficaram fora, com o motivo;
   - o DESCRIBE de cada Parquet publicado (hive_partitioning desligado) contra o contrato;
   - na fato_cambio_diario, a data_ptax de 20/11, 21/11 e 22/11 (esperado: 19/11) e o CDI desses dias (esperado: 0);
   - na fato_preco_diario, as datas de cada coleção e quantas linhas ficaram com preço em reais nulo por falta de PTAX anterior (risco registrado na ADR 0001);
   - a composição real em d0 de cada carteira (esperado: selado e cesta_raras com R$ 1.000 em caixa; propria com 1 unidade do 630686 e cerca de R$ 120,72 em caixa; dolar com os dólares comprados);
   - o valor e o retorno acumulado de cada carteira no último dia, com e sem taxa, e os dias com preço carregado (esperado: 20/11 carregado na propria);
   - que raw/, silver/, quarentena/ e o gold e o gold_turma de outros group_id ficaram com as mesmas chaves e o mesmo sha256;
6. salve as saídas em docs/evidencias/T-44_primeira_gold.md, sem nenhum valor de credencial;
7. marque a T-44 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Commit proposto: docs(T-44): primeira gold e primeira carteira reais [RF-28, RF-35, RF-50]

[A] Ajustes
- Não leia nem imprima o .env; o próprio comando carrega as variáveis.
- Não altere nenhum código; se algo falhar ou um resultado divergir do esperado, pare, mostre e explique, sem tentar corrigir.
- Nenhuma gravação ou remoção fora de gold/group_id=24325/ e gold_turma/carteira/group_id=24325/.
- Antes de salvar a evidência, rode pytest tests/unidade/test_evidencias.py -q.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O arquivo de evidência, as saídas reais e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/ e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano aprovado. Conferi a aba Actions e não há execução em andamento. Pode seguir.
```

### Observação do agente
- O plano (prompt 1) foi aprovado no prompt 2. As conferências usaram um script local fora do repositório (`<scratchpad>/t44_conferencia.py`), só com `list_objects_v2` e `get_object`, carregando as variáveis por `coleta.config`; o `.env` não foi lido nem impresso.
- Duas execuções de `python -m gold` (16:29:07 e 16:29:36 UTC de 26/11), código 0 nas duas, com as mesmas contagens e o mesmo sha256 nas sete chaves publicadas.
- Nenhum resultado divergiu do esperado no prompt. Registrado sem regra nova: o CDI de 25/11 é zero porque a taxa ainda não estava na silver (RF-45, corrigido no reprocessamento seguinte).
- A composição em d0 foi recalculada pelo script com `compor_carteiras` sobre a fato publicada, porque a gold não grava a composição. Nenhum código foi alterado.
- `pytest tests/unidade/test_evidencias.py -q` rodou antes e depois de salvar a evidência.

### Saída dos testes
Antes de salvar a evidência (`.venv/bin/pytest tests/unidade/test_evidencias.py -q`):
```text
...............                                                          [100%]
15 passed in 0.04s
```

Depois de salvar a evidência (mesmo comando):
```text
...............                                                          [100%]
15 passed in 0.04s
```

### Arquivos gerados
- `docs/evidencias/T-44_primeira_gold.md`
- `specs/tasks.md` (T-44 concluída, com nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Primeira gold e primeira carteira reais aprovadas: duas execuções com código 0 e os mesmos sha256; quatro coleções aprovadas (24269, 24325, 24380 e 24541); esquema igual ao contrato; PTAX de 20/11 a 22/11 vinda de 19/11, com CDI zero; composição em 17/11 conforme as ADRs (selado e cesta_raras em caixa, propria com 1 ETB e R$ 120,72 em caixa); preço carregado só na propria em 20/11; prefixos de fora intocados. Risco da ADR 0001 confirmado: linhas das coleções 24269 e 24541 anteriores a 17/11 sem preço em reais, a tratar nas perguntas que comparam a turma.
## 2026-11-27 — Etapa: T-45 (job da gold no workflow)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que configura pipelines agendados no GitHub Actions com cuidado com segredos. Executa uma única tarefa e para.

[R] Pedido
Implemente somente a T-45 de specs/tasks.md: o job gold no workflow .github/workflows/coleta.yml. Siga esta ordem:
1. mostre o plano e o trecho completo do workflow que vai mudar. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes novos em tests/unidade/test_workflow.py, rode e mostre que falham pelo motivo esperado;
3. altere o workflow;
4. valide o YAML localmente e rode o pytest inteiro, mostrando a saída real;
5. marque a T-45 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Elementos esperados, conforme o specs/plan.md:
  um job gold separado, com needs: silver e if: always() && needs.silver.result == 'success', para a gold nunca ler uma silver que falhou;
  os mesmos secrets e os mesmos valores públicos dos jobs coleta e silver;
  passo que roda PYTHONPATH=src python -m gold;
  o job gold fica vermelho quando o comando sai com código diferente de zero;
  o job gold não chama o coletor nem a silver e não lê a opção forcar_falha;
  timeout com o valor e a justificativa no plano (a geração real da T-44 é a referência).
Commit proposto: ci(T-45): gold no workflow depois da silver [RF-50, RNF-07]

[A] Ajustes
- Faça só a T-45; não altere os jobs coleta e silver além do necessário.
- Nenhum valor de segredo no workflow; só referências a secrets.
- Não rode a coleta, a silver nem a gold contra o bucket e não dispare o workflow.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Não declare sucesso sem mostrar a saída dos comandos.

[T] Tipo de saída
O trecho alterado do workflow, os testes, a saída da validação e do pytest e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, .github/workflows/coleta.yml, tests/unidade/test_workflow.py e docs/evidencias/T-44_primeira_gold.md antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-45 aprovado, com a opção (1a), trocando só a linha do conjunto de jobs para {"coleta", "silver", "gold"} e registrando essa correção na entrada da T-45, e com timeout-minutes: 15 como hipótese. Pode seguir.
```

### Observação do agente
- A spec deixa para o plano se a gold roda no mesmo workflow (lacuna v3); o `specs/plan.md` decide pelo job `gold` com `needs: silver` e `if: always() && needs.silver.result == 'success'`.
- Regras fora da spec levadas à aluna no plano (prompt 1) e decididas no prompt 2: (1) test_job_silver_depois_da_coleta_mesmo_com_falha exigia `set(jobs) == {"coleta", "silver"}`, incompatível com o texto "sem mudança" da T-45; só essa linha mudou, para `{"coleta", "silver", "gold"}`, com a correção registrada em `specs/tasks.md`; (2) `timeout-minutes: 15`, hipótese, validação pendente (na T-44, as duas gerações reais locais começaram com 29 s de diferença).
- Jobs coleta e silver sem mudança; só o comentário do cabeçalho do workflow passou a citar a gold, o RF-50 e o RNF-07.
- Nada foi rodado contra o bucket e o workflow não foi disparado; o `.env` não foi lido.

### Saída dos testes
Testes novos antes de alterar o workflow (`.venv/bin/pytest tests/unidade/test_workflow.py -q`), falhando porque o job `gold` ainda não existia:
```text
>       assert set(jobs) == {"coleta", "silver", "gold"}  # T-45: job gold acrescentado
E       AssertionError: assert {'coleta', 'silver'} == {'coleta', 'gold', 'silver'}
>       assert jobs["gold"]["needs"] == "silver"
E       KeyError: 'gold'
>       env_gold = _env_do_passo(jobs["gold"], "python -m gold")
E       KeyError: 'gold'
>       gold = _jobs()["gold"]
E       KeyError: 'gold'
FAILED tests/unidade/test_workflow.py::test_job_silver_depois_da_coleta_mesmo_com_falha
FAILED tests/unidade/test_workflow.py::test_job_gold_depois_da_silver_so_com_sucesso
FAILED tests/unidade/test_workflow.py::test_job_gold_usa_secrets_e_nenhum_valor_literal
FAILED tests/unidade/test_workflow.py::test_job_gold_roda_python_m_gold - Key...
4 failed, 6 passed in 0.23s
```

Validação do YAML depois da mudança (`yaml.safe_load` do workflow):
```text
coleta | needs: None | if: None | timeout: 15 | run: PYTHONPATH=src python -m coleta
silver | needs: coleta | if: always() | timeout: 15 | run: PYTHONPATH=src python -m silver
gold | needs: silver | if: always() && needs.silver.result == 'success' | timeout: 15 | run: PYTHONPATH=src python -m gold
codigo: 0
```

Depois da mudança (`.venv/bin/pytest tests/unidade/test_workflow.py -q`):
```text
..........                                                               [100%]
10 passed in 0.09s
```

Suíte inteira (`.venv/bin/pytest -q`):
```text
561 passed in 218.46s (0:03:38)
```

### Arquivos gerados
- `.github/workflows/coleta.yml` (job `gold`)
- `tests/unidade/test_workflow.py` (três testes da T-45 e a linha do conjunto de jobs)
- `specs/tasks.md` (T-45 concluída, com notas)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Job gold separado no workflow, com needs: silver e if: always() && needs.silver.result == 'success', para nunca ler uma silver que falhou; mesmos secrets e valores públicos dos outros jobs; comando PYTHONPATH=src python -m gold; não chama coletor nem silver e não lê forcar_falha. Timeout de 15 minutos como hipótese. Teste do conjunto de jobs atualizado para incluir a gold. Testes novos falharam antes pelo motivo esperado e passaram depois.
## 2026-11-27 — Etapa: adendo de 2026-11-27 ao RF-38 (plano da T-46)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-46 de specs/tasks.md (base do dashboard). Siga esta ordem:
1. mostre o plano: dependências novas com versões fixadas e compatíveis com o Python 3.14, arquivos, como o dashboard lê a gold publicada (só leitura, com cache), as funções puras de consulta, a chave reais/dólar, o filtro de preço mínimo em dólar, o aviso sobre os limites do dado, o cálculo de dias desde o lançamento na consulta, o comando para abrir o dashboard e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. instale as dependências novas no .venv e confirme que importam no Python 3.14;
3. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
4. implemente o mínimo para os testes passarem;
5. rode a verificação da tarefa e o pytest inteiro, mostre a saída real e o novo tempo da suíte inteira (pendência da T-22: medir de novo agora que o pandas entra como dependência do Streamlit);
6. marque a T-46 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética em arquivos locais, sem rede):
  as consultas são funções puras sobre DuckDB, testadas sem Streamlit;
  a chave reais/dólar troca a coluna de preço exibida, testada com streamlit.testing.v1.AppTest;
  o filtro de preço mínimo em dólar remove os produtos abaixo do valor;
  dias desde o lançamento são calculados na consulta (data menos data_lancamento), sem coluna na gold;
  o aviso sobre os limites do dado aparece na página;
  o dashboard não chama put, delete nem copy no S3.
Commit proposto: feat(T-46): base do dashboard [RF-36, RF-38]

[A] Ajustes
- Faça só a T-46; as perguntas P1 a P5 são das T-47 a T-51.
- Se o streamlit ou o altair não instalarem no Python 3.14, pare e me mostre o erro antes de tentar outra versão.
- Testes sem rede e sem o bucket real; o dashboard de verdade só será aberto na T-54.
- Siga o RF-36 e o RF-38 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois, o tempo da suíte inteira e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/plan.md, specs/tasks.md, requirements.txt e src/gold/ antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-46 aprovado, e as regras 1 a 5 como você propôs. A regra 1 é só apresentação e não precisa de spec. As regras 2 a 5 vão para a spec antes do código: edite apenas specs/spec.md com o adendo de 2026-11-27 ao RF-38 (filtro de preço mínimo por par, pelo preço do primeiro dia da coleção, padrão US$ 0,00, maior ou igual, par sem preço no primeiro dia sai; série de calendário entre o primeiro e o último dia da coleção, média só dos preços não nulos da moeda escolhida, dia sem preço vira ponto nulo e nunca zero; falha na leitura da gold mostra só a classe do erro e para a página). Acrescente esta mudança em docs/prompts.md e pare, sem instalar nada e sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-46 inteira, mas nesta etapa saiu só o plano, com cinco "Regras fora da spec". O prompt 2 aprovou o plano e as cinco regras. A regra 1 (a página base mostra a série diária do preço médio dos pares da 24325 que passam no filtro, em gráfico e tabela, sem citar cartas pelo nome) é só apresentação e não entrou na spec. As regras 2 a 5 entraram na spec antes do código.
- **Plano aprovado:**
  - `streamlit==1.67.0` e `altair==6.3.0` no `requirements.txt`; a compatibilidade com o Python 3.14 foi conferida só com `pip download` (rodas `py3-none-any` das duas e `cp314` do pandas 3.1.1 e do pyarrow 26.0.1), sem instalar;
  - `src/painel/leitura.py`: `ler_gold(s3, bucket)` só com `get_object` nas seis chaves de `gold.parquet.chave_gold`; `baixar_gold_publicada()` com a config do ambiente; cache com `st.cache_data(ttl=3600)` em `dashboard/app.py` (hipótese, validação pendente, já no plano);
  - `src/painel/consultas.py`: `conectar`, `pares_acima_do_minimo`, `serie_diaria` e `dias_desde_o_lancamento` (data − data_lancamento na consulta), puras sobre DuckDB;
  - `dashboard/app.py`: aviso dos limites do RF-38, `st.toggle` desligado (reais por padrão), filtro em US$ e a série diária.
- **No RF-38 entraram (adendo de 2026-11-27):** o filtro por par (group_id, product_id, acabamento) pelo market_price_usd do primeiro dia da coleção, padrão US$ 0,00 sem tirar nenhum par, maior ou igual, e par com preço nulo ou sem linha no primeiro dia fora; a série de calendário da dim_data entre o primeiro e o último dia da coleção, com média só dos preços não nulos da moeda escolhida e dia sem preço como ponto nulo, nunca zero; a falha na leitura da gold só com a classe do erro, parando a página. Entraram também o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- **Para conferir:** a Verificação do adendo cita um teste do dashboard com falha na leitura, que não está na lista de testes da T-46 em `specs/tasks.md`. Esta etapa editou só a spec, como pedido; o teste entra na implementação da T-46 se você concordar, e a lista da T-46 pode ser corrigida junto.
- Nada foi instalado e nenhum código foi criado. A T-46 (instalação, testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (adendo de 2026-11-27 ao RF-38 e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-46 escritas no RF-38 antes do código: filtro de preço mínimo por par, pelo preço do primeiro dia, padrão US$ 0,00; série diária com média só dos preços não nulos e lacuna como ponto nulo; falha na leitura da gold mostra só a classe do erro. Conteúdo da página base (série do preço médio, sem citar cartas) decidido como apresentação.
## 2026-11-27 — Etapa: implementação da T-46 (base do dashboard)

O pedido original da T-46 (prompt 1) e a aprovação do plano com as regras 1 a 5 (prompt 2) estão na entrada "adendo de 2026-11-27 ao RF-38 (plano da T-46)".

### Prompt 3 (literal)

```text
Spec commitada (d47ec78). Pode implementar a T-46 conforme o plano aprovado, com as regras 2 a 5 agora escritas no RF-38 e a regra 1 como apresentação: instale streamlit==1.67.0 e altair==6.3.0 no .venv, confirme os imports no Python 3.14, escreva os testes primeiro, implemente e rode a verificação. Ao final, mostre a saída do pytest antes e depois, o tempo da suíte inteira comparado aos 218 s da T-45 e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Instalação no `.venv`: `streamlit==1.67.0` e `altair==6.3.0` no `requirements.txt`; imports conferidos no Python 3.14.2 (`streamlit 1.67.0 altair 6.3.0 pandas 3.1.1 pyarrow 26.0.1`).
- O teste `test_falha_na_leitura_mostra_so_a_classe_do_erro_e_para` entrou além dos sete da lista da T-46, porque a Verificação do adendo de 2026-11-27 ao RF-38 o exige; a lista da T-46 e a rastreabilidade do RF-38 em `specs/tasks.md` foram atualizadas.
- Testes antes do código: primeiro sem o pacote (`ModuleNotFoundError: No module named 'painel'` na coleta); depois com `src/painel/` vazio, para mostrar o motivo de cada teste.
- Uma correção depois da primeira execução: o auxiliar do teste da chave usava `v != v` para achar nulos, o que não funciona com `pd.NA` da coluna `Float64`; trocado por `pd.isna`. Também troquei `use_container_width=True` (aviso de descontinuação do Streamlit) por `width="stretch"`. Nenhuma regra mudou.
- `serie_diaria` tem um parâmetro opcional `pares`, usado no teste do dia com todos os preços nulos e disponível para as perguntas das T-47 a T-51.
- Tempo da suíte: 74,04 s com 569 testes, contra 218,46 s na T-45 com 561. Compatível com o diagnóstico da T-22 (o pandas agora está no `.venv`), sem isolar a causa.
- Nenhum acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Sem o pacote `painel` (`.venv/bin/pytest tests/unidade/test_painel_base.py -q`):
```text
E   ModuleNotFoundError: No module named 'painel'
ERROR tests/unidade/test_painel_base.py
1 error in 0.94s
```

Com `src/painel/` vazio (mesmo comando, linhas de erro):
```text
E       AttributeError: <module 'painel.leitura' from '/workspaces/projeto-tcg-blk/src/painel/leitura.py'> has no attribute 'baixar_gold_publicada'
E       AttributeError: module 'painel.consultas' has no attribute 'conectar'
E       AttributeError: module 'painel.leitura' has no attribute 'ler_gold'
FAILED tests/unidade/test_painel_base.py::test_falha_na_leitura_mostra_so_a_classe_do_erro_e_para
FAILED tests/unidade/test_painel_base.py::test_leitura_da_gold_so_com_get - A...
2 failed, 6 errors in 1.66s
```

Primeira execução com o código (falha no auxiliar do teste):
```text
E   TypeError: boolean value of NA is ambiguous
FAILED tests/unidade/test_painel_base.py::test_chave_dolar_e_reais_com_ptax_aplicada
1 failed, 7 passed in 3.28s
```

Verificação da T-46 (`.venv/bin/pip install -r requirements.txt && pytest tests/unidade/test_painel_base.py -q && time pytest -q`):
```text
pip codigo: 0
8 passed in 2.40s
569 passed in 74.04s (0:01:14)

real	1m15.358s
user	1m5.090s
sys	0m5.098s
```

### Arquivos gerados
- `requirements.txt` (streamlit e altair)
- `src/painel/__init__.py`, `src/painel/leitura.py`, `src/painel/consultas.py`
- `dashboard/app.py`
- `tests/unidade/test_painel_base.py`
- `specs/tasks.md` (T-46 concluída, lista de testes, notas e rastreabilidade do RF-38)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. streamlit==1.67.0 e altair==6.3.0 fixados e testados no Python 3.14. Dashboard lê a gold publicada só com get_object, com cache de 1 hora, e nunca grava no lake; consultas como funções puras sobre DuckDB, testadas sem Streamlit; chave reais/dólar, filtro de preço mínimo por par no primeiro dia, série de calendário com lacuna como ponto nulo, dias desde o lançamento calculados na consulta e aviso sobre os limites do dado. Tempo da suíte medido de novo para a pendência da T-22. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-27 — Etapa: segundo adendo de 2026-11-27 ao RF-39 (plano da T-47)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-47 de specs/tasks.md (P1: rankings com decomposição, RF-39). Siga esta ordem:
1. mostre o plano: a consulta (pura, sobre DuckDB), os dias usados (primeiro e último), o filtro de cartas, como a decomposição da T-35 é aplicada, as colunas e a ordem dos dois rankings, como imagem e link aparecem, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-47 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética, sem rede):
  só cartas da 24325, sem Code Card, com preço acima de US$ 1 no primeiro dia;
  dois rankings de 10: maiores valorizações e maiores desvalorizações em reais, por par (produto e acabamento);
  cada linha com a variação em reais e os efeitos da carta, do câmbio e cruzado, que somam a variação (decomposição da T-35);
  carta sem preço no primeiro ou no último dia fica fora, sem inventar preço;
  imagem da carta e link para a página do produto em cada linha (AppTest);
  a chave reais/dólar troca os preços exibidos, sem mudar a ordem do ranking, que é sempre em reais (confirme no plano o que a spec diz).
Commit proposto: feat(T-47): pergunta 1 com rankings e decomposicao [RF-37, RF-38, RF-39]

[A] Ajustes
- Faça só a T-47; as outras perguntas são das T-48 a T-51.
- Reaproveite as consultas e a leitura da T-46 e a decomposição da T-35; nada de reimplementar.
- Testes sem rede e sem o bucket real.
- Siga o RF-37, o RF-38 e o RF-39 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, src/gold/decomposicao.py, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-47 aprovado, e as três regras como você propôs. Antes do código: edite specs/spec.md com o adendo de 2026-11-27 ao RF-39 (regra 1: rankings independentes, cada um com até 10 linhas, sem linha vazia, um par pode aparecer nos dois; regra 2: a chave em dólar não reordena nada, a ordem é sempre pela variação em reais, em dólar aparecem os preços em US$ e a variação em dólar, sem os efeitos, com a legenda "ordem pela variação em reais") e specs/tasks.md (regra 3: acrescente tests/unidade/gold_sintetica.py à lista de arquivos da T-47). Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-47 inteira, mas nesta etapa saiu só o plano. O plano trazia três "Regras fora da spec"; o prompt 2 aprovou o plano e as três e pediu a spec e as tarefas antes do código.
- **Plano aprovado:**
  - `ranking_p1(con, minimo_usd)` em `src/painel/consultas.py`: d0 e d1 são a menor e a maior data da fato_preco_diario da 24325; pares (product_id, acabamento) de cartas da 24325 sem "Code Card" (comparação literal), com market_price_usd > 1 em d0, que passam no filtro de preço mínimo da T-46 (`pares_acima_do_minimo`) e têm linha e preço não nulo em d0 e d1;
  - decomposição por `gold.decomposicao.decompor` (T-35), sem reimplementar; par sem decomposição (por exemplo, PTAX nula) fica fora, como no RF-37;
  - valorização por r_brl decrescente e desvalorização por r_brl crescente, com desempate por product_id e acabamento crescentes;
  - na página, duas tabelas com `ImageColumn` (image_url) e `LinkColumn` (url) em todas as linhas; em reais, preços de d0 e d1 em R$ (market_price_brl da gold), r_brl e os três efeitos.
- O adendo se chama "segundo adendo de 2026-11-27", porque o RF-38 já recebeu um adendo nesta data (d47ec78).
- **No RF-39 entraram:** os rankings independentes com até 10 linhas, sem linha vazia, e o mesmo par nos dois com menos de 20 elegíveis; a chave em dólar sem reordenar, com preços em US$ e r_usd, sem r_brl nem os três efeitos, e a legenda "ordem pela variação em reais". Entraram também o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- **Para conferir:** o prompt 2 diz "sem os efeitos"; o texto também tira a r_brl em dólar, como na regra 2 do plano ("saem r_brl e os três efeitos"), porque o RF-38 troca todos os valores para dólar.
- **Para conferir:** a Verificação do adendo cita um teste com menos de 10 cartas elegíveis, que não está na lista de testes da T-47 em `specs/tasks.md`. Esta etapa só acrescentou o arquivo de apoio à lista, como pedido; o teste entra na implementação da T-47 se você concordar, e a lista é corrigida junto.
- **Em `specs/tasks.md`:** `tests/unidade/gold_sintetica.py` entrou na lista de arquivos da T-47.
- Nenhum código foi criado. A T-47 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (segundo adendo de 2026-11-27 ao RF-39 e menção no cabeçalho)
- `specs/tasks.md` (lista de arquivos da T-47)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-47 escritas no RF-39 antes do código: rankings independentes de até 10 linhas, sem linha vazia; a chave em dólar não reordena, a ordem é sempre pela variação em reais, e em dólar aparecem os preços e a variação em dólar, sem os efeitos. Módulo de apoio gold_sintetica.py acrescentado à lista de arquivos da T-47.
## 2026-11-27 — Etapa: implementação da T-47 (P1: rankings com decomposição)

O pedido original da T-47 (prompt 1) e a aprovação do plano com as regras 1 a 3 (prompt 2) estão na entrada "segundo adendo de 2026-11-27 ao RF-39 (plano da T-47)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (c71d158). Pode implementar a T-47 conforme o plano aprovado, com as regras 1 e 2 agora escritas no RF-39 e o módulo de apoio tests/unidade/gold_sintetica.py, sem mudar nenhum teste da T-46. Ao final, mostre a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Prompt 4 (literal)

```text
Opção (a): ajuste só o auxiliar _tabela do teste da T-46 para escolher a tabela com a coluna data, sem mudar nenhuma função test_ nem asserção; isso não conta como tentativa de correção, porque a causa foi a página ganhar mais tabelas. A mensagem "Nenhuma carta elegível com os filtros atuais." pode ficar, como apresentação. Rode de novo os testes da P1, os da T-46 e o pytest inteiro, mostre a saída real, marque a T-47 em specs/tasks.md (registrando o ajuste no auxiliar) e acrescente a entrada da implementação em docs/prompts.md. Não rode git add, git commit nem git push.
```

### Observação do agente
- O construtor da gold sintética foi para `tests/unidade/gold_sintetica.py` (`gravar_gold`). Antes da troca, um script comparou o construtor antigo e o novo: as seis tabelas saíram com o mesmo DESCRIBE e as mesmas linhas. No arquivo da T-46 mudaram só o construtor e os imports; os 8 testes da T-46 passaram em seguida.
- O teste `test_menos_de_10_elegiveis_cada_ranking_com_todas` entrou além dos sete da lista da T-47, porque a Verificação do segundo adendo de 2026-11-27 ao RF-39 o exige; a lista e a rastreabilidade do RF-39 em `specs/tasks.md` foram atualizadas.
- Depois do código da P1, `test_chave_dolar_e_reais_com_ptax_aplicada` (T-46) falhou: o auxiliar `_tabela` esperava uma só tabela na página, e a P1 acrescentou duas (a gold da T-46 tem uma carta elegível para a P1). O agente parou e perguntou; no prompt 4 a aluna escolheu a opção (a): só o auxiliar passou a escolher a tabela com a coluna `data`, sem mudar nenhuma função `test_` nem asserção.
- A mensagem "Nenhuma carta elegível com os filtros atuais." não estava no plano; ficou como apresentação (prompt 4).
- Nenhum acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes do código da P1 (`.venv/bin/pytest tests/unidade/test_painel_p1.py -q`, linhas de erro agrupadas):
```text
      6 E       AttributeError: module 'painel.consultas' has no attribute 'ranking_p1'
      2 E       AssertionError: [['data', 'Preço médio (R$)']]
      1 8 failed in 3.07s
```

Depois do código da P1, antes do ajuste no auxiliar da T-46:
```text
tests/unidade/test_painel_p1.py: 8 passed in 3.13s
tests/unidade/test_painel_base.py: 1 failed, 7 passed in 3.01s
>       (df,) = [d.value for d in at.dataframe]
E       ValueError: too many values to unpack (expected 1, got 3)
pytest -q: 1 failed, 576 passed in 87.31s (0:01:27)
```

Depois do ajuste no auxiliar `_tabela`:
```text
tests/unidade/test_painel_p1.py: 8 passed in 3.44s
tests/unidade/test_painel_base.py: 8 passed in 3.24s
pytest -q: 577 passed in 87.46s (0:01:27)
```

### Arquivos gerados
- `tests/unidade/gold_sintetica.py`
- `tests/unidade/test_painel_p1.py`
- `tests/unidade/test_painel_base.py` (construtor trocado por `gravar_gold` e auxiliar `_tabela`)
- `src/painel/consultas.py` (`ranking_p1` e `LinhaP1`)
- `dashboard/app.py` (seção da P1)
- `specs/tasks.md` (T-47 concluída, lista de testes, notas e rastreabilidade do RF-39)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. P1 como consulta pura: cartas da 24325 sem Code Card, acima de US$ 1 no primeiro dia e dentro do filtro de preço mínimo, sem preço inventado no primeiro ou no último dia; decomposição da T-35 em cada par; dois rankings de até 10 pela variação em reais, com desempate por product_id e acabamento. Página com imagem e link de cada carta; em dólar, preços e variação em dólar, sem os efeitos, sem reordenar; mensagem quando nenhuma carta é elegível. Construtor da gold sintética movido para gold_sintetica.py; no teste da T-46, só o auxiliar que encontra a tabela foi ajustado, porque a página passou a ter mais tabelas, sem mudar nenhuma asserção. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-27 — Etapa: terceiro adendo de 2026-11-27 ao RF-40 (plano da T-48)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-48 de specs/tasks.md (P2: selados contra raras em base 100, RF-40). Siga esta ordem:
1. mostre o plano: a consulta (pura, sobre DuckDB), quais produtos entram em cada série (selados; cartas Double Rare, Ultra Rare, Illustration Rare, Special Illustration Rare e Black White Rare, lista validada na T-30), como o conjunto é fixado, como cada série é calculada por dia, como a base 100 é definida, como a lacuna aparece, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-48 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética, sem rede):
  só a coleção 24325;
  série dos selados: média do preço dos selados por dia, sem contar nulos;
  série das raras: soma do preço das cartas da lista da P2 por dia;
  as duas séries em base 100 no primeiro dia;
  Common, Uncommon, Rare e Code Card ficam fora das raras;
  dia sem coleta aparece como lacuna (ponto nulo), sem interpolar;
  a chave reais/dólar troca a moeda das duas séries (confirme no plano o que acontece com a base 100);
  o filtro de preço mínimo em dólar é aplicado conforme o RF-38.
Commit proposto: feat(T-48): pergunta 2 com selados contra raras [RF-38, RF-40]

[A] Ajustes
- Faça só a T-48; as outras perguntas são das T-49 a T-51.
- Reaproveite as consultas, a leitura e o módulo gold_sintetica.py das tarefas anteriores; nada de reimplementar.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-38 e o RF-40 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/evidencias/T-30_raridades_e_turma.md, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-48 aprovado. Regras 1, 2, 4, 5 e 6 aprovadas como você propôs. Regra 3 com outra solução: a soma das raras usa um conjunto fixo, só com os exemplares que têm preço não nulo em todos os dias do período exibido (do primeiro ao último dia da 24325, exceto os dias sem nenhuma linha, como a lacuna de 20/11, que continuam como ponto nulo); a página informa quantas cartas da lista ficaram fora por falta de preço em algum dia. Motivo: evita quedas falsas na soma quando falta o preço de uma carta e evita apagar dias inteiros, sem inventar preço. Antes do código, edite specs/spec.md com o adendo de 2026-11-27 ao RF-40 (regras 1 a 5) e specs/tasks.md (regra 6 e um teste para a regra 3, por exemplo test_soma_so_com_exemplares_com_preco_em_todos_os_dias), acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-48 inteira, mas nesta etapa saiu só o plano. O plano trazia seis "Regras fora da spec"; o prompt 2 aprovou o plano e as regras 1, 2, 4, 5 e 6, trocou a regra 3 e pediu a spec e as tarefas antes do código.
- **Plano aprovado:**
  - `serie_diaria` (T-46) ganha o parâmetro opcional `agregacao` ("media" por padrão, "soma" como alternativa), sem mudar as chamadas da T-46;
  - `exemplares(con, group_id)` escolhe um par por carta, fixo a partir do primeiro dia;
  - `serie_p2(con, moeda, minimo_usd)` devolve, por dia, os valores e os índices das duas séries, só da 24325, com as raridades de `RARIDADES_P2` em comparação literal;
  - na página, seção da P2 depois da P1, com um gráfico Altair de duas linhas (quebra no ponto nulo) e uma tabela com a coluna "Data" em maiúscula, para não confundir os auxiliares dos testes da T-46 e da T-47.
- O adendo se chama "terceiro adendo de 2026-11-27", porque o RF-38 e o RF-39 já receberam adendos nesta data (d47ec78 e c71d158).
- **No RF-40 entraram:** a regra 1 (média dos selados por par com preço no dia); a regra 2 (exemplar no acabamento de menor market_price_usd do primeiro dia, desempate por acabamento, carta sem preço no primeiro dia sem exemplar); a regra 3 do prompt 2 (conjunto fixo de exemplares com preço em todos os dias, dias sem linha como ponto nulo, contagem na página); a regra 4 (base 100 na moeda escolhida, aviso sem índice com valor nulo ou zero no primeiro dia); a regra 5 (exemplar antes do filtro de preço mínimo). Entraram também o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- **Para conferir (regra 3):** o conjunto fixo é definido pelo market_price_usd e vale nas duas moedas; na série em reais, um dia em que falta o market_price_brl de algum exemplar do conjunto (por exemplo, PTAX nula) vira ponto nulo, em vez de soma parcial. O prompt 2 não dizia a moeda da exigência; com a exigência em reais, uma PTAX nula num dia tiraria todas as cartas do conjunto.
- **Para conferir (regra 3):** a contagem "cartas fora por falta de preço" inclui as cartas da lista sem exemplar (sem preço no primeiro dia) e as com exemplar sem preço em algum dia do período, e não conta as que saíram pelo filtro de preço mínimo (regra 5).
- **Para conferir (regra 3):** "dia sem nenhuma linha" foi escrito como dia sem nenhuma linha da 24325 na fato_preco_diario.
- **Em `specs/tasks.md`:** a lista de testes da T-48 ganhou test_soma_so_com_exemplares_com_preco_em_todos_os_dias e os três testes da regra 6 (lacuna, filtro e chave em dólar), com uma nota. A rastreabilidade do RF-40 será atualizada na conclusão da T-48, como nas tarefas anteriores.
- Nenhum código foi criado. A T-48 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (terceiro adendo de 2026-11-27 ao RF-40 e menção no cabeçalho)
- `specs/tasks.md` (lista de testes e nota da T-48)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-48 escritas no RF-40 antes do código: média dos selados por par com preço no dia; exemplar no acabamento de menor preço do primeiro dia, com desempate; soma das raras com conjunto fixo só de exemplares com preço em todos os dias do período, para evitar quedas falsas sem inventar preço, com a contagem dos que ficaram fora visível na página; base 100 na moeda escolhida, sem dividir por zero; exemplar escolhido antes do filtro de preço mínimo. Testes extras acrescentados à T-48.
## 2026-11-27 — Etapa: implementação da T-48 (P2: selados contra raras em base 100)

O pedido original da T-48 (prompt 1) e a aprovação do plano com as regras 1 a 6 (prompt 2) estão na entrada "terceiro adendo de 2026-11-27 ao RF-40 (plano da T-48)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (67cc0fa), e os três pontos que você completou na regra 3 estão aprovados. Pode implementar a T-48 conforme o plano aprovado, com as regras do terceiro adendo de 2026-11-27 ao RF-40 e os testes listados na T-48. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os nove testes da lista da T-48 foram escritos primeiro. Entraram mais dois, porque o terceiro adendo de 2026-11-27 ao RF-40 os exige: `test_soma_em_reais_nula_quando_falta_preco_em_reais_de_um_exemplar` (ponto 1 da regra 3) e `test_primeiro_dia_nulo_ou_zero_sem_indice_com_aviso` (regra 4, na Verificação). A lista e a rastreabilidade do RF-40 em `specs/tasks.md` foram atualizadas.
- `serie_diaria` (T-46) ganhou o parâmetro `agregacao`; com "soma", o dia só tem valor quando todos os pares escolhidos têm preço, o que garante que a série em reais nunca seja uma soma parcial. As chamadas da T-46 não mudaram.
- A tabela da P2 usa a coluna "Data" com maiúscula e não tem a coluna "Carta"; os auxiliares dos testes da T-46 e da T-47 não a confundem, e nenhum teste existente quebrou ou mudou.
- Nenhum acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes do código da P2 (`.venv/bin/pytest tests/unidade/test_painel_p2.py -q`, linhas de erro agrupadas):
```text
      4 E           AttributeError: module 'painel.consultas' has no attribute 'serie_p2'
      1 E       AttributeError: module 'painel.consultas' has no attribute 'exemplares'
      5 E       AttributeError: module 'painel.consultas' has no attribute 'serie_p2'
      1 E       ValueError: not enough values to unpack (expected 1, got 0)
      1 11 failed in 20.29s
```

Depois da consulta, antes da seção na página:
```text
FAILED tests/unidade/test_painel_p2.py::test_soma_so_com_exemplares_com_preco_em_todos_os_dias
FAILED tests/unidade/test_painel_p2.py::test_chave_dolar_troca_a_moeda_das_duas_series
FAILED tests/unidade/test_painel_p2.py::test_primeiro_dia_nulo_ou_zero_sem_indice_com_aviso
3 failed, 8 passed in 3.92s
```

Depois da seção na página:
```text
tests/unidade/test_painel_p2.py: 11 passed in 4.03s
tests/unidade/test_painel_base.py e test_painel_p1.py: 16 passed in 4.63s
pytest -q: 588 passed in 94.82s (0:01:34)
```

### Arquivos gerados
- `tests/unidade/test_painel_p2.py`
- `src/painel/consultas.py` (`agregacao` em `serie_diaria`, `exemplares`, `serie_p2`, `LinhaP2` e `ResultadoP2`)
- `dashboard/app.py` (seção da P2)
- `specs/tasks.md` (T-48 concluída, lista de testes, nota e rastreabilidade do RF-40)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. P2 como consulta pura, só da 24325: média dos selados com preço no dia e soma das cartas Double Rare em diante, um exemplar por carta no acabamento de menor preço do primeiro dia, num conjunto fixo só com as cartas que têm preço em todos os dias; as duas séries em base 100 na moeda escolhida, com a lacuna de 20/11 como ponto nulo e a contagem das cartas fora visível na página. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-27 — Etapa: quarto adendo de 2026-11-27 ao RF-41 (plano da T-49)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-49 de specs/tasks.md (P3: valor por coleção da turma em base 100, com a PTAX em base 100, RF-41). Siga esta ordem:
1. mostre o plano: a consulta (pura, sobre DuckDB), como o valor de cada coleção é calculado por dia (um exemplar de cada carta, sem Code Card), como o dia base (primeiro dia em comum entre as coleções exibidas) é escolhido, como a PTAX entra em base 100, como ficam os dias anteriores a 17/11 das coleções que começaram antes (preço em reais nulo, risco da ADR 0001), como a lacuna aparece, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-49 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética com pelo menos duas coleções, sem rede):
  valor diário de cada coleção em reais = soma de um exemplar de cada carta, sem Code Card;
  cada coleção em base 100 no primeiro dia em comum entre as coleções exibidas;
  PTAX de venda em base 100 no mesmo dia base, ao lado das coleções;
  coleção de colega com datas anteriores ao dia base não muda o dia base nem gera índice antes dele;
  dia sem coleta aparece como lacuna (ponto nulo), sem interpolar;
  Code Card fora da soma;
  a soma de cada coleção não pode cair só porque faltou o preço de uma carta num dia: aplique a mesma solução de conjunto fixo do terceiro adendo ao RF-40, se a spec da P3 permitir; se não permitir, liste como regra fora da spec.
Commit proposto: feat(T-49): pergunta 3 com valor por colecao da turma [RF-38, RF-41]

[A] Ajustes
- Faça só a T-49; as outras perguntas são das T-50 e T-51.
- Reaproveite as consultas (inclusive exemplares e a série com soma da T-48), a leitura e o módulo gold_sintetica.py; nada de reimplementar.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-38 e o RF-41 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md, docs/evidencias/T-44_primeira_gold.md, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-49 aprovado, e as regras A a G como você propôs (na E, a PTAX aparece em todos os dias de calendário do período, igual à usada na conversão). Antes do código, edite specs/spec.md com o adendo de 2026-11-27 ao RF-41 (regras A a F) e specs/tasks.md (regra G, com os cinco testes extras na lista da T-49), acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-49 inteira, mas nesta etapa saiu só o plano. O plano trazia sete "Regras fora da spec" (A a G); o prompt 2 aprovou o plano e as sete e pediu a spec e as tarefas antes do código.
- **Plano aprovado:**
  - `serie_p3(con, moeda, minimo_usd, colecoes)` em `src/painel/consultas.py`, reaproveitando `exemplares` e `serie_diaria(..., agregacao="soma")` da T-48 sem mudança: por coleção exibida, exemplares das cartas sem "Code Card" (comparação literal), filtro de preço mínimo depois do exemplar, conjunto fixo e soma por dia; dia base pela regra A; índice = valor(d) / valor(dia base) × 100; PTAX de venda da fato_cambio_diario na mesma base;
  - na página, seção da P3 depois da P2, com o seletor das coleções, um gráfico Altair com uma linha por coleção (sigla) e a da PTAX, a legenda com o dia base e a contagem das cartas fora por coleção, e uma tabela com a coluna "Dia", para não confundir os auxiliares dos testes da T-46 a T-48.
- **Dado real que motivou as regras A e B:** na gold da T-44 (`docs/evidencias/T-44_primeira_gold.md`, seção 4.4), a 24269 tem datas só de 03/11 a 15/11, todas com preço em reais nulo, e a 24541 tem 14/11 e 15/11 com preço em reais nulo. Com as quatro coleções, "primeiro dia em comum" ao pé da letra não existe.
- O adendo se chama "quarto adendo de 2026-11-27", porque o RF-38, o RF-39 e o RF-40 já receberam adendos nesta data.
- **No RF-41 entraram:** a regra A (dia base pelo valor em reais não nulo em todas as coleções exibidas, período do dia base ao último dia, aviso sem dia em comum); a regra B (seletor, padrão com as coleções com algum valor em reais, motivo das que ficaram fora); a regra C (conjunto fixo por coleção entre o dia base e o último dia dela, contagem por coleção); a regra D (dia base fixo na chave em dólar, PTAX igual nas duas moedas); a regra E (PTAX em todos os dias de calendário, como na conversão); a regra F (filtro de preço mínimo depois do exemplar, no primeiro dia da própria coleção). Entraram também o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- **Para conferir (regra C):** a contagem das cartas fora segue a mesma definição aprovada na P2 (sem exemplar e com exemplar sem preço em algum dia do período, sem contar as que saíram pelo filtro).
- **Em `specs/tasks.md`:** a lista de testes da T-49 ganhou os cinco testes extras da regra G, com uma nota. A rastreabilidade do RF-41 será atualizada na conclusão da T-49, como nas tarefas anteriores.
- Nenhum código foi criado. A T-49 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (quarto adendo de 2026-11-27 ao RF-41 e menção no cabeçalho)
- `specs/tasks.md` (lista de testes e nota da T-49)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-49 escritas no RF-41 antes do código, a partir dos dados reais da T-44: dia base como o primeiro dia em que todas as coleções exibidas têm valor em reais, com aviso se não houver; seletor de coleções com padrão só das que têm preço em reais, informando as que ficaram fora e o motivo (a 24269 não tem nenhum preço em reais); conjunto fixo de cartas por coleção, como na P2; chave em dólar sem mover o dia base; PTAX em todos os dias de calendário; filtro de preço mínimo por coleção. Testes extras acrescentados à T-49.
## 2026-11-27 — Etapa: implementação da T-49 (P3: valor por coleção da turma em base 100)

O pedido original da T-49 (prompt 1) e a aprovação do plano com as regras A a G (prompt 2) estão na entrada "quarto adendo de 2026-11-27 ao RF-41 (plano da T-49)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (b9d9aef). Pode implementar a T-49 conforme o plano aprovado, com as regras A a F do adendo de 2026-11-27 ao RF-41 e os testes listados na T-49. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os nove testes da lista da T-49 foram escritos primeiro, com uma gold sintética de três coleções (24325, 24541 e 24269), PTAX só a partir de 17/11 e 20/11 com a PTAX de 19/11.
- `colecoes_p3` e `serie_p3` entraram em `src/painel/consultas.py`, reaproveitando `exemplares`, `pares_acima_do_minimo`, `serie_diaria(..., agregacao="soma")` e `_base_100` da T-48 sem mudança.
- **Uma correção no teste novo:** `test_filtro_de_preco_minimo_por_colecao` esperava nenhum dia base com mínimo de US$ 12 na 24325. Pela regra A, o conjunto fixo vale do dia base em diante, e em 21/11 a carta 1004 tem preço até o último dia, então o dia base é 21/11. A expectativa foi corrigida para a leitura literal do adendo; a consulta não mudou.
- **Para conferir (regra A):** como o conjunto depende do dia base, uma carta sem preço num dia do meio pode empurrar o dia base para depois desse dia quando ela é a única do conjunto, como no caso acima. Com várias cartas, a carta sai do conjunto e o dia base fica onde está.
- A tabela da P3 usa a coluna "Dia"; nenhum teste existente quebrou ou mudou.
- Nenhum acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes do código da P3 (`.venv/bin/pytest tests/unidade/test_painel_p3.py -q`, linhas de erro agrupadas):
```text
      8 E       AttributeError: module 'painel.consultas' has no attribute 'serie_p3'. Did you mean: 'serie_p2'?
      1 E       ValueError: not enough values to unpack (expected 1, got 0)
      1 9 failed in 2.86s
```

Depois da consulta, antes da seção na página e da correção da expectativa:
```text
FAILED tests/unidade/test_painel_p3.py::test_sem_dia_em_comum_sem_indice_com_aviso
FAILED tests/unidade/test_painel_p3.py::test_filtro_de_preco_minimo_por_colecao
FAILED tests/unidade/test_painel_p3.py::test_chave_dolar_nao_muda_o_dia_base
3 failed, 6 passed in 3.32s
```

Depois:
```text
tests/unidade/test_painel_p3.py: 9 passed in 3.91s
tests/unidade/test_painel_base.py, test_painel_p1.py e test_painel_p2.py: 27 passed in 7.49s
pytest -q: 597 passed in 90.63s (0:01:30)
```

### Arquivos gerados
- `tests/unidade/test_painel_p3.py`
- `src/painel/consultas.py` (`colecoes_p3`, `serie_p3`, `ColecaoP3`, `LinhaP3` e `ResultadoP3`)
- `dashboard/app.py` (seção da P3)
- `specs/tasks.md` (T-49 concluída, notas e rastreabilidade do RF-41)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. P3 como consulta pura: valor diário de cada coleção exibida como soma de um exemplar por carta, sem Code Card, num conjunto fixo por coleção; índices em base 100 no primeiro dia em que todas as coleções exibidas têm valor em reais, com a PTAX de venda na mesma base; seletor de coleções com padrão só das que têm preço em reais e o motivo das que ficaram fora; lacunas como ponto nulo; chave em dólar sem mover o dia base. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-27 — Etapa: quinto adendo de 2026-11-27 ao RF-42 (plano da T-50)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-50 de specs/tasks.md (P4: concentração por raridade e cartas até 80%, RF-42). Siga esta ordem:
1. mostre o plano: a consulta (pura, sobre DuckDB), qual é o "último dia" de cada coleção, como o valor de cada carta é obtido (um exemplar de cada carta, sem Code Card), como a participação de cada raridade é calculada, como o número de cartas que somam 80% do valor é contado (incluindo o critério de ordenação e de empate), como a chave reais/dólar afeta o resultado, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-50 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética com pelo menos duas coleções, sem rede):
  participação de cada raridade no valor total do último dia de cada coleção, somando 100%;
  número de cartas, da mais cara para a mais barata, até atingir 80% do valor da coleção, com um caso conferido à mão;
  Code Card fora;
  carta sem preço no último dia: o comportamento esperado vai no plano, sem inventar preço;
  uma coleção por vez ou todas lado a lado, conforme o plano;
  o filtro de preço mínimo em dólar aplicado conforme o RF-38.
Commit proposto: feat(T-50): pergunta 4 com concentracao por raridade [RF-38, RF-42]

[A] Ajustes
- Faça só a T-50; a P5 é da T-51.
- Reaproveite as consultas (inclusive exemplares), a leitura e o módulo gold_sintetica.py; nada de reimplementar.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-38 e o RF-42 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/evidencias/T-44_primeira_gold.md, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-50 aprovado, com uma mudança na regra 2: siga a decisão já registrada na spec v3, de que na P3 e na P4 o exemplar é escolhido no acabamento de menor preço do primeiro dia e fica fixo depois (como na P2 e na P3); use a alternativa da regra 2, e a carta cujo exemplar não tem preço no último dia sai pela regra 1. Com isso, exemplares() não precisa do parâmetro dia. Regras 1, 3, 4, 5 e 6 aprovadas como você propôs. Regra 7 aprovada, trocando test_exemplar_no_acabamento_de_menor_preco_do_ultimo_dia por test_exemplar_do_primeiro_dia_sem_preco_no_ultimo_fora. Antes do código, edite specs/spec.md com o adendo de 2026-11-27 ao RF-42 (regras 1 a 6) e specs/tasks.md (regra 7), acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-50 inteira, mas nesta etapa saiu só o plano. O plano trazia sete "Regras fora da spec"; o prompt 2 aprovou o plano e as regras 1, 3, 4, 5 e 6, trocou a regra 2 pela alternativa e ajustou a regra 7.
- **Erro do agente no plano:** a regra 2 propunha escolher o exemplar no último dia como regra nova, mas a spec já decidia esse ponto nas "Convenções do dashboard" (exemplar no acabamento de menor market_price_usd do primeiro dia, fixo depois, decisão de 2026-11-23, valendo de P2 a P4). O adendo segue a convenção e a cita; `exemplares()` não muda.
- **Plano aprovado:**
  - `concentracao_p4(con, moeda, minimo_usd)` em `src/painel/consultas.py`, reaproveitando `exemplares` e `pares_acima_do_minimo` sem mudança: por coleção aprovada, último dia (maior data da fato_preco_diario), cartas sem "Code Card", valor do exemplar no último dia na moeda escolhida, participação por raridade, contagem até 80% e cartas fora por falta de preço;
  - na página, seção da P4 depois da P3, com todas as coleções aprovadas lado a lado, sem seletor: barra empilhada de 100% por coleção, tabela por coleção e raridade e tabela-resumo por coleção, com colunas "Coleção" e "Raridade".
- O adendo se chama "quinto adendo de 2026-11-27", porque o RF-38 a RF-41 já receberam adendos nesta data.
- **No RF-42 entraram:** a regra 1 com a alternativa da regra 2 (exemplar do primeiro dia; sem preço no último dia, fica fora, sem trocar de acabamento; contagem na página); a regra 3 (moeda escolhida; mensagem "sem preço em reais no último dia"); a regra 4 (filtro depois do exemplar); a regra 5 ("(sem raridade)"); a regra 6 (ordem decrescente com desempate por product_id, borda com tolerância de 1e-9 e total zero com aviso). Entraram também o motivo e os testes na Verificação. O cabeçalho cita o adendo.
- **Em `specs/tasks.md`:** a lista de testes da T-50 ganhou os sete testes extras, com test_exemplar_do_primeiro_dia_sem_preco_no_ultimo_fora no lugar do teste do exemplar no último dia, e uma nota. A rastreabilidade do RF-42 será atualizada na conclusão da T-50, como nas tarefas anteriores.
- Nenhum código foi criado. A T-50 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (quinto adendo de 2026-11-27 ao RF-42 e menção no cabeçalho)
- `specs/tasks.md` (lista de testes e nota da T-50)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-50 escritas no RF-42 antes do código: exemplar escolhido no primeiro dia, mantendo a decisão da spec v3 e a coerência com a P2 e a P3; carta sem preço no último dia fora, com contagem na página; participações e contagem na moeda escolhida, com aviso para coleção sem preço em reais; filtro de preço mínimo no exemplar; raridade nula em categoria própria; total zero com aviso e tolerância na borda de 80%. Testes extras acrescentados à T-50.
## 2026-11-27 — Etapa: implementação da T-50 (P4: concentração do valor por raridade)

O pedido original da T-50 (prompt 1) e a aprovação do plano com as regras 1 a 7 (prompt 2) estão na entrada "quinto adendo de 2026-11-27 ao RF-42 (plano da T-50)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (81ee22f). Pode implementar a T-50 conforme o plano aprovado, com o exemplar do primeiro dia (sem o parâmetro dia em exemplares), as regras 1 a 6 do adendo de 2026-11-27 ao RF-42 e os testes listados na T-50. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os onze testes da lista da T-50 foram escritos primeiro, com uma gold sintética de três coleções (24325 com último dia 21/11, 24541 com 18/11 e 24269 com 15/11, sem preço em reais). O caso conferido à mão é a 24541: 50 + 25 = 75 (75%) < 80%, e com 15 chega a 90%, então são 3 cartas; a borda exata é a 24325: 40 + 40 = 80 de 100, 2 cartas.
- `concentracao_p4` entrou em `src/painel/consultas.py`, reaproveitando `colecoes_p3`, `exemplares` (sem o parâmetro `dia`) e `pares_acima_do_minimo` sem mudança.
- As tabelas da P4 usam as colunas "Coleção" e "Raridade"; nenhum teste existente quebrou ou mudou, e nenhuma correção foi necessária.
- Nenhum acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes do código da P4 (`.venv/bin/pytest tests/unidade/test_painel_p4.py -q`, linhas de erro agrupadas):
```text
     10 E       AttributeError: module 'painel.consultas' has no attribute 'concentracao_p4'
      1 E       ValueError: not enough values to unpack (expected 1, got 0)
      1 11 failed in 2.85s
```

Depois:
```text
tests/unidade/test_painel_p4.py: 11 passed in 3.75s
tests/unidade/test_painel_base.py, test_painel_p1.py, test_painel_p2.py e test_painel_p3.py: 36 passed in 9.97s
pytest -q: 608 passed in 91.66s (0:01:31)
```

### Arquivos gerados
- `tests/unidade/test_painel_p4.py`
- `src/painel/consultas.py` (`concentracao_p4`, `ColecaoP4`, `RaridadeP4` e `_cartas_ate_80`)
- `dashboard/app.py` (seção da P4)
- `specs/tasks.md` (T-50 concluída, nota e rastreabilidade do RF-42)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. P4 como consulta pura, com todas as coleções aprovadas lado a lado: no último dia de cada coleção, participação de cada raridade na soma de um exemplar por carta (escolhido no primeiro dia, sem Code Card) e número de cartas, da mais cara para a mais barata, até 80% do valor, com tolerância na borda. Cartas sem preço no último dia fora e contadas na página; raridade nula em categoria própria; aviso para coleção sem preço em reais ou com total zero. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-30 — Etapa: adendo de 2026-11-30 ao RF-43 (plano da T-51)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-51 de specs/tasks.md (P5: retorno contra volatilidade das cartas da turma, RF-43). Siga esta ordem:
1. mostre o plano: a consulta (pura, sobre DuckDB), quais cartas entram (cartas da turma acima de US$ 5 no primeiro dia de cada coleção), em que moeda e em que período o retorno e a volatilidade são calculados, como os retornos diários são obtidos (dias seguidos, lacunas), o mínimo de retornos para calcular a volatilidade, como ficam as datas anteriores a 17/11 das coleções que começaram antes (preço em reais nulo, risco da ADR 0001 confirmado na T-44), como imagem e link aparecem, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-51 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (gold sintética com pelo menos duas coleções, sem rede):
  só cartas acima de US$ 5 no primeiro dia de cada coleção, sem Code Card;
  retorno acumulado no período e volatilidade como desvio-padrão dos retornos diários, com um caso conferido à mão;
  carta com menos retornos que o mínimo fica fora, com contagem visível;
  lacuna não vira retorno inventado;
  gráfico de dispersão com uma cor por coleção, e imagem e link das cartas citadas;
  o filtro de preço mínimo em dólar aplicado conforme o RF-38.
Commit proposto: feat(T-51): pergunta 5 com retorno contra volatilidade [RF-38, RF-43]

[A] Ajustes
- Faça só a T-51; o painel da carteira é da T-52.
- Reaproveite as consultas, a leitura e o módulo gold_sintetica.py; nada de reimplementar.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-38 e o RF-43 e as decisões da spec v3 ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0001-gold-modelagem-estrela.md, docs/evidencias/T-44_primeira_gold.md, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-51 aprovado. Regra 1: siga a spec, não o meu pedido; o RF-38 tira o Code Card só da P1, da P3 e da P4, então na P5 o Code Card não é excluído (o filtro de US$ 5 cuida disso na prática); remova o "sem Code Card" do teste e do código. Regras 2 a 7 aprovadas como você propôs. Regra 8 aprovada como apresentação, sem spec. Antes do código, redija e grave o adendo de 2026-11-30 ao RF-43 em specs/spec.md com as regras 2 a 7, registre na nota da T-51 em specs/tasks.md os testes extras, acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-51 inteira, mas nesta etapa saiu só o plano. O plano trazia oito "Regras fora da spec". O prompt 2 aprovou o plano e as regras 2 a 7, aprovou a regra 8 só como apresentação e recusou a regra 1.
- **Erro do agente no plano:** a regra 1 propunha tirar o Code Card da P5, seguindo o exemplo do pedido. Mas o RF-38 tira o Code Card só da P1, da P3 e da P4. A P5 segue a spec: o Code Card não é excluído, e o limite de US$ 5 cuida disso na prática.
- **Plano aprovado:**
  - `retorno_volatilidade_p5(con, moeda, minimo_usd)` em `src/painel/consultas.py`, reaproveitando `colecoes_p3` e `pares_acima_do_minimo` sem mudança;
  - pares (group_id, product_id, acabamento) com tipo_produto "carta" e market_price_usd > 5 no primeiro dia da própria coleção, mais o filtro de preço mínimo do RF-38;
  - retornos diários só entre dias de calendário seguidos com preço nos dois dias; mínimo de 5 retornos (hipótese, validação pendente);
  - na página, seção da P5 depois da P4: gráfico de dispersão (volatilidade × retorno acumulado, uma cor por coleção) e tabela com imagem e link, sem as colunas "Carta", "Dia", "data" e "Participação", que os testes da P1 à P4 usam para achar as suas tabelas.
- **No RF-43 entraram:**
  - regra 2: moeda escolhida; em reais, as datas anteriores a 17/11 não geram retorno; os limites de preço sempre em dólar;
  - regra 3: retorno simples, e o acumulado do primeiro ao último dia com preço;
  - regra 4: desvio-padrão amostral, diário e sem anualizar;
  - regra 5: preço zero no dia anterior não gera retorno; zero no dia atual é −100%; zero no primeiro dia com preço deixa o par fora;
  - regra 6: contagem dos pares fora, por coleção;
  - regra 7: aviso para a coleção sem nenhuma carta.
  
  Entraram também o motivo (com a nota sobre o Code Card) e os testes na Verificação. O cabeçalho da spec cita o adendo.
- **Em `specs/tasks.md`:** a lista de testes da T-51 ganhou oito testes extras e uma nota, que registra também a ordem da tabela como apresentação (regra 8). A rastreabilidade do RF-43 será atualizada na conclusão da T-51, como nas tarefas anteriores.
- Nenhum código foi criado. A T-51 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (adendo de 2026-11-30 ao RF-43 e menção no cabeçalho)
- `specs/tasks.md` (lista de testes e nota da T-51)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-51 escritas no RF-43 antes do código: retornos e volatilidade na moeda da chave, sem retorno nos dias sem preço; retorno simples; desvio-padrão amostral diário; preço zero tratado como no RF-37; contagem visível das cartas com menos de 5 retornos e aviso por coleção sem nenhuma carta. Code Card mantido na P5, conforme o RF-38, corrigindo o pedido da aluna. Ordem da tabela decidida como apresentação.## 2026-11-30 — Etapa: implementação da T-51 (P5: retorno contra volatilidade)

O pedido original da T-51 (prompt 1) e a aprovação do plano com as regras 2 a 8 (prompt 2) estão na entrada "adendo de 2026-11-30 ao RF-43 (plano da T-51)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (d838195). Pode implementar a T-51 conforme o plano aprovado, com as regras 2 a 7 do adendo de 2026-11-30 ao RF-43, a ordem da tabela da regra 8 e o Code Card mantido na P5, conforme o RF-38. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os doze testes da lista da T-51 foram escritos primeiro, com uma gold sintética de duas coleções: a 24325 vai de 17/11 a 25/11, sem nenhuma linha em 20/11, e a 24269 vai de 12/11 a 19/11, com PTAX só a partir de 17/11.
- **Caso conferido à mão:** a carta 1001 tem os retornos 0,1; −0,1; 0,1; −0,1; 0; 0,1, e a passagem de 19/11 para 21/11 não vira retorno. O desvio-padrão amostral é √(0,29/30) ≈ 0,0983192.
- `retorno_volatilidade_p5` entrou em `src/painel/consultas.py`, reaproveitando `colecoes_p3` e `pares_acima_do_minimo` sem mudança. O Code Card fica na P5, conforme o RF-38.
- **Ajustes nos testes novos, não no código:**
  - a comparação com `approx` dentro de `not in` foi trocada por uma comparação explícita;
  - o caso do preço zero em reais ganhou 20/11, para ter 6 retornos e sair só pela regra do zero no primeiro dia com preço;
  - o gráfico é procurado pelo elemento `vega_lite_chart`, o nome nesta versão do Streamlit, e não `arrow_vega_lite_chart`.
- Nenhum teste existente quebrou ou mudou. Não houve acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes do código da P5 (`.venv/bin/pytest tests/unidade/test_painel_p5.py -q`, linhas de erro agrupadas):
```text
      2 E           AttributeError: module 'painel.consultas' has no attribute 'retorno_volatilidade_p5'
      8 E       AttributeError: module 'painel.consultas' has no attribute 'retorno_volatilidade_p5'
      2 E       ValueError: not enough values to unpack (expected 1, got 0)
      1 12 failed in 17.95s
```

Depois:
```text
tests/unidade/test_painel_p5.py: 12 passed in 4.67s
tests/unidade/test_painel_base.py, test_painel_p1.py a test_painel_p4.py: 47 passed in 11.69s
pytest -q: 620 passed in 99.77s (0:01:39)
```

### Arquivos gerados
- `tests/unidade/test_painel_p5.py`
- `src/painel/consultas.py` (`retorno_volatilidade_p5`, `LinhaP5`, `ColecaoP5`, `ResultadoP5` e `_retornos_diarios`)
- `dashboard/app.py` (seção da P5)
- `specs/tasks.md` (T-51 concluída, nota e rastreabilidade do RF-43)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. P5 como consulta pura, por par: cartas da turma acima de US$ 5 no primeiro dia de cada coleção, dentro do filtro de preço mínimo; retorno acumulado e volatilidade (desvio-padrão amostral dos retornos diários simples) na moeda da chave, sem retorno nos dias sem preço; mínimo de 5 retornos como hipótese, com a contagem das cartas fora e aviso por coleção. Dispersão com uma cor por coleção e tabela com imagem e link. Code Card mantido, conforme o RF-38. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-30 — Etapa: segundo adendo de 2026-11-30 ao RF-46 e ao RF-47 (plano da T-52)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-52 de specs/tasks.md (painel da carteira: séries, métricas e marca de preço carregado, RF-46 e RF-47). Siga esta ordem:
1. mostre o plano: como o painel lê o carteira.parquet publicado (só leitura, mesma leitura com cache da T-46), as funções puras de consulta, o gráfico do valor das cinco carteiras por dia, como a taxa de venda (0 e 15%) aparece, quais métricas são exibidas no último dia, como os dias com preço carregado são marcados no gráfico e na tabela, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec ou nas ADRs, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. acrescente a linha .vscode/ ao .gitignore;
6. marque a T-52 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (carteira sintética, sem rede):
  uma linha por carteira no gráfico do valor em reais, de d0 ao último dia;
  escolha entre com e sem taxa de venda (ADR 0004), deixando claro qual está sendo exibida;
  métricas do último dia por carteira: valor, retorno acumulado, excesso sobre o CDI, perda máxima e dias com preço carregado;
  os dias com preço carregado aparecem marcados (por exemplo, 20/11 na propria);
  uma nota explicando que as carteiras selado e cesta_raras ficaram em caixa pela regra das unidades inteiras (ADRs 0002 e 0003);
  o painel não chama put, delete nem copy no S3.
Commit proposto: feat(T-52): painel da carteira [RF-46, RF-47]

[A] Ajustes
- Faça só a T-52; o placar da turma é da T-53.
- Reaproveite a leitura e as consultas do painel e o contrato da carteira da T-43; nada de recalcular a carteira no dashboard.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-46, o RF-47 e as ADRs ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, docs/adr/0002 a 0005, docs/evidencias/T-44_primeira_gold.md, src/gold/contrato.py, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-52 aprovado, e as regras A a F como você propôs (na E, padrão 15%). Antes do código: edite specs/spec.md com o adendo de 2026-11-30 ao RF-46 e ao RF-47 (regras B a E: painel da carteira sempre em reais, sem a chave em dólar nem o filtro de preço mínimo, com legenda; marca do dia com preço carregado quando a contagem acumulada aumenta, por carteira e taxa; nota fixa sobre selado e cesta_raras com os números e a fonte das ADRs 0002 e 0003 e da evidência da T-44; seletor da taxa com 15% como padrão) e specs/tasks.md (regra A: src/painel/leitura.py na lista de arquivos da T-52). Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-52 inteira, mas nesta etapa saiu só o plano, com seis "Regras fora da spec" (A a F). O prompt 2 aprovou o plano e todas as regras, com 15% como padrão na regra E.
- **Achados da leitura que moldaram o plano:**
  - a gold não grava a composição das carteiras, e o painel só tem o `carteira.parquet` (RF-48);
  - test_leitura_da_gold_so_com_get (T-46) exige exatamente as seis leituras de `ler_gold`;
  - os testes da P1 à P5 substituem só `leitura.baixar_gold_publicada`, então uma segunda função de leitura sem substituto carregaria a configuração do ambiente nesses testes.
- **Plano aprovado:**
  - `ler_carteira` em `src/painel/leitura.py`, e `baixar_gold_publicada` devolvendo também `"carteira"`;
  - `serie_carteira(con, taxa_venda)` e `metricas_carteira(con, taxa_venda)` em `src/painel/consultas.py`, sem recalcular a carteira;
  - na página, seção das carteiras depois da P5: seletor da taxa, gráfico de linhas com os dias de preço carregado destacados, tabela diária, tabela de métricas do último dia e a nota fixa.
- O adendo se chama "segundo adendo de 2026-11-30", porque o RF-43 já recebeu um adendo nesta data.
- **No RF-46 entrou** a regra C: marca quando a contagem acumulada aumenta, inclusive em d0, por carteira e taxa_venda, no gráfico e na tabela, sem o produto.
- **No RF-47 entraram:**
  - a exibição das métricas como estão no Parquet;
  - a regra B: sempre em reais, sem a chave em dólar nem o filtro de preço mínimo, com legenda;
  - a regra E: seletor com 15% como padrão e a taxa visível;
  - a regra D: nota fixa com os números e a fonte das ADRs 0002 e 0003 e da evidência da T-44.
  
  Entraram também os motivos e os testes na Verificação. O cabeçalho da spec cita o adendo.
- **Em `specs/tasks.md`:**
  - a T-52 ganhou `src/painel/leitura.py` e `.gitignore` na lista de arquivos e quatro testes extras;
  - uma nota registra a regra A (leitura e falha) e outra registra a ordem das carteiras como apresentação (regra F);
  - a rastreabilidade do RF-46 e do RF-47 será atualizada na conclusão da T-52.
- Nenhum código foi criado. A T-52 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (segundo adendo de 2026-11-30 ao RF-46 e ao RF-47 e menção no cabeçalho)
- `specs/tasks.md` (lista de arquivos e de testes e notas da T-52)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-52 escritas no RF-46 e no RF-47 antes do código: painel da carteira sempre em reais, com legenda; marca do dia com preço carregado quando a contagem acumulada aumenta; nota fixa sobre selado e cesta_raras com os números e a fonte das ADRs; taxa de venda de 15% como padrão do seletor. Carteira lida junto com a gold, com a mesma regra de falha; leitura.py acrescentado à T-52.
## 2026-11-30 — Etapa: implementação da T-52 (painel da carteira)

O pedido original da T-52 (prompt 1) e a aprovação do plano com as regras A a F (prompt 2) estão na entrada "segundo adendo de 2026-11-30 ao RF-46 e ao RF-47 (plano da T-52)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (db4b1ff). Pode implementar a T-52 conforme o plano aprovado, com as regras B a E do adendo de 2026-11-30 ao RF-46 e ao RF-47, a leitura da carteira em leitura.py (regra A), a ordem das carteiras da regra F e a linha .vscode/ no .gitignore. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Prompt 4 (literal)

```text
Responda em português e mantenha em português todo o registro em docs/prompts.md e as notas em specs/tasks.md. Use a opção 1: gravar_gold em tests/unidade/gold_sintetica.py também grava um carteira.parquet vazio com o contrato da carteira, e test_leitura_da_gold_so_com_get em tests/unidade/test_painel_base.py passa a comparar só as seis tabelas da gold, sem mudar nenhuma outra asserção. Isso não conta como tentativa de correção, porque a causa foi a página passar a ler a carteira. Registre na nota da T-52 os dois arquivos de teste alterados e o motivo. Rode de novo os testes da T-52, os do painel (base e P1 a P5) e o pytest inteiro, mostre a saída real, marque a T-52 em specs/tasks.md e acrescente a entrada da implementação em docs/prompts.md. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os sete testes da lista da T-52 foram escritos primeiro, com um carteira.parquet sintético gravado com os tipos de `CONTRATO_CARTEIRA`: cinco carteiras, duas taxas e cinco dias (17/11 a 21/11).
  - Na "propria" a 0%, dias_preco_carregado é 0, 0, 0, 1, 1, com marca só em 20/11.
  - Na "propria" a 15%, é 1, 1, 1, 2, 2, com marca em d0 e em 20/11.
  - As métricas do último dia da "propria" a 15% são de propósito diferentes de qualquer conta, para provar que o painel mostra o Parquet sem recalcular.
- **Implementação:**
  - `ler_carteira` em `src/painel/leitura.py`, e `baixar_gold_publicada` devolvendo também `"carteira"` (regra A);
  - `serie_carteira` e `metricas_carteira` em `src/painel/consultas.py`, só leitura do carteira.parquet, com a ordem de `gold.carteira.CARTEIRAS` (regra F);
  - seção "Carteiras de R$ 1.000" em `dashboard/app.py`, depois da P5, com as regras B a E;
  - linha `.vscode/` no `.gitignore`.
- No AppTest, o gráfico é lido pelo elemento `vega_lite_chart`: o título vem da spec em JSON e os pontos marcados vêm dos dados em Arrow.
- **Testes existentes quebrados (prompt 3, "pare e me mostre"):** com a página lendo a carteira, 14 testes AppTest do painel (base e P1 a P5) falharam com `CatalogException: Table with name carteira does not exist!`, porque a gold sintética de `gravar_gold` só trazia as seis tabelas.
  - Antes de mudar qualquer arquivo, um plugin temporário do pytest, fora do repositório, acrescentou uma carteira vazia à saída de `gravar_gold`: 65 passaram e só test_leitura_da_gold_so_com_get falhou (`ValueError: tabela fora do contrato da gold: 'carteira'`).
  - O agente parou e mostrou três opções; a aluna escolheu a opção 1 (prompt 4).
- **Opção 1 aplicada:** `gravar_gold` em `tests/unidade/gold_sintetica.py` devolve também um carteira.parquet vazio com o contrato da carteira, e test_leitura_da_gold_so_com_get em `tests/unidade/test_painel_base.py` compara só as seis tabelas da gold, sem mudar nenhuma outra asserção. Os arquivos de teste da P1 à P5 não mudaram.
- Não houve acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes de qualquer mudança (`pytest -q`):
```text
620 passed in 95.25s (0:01:35)
```

Testes da T-52 antes do código (`pytest tests/unidade/test_painel_carteira.py -q`):
```text
FAILED tests/unidade/test_painel_carteira.py::test_leitura_da_carteira_so_com_get
FAILED tests/unidade/test_painel_carteira.py::test_marca_so_no_dia_em_que_a_contagem_aumenta
FAILED tests/unidade/test_painel_carteira.py::test_series_das_cinco_carteiras_com_e_sem_taxa
FAILED tests/unidade/test_painel_carteira.py::test_metricas_exibidas - Attrib...
FAILED tests/unidade/test_painel_carteira.py::test_dias_com_preco_carregado_marcados
FAILED tests/unidade/test_painel_carteira.py::test_escolha_da_taxa_visivel - ...
FAILED tests/unidade/test_painel_carteira.py::test_nota_selado_e_cesta_raras_em_caixa
7 failed in 3.31s
```

Suíte inteira com o código da T-52, antes da opção 1 (`pytest -q`):
```text
14 failed, 613 passed in 101.64s (0:01:41)
```

Depois da opção 1:
```text
tests/unidade/test_painel_carteira.py: 7 passed in 4.90s
tests/unidade/test_painel_base.py, test_painel_p1.py a test_painel_p5.py: 59 passed in 16.68s
pytest -q: 627 passed in 98.07s (0:01:38)
```

### Arquivos gerados
- `tests/unidade/test_painel_carteira.py`
- `src/painel/leitura.py` (`ler_carteira`; `baixar_gold_publicada` com `"carteira"`)
- `src/painel/consultas.py` (`serie_carteira`, `metricas_carteira`, `LinhaCarteira` e `MetricaCarteira`)
- `dashboard/app.py` (seção das carteiras, `ROTULO_TAXA` e `NOTA_CARTEIRAS`)
- `tests/unidade/gold_sintetica.py` (carteira.parquet vazio)
- `tests/unidade/test_painel_base.py` (test_leitura_da_gold_so_com_get só com as seis tabelas da gold)
- `.gitignore` (linha `.vscode/`)
- `specs/tasks.md` (T-52 concluída, notas e rastreabilidade do RF-46, do RF-47 e do RNF-06)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Painel da carteira lendo o carteira.parquet publicado na mesma leitura com cache da gold, só com get, sem recalcular a carteira: valor diário das cinco carteiras em reais, seletor da taxa de venda com 15% como padrão, métricas do último dia e marca dos dias com preço carregado (20/11 na propria com os dados reais); nota sobre selado e cesta_raras em caixa, com a fonte das ADRs. Construtor da gold sintética passou a incluir uma carteira vazia, e o teste de leitura da T-46 passou a conferir só as seis tabelas da gold, porque a página agora lê também a carteira; nenhuma asserção das perguntas mudou. .vscode/ acrescentado ao .gitignore. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-30 — Etapa: terceiro adendo de 2026-11-30 ao RF-49 (plano da T-53)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados Python que constrói dashboards testáveis, com a lógica separada da interface. Pratica desenvolvimento orientado a testes, executa uma única tarefa, prova com a saída real do terminal e para.

[R] Pedido
Implemente somente a tarefa T-53 de specs/tasks.md (placar da turma, RF-49). Responda em português e mantenha em português o registro em docs/prompts.md e as notas em specs/tasks.md. Siga esta ordem:
1. mostre o plano: como o placar lista e lê os carteira.parquet de todos os group_id em gold_turma/carteira/ (só leitura), como confere o contrato comum de cada arquivo (DESCRIBE com hive_partitioning desligado, como no RF-27), o que acontece com o arquivo de um colega fora do contrato ou ilegível, qual dia e qual taxa de venda o placar compara, o que é exibido e em que ordem, e o comando de verificação. Se o plano precisar de alguma regra que ainda não está escrita na spec, liste essas regras numa seção separada "Regras fora da spec" e espere minha decisão, sem implementá-las; espere minha confirmação;
2. escreva primeiro os testes da tarefa, rode e mostre que falham pelo motivo esperado;
3. implemente o mínimo para os testes passarem;
4. rode a verificação da tarefa e o pytest inteiro e mostre a saída real;
5. marque a T-53 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Casos que os testes precisam cobrir (carteiras sintéticas de três group_id, sem rede):
  o placar lê só gold_turma/carteira/*/carteira.parquet, só com list e get, sem put, delete nem copy;
  arquivo de colega com o contrato comum entra; arquivo fora do contrato ou ilegível fica fora, com aviso, sem derrubar a página;
  a carteira da 24325 aparece destacada;
  o placar compara as carteiras no mesmo dia e com a mesma taxa de venda, conforme o plano;
  colunas extras de outros alunos são aceitas, como no contrato.
Commit proposto: feat(T-53): placar da turma [RF-27, RF-49]

[A] Ajustes
- Faça só a T-53; a conferência visual com a gold real é da T-54.
- Reaproveite a leitura com conferência de contrato da T-29, a leitura e as consultas do painel; nada de reimplementar.
- Testes sem rede e sem o bucket real; se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele.
- Siga o RF-27, o RF-49 e o contrato comum da carteira ao pé da letra; regras novas só depois da minha decisão.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.
- Se a verificação falhar, tente corrigir no máximo duas vezes; depois disso, pare e explique.
- Não declare sucesso sem mostrar a saída do comando.

[T] Tipo de saída
Os arquivos da tarefa, a saída do pytest antes e depois e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md, specs/tasks.md, src/gold/leitura.py, src/gold/contrato.py, src/painel/ e dashboard/app.py antes de começar. Pare ao final da tarefa.
```

### Prompt 2 (literal)

```text
Plano da T-53 aprovado, e as regras G1 a G9 como você propôs. G7 é só apresentação, sem spec. Antes do código, escreva as regras G1 a G6 como adendo de 2026-11-30 ao RF-49 em specs/spec.md e aplique a G8 e a G9 em specs/tasks.md (conftest.py e os nove testes extras na lista da T-53, e o RF-27 nos requisitos dela). Acrescente esta mudança em docs/prompts.md, em português, e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O prompt 1 pedia a T-53 inteira, mas nesta etapa saiu só o plano, com nove "Regras fora da spec" (G1 a G9). O prompt 2 aprovou o plano e todas as regras; a G7 fica só como apresentação.
- **Achados da leitura que moldaram o plano:**
  - `gold.leitura.group_id_da_chave` só aceita chaves de silver/, então o padrão da chave da carteira é conferido no painel, com o mesmo critério de inteiro simples da T-29; `_listar` e `_group_id_diferente` são reaproveitadas sem mudar `src/gold/leitura.py`;
  - `comparar_esquema_gold("carteira", ...)` exige as nove colunas desta coleção; o contrato comum dos colegas é só o das seis colunas do RF-48;
  - o RF-28 já tira do placar a coleção fora da gold, então um arquivo de group_id ausente da dim_colecao fica fora, com aviso, sem regra nova;
  - os AppTests da T-46 à T-52 substituem só `leitura.baixar_gold_publicada`; uma função de leitura do placar sem substituto carregaria a configuração do ambiente nesses testes (regra G8).
- **Plano aprovado:**
  - `ler_carteiras_da_turma(s3, bucket)` e `baixar_placar_da_turma()` em `src/painel/leitura.py`, só com list e get, com cache próprio no dashboard;
  - `placar(arquivos, colecoes)` em `src/painel/consultas.py`, com DESCRIBE com hive_partitioning desligado, contrato comum de seis colunas, group_id do arquivo igual ao do caminho, último dia em comum e retorno_acumulado com taxa 0 e 0,15, sem recalcular;
  - seção "Placar da turma" depois das carteiras: legenda, avisos e tabela por coleção e carteira, com a 24325 destacada.
- O adendo se chama "terceiro adendo de 2026-11-30", porque o RF-43 e o RF-46/RF-47 já receberam adendos nesta data.
- **No RF-49 entraram:**
  - G1: chaves fora do padrão ignoradas, com aviso, sem tirar coleção;
  - o contrato comum de seis colunas, com extras aceitas e sem exigir as extras desta coleção (parte do plano, escrita junto com as regras);
  - G2: falha na listagem só na seção do placar, com o prefixo e a classe do erro; arquivo ilegível fora, com aviso;
  - G3: grão quebrado fora, com aviso;
  - G4: arquivo sem linhas fora do placar e do último dia em comum; sem dia em comum, aviso e nenhuma tabela;
  - G5: taxas 0 e 0,15 com tolerância de 1e-9, outras taxas fora, célula vazia com aviso;
  - G6: nomes das carteiras como gravados em cada arquivo, retorno sem recalcular.
  
  Entraram também o motivo e os testes na Verificação. O cabeçalho da spec cita o adendo.
- **Em `specs/tasks.md`:**
  - a T-53 ganhou o RF-27 nos requisitos (G9), `tests/unidade/conftest.py` na lista de arquivos (G8) e os nove testes extras;
  - três notas registram o reaproveitamento e a G9, a fixture da G8 e a apresentação da G7.
- Nenhum código foi criado. A T-53 (testes e código) continua pendente até o commit desta mudança.

### Arquivos gerados
- `specs/spec.md` (terceiro adendo de 2026-11-30 ao RF-49 e menção no cabeçalho)
- `specs/tasks.md` (requisitos, lista de arquivos e de testes e notas da T-53)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regras encontradas no plano da T-53 escritas no RF-49 antes do código: chaves fora do padrão ignoradas com aviso; falha na listagem afeta só a seção do placar, e arquivo ilegível fica fora com aviso; grão quebrado e arquivo sem linhas ficam fora; comparação no último dia em comum, com e sem taxa de venda, sem recalcular; nomes das carteiras como gravados por cada aluno. Ordem e destaque da 24325 decididos como apresentação. conftest.py, testes extras e RF-27 acrescentados à T-53.

## 2026-11-30 — Etapa: implementação da T-53 (placar da turma)

O pedido original da T-53 (prompt 1) e a aprovação do plano com as regras G1 a G9 (prompt 2) estão na entrada "terceiro adendo de 2026-11-30 ao RF-49 (plano da T-53)".

### Prompt 3 (literal)

```text
Spec e tasks commitados (42c359a). Pode implementar a T-53 conforme o plano aprovado, com as regras G1 a G6 do adendo de 2026-11-30 ao RF-49, a apresentação da G7 e o conftest.py da G8. Responda em português e mantenha o registro em português. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Ao final, mostre a saída do pytest antes e depois, com a última linha da suíte inteira, e um resumo de até cinco linhas com a mensagem de commit proposta. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os 13 testes da lista da T-53 foram escritos primeiro, com carteiras sintéticas de três group_id:
  - 24325 (BLK), de 17/11 a 21/11, com as três colunas extras desta coleção;
  - 24269 (DRI), de 17/11 a 20/11, com uma coluna extra própria;
  - 24380 (XYZ), com taxa_venda FLOAT, fora do contrato.
  
  O último dia em comum esperado é 20/11.
- O `tests/unidade/conftest.py` (G8) troca `leitura.baixar_placar_da_turma` por um placar vazio em todos os testes de unidade; a função original fica disponível pela fixture `baixar_placar_original`.
- **Implementação:**
  - `ler_carteiras_da_turma`, `group_id_da_chave_carteira`, `baixar_placar_da_turma` e `LeituraPlacar` em `src/painel/leitura.py`, reaproveitando `_listar`, `_INTEIRO_SIMPLES` e `_PREFIXO_GRUPO` de `gold.leitura` sem mudar esse arquivo;
  - `placar`, `LinhaPlacar`, `ResultadoPlacar` e `CONTRATO_COMUM_CARTEIRA` em `src/painel/consultas.py`, reaproveitando `silver.parquet.ler_esquema`, `gold.leitura._group_id_diferente` e `colecoes_p3`;
  - seção "Placar da turma" em `dashboard/app.py`, depois das carteiras, com cache próprio.
- **Ajustes durante a implementação:**
  - o caso do `get_object` que falha ficou dentro de test_arquivo_ilegivel_fica_fora_com_aviso, para manter os 13 testes da lista;
  - o aviso da chave fora do padrão passou a "Placar: chave fora do padrão ignorada: <chave>", porque o teste procura o trecho em minúsculas (ajuste no código, não no teste).
- Nenhum teste existente quebrou ou mudou. Não houve acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido.

### Saída dos testes
Antes de qualquer mudança (`pytest -q`):
```text
627 passed in 100.78s (0:01:40)
```

Testes da T-53 antes do código (`pytest tests/unidade/test_painel_placar.py -q`, linhas de erro agrupadas):
```text
      8 E       AttributeError: module 'painel.consultas' has no attribute 'placar'
      2 E       AttributeError: module 'painel.leitura' has no attribute 'ler_carteiras_da_turma'
      1 E           AttributeError: module 'painel.consultas' has no attribute 'placar'
      1 E       ValueError: not enough values to unpack (expected 1, got 0)
      1 E       AssertionError: assert ('gold_turma/carteira/' in '')
      1 13 failed in 4.05s
```

Depois:
```text
pytest tests/unidade/test_painel_placar.py -q: 13 passed in 5.33s
pytest -m "not integracao and not vcr" -q: 613 passed, 27 deselected in 81.74s (0:01:21)
tests/unidade/test_painel_base.py, test_painel_p1.py a test_painel_p5.py e test_painel_carteira.py: 66 passed in 21.90s
pytest -q: 640 passed in 104.98s (0:01:44)
```

### Arquivos gerados
- `tests/unidade/test_painel_placar.py`
- `tests/unidade/conftest.py` (placar vazio em todos os testes de unidade, regra G8)
- `src/painel/leitura.py` (`ler_carteiras_da_turma`, `group_id_da_chave_carteira`, `baixar_placar_da_turma` e `LeituraPlacar`)
- `src/painel/consultas.py` (`placar`, `LinhaPlacar`, `ResultadoPlacar` e `CONTRATO_COMUM_CARTEIRA`)
- `dashboard/app.py` (seção do placar da turma)
- `specs/tasks.md` (T-53 concluída, nota e rastreabilidade do RF-27, do RF-49 e do RNF-06)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Plano aprovado. Placar da turma lendo gold_turma/carteira/ de todos os group_id só com list e get, numa leitura separada da gold, com o contrato comum conferido por DESCRIBE com hive desligado e o group_id do arquivo contra o do caminho; arquivos fora do contrato, ilegíveis, com grão quebrado, sem linhas ou de coleção fora da gold ficam fora com aviso, sem derrubar a página. Comparação no último dia em comum, com e sem taxa de venda, sem recalcular, com a 24325 destacada. conftest.py protege os testes anteriores sem alterá-los. Testes falharam antes pelo motivo esperado e passaram depois.
## 2026-11-30 — Ajuste do AGENTS.md (idioma das respostas e dos registros)

### Prompt (literal)

```text
Acrescente ao AGENTS.md, na seção de regras gerais, a linha: "Responda sempre em português do Brasil, e escreva em português todo o registro em docs/prompts.md, as notas em specs/tasks.md e as evidências." Não altere mais nada no AGENTS.md. Registre esta mudança em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- O AGENTS.md não tinha uma seção "regras gerais". O agente perguntou onde colocar a linha, e a resposta foi criar a seção nova "## Regras gerais" logo após o título, antes de "## Escopo", contendo só essa linha.
- Nenhuma outra linha do AGENTS.md mudou. Não houve git add, git commit nem git push.

### Arquivos gerados
- `AGENTS.md` (seção nova "Regras gerais")
- `docs/prompts.md` (esta entrada)

### Decisão humana
Aprovado. AGENTS.md passa a exigir respostas e registros em português do Brasil, depois de o agente ter respondido em inglês numa etapa da T-52.

## 2026-11-30 — Etapa: quarto adendo de 2026-11-30 ao RF-49 (conferência visual da T-54)

### Prompt (literal)

```text
Na conferência visual da T-54, com os dados reais, o placar apareceu vazio: "Placar sem dia em comum entre BLK (24325), MEW (23237), DRI (24269), MEG (24380), ASC (24541), PBL (24688)", porque a carteira da DRI termina em 15/11 e a regra atual exige um dia presente em todas as carteiras. Antes do código, edite apenas specs/spec.md com o adendo de 2026-11-30 ao RF-49, substituindo a regra do dia comparado: o placar compara as carteiras no dia mais recente presente na carteira da 24325 e em pelo menos uma outra carteira aprovada; as carteiras sem linha nesse dia ficam fora do placar, com um aviso que informa o último dia de cada uma; se nenhuma outra carteira tiver dia em comum com a 24325, a seção mostra um aviso e nenhuma tabela. Registre o motivo (um colega com carteira desatualizada não pode apagar o placar inteiro). Acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente
- O adendo se chama "quarto adendo de 2026-11-30", porque o RF-43, o RF-46/RF-47 e o próprio RF-49 (plano da T-53) já receberam adendos nesta data.
- **No RF-49 entraram:**
  - o dia comparado: o dia mais recente presente na carteira da 24325 e em pelo menos uma outra carteira aprovada (arquivo de outra coleção que ficou no placar depois das conferências do terceiro adendo);
  - carteiras aprovadas sem linha no dia comparado ficam fora, com aviso que informa o último dia de cada uma;
  - sem nenhuma outra carteira com dia em comum com a 24325, aviso e nenhuma tabela;
  - o motivo, com o aviso observado na T-54 e a carteira da DRI terminando em 15/11;
  - dois testes de unidade na Verificação (carteira desatualizada fora, com aviso; nenhuma outra carteira com dia em comum).
- **Regra antiga marcada como substituída, sem apagar o texto:** o "último dia em comum entre as coleções" do texto original e a regra do terceiro adendo ("maior data presente em todos os arquivos"); a célula vazia do terceiro adendo passa a valer no dia comparado. O arquivo sem linhas continua fora com o aviso "sem linhas". O cabeçalho da spec cita o adendo.
- `specs/tasks.md` não foi alterado, como pedido; a lista de testes da tarefa que implementar o adendo fica para a etapa seguinte.
- Nenhum código foi criado. Não houve acesso ao bucket, o `.env` não foi lido e não houve git add, git commit nem git push.

### Arquivos gerados
- `specs/spec.md` (quarto adendo de 2026-11-30 ao RF-49 e menção no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regra do placar corrigida no RF-49 antes do código, a partir da conferência visual com os dados reais: o dia comparado passa a ser o mais recente que a 24325 tem em comum com pelo menos uma outra carteira, e as carteiras sem esse dia ficam fora com aviso, para que um colega desatualizado não apague o placar inteiro.

## 2026-11-30 — Etapa: correção da T-53 (dia comparado do placar, quarto adendo de 2026-11-30 ao RF-49)

### Prompt 1 (literal)

```text
Spec commitada (deb26f9). Sobre o caso da própria carteira da 24325 fora do placar: não precisa de mais spec, a regra já leva ao aviso sem tabela; cubra-o com um teste. Agora implemente a correção do placar conforme o quarto adendo de 2026-11-30 ao RF-49, como uma correção da T-53: escreva primeiro os testes (carteira desatualizada fora com o aviso do último dia; nenhuma outra carteira com dia em comum; carteira da 24325 fora), rode e mostre que falham pelo motivo esperado, ajuste o código, rode os testes do placar, os do painel e o pytest inteiro e mostre a saída real. Se um teste existente da T-53 precisar mudar por causa da regra substituída, mostre qual e por quê antes de mudar. Registre em specs/tasks.md uma nota na T-53 sobre a correção e acrescente a entrada em docs/prompts.md. Proponha a mensagem de commit e pare. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Prompt 2 (literal)

```text
Opção A aprovada: nos cinco testes de exclusão, acrescente a MEW (23237) válida de 17/11 a 20/11 e ajuste o esperado para {BLK, MEW} no dia 20/11; em test_ultimo_dia_em_comum, o caso "só a BLK" passa a esperar dia None, nenhuma linha e o aviso "sem dia em comum". A legenda muda para "Dia comparado", ajustando a linha correspondente de test_24325_destacada. Essas mudanças são consequência da regra substituída no quarto adendo ao RF-49; registre isso na nota da T-53. Rode os testes do placar, os do painel e o pytest inteiro, mostre a saída real, acrescente a entrada em docs/prompts.md e proponha a mensagem de commit. Não rode git add, git commit nem git push.
```

### Observação do agente
- Os três testes novos foram escritos primeiro em `tests/unidade/test_painel_placar.py`:
  - test_carteira_desatualizada_fica_fora_com_aviso_do_ultimo_dia: BLK de 10/11 a 21/11, MEW até 20/11 e DRI até 15/11 (dia 20/11, DRI fora com "último dia 15/11/2026"); com uma terceira coleção até 21/11, o dia passa a 21/11 e a MEW também sai, com aviso;
  - test_nenhuma_outra_carteira_com_dia_em_comum: DRI de 10/11 a 12/11 e o caso só com a BLK (aviso e nenhuma tabela);
  - test_carteira_da_24325_fora_do_placar: a 24325 ilegível, sem linhas, fora do contrato, fora da gold e sem arquivo (aviso e nenhuma tabela, mesmo com DRI e MEW em comum).
- **Código:** em `placar` (`src/painel/consultas.py`), o dia comparado é o maior dia da carteira da 24325 que aparece em pelo menos uma outra carteira aprovada. As aprovadas sem linha nesse dia saem com o aviso "<coleção> (último dia DD/MM/AAAA): sem linha em DD/MM/AAAA; fora do placar.". Sem outra carteira com dia em comum, o aviso de "sem dia em comum" informa o último dia de cada uma; sem a carteira da 24325, o aviso diz que ela está fora do placar. A legenda da página passou a "Dia comparado", e o texto de apoio da seção e as docstrings foram atualizados.
- Ao rodar o arquivo do placar depois do código, seis testes existentes da T-53 quebraram, porque usavam só a BLK e uma DRI excluída e esperavam o placar com a BLK sozinha em 21/11. Pela regra nova isso dá aviso e nenhuma tabela. O agente parou, mostrou os testes e as linhas, e a aluna aprovou a opção A (prompt 2):
  - MEW (23237) válida de 17/11 a 20/11 nos cinco testes de exclusão, com o esperado {BLK, MEW} no dia 20/11;
  - em test_ultimo_dia_em_comum, o caso "só a BLK" com dia nulo, nenhuma linha e o aviso "sem dia em comum";
  - em test_24325_destacada, a legenda "Dia comparado: 20/11/2026".
- `specs/tasks.md`: nota de correção na T-53 e os três testes novos na lista da tarefa e na rastreabilidade do RF-49.
- Não houve acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido. Não houve git add, git commit nem git push.

### Saída dos testes
Testes novos antes do código (`pytest tests/unidade/test_painel_placar.py -q -k "desatualizada or nenhuma_outra or 24325_fora"`, linhas de erro):
```text
E       AssertionError: assert datetime.date(2026, 11, 15) == datetime.date(2026, 11, 20)
E           AssertionError: {24325}
E           assert (datetime.date(2026, 11, 21) is None)
E           AssertionError: ilegível
E           assert (datetime.date(2026, 11, 20) is None)
3 failed, 13 deselected in 2.20s
```

Depois do código, antes de ajustar os testes existentes (`pytest tests/unidade/test_painel_placar.py -q`):
```text
FAILED tests/unidade/test_painel_placar.py::test_ultimo_dia_em_comum - Assert...
FAILED tests/unidade/test_painel_placar.py::test_group_id_do_arquivo_com_hive_desligado
FAILED tests/unidade/test_painel_placar.py::test_arquivo_ilegivel_fica_fora_com_aviso
FAILED tests/unidade/test_painel_placar.py::test_colecao_fora_da_gold_fica_fora
FAILED tests/unidade/test_painel_placar.py::test_grao_quebrado_fica_fora - As...
FAILED tests/unidade/test_painel_placar.py::test_arquivo_sem_linhas_fica_fora
6 failed, 10 passed in 6.07s
```

Depois da opção A:
```text
pytest tests/unidade/test_painel_placar.py -q: 16 passed in 6.83s
pytest tests/unidade/test_painel_*.py -q: 82 passed in 25.08s
pytest -q: 643 passed in 109.66s (0:01:49)
```

### Arquivos gerados
- `tests/unidade/test_painel_placar.py` (três testes novos, a MEW nos cinco testes de exclusão, o caso "só a BLK" e a legenda)
- `src/painel/consultas.py` (`placar` com o dia comparado)
- `dashboard/app.py` (legenda "Dia comparado" e texto de apoio do placar)
- `specs/tasks.md` (nota de correção, lista de testes da T-53 e rastreabilidade do RF-49)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Correção do placar aprovada, com a regra do quarto adendo ao RF-49 já commitada antes: dia comparado como o mais recente que a 24325 tem em comum com pelo menos uma outra carteira; carteiras sem esse dia fora com aviso do último dia; aviso sem tabela quando não há outra carteira com dia em comum ou quando a carteira da 24325 está fora. Testes novos falharam antes pelo motivo esperado e passaram depois.

## 2026-11-30 — Etapa: correção de apresentação da T-54 (datas, moedas e cores do dashboard)

### Prompt 1 (literal)

```text
Na conferência visual da T-54, com os dados reais, encontrei três problemas só de apresentação, sem mudança de regra: 1) as datas das tabelas aparecem como "2026-11-17 00:00:00" e o eixo do gráfico da P3 mostra horas ("03 AM", "06 AM"); as datas devem aparecer só como dia, no formato DD/MM/AAAA nas tabelas, e os eixos não devem mostrar horas; 2) os valores em reais aparecem com ponto decimal ("R$ 17.24") enquanto os percentuais usam vírgula ("10,93%"); padronize os valores em reais e em dólar com vírgula decimal e ponto de milhar (por exemplo "R$ 1.234,56" e "US$ 17,24"); 3) na P4, "Black White Rare" e "Uncommon" estão com a mesma cor; use uma escala de cores sem cores repetidas para as raridades. Faça a correção como fix da T-54, sem mudar nenhuma consulta nem regra. Escreva ou ajuste os testes que conferem esses formatos (por exemplo, a data sem horário e a vírgula decimal) e, se um teste existente quebrar só por causa do formato, mostre qual e por quê antes de mudar. Rode os testes do painel e o pytest inteiro, mostre a saída real, registre uma nota na T-54 em specs/tasks.md, acrescente a entrada em docs/prompts.md e proponha a mensagem de commit. Não acesse o bucket real e não abra o dashboard. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Testes escritos primeiro**, em `tests/unidade/test_painel_formato.py`:
  - unidade: `formatar_moeda` ("R$ 1.234,56", "US$ 17,24", milhões, negativo, arredondamento para zero sem sinal e nulo vazio), cores das raridades sem repetição (inclusive com 35 raridades) e eixo de datas com rótulo %d/%m/%Y e marcas por dia inteiro;
  - página (AppTest), com uma gold sintética de dez raridades (inclusive "Black White Rare" e "Uncommon") e um carteira.parquet com valores acima de R$ 1.000: colunas de data com `DateColumn` em DD/MM/YYYY nas seis tabelas com data; valores em moeda exibidos com vírgula decimal e ponto de milhar nas 12 colunas de moeda, em reais e em dólar (as carteiras sempre em reais); eixos de data com formato e marcas por dia e locale pt-BR nos gráficos; escala de cores da P4 com uma cor por raridade.
- **Código:**
  - módulo novo `src/painel/formato.py` com as funções de apresentação;
  - em `dashboard/app.py`: `DateColumn` nas datas, o pandas Styler nos valores em moeda (no lugar de "R$ %.2f" e "dollar" do `NumberColumn`), `eixo_datas` e locale pt-BR em todos os gráficos e a escala de cores na P4.
  - Nenhuma consulta de `src/painel/consultas.py` nem regra mudou.
- **Ajustes durante a implementação:**
  - o auxiliar do teste lia `proto.styler`, mas os valores exibidos pelo Styler ficam em `proto.arrow_data.styler`;
  - a gold sintética traz o carteira.parquet vazio, então o teste ganhou uma carteira com linhas;
  - o teste da moeda contava as colunas em reais duas vezes e conferia as carteiras com o padrão de US$.
  - Os três ajustes foram nos testes novos, não no código.
- Nenhum teste existente quebrou nem mudou.
- **Fora da primeira rodada:** os índices base 100, a PTAX de venda da P3 e os percentuais ficaram como estavam; os índices e a PTAX entraram na segunda rodada (prompt 2, abaixo). A legenda do eixo e o locale dos gráficos não foram conferidos na tela, porque o dashboard não foi aberto; a conferência visual é da T-54.
- Não houve acesso ao bucket, o dashboard não foi aberto e o `.env` não foi lido. Não houve git add, git commit nem git push.

### Saída dos testes
Antes do código (`pytest tests/unidade/test_painel_formato.py -q`):
```text
E   ImportError: cannot import name 'formato' from 'painel' (/workspaces/projeto-tcg-blk/src/painel/__init__.py)
1 error in 1.02s
```

Com `src/painel/formato.py` e a página ainda sem mudança (falhas da página, motivo de cada uma):
```text
E                   AssertionError: ('data', None)
E                   assert {} == {'type': 'dat... 'DD/MM/YYYY'}
E               AssertionError: Preço médio (R$)
E               assert None is not None
E                   KeyError: 'axis'
E       KeyError: 'scale'
6 failed, 11 passed in 4.73s
```

Depois:
```text
pytest tests/unidade/test_painel_formato.py -q: 17 passed in 6.73s
pytest tests/unidade/test_painel_*.py -q: 99 passed in 32.66s
pytest -q: 660 passed in 106.69s (0:01:46)
```

Conferência dos testes novos contra a página antiga (`git stash` só de `dashboard/app.py`; os arquivos novos continuam presentes):
```text
6 failed, 11 passed in 5.17s
```

### Arquivos gerados
- `src/painel/formato.py` (novo: moeda, datas, eixos, cores e locale)
- `dashboard/app.py` (uso do `painel.formato` nas tabelas e nos gráficos)
- `tests/unidade/test_painel_formato.py` (novo: 17 casos)
- `specs/tasks.md` (nota de correção na T-54)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Correção de apresentação aprovada, a partir da conferência visual com os dados reais: datas só com o dia, sem horário, nas tabelas e nos eixos; valores em reais e em dólar com vírgula decimal; escala de cores da P4 sem cores repetidas. Nenhuma consulta nem regra mudou.

### Prompt 2 (literal)

```text
Decisões: 1) acrescente src/painel/formato.py e tests/unidade/test_painel_formato.py à lista de arquivos da T-54 em specs/tasks.md; 2) padronize também com vírgula decimal os índices base 100 e a PTAX de venda (P2, P3 e onde mais aparecerem), com teste; 3) a mensagem de commit proposta está aprovada. Rode os testes do painel e o pytest inteiro, mostre a saída real e atualize a entrada em docs/prompts.md. Não rode git add, git commit nem git push.
```

### Observação do agente (prompt 2)
- **Lista de arquivos da T-54:** entraram `src/painel/formato.py`, `tests/unidade/test_painel_formato.py` e `dashboard/app.py`. O `dashboard/app.py` também foi alterado nesta correção.
- **Índices e PTAX:** `formatar_numero(valor, casas)` em `src/painel/formato.py`, e `estilo_moeda` ganhou o parâmetro `numeros` (coluna → casas decimais). Ficou assim:
  - os índices base 100 da P2 ("Selados (índice)", "Raras (índice)") e da P3 ("<sigla> (índice)", "PTAX (índice)") com duas casas (hipótese, validação pendente);
  - a "PTAX de venda" da P3 com quatro casas, como publicada pelo Banco Central;
  - vírgula decimal e ponto de milhar nos dois casos.
  
  Os índices e a PTAX só aparecem nessas duas tabelas. Os eixos dos gráficos já usavam o locale pt-BR desde a primeira rodada.
- **Testes novos:** test_numero_com_virgula_decimal (8 casos) e test_indices_e_ptax_com_virgula_decimal (reais e dólar). Contra a página sem a mudança (`git stash` só de `dashboard/app.py`), o teste da página falhou:
  ```text
  E               AssertionError: Selados (índice)
  E               assert None is not None
  2 failed, 25 deselected in 2.95s
  ```
- O filtro "Preço mínimo em US$ no primeiro dia", na barra lateral, continua com ponto ("0.00"): o `st.number_input` só aceita formato printf, sem vírgula decimal.
- A "Decisão humana" acima, já preenchida pela aluna, não foi alterada.
- A mensagem de commit foi aprovada no prompt 2. Não houve git add, git commit nem git push.

### Saída dos testes (prompt 2)
```text
pytest tests/unidade/test_painel_formato.py -q: 27 passed in 9.14s
pytest tests/unidade/test_painel_*.py -q: 109 passed in 37.09s
pytest -q: 670 passed in 128.16s (0:02:08)
```

### Arquivos gerados (prompt 2)
- `src/painel/formato.py` (`formatar_numero`, `CASAS_INDICE`, `CASAS_PTAX` e o parâmetro `numeros` de `estilo_moeda`)
- `dashboard/app.py` (índices e PTAX formatados na P2 e na P3)
- `tests/unidade/test_painel_formato.py` (dois testes novos, 27 casos no total)
- `specs/tasks.md` (lista de arquivos e nota da T-54)
- `docs/prompts.md` (esta entrada)

### Decisão humana (prompt 2)
Aprovado. Índices base 100 da P2 e da P3 com duas casas e PTAX de venda com quatro casas, como o Banco Central publica, todos com vírgula decimal; módulo de formato e seus testes na lista da T-54. O filtro de preço mínimo da barra lateral continua com ponto, por limitação do campo do Streamlit.

## 2026-12-01 — Etapa: conferência final da T-54 (evidência do dashboard)

### Prompt 1 (literal)

```text
Primeiro, mova as duas subpastas de docs/evidencias/T-54_dashboard/T-54/ para docs/evidencias/T-54_dashboard/ e apague a pasta T-54 que ficar vazia (são arquivos novos, ainda sem commit). Depois, execute a conferência final da T-54 de specs/tasks.md e registre a evidência. A conferência visual foi feita pela aluna, com o dashboard aberto sobre a gold real, e os prints estão em docs/evidencias/T-54_dashboard/, em duas subpastas: a primeira conferência (30/11) e a conferência final (01/12). Escreva docs/evidencias/T-54_conferencia_dashboard.md com:
1. a data, o comando usado para abrir o dashboard e a lista dos prints de cada subpasta, cada um com uma linha dizendo o que mostra;
2. a lista do que a aluna conferiu, com o resultado: aviso dos limites do dado; série com a lacuna de 20/11; P1 com imagem, link e decomposição (conferida à mão na primeira linha: Zekrom ex com +15,77% em dólar, câmbio −4,18% e +10,93% em reais); P2 com "0 cartas fora"; P3 com a DRI fora do padrão e o dia base; P4 com as cores distintas; P5 trocando para dólar com a chave e a DRI entrando em dólar; carteiras com o losango em 20/11 na propria e a nota sobre selado e cesta_raras; placar com tabela, a DRI e a MEG fora com o aviso do último dia;
3. os problemas encontrados na primeira conferência e os commits que os corrigiram (placar sem dia em comum: deb26f9 e 77c5269; datas, moedas e cores: 2f90b0d e 98dfb9a);
4. as limitações conhecidas: o campo do filtro de preço mínimo usa ponto decimal por limitação do Streamlit; carteiras e placar ficam sempre em reais, por decisão da spec; imagens ausentes em algumas cartas na fonte.
Antes de salvar, abra cada imagem de docs/evidencias/T-54_dashboard/ e confirme que nenhuma mostra credencial, endpoint ou nome de bucket, e rode pytest tests/unidade/test_evidencias.py -q. Marque a T-54 como concluída em specs/tasks.md, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit. Não acesse o bucket, não leia o .env e não rode git add, git commit nem git push.
```

### Observação do agente
- **Pastas:** `1_primeira_conferencia_2026-11-30/` (14 prints) e `2_conferencia_final_2026-12-01/` (6 prints) foram movidas para `docs/evidencias/T-54_dashboard/`, e a pasta `T-54/`, vazia, foi removida com `rmdir`.
- **Imagens:** as 20 imagens foram abertas uma a uma. Nenhuma mostra credencial, endpoint ou nome de bucket. O único caminho que aparece é o padrão `gold_turma/carteira/group_id=<id>/carteira.parquet`, na legenda do placar.
- **Zekrom ex:** a conta da primeira linha da P1 confere: (1 + 0,1577) × (1 − 0,0418) − 1 = 0,1093, com efeito cruzado de −0,66%, como na tela.
- **Nome da evidência:** a lista de arquivos da T-54 previa `docs/evidencias/T-54_dashboard.md`. Usei `docs/evidencias/T-54_conferencia_dashboard.md`, o nome pedido no prompt, e atualizei a lista em `specs/tasks.md`.
- **Sem acesso:** o bucket não foi acessado, o `.env` não foi lido, nenhum código mudou e não houve git add, git commit nem git push.

### Saída dos testes
```text
pytest tests/unidade/test_evidencias.py -q
...............                                                          [100%]
15 passed in 0.64s
```

### Arquivos gerados
- `docs/evidencias/T-54_conferencia_dashboard.md` (novo)
- `docs/evidencias/T-54_dashboard/1_primeira_conferencia_2026-11-30/` (14 prints, movidos)
- `docs/evidencias/T-54_dashboard/2_conferencia_final_2026-12-01/` (6 prints, movidos)
- `specs/tasks.md` (T-54 concluída, lista de arquivos e nota)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Conferência visual do dashboard aprovada sobre a gold real: aviso, lacuna de 20/11, as cinco perguntas, a troca para dólar, o painel da carteira com o preço carregado em 20/11 e o placar da turma. Os problemas da primeira conferência (placar vazio, formato de datas e moedas e cores repetidas na P4) foram corrigidos em commits próprios antes desta evidência. Prints das duas rodadas salvos em docs/evidencias/T-54_dashboard/, sem credenciais.

## 2026-12-01 — Etapa: validação ATAM (docs/02_atam.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um arquiteto de software de dados que conduz uma avaliação ATAM honesta, ligando cada cenário a decisões, evidências e requisitos reais do projeto. Nesta tarefa você só escreve documentação; não altera código.

[R] Pedido
Escreva docs/02_atam.md, seguindo o método das aulas (Aula 01 e Aula 08). Siga esta ordem:
1. mostre o rascunho completo e espere minha confirmação;
2. grave o arquivo, acrescente este prompt em docs/prompts.md e proponha a mensagem de commit.
Antes, corrija em docs/evidencias/T-54_conferencia_dashboard.md a explicação da DRI: ela não tem preço em reais porque todas as suas datas (03 a 15/11) são anteriores à primeira PTAX da coleção, em 17/11 (risco da ADR 0001, confirmado na T-44).

[E] Exemplos
Seções esperadas:
- drivers de negócio (personas e objetivos de docs/00_persona.md e docs/01_objetivos_negocio.md);
- árvore de utilidade com os atributos de qualidade (continuidade da série, correção do dado, idempotência, isolamento da coleção no lake compartilhado, compatibilidade com a turma, segurança de segredos, rastreabilidade, testabilidade), cada folha com prioridade (importância e dificuldade);
- cenários de qualidade no formato estímulo, fonte, ambiente, artefato, resposta e medida, usando os casos reais do projeto, cada um com a evidência e o commit:
  atraso de 5 a 8 h do agendador do GitHub Actions em 17 e 18/11 (resposta: nova definição de D na T-28);
  lake da turma fora do ar em 20 e 21/11 (lacuna de 20/11 declarada no README, sem dado inventado);
  Set-Cookie do BCB nos cassetes, barrado pelo teste de segredos na T-12;
  silver de colega fora do contrato ou desatualizada (exclusão com aviso, T-29, T-53 e correção do placar);
  group_id lido como BIGINT por causa do particionamento hive (achado da T-22, tratado na T-29);
  datas de colegas anteriores à primeira PTAX (risco da ADR 0001, confirmado na T-44);
  reexecução de qualquer etapa (idempotência e recusa de sobrescrita no raw);
  carteiras selado e cesta_raras em caixa pela regra das unidades inteiras (ADRs 0002 e 0003);
- abordagens arquiteturais e decisões ligadas a cada cenário (ADRs 0001 a 0005 e escolhas do specs/plan.md);
- pontos de sensibilidade, pontos de troca (trade-offs), riscos e não-riscos, separados;
- temas de risco e o que fica como limitação conhecida para a entrega (por exemplo: atualização do TCGCSV às 20h UTC como hipótese; taxa de venda de 15% como hipótese; mínimo de 5 retornos na P5; dashboard só local).

[A] Ajustes
- Use só fatos do repositório: spec, plano, tarefas, ADRs, evidências e o registro de prompts; números sem fonte marcados como "hipótese, validação pendente".
- Cite os requisitos (RF e RNF) e os arquivos de evidência em cada cenário.
- Não invente datas, commits nem medidas; se não encontrar a evidência de algo, diga que não encontrou.
- Não altere código nem testes.
- Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O rascunho do docs/02_atam.md e, depois da minha confirmação, o arquivo gravado e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, docs/00_persona.md, docs/01_objetivos_negocio.md, specs/spec.md, specs/plan.md, specs/tasks.md, docs/adr/, docs/evidencias/, README.md e docs/prompts.md antes de começar. Pare ao final.
```

### Prompt 2 (literal)

```text
Rascunho aprovado, com estas mudanças:
1. A mentoria de 05/12/2026 foi cancelada para a aluna. Decisão da aluna: a regra literal das carteiras selado e cesta_raras fica mantida para a entrega, como limitação conhecida e justificada (é a regra do enunciado, e o resultado em caixa é consequência dos preços reais de 17/11). Atualize as ADRs 0002 e 0003: troque as menções à mentoria por essa decisão de 2026-12-01; na Condição de revisão, deixe "se o professor definir outra regra antes da entrega, a spec ganha um adendo e esta ADR é revista". No ATAM, ajuste C8, R6, as limitações e a seção 11 da mesma forma, sem citar mentoria.
2. No cabeçalho e na seção 11, troque a frase sobre o material das aulas por: "A estrutura segue o método ATAM da disciplina, com as seções definidas pela aluna nesta etapa."
3. Prioridades da árvore de utilidade aprovadas como estão.
Grave docs/02_atam.md e as ADRs, rode pytest tests/unidade/test_adr.py -q e tests/unidade/test_evidencias.py -q, mostre a saída, acrescente esta etapa em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente
- **DRI na evidência da T-54:** a explicação da P5 em dólar foi corrigida em `docs/evidencias/T-54_conferencia_dashboard.md`. Todas as datas da DRI (03/11 a 15/11/2026) são anteriores à primeira PTAX da coleção, em 17/11/2026, então o preço em reais fica nulo (risco da ADR 0001, confirmado na T-44: 5.785 linhas da 24269). Como a T-54 já tinha commit (`30c34b0`), a correção fica fora do commit dela.
- **Fontes do ATAM:** os oito cenários citam requisitos, arquivos de evidência e commits tirados do `git log`. O que não foi encontrado no repositório está na seção 11.
- **C3:** quem barrou o Set-Cookie na T-12 foi o `test_cassetes_sem_authorization`, da suíte de contrato, e não o `test_evidencias.py`.
- **C4:** nenhuma silver de colega ficou fora do contrato no bucket real (T-44). A regra só foi exercitada com dados sintéticos; o caso real é o de carteiras desatualizadas (DRI e MEG no placar).
- **ADRs 0002 e 0003:** as menções à mentoria em Riscos e em Evidência necessária foram trocadas pela decisão de 2026-12-01, e a Condição de revisão ficou com o texto pedido. As notas antigas da T-39 em `specs/tasks.md` e as entradas anteriores deste registro, que citam a mentoria, não foram alteradas.
- **Seção 11 do ATAM:** a linha sobre a posição do professor saiu, porque passou a ser decisão da aluna (C8, R6 e limitações).
- **Sem acesso:** nenhum código nem teste mudou, o bucket não foi acessado, o `.env` não foi lido e não houve git add, git commit nem git push.

### Saída dos testes
```text
pytest tests/unidade/test_adr.py -q
.......                                                                  [100%]
7 passed in 0.03s

pytest tests/unidade/test_evidencias.py -q
...............                                                          [100%]
15 passed in 0.52s
```

### Arquivos gerados
- `docs/02_atam.md` (novo)
- `docs/adr/0002-carteira-selado-sem-case-display.md` (decisão de 2026-12-01 e Condição de revisão)
- `docs/adr/0003-cesta-raras-unidades-inteiras-sem-code-cards.md` (decisão de 2026-12-01 e Condição de revisão)
- `docs/evidencias/T-54_conferencia_dashboard.md` (explicação da DRI na P5)
- `docs/prompts.md` (esta entrada)

### Decisão humana
ATAM aprovado com oito cenários reais do projeto, cada um ligado a requisitos, evidências e commits: atraso do agendador, lake fora do ar, Set-Cookie nos cassetes, colegas fora do contrato ou desatualizados, group_id como BIGINT, datas anteriores à primeira PTAX, reexecução e carteiras em caixa. Prioridades da árvore de utilidade aprovadas. Com a mentoria cancelada, decisão da aluna em 01/12: manter a regra literal das carteiras selado e cesta_raras como limitação conhecida; ADRs 0002 e 0003 atualizadas.

## 2026-12-01 — Etapa: rastreabilidade (docs/03_rastreabilidade.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de qualidade que monta a rastreabilidade de um projeto a partir dos artefatos reais, sem inventar ligações. Nesta etapa você só escreve documentação; não altera código nem testes.

[R] Pedido
1. Corrija a nota de 2026-11-25 da T-39 em specs/tasks.md: troque "a questão será levada ao professor na mentoria de 05/12/2026" pela decisão de 2026-12-01 (regra literal mantida para a entrega, como limitação conhecida, conforme as ADRs 0002 e 0003).
2. Escreva docs/03_rastreabilidade.md com:
   - uma tabela objetivo → requisitos (OBJ-01 a OBJ-09, de docs/01_objetivos_negocio.md);
   - a matriz principal, uma linha por requisito (RF-01 a RF-50 e RNF-01 a RNF-07): título curto, objetivo de origem, tarefas, testes que o provam (nome do teste e arquivo), evidência real (arquivo em docs/evidencias/, quando houver), ADR (quando houver) e situação (ativo, substituído, como o RF-25);
   - uma tabela das perguntas do dashboard e do desafio (P1 a P5, carteira e placar) → requisitos → seção do dashboard → print da T-54;
   - uma seção "Lacunas da rastreabilidade" listando qualquer requisito sem teste, sem tarefa ou sem evidência, sem esconder nada;
3. Para conferir, liste os testes reais com pytest --collect-only -q e confirme que cada teste citado na matriz existe; mostre quantos testes a suíte tem e rode pytest -q, mostrando a última linha;
4. Mostre a seção "Lacunas da rastreabilidade" antes de gravar e espere minha confirmação; depois grave, acrescente esta etapa em docs/prompts.md e proponha a mensagem de commit.

[A] Ajustes
- Use só o que está em specs/spec.md, specs/tasks.md, docs/adr/, docs/evidencias/, docs/prompts.md, os testes e o git log.
- Não invente teste, evidência nem commit; o que não encontrar vai para as lacunas.
- Não altere código nem testes. Não acesse o bucket. Não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
A seção de lacunas para a minha revisão; depois, o arquivo gravado, a saída do pytest e a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, docs/01_objetivos_negocio.md, specs/spec.md, specs/tasks.md, docs/adr/, docs/evidencias/, docs/02_atam.md e a pasta tests/ antes de começar. Pare ao final.
```

### Prompt 2 (literal)

```text
Lacunas aprovadas como estão. Grave docs/03_rastreabilidade.md, acrescente esta etapa em docs/prompts.md e pare. Nas próximas etapas vamos fechar três lacunas (evidência do job gold no Actions, consulta de zeros na silver real do RF-19 e exibição dos dias desde o lançamento do RF-36), e cada uma vai atualizar esta seção. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Nota da T-39:** a nota de 2026-11-25 em `specs/tasks.md` passou a citar a decisão da aluna de 2026-12-01 (regra literal mantida para a entrega, como limitação conhecida), no lugar da mentoria.
- **Como a matriz foi montada:**
  - a matriz sai das três tabelas de rastreabilidade de `specs/tasks.md`, e a tabela objetivo → requisitos sai da linha "Origem:" de cada requisito da spec;
  - a evidência de cada requisito vem do cabeçalho de cada arquivo de `docs/evidencias/` e das notas das tarefas;
  - as ADRs vêm da seção "Requisitos e cenários relacionados" de cada ADR.
- **Conferência dos testes:** os 56 testes citados na matriz existem no `pytest --collect-only`. O único nome das tabelas que não existe, `test_workflow_tem_cron_17_21_e_dispatch`, já está marcado como substituído (lacuna 4.3).
- **Nomes repetidos:** quando o mesmo nome de teste existe em mais de um arquivo, o arquivo foi escolhido pela tarefa do requisito; quando todos provam o requisito, todos foram listados.
- **Títulos das seções:** os títulos da tabela da seção 3 foram conferidos em `dashboard/app.py`.
- **Lacunas a fechar nas próximas etapas:** evidência do job gold no Actions (RF-50, T-45), consulta de zeros na silver real (RF-19) e exibição dos dias desde o lançamento (RF-36). Cada uma vai atualizar a seção 4.
- **Sem acesso:** nenhum código nem teste mudou, o bucket não foi acessado, o `.env` não foi lido e não houve git add, git commit nem git push.

### Saída dos testes
```text
pytest --collect-only -q
670 tests collected in 6.21s

pytest -q
670 passed in 129.87s (0:02:09)
```

### Arquivos gerados
- `docs/03_rastreabilidade.md` (novo)
- `specs/tasks.md` (nota de 2026-11-25 da T-39)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Matriz de rastreabilidade aprovada: objetivos, os 57 requisitos com tarefas, testes conferidos contra a suíte (670 testes), evidências e ADRs, e as perguntas do dashboard ligadas aos prints da T-54. Lacunas registradas sem esconder nada; três serão fechadas nas próximas etapas (job gold no Actions, zeros na silver real do RF-19 e dias desde o lançamento no dashboard). Nota da T-39 corrigida para a decisão de 01/12.

## 2026-12-01 — Etapa: evidências do job gold no Actions (RF-50, T-45) e do preço nulo na silver real (RF-19)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que registra evidências de execuções reais com precisão. Nesta etapa você só lê (logs do GitHub Actions e o bucket) e escreve documentação; não altera código.

[R] Pedido
Feche duas lacunas da docs/03_rastreabilidade.md:
1. Job gold no Actions (RF-50, T-45): com o gh CLI, só leitura (gh run list --workflow coleta.yml e gh run view <id> --log), encontre a primeira execução com os três jobs (coleta, silver e gold) e a execução agendada mais recente que gravou um dia novo. Registre em docs/evidencias/T-45_gold_workflow.md: a lista das execuções com o job gold (número, evento, data e hora, resultado de cada job), o log do passo "Gerar a gold e a carteira" das duas execuções escolhidas (coleções aprovadas, linhas por tabela, verificação, objetos publicados e código de saída) e o tempo do job gold, para comparar com o timeout-minutes: 15.
2. Preço nulo na silver real (RF-19): leia, só lendo, as partições de silver/preco_diario/group_id=24325/ (hive_partitioning desligado) e mostre, por coluna de preço (market_price, low_price, mid_price, high_price, direct_low_price), quantas linhas têm valor nulo e quantas têm valor exatamente zero; para cada zero encontrado, confira no raw correspondente se a fonte trouxe zero ou nulo. Registre em docs/evidencias/RF-19_precos_nulos.md.
Depois, atualize a seção "Lacunas da rastreabilidade" e as linhas do RF-19 e do RF-50 da matriz em docs/03_rastreabilidade.md, marque na T-45 em specs/tasks.md que a evidência foi registrada, rode pytest tests/unidade/test_evidencias.py -q, acrescente esta etapa em docs/prompts.md e proponha a mensagem de commit.

[A] Ajustes
- Só leitura: no gh, nada de disparar workflow; no bucket, só list_objects_v2, head_object e get_object, com as funções de configuração e de cliente S3 do projeto.
- Não leia nem imprima o .env; nenhum valor de credencial nas evidências (o GitHub mascara os secrets com ***; mantenha assim).
- Se algum log não puder ser lido ou algum zero vier da fonte, diga exatamente isso, sem inventar.
- Não altere código nem testes.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
Os dois arquivos de evidência, a saída do test_evidencias.py e um resumo de até cinco linhas com a mensagem de commit proposta.

[E] Extras
Leia AGENTS.md, specs/spec.md (RF-19 e RF-50), specs/tasks.md (T-45), docs/03_rastreabilidade.md e docs/evidencias/T-10_workflow.md antes de começar. Pare ao final.
```

### Observação do agente
- **Leitura do Actions:**
  - só `gh run list --workflow coleta.yml`, `gh run view <id> --json number,event,createdAt,jobs` e `gh run view <id> --log`; nenhum workflow foi disparado;
  - todos os logs pedidos puderam ser lidos;
  - primeira execução com os três jobs: #41 (manual, 27/11/2026); agendada mais recente com dia novo: #54 (01/12/2026, D = 2026-11-30, 4 gravado);
  - job gold de 29 s a 63 s nas execuções #41 a #55.
- **Leitura do bucket:**
  - dois scripts no scratchpad, fora do repositório, com `carregar_env_local`, `carregar_config` e `criar_cliente_s3` do projeto;
  - o primeiro recusa qualquer operação fora de `list_objects_v2`, `head_object` e `get_object`, e o segundo só chama `get_object`;
  - o `.env` foi carregado pela função do projeto, sem ser lido nem impresso pelo agente;
  - nada foi escrito nem apagado.
- **RF-19:**
  - nenhum zero nas cinco colunas de preço das 13 partições, de 17/11 a 30/11/2026, sem 20/11, com 5.686 linhas;
  - os 3.081 nulos de `direct_low_price` batem, data a data, com os `null` de `directLowPrice` no raw, e nenhum campo veio ausente;
  - `market_price`, `low_price`, `mid_price` e `high_price` não vieram nulos nos dados reais; para essas colunas, a regra "nulo continua nulo" fica provada só pelos testes de unidade (registrado na evidência e na lacuna 4.4).
- **Arquivos de documentação:**
  - em `docs/03_rastreabilidade.md`, as linhas do RF-19 e do RF-50 ganharam as novas evidências, e as lacunas 4.4 (RF-19) e 4.5 (RF-50) foram marcadas como fechadas em 2026-12-01;
  - a T-45, em `specs/tasks.md`, ganhou uma nota com a evidência registrada.
- **Sem alterações:** nenhum código nem teste mudou, e não houve git add, git commit nem git push.

### Saída dos testes
```text
pytest tests/unidade/test_evidencias.py -q
...............                                                          [100%]
15 passed in 0.60s
```

### Arquivos gerados
- `docs/evidencias/T-45_gold_workflow.md` (novo)
- `docs/evidencias/RF-19_precos_nulos.md` (novo)
- `docs/03_rastreabilidade.md` (linhas do RF-19 e do RF-50; lacunas 4.4 e 4.5)
- `specs/tasks.md` (nota de 2026-12-01 na T-45)
- `docs/prompts.md` (esta entrada)

### Prompt 2 (literal)

```text
Aprovado. Antes do commit, atualize o docs/02_atam.md: no risco R8 e na seção 11, troque a afirmação de que não há medida do tempo do job gold pela medida registrada em docs/evidencias/T-45_gold_workflow.md (de 29 s a 63 s, nas execuções #41 a #55, contra o timeout de 15 minutos). Registre essa atualização na mesma entrada de docs/prompts.md. Não rode git add, git commit nem git push.
```

### Observação do agente (prompt 2)
- **`docs/02_atam.md`, risco R8:** "Não há medida do tempo da gold no Actions no repositório." foi trocado pela medida de `docs/evidencias/T-45_gold_workflow.md`: de 29 s a 63 s nas execuções #41 a #55, contra o timeout de 15 minutos. O `timeout-minutes: 15` continua marcado como hipótese, validação pendente.
- **`docs/02_atam.md`, seção 11:** o item "Tempo de execução do job gold no Actions" agora diz que a medida foi encontrada depois da avaliação, com o mesmo número e o arquivo de evidência.
- **Decisão humana:** o bloco abaixo, já preenchido pela aluna, foi mantido sem alteração; esta parte foi inserida antes dele.
- **Sem alterações:** nenhum código nem teste mudou, e não houve git add, git commit nem git push.

### Arquivos gerados (prompt 2)
- `docs/02_atam.md` (risco R8 e seção 11)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Lacunas do job gold e do preço nulo fechadas com dados reais: job gold em sucesso da execução #41 à #55, com 29 s a 63 s contra o timeout de 15 minutos; nenhuma ocorrência de preço zero nas 13 partições da silver real, e os nulos de direct_low_price batem com o raw. Limite registrado: as quatro colunas principais nunca vieram nulas na fonte, então a regra delas segue provada pelos testes de unidade. Risco R8 do ATAM atualizado com a medida.

## 2026-12-01 — Etapa: spec, adendo de 2026-12-01 ao RF-36 (dias desde o lançamento no dashboard)

### Prompt 1 (literal)

```text
Spec do adendo de 2026-12-01 ao RF-36 commitada. Implemente a exibição dos dias desde o lançamento, fechando a lacuna do RF-36 em docs/03_rastreabilidade.md, conforme este plano já aprovado:
- uma legenda logo abaixo do título e acima do aviso "Limites do dado", no formato "Lançada em DD/MM/AAAA · N dias até o último dia coletado (DD/MM/AAAA)", reservando o lugar com st.empty() e preenchendo depois da leitura da gold;
- reaproveite consultas.dias_desde_o_lancamento(con, 24325), sem consulta nova nem coluna nova na gold;
- acrescente formatar_data(d) em src/painel/formato.py (DD/MM/AAAA) e use formatar_numero(n, 0) para N;
- a legenda não depende da chave reais/dólar nem do filtro de preço mínimo (adendo ao RF-36); se a coleção não tiver nenhuma linha de preço, a legenda é omitida, como proteção.
Escreva primeiro os testes test_lancamento_e_dias_ate_o_ultimo_dia_abaixo_do_titulo e test_linha_do_lancamento_nao_muda_com_a_chave_nem_com_o_filtro em tests/unidade/test_painel_base.py e test_data_em_dd_mm_aaaa em tests/unidade/test_painel_formato.py; rode e mostre que falham pelo motivo esperado; implemente; rode os testes do painel e o pytest inteiro e mostre a última linha. Se um teste existente quebrar por causa da página ganhar mais elementos, pare e me mostre antes de mudar o arquivo dele. Depois, atualize a linha do RF-36 e a seção de lacunas em docs/03_rastreabilidade.md, registre uma nota na T-46 em specs/tasks.md, acrescente esta etapa em docs/prompts.md e proponha a mensagem de commit. Não acesse o bucket real, não abra o dashboard, não leia o .env e não rode git add, git commit nem git push.
```

### Observação do agente (prompt 1)
- **Parada antes do código:** o adendo de 2026-12-01 ao RF-36 não estava em `specs/spec.md`. O RF-36 tinha só o texto original, o último commit da spec era o `deb26f9` (T-53) e a árvore de trabalho estava limpa. Pelo AGENTS.md (nenhum código sem requisito commitado), nenhum teste nem código foi escrito, e o agente perguntou se a aluna commitaria o adendo ou se o agente deveria redigi-lo.

### Prompt 2 (literal)

```text
Opção 2. Redija o adendo de 2026-12-01 ao RF-36 em specs/spec.md: o dashboard exibe, abaixo do título, a data de lançamento e os dias desde o lançamento até o último dia com preço da coleção, sem depender da chave reais/dólar nem do filtro de preço mínimo; acrescente na Verificação os três testes do plano. A omissão da legenda quando a coleção não tem preço é só proteção e não entra na spec. Edite apenas specs/spec.md, acrescente esta mudança em docs/prompts.md e pare, sem criar código. Não rode git add, git commit nem git push.
```

### Observação do agente (prompt 2)
- **RF-36:** três itens "E (adendo de 2026-12-01)" e o motivo do adendo:
  - a linha fica logo abaixo do título e acima do aviso dos limites do dado (RF-38), com a data de lançamento da 24325 e os dias até o último dia com preço da coleção (a maior data da fato_preco_diario da 24325), no formato "Lançada em DD/MM/AAAA · N dias até o último dia coletado (DD/MM/AAAA)", com N com ponto de milhar e sem casas decimais;
  - N vem da consulta do próprio RF-36, sem consulta nova nem coluna nova na gold;
  - o texto é o mesmo com qualquer posição da chave reais/dólar e qualquer filtro de preço mínimo.
- **Verificação do RF-36:** acrescidos os três testes do plano: test_lancamento_e_dias_ate_o_ultimo_dia_abaixo_do_titulo, test_linha_do_lancamento_nao_muda_com_a_chave_nem_com_o_filtro e test_data_em_dd_mm_aaaa.
- **Cabeçalho da spec:** o histórico de adendos ganhou "Adendo de 2026-12-01 (RF-36: ...)".
- **Fora da spec, por decisão da aluna:** a omissão da linha quando a coleção não tem nenhuma linha de preço (só proteção de implementação).
- **Sem alterações:** nenhum código nem teste foi criado, e não houve git add, git commit nem git push.

### Arquivos gerados
- `specs/spec.md` (RF-36 e histórico de adendos no cabeçalho)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Regra encontrada no plano da exibição do RF-36 escrita na spec antes do código: o dashboard mostra, abaixo do título, a data de lançamento e os dias até o último dia com preço da coleção, sem depender da chave reais/dólar nem do filtro de preço mínimo.

## 2026-12-01 — Etapa: implementação do adendo de 2026-12-01 ao RF-36 (T-46, dias desde o lançamento no dashboard)

### Prompt 1 (literal)

```text
Adendo ao RF-36 commitado. Pode executar o plano aprovado como está.
```

O plano aprovado é o do prompt 1 da entrada anterior ("Spec do adendo de 2026-12-01 ao RF-36 commitada. Implemente a exibição dos dias desde o lançamento…").

### Observação do agente
- **Spec:** o adendo está no commit `a107852`; o agente conferiu antes de escrever os testes.
- **Testes primeiro:** test_lancamento_e_dias_ate_o_ultimo_dia_abaixo_do_titulo e test_linha_do_lancamento_nao_muda_com_a_chave_nem_com_o_filtro em `tests/unidade/test_painel_base.py` (AppTest com a gold sintética: 24325 lançada em 18/07/2025, último dia 21/11/2026, 491 dias); test_data_em_dd_mm_aaaa em `tests/unidade/test_painel_formato.py` (cinco casos: duas datas, um `pd.Timestamp`, `None` e `pd.NaT`). Falharam pelo motivo esperado: a linha não existia na página e `formatar_data` não existia.
- **Implementação:**
  - `src/painel/formato.py`: `formatar_data(valor)` em DD/MM/AAAA, com nulo virando texto vazio.
  - `dashboard/app.py`: `st.empty()` entre o título e o aviso "Limites do dado", preenchido com `caption` depois da leitura da gold. O último dia e N vêm da última linha de `consultas.dias_desde_o_lancamento(con, 24325)`, e o lançamento é o último dia menos N, sem consulta nova nem coluna nova na gold. N usa `formatar_numero(n, 0)`. A linha não usa a chave nem o filtro, e é omitida se a coleção não tem nenhuma linha de preço (só proteção).
- **Testes existentes:** nenhum quebrou e nenhum mudou.
- **Documentação:** linha do RF-36 da matriz e lacuna do RF-36 (seção 4.6) em `docs/03_rastreabilidade.md`, marcada como fechada em 2026-12-01; na mesma seção, a contagem de testes passou de 670 para 677. Nota de 2026-12-01 na T-46 em `specs/tasks.md`.
- **Sem acesso externo:** o dashboard não foi aberto, o bucket não foi lido, o `.env` não foi lido, e não houve git add, git commit nem git push.

### Saída dos testes
Antes da implementação:
```text
pytest tests/unidade/test_painel_base.py tests/unidade/test_painel_formato.py -q -k "lancamento_e_dias or linha_do_lancamento or data_em_dd"
E       AssertionError: assert 0 == 1            (test_lancamento_e_dias_ate_o_ultimo_dia_abaixo_do_titulo)
E       AssertionError: (False, 0.0)             (test_linha_do_lancamento_nao_muda_com_a_chave_nem_com_o_filtro)
E       AttributeError: module 'painel.formato' has no attribute 'formatar_data'. Did you mean: 'formatar_moeda'?   (5 casos de test_data_em_dd_mm_aaaa)
7 failed, 35 deselected in 15.07s
```
Depois da implementação:
```text
pytest tests/unidade/test_painel_base.py tests/unidade/test_painel_formato.py -q -k "lancamento_e_dias or linha_do_lancamento or data_em_dd"
7 passed, 35 deselected in 5.22s
pytest tests/unidade/test_painel_*.py -q
116 passed in 41.03s
pytest -q
677 passed in 134.66s (0:02:14)
```

### Arquivos gerados
- `src/painel/formato.py` (`formatar_data`)
- `dashboard/app.py` (linha do lançamento abaixo do título)
- `tests/unidade/test_painel_base.py` (dois testes novos)
- `tests/unidade/test_painel_formato.py` (um teste novo, cinco casos)
- `docs/03_rastreabilidade.md` (linha do RF-36; lacuna do RF-36 e contagem de testes na seção 4.6)
- `specs/tasks.md` (nota de 2026-12-01 na T-46)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Exibição do RF-36 aprovada: legenda abaixo do título com a data de lançamento e os dias até o último dia coletado, usando a consulta existente, sem coluna nova na gold e sem depender da chave nem do filtro. Lacuna do RF-36 fechada na matriz. Testes falharam antes pelo motivo esperado e passaram depois.

## 2026-12-01 — Etapa: README de entrega (README.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um engenheiro de dados que escreve o README de entrega de um projeto: claro para quem nunca viu o repositório, com comandos que funcionam exatamente como escritos. Nesta etapa você só escreve documentação; não altera código.

[R] Pedido
Reescreva o README.md completo, preservando as seções "Coleção" e "Lacunas da série" já existentes (atualize a tabela de lacunas se houver outra). Siga esta ordem:
1. mostre o rascunho completo e espere minha confirmação;
2. antes de gravar, execute de verdade os comandos que não gravam no lake e mostre a saída: criação do ambiente e instalação (pode pular se o .venv já estiver pronto, mas confira pip install -r requirements.txt), python -m coleta --help, python -m silver --help e python -m gold --help (ou o equivalente), pytest -m "not integracao and not vcr" -q, pytest -m vcr -q e pytest -m integracao -q; os comandos que gravam no lake (coleta, silver e gold reais) e o dashboard ficam só descritos, sem executar;
3. grave, acrescente esta etapa em docs/prompts.md e proponha a mensagem de commit.

[E] Exemplos
Seções esperadas:
- o que é o projeto, em linguagem simples, e as perguntas que ele responde (P1 a P5 e o desafio da carteira);
- a coleção (já existente);
- arquitetura em poucas linhas: fontes (TCGCSV, PTAX e CDI) → raw imutável → silver no contrato da turma → gold em estrela e carteira → dashboard, com o layout de chaves no lake e um diagrama Mermaid simples;
- pré-requisitos (Python 3.14, Docker só para os testes de integração, acesso ao lake da turma);
- configuração: copiar .env.example para .env e preencher os nomes das variáveis, sem nenhum valor de segredo; e os secrets do GitHub Actions com os nomes;
- como rodar cada etapa à mão (PYTHONPATH=src ... python -m coleta, python -m silver, python -m gold), o que cada uma grava e a regra da data D (instante − 20 h);
- agendamento no GitHub Actions: horários, os três jobs e como disparar à mão (com a opção forcar_falha);
- como abrir o dashboard (PYTHONPATH=src streamlit run dashboard/app.py) e o que cada seção mostra;
- como rodar os testes, por camada, e quantos são;
- reprocessamento: silver e gold reconstruídas do raw, idempotentes;
- lacunas da série e limitações conhecidas (as do ATAM, seção 10);
- mapa da documentação: persona, objetivos, spec, plano, tarefas, ADRs, ATAM, rastreabilidade, evidências e registro de prompts, com links relativos;
- uso de IA: projeto feito pelo método SDD com o Claude Code, prompts e decisões humanas em docs/prompts.md.

[A] Ajustes
- Use só fatos do repositório; números sem fonte como "hipótese, validação pendente".
- Nenhum valor de credencial, endpoint privado preenchido nem conteúdo do .env; só nomes de variáveis (o endpoint pode aparecer como está no .env.example, que é público).
- Todo comando escrito no README precisa ser o mesmo que você executou ou o que está no workflow e na spec.
- Não acesse o bucket real e não leia nem imprima o .env.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O rascunho do README, a saída dos comandos e, depois da minha confirmação, o arquivo gravado e a mensagem de commit.

[E] Extras
Leia AGENTS.md, README.md, .env.example, requirements.txt, pytest.ini, .github/workflows/coleta.yml, specs/spec.md, specs/plan.md, docs/02_atam.md, docs/03_rastreabilidade.md e docs/evidencias/ antes de começar. Pare ao final.
```

### Observação do agente (prompt 1)
- **Rascunho:** gravado só no scratchpad e mostrado à aluna antes de qualquer comando.
- **`--help` sem efeito no lake:** nos três módulos, `parse_args` roda antes de `carregar_env_local`, então `--help` sai sem ler o `.env` nem acessar o lake (conferido no código de `src/coleta/orquestrador.py`, `src/silver/reprocessamento.py` e `src/gold/reprocessamento.py`).
- **Contagem prévia dos testes:** por `pytest --collect-only` em cada marcador (650, 7 e 20), a confirmar na execução.
- **Comentário desatualizado:** o `.github/workflows/coleta.yml` diz que os horários do cron estão "na janela de 20:00 a 02:59 UTC do RF-25", mas o RF-25 foi substituído no adendo de 2026-11-19. O README não repete isso.

### Prompt 2 (literal)

```text
Rascunho aprovado, incluindo a criação do ambiente no scratchpad e os comandos com o .venv ativo. Registre como pendência para a autoauditoria o comentário do coleta.yml que ainda cita a janela do RF-25, sem mexer no workflow agora. Pode rodar os comandos, mostrar a saída real, ajustar no README os números de testes que mudarem, gravar, acrescentar esta etapa em docs/prompts.md e propor a mensagem de commit. Não rode git add, git commit nem git push.
```

### Observação do agente (prompt 2)
- **Ambiente:**
  - `python3.14 -m venv` foi rodado num diretório do scratchpad, fora do repositório, para não recriar o `.venv` existente; o código de saída foi 0 e o ambiente novo tem Python 3.14.2;
  - no `.venv` do projeto, ativado com `source .venv/bin/activate`, `pip install -r requirements.txt` terminou com código 0, com todas as dependências já satisfeitas.
- **Contagem dos testes:** as três camadas deram 650, 7 e 20, como no rascunho, e nenhum número do README mudou. `pytest -q`, citado no README, foi rodado na etapa anterior (implementação do adendo ao RF-36), com 677 passed.
- **Não executados, só descritos:**
  - `cp .env.example .env`, porque o `.env` local já existe e não pode ser lido nem sobrescrito;
  - `python -m coleta`, `python -m silver` e `python -m gold` reais, que gravam no lake;
  - `streamlit run dashboard/app.py`, cujo comando é o da spec e do plano.
- **README:** o arquivo é o rascunho aprovado, sem mudança. As seções "Coleção" e "Lacunas da série" ficaram iguais às anteriores; a tabela de lacunas continua só com 2026-11-20, porque nenhuma outra lacuna está registrada até D = 2026-11-30 (`docs/evidencias/RF-19_precos_nulos.md`). A única linha removida é o aviso "README parcial".
- **Segredos:** o README só traz nomes de variáveis e os valores públicos do `.env.example`; a varredura do arquivo não encontrou credencial.
- **Sem alterações fora do pedido:** nenhum código, teste ou workflow mudou; o bucket não foi acessado, o `.env` não foi lido, e não houve git add, git commit nem git push.

### Saída dos comandos
```text
$ python3.14 -m venv <scratchpad>/venv_teste
código 0
Python 3.14.2
$ source .venv/bin/activate && python --version
Python 3.14.2
$ pip install -r requirements.txt
(todas as linhas "Requirement already satisfied")
código 0
$ PYTHONPATH=src python -m coleta --help
usage: python -m coleta [-h]

Coleta diaria do groupId 24325 (D = data UTC de instante - 20 h).

options:
  -h, --help  show this help message and exit
código 0
$ PYTHONPATH=src python -m silver --help
usage: python -m silver [-h]

Reconstroi toda a silver do groupId 24325 a partir do raw (sem parametros).

options:
  -h, --help  show this help message and exit
código 0
$ PYTHONPATH=src python -m gold --help
usage: python -m gold [-h]

Reconstroi toda a gold do groupId 24325 a partir da silver da turma (sem
parametros).

options:
  -h, --help  show this help message and exit
código 0
$ pytest -m "not integracao and not vcr" -q
650 passed, 27 deselected in 99.04s (0:01:39)
$ pytest -m vcr -q
7 passed, 670 deselected in 2.98s
$ pytest -m integracao -q
20 passed, 657 deselected in 30.90s
```

### Pendência para a autoauditoria
- **Comentário do workflow:** `.github/workflows/coleta.yml`, no bloco `schedule`, ainda diz "quatro horarios na noite, todos na janela de 20:00 a 02:59 UTC do RF-25". O RF-25 foi substituído pelo adendo de 2026-11-19 (nova definição de D). O workflow não foi alterado nesta etapa, por decisão da aluna.

### Arquivos gerados
- `README.md` (reescrito)
- `docs/prompts.md` (esta entrada)

### Decisão humana
README de entrega aprovado: o que é o projeto e as perguntas, coleção, arquitetura com o layout do lake, pré-requisitos, instalação, configuração só com nomes de variáveis, execução de cada etapa com a regra da data D, agendamento, dashboard, testes por camada, reprocessamento, lacunas, limitações, mapa da documentação e uso de IA. Comandos que não gravam no lake executados de verdade antes de gravar; coleta, silver, gold reais e dashboard só descritos. Comentário do workflow sobre o RF-25 registrado como pendência da autoauditoria.

## 2026-12-01 — Etapa: autoauditoria (docs/04_autoauditoria.md)

### Prompt 1 (literal)

```text
[C] Personagem
Você é um avaliador rigoroso que audita um projeto de engenharia de dados contra os critérios de correção do professor, sem complacência. Nesta etapa você só lê e escreve o relatório; não corrige nada.

[R] Pedido
Escreva docs/04_autoauditoria.md, conferindo o repositório contra os critérios abaixo (origem: enunciado do projeto final). Para cada item: o que o critério pede, a evidência no repositório (arquivo, teste, commit ou saída de comando), a situação (atende, atende parcialmente, não atende) e a ação sugerida. Mostre o relatório antes de gravar e espere minha confirmação.

Limitadores (cada um pode zerar ou derrubar a nota):
L1 pipeline que não roda pelo README;
L2 segredo versionado: confira com git log --all -p e busca por padrões de chave, senha, endpoint com credencial e o arquivo .env em qualquer commit (git log --all -- .env), sem imprimir nenhum valor encontrado;
L3 silver fora do contrato comum da turma;
L4 dado inventado (lacuna preenchida, preço zero no lugar de nulo, PTAX posterior);
L5 código sem spec prévia: para cada commit feat ou fix, confira se o requisito citado já estava em specs/spec.md num commit anterior; liste os casos duvidosos;
L6 não saber explicar o projeto: confira se o README, o ATAM e as ADRs permitem explicar cada decisão.

Critérios e pesos:
coleta e camada bruta (20%): coleta diária automatizada, raw imutável, série contínua, lacunas declaradas, PTAX e CDI;
lakehouse e modelagem (20%): silver Parquet validada com Pydantic, quarentena, contrato comum, gold em estrela no DuckDB, reprocessamento;
dashboard, perguntas e desafio (20%): P1 a P5, valores em reais com opção em dólar, imagem e link das cartas, desafio das cinco carteiras, gold_turma/carteira no contrato;
artefatos SDD e ATAM (15%): persona, objetivos, spec, plano, tarefas, ADRs, ATAM;
testes e rastreabilidade (15%): unidade, contrato, integração, matriz requisito → teste;
operação, README e prompts (10%): agendamento, logs, evidências, README, registro de prompts com decisões humanas.

Inclua também:
- a pendência já registrada: o comentário do .github/workflows/coleta.yml que ainda cita a janela do RF-25;
- uma busca por "Decisão humana" vazia em docs/prompts.md, listando as entradas sem texto;
- uma busca por menções à mentoria de 05/12 que ainda tratem o assunto como futuro, fora dos registros históricos;
- a lista final de ações, em ordem de prioridade.

[A] Ajustes
- Só leitura e comandos que não gravam: git log, git grep, pytest --collect-only, leitura de arquivos. Não acesse o bucket. Não leia nem imprima o .env.
- Nenhum valor de segredo no relatório; se encontrar algo suspeito, informe só o arquivo, o commit e o tipo de padrão.
- Não altere nenhum arquivo além de docs/04_autoauditoria.md e docs/prompts.md, e só depois da minha confirmação.
- Não rode git add, git commit nem git push.

[T] Tipo de saída
O relatório para revisão; depois da minha confirmação, o arquivo gravado e a mensagem de commit.

[E] Extras
Leia AGENTS.md, README.md, docs/, specs/, .github/workflows/coleta.yml, .gitignore, .env.example e a pasta tests/ antes de começar. Pare ao final.
```

### Observação do agente (prompt 1)
- **Estado auditado:** commit `210ac1f`, árvore limpa, 119 commits; `pytest --collect-only -q` com 677 testes.
- **L2 (segredos):** `git log --all -- .env '.env.*'` só mostrou o `.env.example` (`15fb9ca`, `f087cac`), com as chaves vazias. A varredura de `git log --all -p` com oito padrões (chave AWS, secret ou access key com valor, senha com valor, URL com usuário e senha, Authorization ou Bearer, assinatura AWS4, chave privada, token do GitHub) só imprimiu commit, arquivo e tipo de padrão, e não achou nenhuma ocorrência. Nenhum valor foi impresso.
- **L5 (spec antes do código):** um script conferiu os 43 commits `feat` e `fix` contra `specs/spec.md` e `specs/tasks.md` do commit anterior. Nenhuma falha mecânica; casos duvidosos: `2f90b0d` (apresentação da T-54 sem adendo), `chore(T-00)` sem T-00 em `specs/tasks.md` e commits `docs:` sem tarefa.
- **Buscas:** 110 campos "Decisão humana", nenhum vazio; nenhuma menção à mentoria fora de `docs/prompts.md`.
- **Relatório:** mostrado à aluna antes de gravar, no scratchpad.

### Prompt 2 (literal)

```text
Relatório aprovado, incluindo a classificação do CDI zero. Decisões sobre as ações: 1) corrigir o comentário do coleta.yml; 2) declarar na rastreabilidade que o 2f90b0d foi só correção de apresentação, sem mudança de regra nem de número; 3) atualizar a rastreabilidade (677 testes e a linha do RF-36 em specs/tasks.md); 4) declarar o CDI zero antes da publicação da taxa nas limitações do ATAM; 5) explicar a T-00 na rastreabilidade (troca do endpoint do lake, antes da numeração das tarefas); 6) sem ação; 7) conferir lacunas na véspera da entrega. Registre essas decisões no relatório. Grave docs/04_autoauditoria.md, acrescente esta etapa em docs/prompts.md e pare. Não rode git add, git commit nem git push.
```

### Observação do agente (prompt 2)
- **`docs/04_autoauditoria.md`:** gravado com o relatório aprovado, sem mudança, mais a seção 5 com as decisões da aluna sobre as sete ações.
- **Ações:** nenhuma das ações 1 a 5 foi executada nesta etapa; `coleta.yml`, `docs/03_rastreabilidade.md`, `specs/tasks.md` e `docs/02_atam.md` não mudaram.
- **Sem alterações fora do pedido:** só `docs/04_autoauditoria.md` e `docs/prompts.md`; o bucket não foi acessado, o `.env` não foi lido, e não houve git add, git commit nem git push.

### Arquivos gerados
- `docs/04_autoauditoria.md` (novo)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Autoauditoria aprovada: nenhum limitador reprova o projeto. Ações decididas: corrigir o comentário do workflow; declarar o 2f90b0d como correção de apresentação; atualizar os números da rastreabilidade; declarar o CDI zero antes da publicação da taxa no ATAM; explicar a T-00; conferir lacunas na véspera da entrega.

## 2026-12-01 — Etapa: ações 1 a 5 da autoauditoria (workflow, rastreabilidade, tarefas e ATAM)

### Prompt 1 (literal)

```text
Execute as ações 1 a 5 decididas na autoauditoria, sem mudar nenhum comportamento:
1. no .github/workflows/coleta.yml, troque o comentário que cita a janela do RF-25 por um que cite a regra da data D (instante − 20 h, RF-05, T-28), sem mudar os crons nem nenhuma outra linha; rode pytest tests/unidade/test_workflow.py -q;
2, 3 e 5. em docs/03_rastreabilidade.md e specs/tasks.md: o 2f90b0d como correção de apresentação, 677 testes e a linha do RF-36 com os três testes novos, e a explicação da T-00;
4. em docs/02_atam.md, nas limitações: o CDI do dia fica zero quando a taxa ainda não foi publicada e é corrigido no reprocessamento seguinte (RF-33).
Rode pytest -q e mostre a última linha. Atualize em docs/04_autoauditoria.md a situação das ações, acrescente esta etapa em docs/prompts.md e proponha dois commits: um ci para o workflow e um docs para o resto. Não rode git add, git commit nem git push.
```

### Observação do agente
- **Ação 1, `.github/workflows/coleta.yml`:** só a linha 7 mudou; o comentário "todos na janela de 20:00 a 02:59 UTC do RF-25" virou "D = data UTC de (instante - 20 h) (RF-05, T-28), mesmo se a execucao atrasar", sem acentos, como o resto do arquivo. A linha 1 ainda lista o RF-25 entre os requisitos do arquivo, sem citar a janela; ela não foi alterada, porque o pedido era não mudar nenhuma outra linha.
- **Ação 2, `docs/03_rastreabilidade.md` (seção 4.6):** o `2f90b0d` ficou declarado como correção só de apresentação (datas, separadores decimais e cores), sem mudança de consulta, regra ou número; o commit não toca em `src/painel/consultas.py`.
- **Ação 3:**
  - o cabeçalho de `docs/03_rastreabilidade.md` passou a dizer 677 testes coletados (670 na primeira conferência do mesmo dia);
  - a linha do RF-36 na tabela da v3 de `specs/tasks.md` ganhou os três testes do adendo de 2026-12-01.
- **Ação 5, `docs/03_rastreabilidade.md` (seção 4.6), T-00:**
  - o `git log` mostrou oito commits T-00: sete de 09/11 a 11/11, antes da numeração das tarefas (o último deles, `850e1a2`, é o próprio plano e tarefas v1), e a troca do endpoint (`f087cac`), de 17/11;
  - a troca do endpoint é posterior à numeração (a T-01 é de 11/11), então o texto a descreve como mudança de infraestrutura fora de qualquer tarefa, e não como anterior à numeração.
- **Ação 4, `docs/02_atam.md` (seção 10):** item novo sobre o CDI zero antes da publicação da taxa, com a correção no reprocessamento seguinte: janela de 10 dias do CDI (RF-04), ocorrência do raw mais recente na silver (RF-18) e gold reconstruída inteira (RF-50).
- **`docs/04_autoauditoria.md`:** a tabela da seção 5 ganhou a coluna "Situação em 2026-12-01", com as ações 1 a 5 feitas, a 6 sem ação e a 7 pendente.
- **Sem mudança de comportamento:** nenhum código, teste nem cron mudou; o bucket não foi acessado, o `.env` não foi lido, e não houve git add, git commit nem git push.

### Saída dos testes
```text
pytest tests/unidade/test_workflow.py -q
10 passed in 0.11s
pytest -q
677 passed in 121.58s (0:02:01)
```

### Arquivos gerados
- `.github/workflows/coleta.yml` (comentário da linha 7)
- `docs/03_rastreabilidade.md` (cabeçalho; seção 4.6 com o `2f90b0d` e a T-00)
- `specs/tasks.md` (linha do RF-36 na tabela da v3)
- `docs/02_atam.md` (seção 10)
- `docs/04_autoauditoria.md` (situação das ações)
- `docs/prompts.md` (esta entrada)

### Decisão humana
Ações da autoauditoria executadas sem mudar comportamento: comentário do workflow corrigido para a regra da data D, rastreabilidade atualizada (677 testes, RF-36, 2f90b0d como apresentação e T-00) e CDI zero declarado no ATAM.