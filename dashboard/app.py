"""Dashboard da colecao BLK (groupId 24325): base com aviso, chave reais/dolar e filtro [RF-36, RF-38, RF-46, RF-47, RF-49].

Abrir (so local, credenciais do ambiente): PYTHONPATH=src streamlit run dashboard/app.py
A pagina so exibe: a leitura da gold publicada esta em painel.leitura (so get_object) e as contas em
painel.consultas (DuckDB). P1 na T-47; P2 na T-48; P3 na T-49; P4 na T-50; P5 na T-51; carteiras na T-52; placar da turma na T-53
(lido por painel.leitura.baixar_placar_da_turma, com cache proprio, para uma falha nele nao derrubar a pagina).
Apresentacao (correcao da T-54, sem mudar consulta nem regra): painel.formato da as datas em DD/MM/AAAA, os eixos
de data sem horas, os valores em moeda, os indices base 100 e a PTAX com virgula decimal e ponto de milhar e as
cores das raridades da P4.
"""

from datetime import timedelta

import altair as alt
import pandas as pd
import streamlit as st

from gold.carteira import CARTEIRAS, TAXAS_VENDA
from gold.leitura import ErroListagemSilver
from painel import consultas, formato, leitura

GROUP_ID = 24325


def coluna_data(nome: str):
    """Coluna de data exibida só com o dia, em DD/MM/AAAA (correção da T-54)."""
    return st.column_config.DateColumn(nome, format=formato.FORMATO_DATA_TABELA)

TTL_CACHE_S = 3600  # hipotese, validacao pendente (specs/plan.md)

# Itens do aviso do RF-38, na ordem e com as palavras do requisito
AVISO = (
    "**Limites do dado**\n"
    "- Preço: market_price do TCGplayer em dólar, sem condição da carta, frete nem IOF; "
    "em reais, multiplicado pela PTAX de venda aplicada.\n"
    "- Carteiras: taxa de venda como parâmetro (hipótese).\n"
    "- Câmbio e juros: PTAX e CDI desta coleção (Banco Central).\n"
    "- Dias sem coleta: lacunas declaradas, sem interpolar nem repetir o valor anterior.\n"
    "- Números sem fonte: valores marcados como hipótese."
)

# Painel da carteira (segundo adendo de 2026-11-30 ao RF-46 e ao RF-47)
ROTULO_TAXA = {
    0.0: "sem taxa de venda (0%)",
    0.15: "com taxa de venda de 15% (hipótese, validação pendente; ADR 0004)",
}
NOTA_CARTEIRAS = (
    "**Carteiras \"selado\" e \"cesta_raras\" em caixa.** Pela composição de d0 com os preços reais de "
    "17/11/2026, o selado escolhido (630687) custa R$ 1.503,95 e as 10 cartas da cesta custam de R$ 245,81 a "
    "R$ 3.477,66, todos acima do orçamento. Pela regra das unidades inteiras, \"selado\" e \"cesta_raras\" "
    "ficaram com R$ 1.000,00 em caixa, rendendo CDI, e acompanham a carteira \"cdi\". Fonte: ADR 0002, "
    "ADR 0003 e `docs/evidencias/T-44_primeira_gold.md`."
)


@st.cache_data(ttl=TTL_CACHE_S, show_spinner="Lendo a gold publicada...")
def _gold_publicada() -> dict[str, bytes]:
    return leitura.baixar_gold_publicada()


@st.cache_data(ttl=TTL_CACHE_S, show_spinner="Lendo as carteiras da turma...")
def _placar_da_turma() -> leitura.LeituraPlacar:
    return leitura.baixar_placar_da_turma()


st.set_page_config(page_title="Coleção BLK", layout="wide")
st.title("Coleção SV: Black Bolt (BLK)")
lugar_do_lancamento = st.empty()  # preenchido depois da leitura da gold (adendo de 2026-12-01 ao RF-36)
st.warning(AVISO)

try:
    con = consultas.conectar(_gold_publicada())
except Exception as erro:  # adendo de 2026-11-27 ao RF-38: so a classe do erro, nunca o texto
    st.error(f"Não foi possível ler a gold publicada: {type(erro).__name__}")
    st.stop()

# Adendo de 2026-12-01 ao RF-36: lancamento e dias ate o ultimo dia coletado, pela consulta do RF-36, sem
# depender da chave reais/dolar nem do filtro de preco minimo; sem linha de preco da colecao, nada e exibido
dias_por_data = consultas.dias_desde_o_lancamento(con, GROUP_ID)
if dias_por_data:
    ultimo_dia, dias = dias_por_data[-1]
    lancamento = ultimo_dia - timedelta(days=dias)  # data_lancamento = data - dias (RF-36)
    lugar_do_lancamento.caption(
        f"Lançada em {formato.formatar_data(lancamento)} · {formato.formatar_numero(dias, 0)} dias até o último "
        f"dia coletado ({formato.formatar_data(ultimo_dia)})"
    )

em_dolar = st.sidebar.toggle("Valores em dólar (US$)", value=False)
moeda = "usd" if em_dolar else "brl"
simbolo = "US$" if em_dolar else "R$"
minimo_usd = st.sidebar.number_input(
    "Preço mínimo em US$ no primeiro dia", min_value=0.0, value=0.0, step=1.0, format="%.2f"
)

st.subheader(f"Preço médio diário dos pares da coleção ({simbolo})")
st.caption(
    "Média só dos preços não nulos de cada dia; dia sem preço fica vazio, sem interpolar nem repetir o anterior."
)
coluna = f"Preço médio ({simbolo})"
serie = pd.DataFrame(consultas.serie_diaria(con, GROUP_ID, moeda, minimo_usd), columns=["data", coluna])
serie["data"] = pd.to_datetime(serie["data"])
serie[coluna] = serie[coluna].astype("Float64")
grafico = (
    alt.Chart(serie)
    .mark_line(point=True)
    .encode(x=alt.X("data:T", title="Data", axis=formato.eixo_datas(serie["data"])), y=alt.Y(f"{coluna}:Q", title=coluna))
)
st.altair_chart(formato.com_locale(grafico), width="stretch")
st.dataframe(
    formato.estilo_moeda(serie, [coluna], simbolo), hide_index=True, column_config={"data": coluna_data("data")}
)

# --- P1 (RF-39; segundo adendo de 2026-11-27): a ordem e sempre pela variacao em reais ---
st.header("P1 — Cartas que mais valorizaram e desvalorizaram em reais")
st.caption(
    "Cartas da coleção 24325, sem Code Card, por produto e acabamento, com preço acima de US$ 1 no primeiro "
    "dia e preço no primeiro e no último dia; ordem pela variação em reais. Desempate por produto e acabamento."
)
maiores, menores = consultas.ranking_p1(con, minimo_usd)


def _tabela_p1(linhas) -> pd.DataFrame:
    """Uma linha por par, na ordem do ranking; em dolar, sem r_brl nem os tres efeitos (RF-38)."""
    registros = []
    for posicao, l in enumerate(linhas, start=1):
        registro = {
            "Posição": posicao,
            "Imagem": l.image_url,
            "Carta": l.nome,
            "Número": l.numero,
            "Acabamento": l.acabamento,
        }
        if em_dolar:
            registro |= {
                "Preço no primeiro dia (US$)": l.usd_d0,
                "Preço no último dia (US$)": l.usd_d1,
                "Variação em dólar": l.r_usd,
            }
        else:
            registro |= {
                "Preço no primeiro dia (R$)": l.brl_d0,
                "Preço no último dia (R$)": l.brl_d1,
                "Variação em reais": l.r_brl,
                "Efeito da carta": l.efeito_carta,
                "Efeito do câmbio": l.efeito_cambio,
                "Efeito cruzado": l.efeito_cruzado,
            }
        registro["Página do produto"] = l.url
        registros.append(registro)
    return pd.DataFrame(registros)


colunas_moeda_p1 = (
    "Preço no primeiro dia (R$)", "Preço no último dia (R$)", "Preço no primeiro dia (US$)", "Preço no último dia (US$)"
)
configuracao_p1 = {
    "Imagem": st.column_config.ImageColumn("Imagem"),
    "Página do produto": st.column_config.LinkColumn("Página do produto", display_text="abrir no TCGplayer"),
    **{
        nome: st.column_config.NumberColumn(nome, format="percent")
        for nome in ("Variação em reais", "Variação em dólar", "Efeito da carta", "Efeito do câmbio", "Efeito cruzado")
    },
}
for titulo, linhas in (("Maiores valorizações", maiores), ("Maiores desvalorizações", menores)):
    st.subheader(titulo)
    if em_dolar:
        st.caption("Valores em dólar, sem a decomposição; ordem pela variação em reais.")
    if linhas:
        st.dataframe(
            formato.estilo_moeda(_tabela_p1(linhas), colunas_moeda_p1, simbolo),
            hide_index=True,
            column_config=configuracao_p1,
        )
    else:
        st.info("Nenhuma carta elegível com os filtros atuais.")

# --- P2 (RF-40; terceiro adendo de 2026-11-27): base 100 no primeiro dia da moeda escolhida ---
st.header("P2 — Selados contra cartas Double Rare em diante (base 100)")
p2 = consultas.serie_p2(con, moeda, minimo_usd)
st.caption(
    f"Coleção 24325. Selados: média do preço dos selados com preço no dia. Raras: soma do preço de um exemplar "
    f"de cada carta Double Rare, Ultra Rare, Illustration Rare, Special Illustration Rare ou Black White Rare "
    f"(acabamento de menor preço no primeiro dia), só com os exemplares com preço em todos os dias. "
    f"Base 100 no primeiro dia, em {simbolo}; em reais, o índice inclui a variação do câmbio."
)
st.caption(f"{p2.cartas_fora_sem_preco} cartas da lista ficaram fora por falta de preço em algum dia.")
for nome, sem_indice in (("Selados", p2.sem_indice_selados), ("Raras", p2.sem_indice_raras)):
    if sem_indice:
        st.warning(f"{nome} sem índice: o valor do primeiro dia é nulo ou zero.")
tabela_p2 = pd.DataFrame(
    {
        "Data": pd.to_datetime([l.data for l in p2.linhas]),
        "Selados (índice)": [l.indice_selados for l in p2.linhas],
        "Raras (índice)": [l.indice_raras for l in p2.linhas],
        f"Selados ({simbolo})": [l.selados for l in p2.linhas],
        f"Raras ({simbolo})": [l.raras for l in p2.linhas],
    }
)
for coluna_p2 in tabela_p2.columns[1:]:
    tabela_p2[coluna_p2] = tabela_p2[coluna_p2].astype("Float64")
grafico_p2 = (
    alt.Chart(tabela_p2)
    .transform_fold(["Selados (índice)", "Raras (índice)"], as_=["Série", "Índice"])
    .mark_line(point=True)
    .encode(
        x=alt.X("Data:T", title="Data", axis=formato.eixo_datas(tabela_p2["Data"])),
        y=alt.Y("Índice:Q", title=f"Índice (base 100, {simbolo})"),
        color=alt.Color("Série:N", title="Série"),
    )
)
st.altair_chart(formato.com_locale(grafico_p2), width="stretch")
st.dataframe(
    formato.estilo_moeda(
        tabela_p2,
        [f"Selados ({simbolo})", f"Raras ({simbolo})"],
        simbolo,
        numeros={"Selados (índice)": formato.CASAS_INDICE, "Raras (índice)": formato.CASAS_INDICE},
    ),
    hide_index=True,
    column_config={"Data": coluna_data("Data")},
)

# --- P3 (RF-41; quarto adendo de 2026-11-27): dia base pelo valor em reais, fixo nas duas moedas ---
st.header("P3 — Valor da coleção em base 100 por coleção da turma")
colecoes = consultas.colecoes_p3(con)
rotulo = {c.group_id: f"{c.sigla} ({c.group_id})" for c in colecoes}
sigla = {c.group_id: c.sigla for c in colecoes}
exibidas = st.multiselect(
    "Coleções exibidas",
    options=[c.group_id for c in colecoes],
    default=[c.group_id for c in colecoes if c.tem_valor_em_reais],
    format_func=lambda g: rotulo[g],
)
fora_do_padrao = [rotulo[c.group_id] for c in colecoes if not c.tem_valor_em_reais]
if fora_do_padrao:
    st.caption("Fora do padrão: " + "; ".join(f"{r}: nenhum preço em reais" for r in fora_do_padrao) + ".")
st.caption(
    "Valor no dia: soma de um exemplar de cada carta, sem Code Card (acabamento de menor preço no primeiro dia "
    "da coleção), só com os exemplares com preço em todos os dias; base 100 no primeiro dia em comum com valor "
    "em reais, o mesmo nas duas moedas. PTAX de venda na mesma base, em todos os dias de calendário."
)
if exibidas:
    p3 = consultas.serie_p3(con, moeda, minimo_usd, exibidas)
    if p3.dia_base is None:
        st.warning("Sem dia em comum com valor em reais entre " + ", ".join(rotulo[g] for g in exibidas) + "; sem índice.")
    else:
        st.caption(
            f"Dia base: {p3.dia_base:%d/%m/%Y}. Cartas fora por falta de preço em algum dia: "
            + "; ".join(f"{sigla[g]}: {n}" for g, n in p3.cartas_fora.items())
            + "."
        )
        dados_p3 = {"Dia": pd.to_datetime([l.data for l in p3.linhas])}
        for g in p3.colecoes:
            dados_p3[f"{sigla[g]} (índice)"] = [l.indices[g] for l in p3.linhas]
        dados_p3["PTAX (índice)"] = [l.indice_ptax for l in p3.linhas]
        for g in p3.colecoes:
            dados_p3[f"{sigla[g]} ({simbolo})"] = [l.valores[g] for l in p3.linhas]
        dados_p3["PTAX de venda"] = [l.ptax for l in p3.linhas]
        tabela_p3 = pd.DataFrame(dados_p3)
        for coluna_p3 in tabela_p3.columns[1:]:
            tabela_p3[coluna_p3] = tabela_p3[coluna_p3].astype("Float64")
        series_p3 = [f"{sigla[g]} (índice)" for g in p3.colecoes] + ["PTAX (índice)"]
        grafico_p3 = (
            alt.Chart(tabela_p3)
            .transform_fold(series_p3, as_=["Série", "Índice"])
            .mark_line(point=True)
            .encode(
                x=alt.X("Dia:T", title="Data", axis=formato.eixo_datas(tabela_p3["Dia"])),
                y=alt.Y("Índice:Q", title=f"Índice (base 100, {simbolo})"),
                color=alt.Color("Série:N", title="Série"),
            )
        )
        st.altair_chart(formato.com_locale(grafico_p3), width="stretch")
        st.dataframe(
            formato.estilo_moeda(
                tabela_p3,
                [f"{sigla[g]} ({simbolo})" for g in p3.colecoes],
                simbolo,
                numeros={c: formato.CASAS_INDICE for c in series_p3} | {"PTAX de venda": formato.CASAS_PTAX},
            ),
            hide_index=True,
            column_config={"Dia": coluna_data("Dia")},
        )
else:
    st.info("Nenhuma coleção selecionada.")

# --- P4 (RF-42; quinto adendo de 2026-11-27): todas as colecoes aprovadas no ultimo dia de cada uma ---
st.header("P4 — Concentração do valor por raridade")
st.caption(
    "Valor no último dia de cada coleção: soma de um exemplar de cada carta, sem Code Card (acabamento de menor "
    "preço no primeiro dia, fixo depois); a carta cujo exemplar não tem preço no último dia fica fora. Cartas até "
    "80%: da mais cara para a mais barata, até somar pelo menos 80% do valor."
)
p4 = consultas.concentracao_p4(con, moeda, minimo_usd)
for c in p4:
    if c.sem_preco_em_reais:
        st.warning(f"{c.sigla} ({c.group_id}): sem preço em reais no último dia.")
    elif not c.raridades:
        st.warning(f"{c.sigla} ({c.group_id}): total zero ou nenhuma carta com preço no último dia; sem participação.")
resumo_p4 = pd.DataFrame(
    {
        "Coleção": [f"{c.sigla} ({c.group_id})" for c in p4],
        "Último dia": [c.ultimo_dia for c in p4],
        f"Total ({simbolo})": pd.array([c.total for c in p4], dtype="Float64"),
        "Cartas com preço": [c.cartas for c in p4],
        "Cartas até 80%": pd.array([c.ate_80 for c in p4], dtype="Int64"),
        "Cartas fora por falta de preço": [c.cartas_fora for c in p4],
    }
)
raridades_p4 = pd.DataFrame(
    [
        {"Coleção": f"{c.sigla} ({c.group_id})", "Raridade": r.raridade, f"Valor ({simbolo})": r.valor,
         "Participação": r.participacao}
        for c in p4
        for r in c.raridades
    ],
    columns=["Coleção", "Raridade", f"Valor ({simbolo})", "Participação"],
)
if not raridades_p4.empty:
    grafico_p4 = (
        alt.Chart(raridades_p4)
        .mark_bar()
        .encode(
            y=alt.Y("Coleção:N", title="Coleção"),
            x=alt.X("Participação:Q", title="Participação no valor", stack="normalize", axis=alt.Axis(format="%")),
            color=alt.Color("Raridade:N", title="Raridade", scale=formato.escala_raridades(raridades_p4["Raridade"])),
            tooltip=["Coleção", "Raridade", alt.Tooltip("Participação:Q", format=".1%")],
        )
    )
    st.altair_chart(formato.com_locale(grafico_p4), width="stretch")
st.dataframe(
    formato.estilo_moeda(resumo_p4, [f"Total ({simbolo})"], simbolo),
    hide_index=True,
    column_config={"Último dia": coluna_data("Último dia")},
)
st.dataframe(
    formato.estilo_moeda(raridades_p4, [f"Valor ({simbolo})"], simbolo),
    hide_index=True,
    column_config={
        "Participação": st.column_config.NumberColumn("Participação", format="percent"),
    },
)

# --- P5 (RF-43; adendo de 2026-11-30): retorno e volatilidade na moeda escolhida ---
st.header("P5 — Retorno contra volatilidade das cartas da turma")
st.caption(
    f"Cartas das coleções aprovadas, por produto e acabamento, com preço acima de US$ 5 no primeiro dia da "
    f"coleção. Em {simbolo}: retorno diário só entre dois dias seguidos com preço nos dois (lacuna não gera "
    f"retorno); retorno acumulado do primeiro ao último dia com preço; volatilidade = desvio-padrão amostral "
    f"dos retornos diários, sem anualizar. Só cartas com pelo menos {consultas.MINIMO_RETORNOS_P5} retornos "
    f"diários (hipótese, validação pendente)."
)
p5 = consultas.retorno_volatilidade_p5(con, moeda, minimo_usd)
for c in p5.colecoes:
    if c.cartas == 0:
        st.warning(
            f"{c.sigla} ({c.group_id}): nenhuma carta com pelo menos {consultas.MINIMO_RETORNOS_P5} retornos "
            f"diários ({c.fora} fora)."
        )
st.caption(
    f"Pares fora por menos de {consultas.MINIMO_RETORNOS_P5} retornos diários ou preço zero no primeiro dia: "
    + "; ".join(f"{c.sigla}: {c.fora}" for c in p5.colecoes)
    + "."
)
tabela_p5 = pd.DataFrame(
    [
        {
            "Coleção": f"{l.sigla} ({l.group_id})",
            "Imagem": l.image_url,
            "Produto": l.nome,
            "Acabamento": l.acabamento,
            "Retorno acumulado": l.retorno_acumulado,
            "Volatilidade": l.volatilidade,
            "Retornos diários": len(l.retornos),
            "Página do produto": l.url,
        }
        for l in p5.linhas
    ],
    columns=["Coleção", "Imagem", "Produto", "Acabamento", "Retorno acumulado", "Volatilidade",
             "Retornos diários", "Página do produto"],
)
if tabela_p5.empty:
    st.info("Nenhuma carta elegível com os filtros atuais.")
else:
    grafico_p5 = (
        alt.Chart(tabela_p5)
        .mark_point(filled=True, size=80)
        .encode(
            x=alt.X("Volatilidade:Q", title=f"Volatilidade diária ({simbolo})", axis=alt.Axis(format="%")),
            y=alt.Y("Retorno acumulado:Q", title=f"Retorno acumulado ({simbolo})", axis=alt.Axis(format="%")),
            color=alt.Color("Coleção:N", title="Coleção"),
            tooltip=["Coleção", "Produto", "Acabamento",
                     alt.Tooltip("Retorno acumulado:Q", format=".1%"), alt.Tooltip("Volatilidade:Q", format=".1%")],
        )
    )
    st.altair_chart(formato.com_locale(grafico_p5), width="stretch")
    st.dataframe(
        tabela_p5,
        hide_index=True,
        column_config={
            "Imagem": st.column_config.ImageColumn("Imagem"),
            "Página do produto": st.column_config.LinkColumn("Página do produto", display_text="abrir no TCGplayer"),
            "Retorno acumulado": st.column_config.NumberColumn("Retorno acumulado", format="percent"),
            "Volatilidade": st.column_config.NumberColumn("Volatilidade", format="percent"),
        },
    )

# --- Carteiras de R$ 1.000 (RF-46, RF-47; segundo adendo de 2026-11-30): so o carteira.parquet, em reais ---
st.header("Carteiras de R$ 1.000")
st.caption(
    "Valores sempre em reais (valor_brl, a única moeda do carteira.parquet): a chave em dólar e o filtro de "
    "preço mínimo não se aplicam a este painel. Números lidos do carteira.parquet publicado, sem recalcular."
)
taxa = st.radio(
    "Taxa de venda exibida",
    options=list(TAXAS_VENDA),
    index=list(TAXAS_VENDA).index(0.15),
    format_func=ROTULO_TAXA.get,
    horizontal=True,
)
rotulo_taxa = ROTULO_TAXA[taxa]
serie_carteira = pd.DataFrame(
    [(l.data, l.carteira, l.valor_brl, l.preco_carregado) for l in consultas.serie_carteira(con, taxa)],
    columns=["Data", "Carteira", "Valor (R$)", "Preço carregado"],
)
serie_carteira["Data"] = pd.to_datetime(serie_carteira["Data"])
eixo_carteira = formato.eixo_datas(serie_carteira["Data"])
cor_carteira = alt.Color("Carteira:N", title="Carteira", sort=list(CARTEIRAS))
linhas_carteira = (
    alt.Chart(serie_carteira)
    .mark_line()
    .encode(x=alt.X("Data:T", title="Data", axis=eixo_carteira), y=alt.Y("Valor (R$):Q", title="Valor (R$)"),
            color=cor_carteira)
)
marcas_carteira = (
    alt.Chart(serie_carteira[serie_carteira["Preço carregado"]])
    .mark_point(shape="diamond", size=120, filled=True)
    .encode(
        x=alt.X("Data:T", title="Data", axis=eixo_carteira),
        y="Valor (R$):Q",
        color=cor_carteira,
        tooltip=[alt.Tooltip("Data:T", format=formato.FORMATO_DATA_EIXO), "Carteira:N",
                 alt.Tooltip("Valor (R$):Q", format=",.2f")],
    )
)
st.altair_chart(
    formato.com_locale(
        (linhas_carteira + marcas_carteira).properties(title=f"Valor das carteiras por dia (R$), {rotulo_taxa}")
    ),
    width="stretch",
)
st.caption("Losango: dia com preço carregado (algum produto sem preço no dia, avaliado pelo último preço anterior).")
st.caption(f"Valor diário por carteira (R$), {rotulo_taxa}. Preço carregado marcado na última coluna.")
st.dataframe(
    formato.estilo_moeda(serie_carteira, ["Valor (R$)"], "R$"),
    hide_index=True,
    column_config={
        "Data": coluna_data("Data"),
        "Preço carregado": st.column_config.CheckboxColumn("Preço carregado"),
    },
)
st.caption(f"Métricas do último dia por carteira, {rotulo_taxa}, como estão no carteira.parquet.")
metricas_carteira = pd.DataFrame(
    [
        {
            "Carteira": m.carteira,
            "Último dia": pd.Timestamp(m.data),
            "Valor (R$)": m.valor_brl,
            "Retorno acumulado": m.retorno_acumulado,
            "Excesso sobre o CDI": m.excesso_cdi,
            "Perda máxima": m.perda_maxima,
            "Dias com preço carregado": m.dias_preco_carregado,
        }
        for m in consultas.metricas_carteira(con, taxa)
    ],
    columns=["Carteira", "Último dia", "Valor (R$)", "Retorno acumulado", "Excesso sobre o CDI", "Perda máxima",
             "Dias com preço carregado"],
)
st.dataframe(
    formato.estilo_moeda(metricas_carteira, ["Valor (R$)"], "R$"),
    hide_index=True,
    column_config={
        "Último dia": coluna_data("Último dia"),
        **{
            nome: st.column_config.NumberColumn(nome, format="percent")
            for nome in ("Retorno acumulado", "Excesso sobre o CDI", "Perda máxima")
        },
    },
)
st.info(NOTA_CARTEIRAS)

# --- Placar da turma (RF-49; terceiro e quarto adendos de 2026-11-30): so leitura dos carteira.parquet da turma ---
st.header("Placar da turma")
st.caption(
    "Retorno acumulado de cada carteira, por coleção, no dia comparado: o dia mais recente presente na carteira "
    "desta coleção e em pelo menos uma outra carteira do contrato comum "
    "(gold_turma/carteira/group_id=<id>/carteira.parquet); carteiras sem linha nesse dia ficam fora, com aviso. "
    "Sem taxa de venda (0%) e "
    "com taxa de venda de 15% (hipótese, validação pendente; ADR 0004), como gravado em cada arquivo. "
    "A chave em dólar e o filtro de preço mínimo não se aplicam ao placar."
)
siglas = {c.group_id: c.sigla for c in consultas.colecoes_p3(con)}
try:
    leitura_placar = _placar_da_turma()
except ErroListagemSilver as erro:  # a mensagem traz so o prefixo e a classe do erro (G2)
    st.error(f"Placar indisponível: {erro}")
except Exception as erro:  # so a classe do erro, nunca o texto
    st.error(f"Placar indisponível: {type(erro).__name__}")
else:
    resultado_placar = consultas.placar(leitura_placar.arquivos, siglas)
    for aviso in [*leitura_placar.avisos, *resultado_placar.avisos]:
        st.warning(aviso)
    if resultado_placar.dia is not None:
        st.caption(f"Dia comparado: {resultado_placar.dia:%d/%m/%Y}. A linha em destaque é desta coleção.")
        coluna_com_taxa = "Retorno com taxa de 15% (hipótese, validação pendente; ADR 0004)"
        tabela_placar = pd.DataFrame(
            [
                {
                    "Coleção": f"{l.sigla} ({l.group_id})"
                    + (" — esta coleção" if l.group_id == consultas.GROUP_ID_PROPRIO else ""),
                    "Carteira": l.carteira,
                    "Retorno sem taxa (0%)": l.retorno_sem_taxa,
                    coluna_com_taxa: l.retorno_com_taxa,
                }
                for l in resultado_placar.linhas
            ],
            columns=["Coleção", "Carteira", "Retorno sem taxa (0%)", coluna_com_taxa],
        )
        for coluna_placar in ("Retorno sem taxa (0%)", coluna_com_taxa):
            tabela_placar[coluna_placar] = tabela_placar[coluna_placar].astype("Float64")
        destaque = "font-weight: bold; background-color: rgba(250, 202, 43, 0.25)"
        st.dataframe(
            tabela_placar.style.apply(
                lambda linha: [destaque if "esta coleção" in linha["Coleção"] else ""] * len(linha), axis=1
            ),
            hide_index=True,
            column_config={
                nome: st.column_config.NumberColumn(nome, format="percent")
                for nome in ("Retorno sem taxa (0%)", coluna_com_taxa)
            },
        )
con.close()
