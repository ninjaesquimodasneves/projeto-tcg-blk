# Evidência T-54 — Conferência visual do dashboard

- Tarefa: T-54 (`specs/tasks.md`). Requisitos: RF-38, RF-46 (e a apresentação de RF-39 a RF-43, RF-47 e RF-49 na página).
- Datas: primeira conferência em 2026-11-30 e conferência final em 2026-12-01.
- Quem conferiu: a aluna, com o dashboard aberto sobre a gold real publicada no bucket da turma (nome e endpoint omitidos; vêm de `BUCKET` e `S3_ENDPOINT_URL`). O dashboard só lê o bucket (`get_object` e, no placar, `list_objects_v2`).
- Comando usado para abrir o dashboard:

```text
PYTHONPATH=src .venv/bin/streamlit run dashboard/app.py
```

- Prints: `docs/evidencias/T-54_dashboard/`, em duas subpastas. Todas as imagens foram abertas antes do registro; nenhuma mostra credencial, endpoint ou nome de bucket.

## 1. Prints

### 1.1 Primeira conferência (30/11/2026) — `T-54_dashboard/1_primeira_conferencia_2026-11-30/`

| Arquivo | O que mostra |
|---|---|
| `01_topo_aviso_e_serie.png` | Título da coleção, aviso "Limites do dado" com os cinco itens, chave em dólar desligada (reais) e gráfico do preço médio diário com o vazio em 20/11. |
| `02_serie_tabela.png` | Tabela da série diária com 20/11 sem valor ("None") e datas ainda com horário ("2026-11-17 00:00:00"). |
| `03_p1_rankings.png` | P1: as duas tabelas de 10 cartas com imagem, link "abrir no TCGplayer" e decomposição (variação em reais, efeito da carta, do câmbio e cruzado); Zekrom ex na primeira linha. |
| `04_p2_grafico.png` | P2: selados e raras em base 100, com "0 cartas da lista ficaram fora" e a lacuna de 20/11. |
| `05_p2_tabela_e_p3_seletor.png` | Tabela da P2 com moedas em ponto decimal ("R$ 2347.25") e o início da P3: seletor, DRI fora do padrão e dia base 27/11/2026. |
| `06_p3_grafico_e_tabela.png` | P3: gráfico com horas no eixo ("03 AM", "06 AM") e tabela com datas com horário e PTAX com ponto decimal. |
| `07_p4_resumo.png` | P4: aviso da DRI sem preço em reais no último dia, barras por raridade e o resumo por coleção. |
| `08_p4_barras_cores_repetidas.png` | P4 ampliada: "Black White Rare" e "Uncommon" com a mesma cor. |
| `09_p4_tabela_por_raridade.png` | Tabela da P4 por coleção e raridade, com valores em ponto decimal, e o início da P5. |
| `10_p5_reais.png` | P5 em reais: avisos das coleções sem carta com 5 retornos, contagem dos pares fora e dispersão por coleção. |
| `11_p5_tabela_e_carteiras.png` | Tabela da P5 com imagem e link, e o início das carteiras: nota de que ficam sempre em reais e a escolha da taxa de venda. |
| `12_carteiras_grafico.png` | Gráfico das cinco carteiras com o losango em 20/11 na carteira "propria" e a legenda do losango. |
| `13_carteiras_tabela_e_metricas.png` | Tabela diária das carteiras com a coluna "Preço carregado" e as métricas do último dia. |
| `14_nota_carteiras_e_placar_vazio.png` | Nota sobre "selado" e "cesta_raras" em caixa e o placar vazio com o aviso "Placar sem dia em comum". |

### 1.2 Conferência final (01/12/2026) — `T-54_dashboard/2_conferencia_final_2026-12-01/`

| Arquivo | O que mostra |
|---|---|
| `01_p2_tabela_formato_corrigido.png` | Tabela da P2 com datas DD/MM/AAAA, índices com duas casas e moedas no padrão "R$ 2.311,31"; 20/11 sem valor. |
| `02_p3_eixo_sem_horas.png` | P3 com eixo só em dias (DD/MM/AAAA), DRI fora do padrão, dia base 27/11/2026 e contagem das cartas fora por coleção. |
| `03_p4_cores_distintas.png` | P4 com uma cor por raridade, sem repetição na legenda. |
| `04_placar_com_tabela.png` | Placar com o dia comparado 30/11/2026, a BLK em destaque, avisos da DRI (último dia 15/11/2026) e da MEG (último dia 27/11/2026) fora do placar. |
| `05_carteiras_em_reais_com_chave_dolar.png` | Chave em dólar ligada e as carteiras continuando em reais ("R$ 1.000,00"), com datas DD/MM/AAAA. |
| `06_p5_dolar.png` | P5 com a chave em dólar: retorno e volatilidade em US$ e a DRI (24269) entrando na dispersão. |

## 2. O que a aluna conferiu

| Item | Resultado |
|---|---|
| Aviso dos limites do dado | Conferido: o quadro "Limites do dado" aparece no topo com os cinco itens (preço, carteiras, câmbio e juros, dias sem coleta, números sem fonte). Print 1.1/01. |
| Série com a lacuna de 20/11 | Conferido: o gráfico tem um vazio em 20/11, sem interpolar nem repetir o valor anterior, e a tabela mostra 20/11 sem valor. Prints 1.1/01, 1.1/02, 1.1/04 e 1.2/01. |
| P1 com imagem, link e decomposição | Conferido: as duas tabelas trazem imagem, link "abrir no TCGplayer" e os três efeitos. Primeira linha conferida à mão: Zekrom ex - 158/086, efeito da carta +15,77% (variação em dólar), câmbio −4,18% e variação em reais +10,93%; (1 + 0,1577) × (1 − 0,0418) − 1 = 0,1093, com efeito cruzado 0,1577 × (−0,0418) = −0,66%, como na tela. Print 1.1/03. |
| P2 com "0 cartas fora" | Conferido: a legenda mostra "0 cartas da lista ficaram fora por falta de preço em algum dia". Print 1.1/04. |
| P3 com a DRI fora do padrão e o dia base | Conferido: "Fora do padrão: DRI (24269): nenhum preço em reais." e "Dia base: 27/11/2026". Prints 1.1/05 e 1.2/02. |
| P4 com as cores distintas | Conferido na conferência final: cada raridade com uma cor própria. Na primeira conferência, "Black White Rare" e "Uncommon" tinham a mesma cor (ver seção 3). Prints 1.1/08 e 1.2/03. |
| P5 trocando para dólar | Conferido: com a chave em dólar, os eixos passam a "(US$)" e a DRI (24269) entra na dispersão. Em reais ela fica fora porque todas as suas datas (03/11 a 15/11/2026) são anteriores à primeira PTAX da coleção, em 17/11/2026, e o preço em reais fica nulo (risco da ADR 0001, confirmado na T-44, `docs/evidencias/T-44_primeira_gold.md`). Prints 1.1/10 e 1.2/06. |
| Carteiras | Conferido: o losango aparece em 20/11 na carteira "propria", a tabela marca o preço carregado, a métrica "Dias com preço carregado" é 1 na "propria", e a nota explica que "selado" e "cesta_raras" ficaram em caixa (ADR 0002, ADR 0003). Prints 1.1/12, 1.1/13 e 1.1/14. |
| Placar | Conferido na conferência final: tabela com o dia comparado 30/11/2026 e a BLK em destaque; a DRI e a MEG ficam fora com o aviso do último dia de cada uma (15/11/2026 e 27/11/2026). Print 1.2/04. |

## 3. Problemas da primeira conferência e commits que os corrigiram

| Problema (30/11/2026) | Prints | Correção | Commits |
|---|---|---|---|
| Placar vazio com "Placar sem dia em comum": a carteira da DRI termina em 15/11 e a regra exigia um dia presente em todas as carteiras. | 1.1/14 | Quarto adendo de 2026-11-30 ao RF-49: o placar compara no dia mais recente presente na carteira da 24325 e em pelo menos uma outra; as demais saem com aviso do último dia. | `deb26f9` (spec e tarefa), `77c5269` (código e testes) |
| Datas com horário nas tabelas e horas no eixo da P3; moedas com ponto decimal; "Black White Rare" e "Uncommon" com a mesma cor na P4. | 1.1/02, 1.1/05, 1.1/06, 1.1/08, 1.1/09 | Correção só de apresentação: `src/painel/formato.py`, datas DD/MM/AAAA, moedas "R$ 1.234,56" e "US$ 17,24", índices e PTAX com vírgula decimal, uma cor por raridade. | `2f90b0d` (código e testes), `98dfb9a` (decisão humana da segunda rodada) |

Os prints da conferência final (seção 1.2) mostram as correções na tela.

## 4. Limitações conhecidas

- O campo "Preço mínimo em US$ no primeiro dia", na barra lateral, usa ponto decimal: o `st.number_input` do Streamlit só aceita formato printf, sem vírgula decimal.
- As carteiras e o placar ficam sempre em reais, por decisão da spec: o `carteira.parquet` só tem `valor_brl`, e a chave em dólar e o filtro de preço mínimo não se aplicam a esses painéis (print 1.2/05).
- Algumas cartas não têm imagem na fonte (por exemplo, Gurdurr e Tranquill (Master Ball Pattern) na P1, print 1.1/03); a célula da imagem fica vazia e o link para o TCGplayer continua presente.

## 5. Varredura de segredos

Comando: `pytest tests/unidade/test_evidencias.py -q` (saída real registrada em `docs/prompts.md`, na entrada desta etapa).
