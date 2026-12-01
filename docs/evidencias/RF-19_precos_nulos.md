# Evidência RF-19 — Preço nulo na silver real, nunca zero

- Requisito: RF-19 (`specs/spec.md`). Verificação pedida: "consulta no Parquet gerado contando zeros onde a fonte trouxe nulo (resultado esperado: zero linhas)". Fecha a lacuna 4.4 de `docs/03_rastreabilidade.md`.
- Data: 2026-12-01 (UTC).
- Bucket: o bucket da turma (nome e endpoint omitidos; vêm de `BUCKET` e `S3_ENDPOINT_URL`).
- Leitura: dois scripts locais fora do repositório (`<scratchpad>/rf19_conferencia.py` e `<scratchpad>/rf19_raw.py`), com `coleta.config.carregar_config` e `coleta.gravador.criar_cliente_s3`.
  - O primeiro envolve o cliente numa classe que recusa qualquer operação fora de `list_objects_v2`, `head_object` e `get_object`.
  - O segundo só chama `get_object`.
  - Nenhuma escrita nem remoção.
  - Os Parquet baixados foram lidos com DuckDB e `hive_partitioning = false`.
- Código de produção e testes: nenhum alterado.

## 1. Silver: nulos e zeros por coluna de preço

Comando: `PYTHONPATH=src .venv/bin/python <scratchpad>/rf19_conferencia.py <scratchpad>/rf19`; código de saída 0; stderr vazio. Saída literal:

```text
== list_objects_v2 em silver/preco_diario/group_id=24325/: 13 objetos
silver/preco_diario/group_id=24325/data=2026-11-17/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-18/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-19/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-21/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-22/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-23/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-24/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-25/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-26/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-27/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-28/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-29/preco.parquet
silver/preco_diario/group_id=24325/data=2026-11-30/preco.parquet

== DESCRIBE (hive_partitioning = false)
data	DATE
product_id	INTEGER
group_id	INTEGER
acabamento	VARCHAR
market_price	DOUBLE
low_price	DOUBLE
mid_price	DOUBLE
high_price	DOUBLE
moeda	VARCHAR
fonte	VARCHAR
chave_raw	VARCHAR
direct_low_price	DOUBLE

== Linhas: 5686

== Por coluna (todas as datas)
coluna	nulos	zeros
market_price	0	0
low_price	0	0
mid_price	0	0
high_price	0	0
direct_low_price	3081	0

== Por data
data	linhas	market_price_nulos	market_price_zeros	low_price_nulos	low_price_zeros	mid_price_nulos	mid_price_zeros	high_price_nulos	high_price_zeros	direct_low_price_nulos	direct_low_price_zeros
2026-11-17	437	0	0	0	0	0	0	0	0	240	0
2026-11-18	437	0	0	0	0	0	0	0	0	245	0
2026-11-19	437	0	0	0	0	0	0	0	0	242	0
2026-11-21	437	0	0	0	0	0	0	0	0	219	0
2026-11-22	437	0	0	0	0	0	0	0	0	226	0
2026-11-23	437	0	0	0	0	0	0	0	0	228	0
2026-11-24	437	0	0	0	0	0	0	0	0	220	0
2026-11-25	437	0	0	0	0	0	0	0	0	204	0
2026-11-26	438	0	0	0	0	0	0	0	0	212	0
2026-11-27	438	0	0	0	0	0	0	0	0	232	0
2026-11-28	438	0	0	0	0	0	0	0	0	251	0
2026-11-29	438	0	0	0	0	0	0	0	0	273	0
2026-11-30	438	0	0	0	0	0	0	0	0	289	0

== Zeros encontrados: 0
```

## 2. Raw: nulos, ausentes e zeros nos prices.json de origem

Para cada `chave_raw` da silver, o `prices.json` foi baixado com `get_object` e os registros de `results` foram contados. "nulo" é o campo presente com `null`, "ausente" é o campo que não existe no registro e "zero" é o valor exatamente 0.

Comando: `PYTHONPATH=src .venv/bin/python <scratchpad>/rf19_raw.py <scratchpad>/rf19`; código de saída 0; stderr vazio. Saída literal:

```text
chave_raw	registros	marketPrice_nulo	marketPrice_ausente	marketPrice_zero	lowPrice_nulo	lowPrice_ausente	lowPrice_zero	midPrice_nulo	midPrice_ausente	midPrice_zero	highPrice_nulo	highPrice_ausente	highPrice_zero	directLowPrice_nulo	directLowPrice_ausente	directLowPrice_zero
data=2026-11-17	437	0	0	0	0	0	0	0	0	0	0	0	0	240	0	0
data=2026-11-18	437	0	0	0	0	0	0	0	0	0	0	0	0	245	0	0
data=2026-11-19	437	0	0	0	0	0	0	0	0	0	0	0	0	242	0	0
data=2026-11-21	437	0	0	0	0	0	0	0	0	0	0	0	0	219	0	0
data=2026-11-22	437	0	0	0	0	0	0	0	0	0	0	0	0	226	0	0
data=2026-11-23	437	0	0	0	0	0	0	0	0	0	0	0	0	228	0	0
data=2026-11-24	437	0	0	0	0	0	0	0	0	0	0	0	0	220	0	0
data=2026-11-25	437	0	0	0	0	0	0	0	0	0	0	0	0	204	0	0
data=2026-11-26	438	0	0	0	0	0	0	0	0	0	0	0	0	212	0	0
data=2026-11-27	438	0	0	0	0	0	0	0	0	0	0	0	0	232	0	0
data=2026-11-28	438	0	0	0	0	0	0	0	0	0	0	0	0	251	0	0
data=2026-11-29	438	0	0	0	0	0	0	0	0	0	0	0	0	273	0	0
data=2026-11-30	438	0	0	0	0	0	0	0	0	0	0	0	0	289	0	0
```

## 3. Conclusão
- **Zeros:** nenhuma linha da silver tem valor exatamente zero em `market_price`, `low_price`, `mid_price`, `high_price` ou `direct_low_price` (13 partições, de 17/11 a 30/11/2026, sem 20/11; 5.686 linhas). Não houve zero a conferir no raw, e o raw também não traz nenhum zero nesses campos.
- **Nulos:** os nulos da silver aparecem só em `direct_low_price` (3.081 linhas). Em cada data, o número é igual ao de registros do raw com `directLowPrice` igual a `null`, de 240 em 17/11 a 289 em 30/11. Nenhum registro do raw tem o campo ausente.
- **Resultado:** a consulta pedida pelo RF-19 dá zero linhas, como esperado. A fonte trouxe nulo e a silver guardou nulo, nunca zero.
- **Limite da evidência:** `marketPrice`, `lowPrice`, `midPrice` e `highPrice` não vieram nulos em nenhum registro desses 13 dias. Para essas quatro colunas, a regra "nulo continua nulo" só está provada pelos testes de unidade (`test_preco_nulo_continua_nulo` e `test_direct_low_price_extra_nulo_quando_ausente`), não pelo dado real.

## 4. Conferência de segredos

Este arquivo não contém valores de `S3_ENDPOINT_URL`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION` nem `BUCKET`, nem cabeçalhos HTTP, `Authorization` ou assinaturas.
