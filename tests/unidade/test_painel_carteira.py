"""T-52: painel da carteira [RF-46, RF-47; segundo adendo de 2026-11-30].

O painel so le o carteira.parquet publicado (RF-48) e exibe o que ele traz, sem recalcular a carteira:
valor das cinco carteiras por dia, metricas do ultimo dia, marca do dia com preco carregado (quando
dias_preco_carregado aumenta em relacao ao dia anterior da mesma carteira e taxa_venda, ou e maior que zero
em d0), seletor da taxa_venda com 15% como padrao, sempre em reais, e a nota fixa sobre "selado" e
"cesta_raras" em caixa. Carteira sintetica gravada com os tipos de gold.contrato.CONTRATO_CARTEIRA; sem
rede, sem .env e sem bucket.
"""

import io
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import duckdb
import pandas as pd
import pyarrow as pa
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from gold.contrato import CHAVE_CARTEIRA, CONTRATO_CARTEIRA, CONTRATO_GOLD
from gold.parquet import chave_gold
from gold_sintetica import gravar_gold
from painel import consultas, leitura

RAIZ = Path(__file__).resolve().parents[2]
APP = RAIZ / "dashboard" / "app.py"
CARTEIRAS = ("selado", "cesta_raras", "propria", "dolar", "cdi")  # regra F: ordem de apresentacao
DIAS = [date(2026, 11, d) for d in (17, 18, 19, 20, 21)]
D0, ULTIMO = DIAS[0], DIAS[-1]

# Valor em reais por (carteira, taxa_venda), de 17/11 a 21/11; "selado" e "cesta_raras" acompanham o cdi
CDI = [1000.0, 1000.4, 1000.8, 1001.2, 1001.6]
VALORES = {
    ("selado", 0.0): CDI, ("selado", 0.15): CDI,
    ("cesta_raras", 0.0): CDI, ("cesta_raras", 0.15): CDI,
    ("propria", 0.0): [1000.0, 1010.0, 990.0, 990.0, 1020.0],
    ("propria", 0.15): [850.0, 858.5, 841.5, 841.5, 867.0],
    ("dolar", 0.0): [1000.0, 995.0, 1005.0, 1005.0, 1012.0], ("dolar", 0.15): [1000.0, 995.0, 1005.0, 1005.0, 1012.0],
    ("cdi", 0.0): CDI, ("cdi", 0.15): CDI,
}
# dias_preco_carregado acumulado (RF-47, terceiro adendo de 2026-11-26)
# propria 0%: aumenta so em 20/11; propria 15%: ja e 1 em d0 e aumenta em 20/11; as outras ficam em zero
CARREGADOS = {("propria", 0.0): [0, 0, 0, 1, 1], ("propria", 0.15): [1, 1, 1, 2, 2]}
# Metricas de proposito diferentes de qualquer conta (o painel so mostra o que o Parquet traz)
METRICA_PROPRIA_15 = {"retorno_acumulado": -0.133, "excesso_cdi": -0.1346, "perda_maxima": -0.0189}


def _linhas_carteira() -> list[tuple]:
    linhas = []
    for (carteira, taxa), valores in VALORES.items():
        carregados = CARREGADOS.get((carteira, taxa), [0] * len(DIAS))
        topo = 0.0
        for dia, valor, dias_carregados in zip(DIAS, valores, carregados):
            topo = max(topo, valor)
            retorno = valor / 1000 - 1
            excesso = retorno - (CDI[DIAS.index(dia)] / 1000 - 1)
            linha = {"retorno_acumulado": retorno, "excesso_cdi": excesso, "perda_maxima": valor / topo - 1}
            if (carteira, taxa) == ("propria", 0.15) and dia == ULTIMO:
                linha = METRICA_PROPRIA_15
            linhas.append((dia, 24325, carteira, valor, linha["retorno_acumulado"], taxa, linha["excesso_cdi"],
                           linha["perda_maxima"], dias_carregados))
    return linhas


def _gravar_carteira(diretorio: Path, linhas: list[tuple]) -> bytes:
    con = duckdb.connect()
    colunas = ", ".join(f"{nome} {tipo}" for nome, tipo in CONTRATO_CARTEIRA["carteira"])
    con.execute(f"CREATE TABLE carteira ({colunas})")
    con.executemany(f"INSERT INTO carteira VALUES ({', '.join('?' * 9)})", linhas)
    caminho = Path(diretorio) / "carteira.parquet"
    con.execute(f"COPY (SELECT * FROM carteira ORDER BY data, carteira, taxa_venda) TO '{caminho}' (FORMAT parquet)")
    con.close()
    return caminho.read_bytes()


@pytest.fixture
def gold(tmp_path) -> dict[str, bytes]:
    datas = [d.isoformat() for d in DIAS]
    precos = [(d, 24325, 1, "Normal", 10.0) for d in datas]
    base = gravar_gold(tmp_path, produtos=[(24325, 1, "Carta 1", "carta", "Rare", None, None, None)], datas=datas,
                       ptax={d: 5.0 for d in datas}, precos=precos)
    return base | {"carteira": _gravar_carteira(tmp_path, _linhas_carteira())}


@pytest.fixture
def con(gold):
    conexao = consultas.conectar(gold)
    yield conexao
    conexao.close()


@pytest.fixture
def app(gold, monkeypatch):
    st.cache_data.clear()
    monkeypatch.setattr(leitura, "baixar_gold_publicada", lambda: gold)
    yield AppTest.from_file(str(APP), default_timeout=60)
    st.cache_data.clear()


def _tabela(at, coluna: str) -> pd.DataFrame:
    (df,) = [d.value for d in at.dataframe if coluna in d.value.columns]
    return df


def _diaria(at) -> pd.DataFrame:
    df = _tabela(at, "Preço carregado").copy()
    df["Data"] = [pd.Timestamp(d).date() for d in df["Data"]]
    return df


def _grafico_carteira(at) -> tuple[dict, list[pd.DataFrame]]:
    """Spec e dados do grafico das carteiras (o unico com o campo "Carteira")."""
    graficos = [g.proto for g in at.get("vega_lite_chart") if '"Carteira"' in g.proto.spec]
    assert len(graficos) == 1, len(graficos)
    (proto,) = graficos
    dados = [pa.ipc.open_stream(io.BytesIO(d.data.data)).read_all().to_pandas() for d in proto.datasets]
    return json.loads(proto.spec), dados


# --- leitura do carteira.parquet (regra A) [RF-46, RF-48, RNF-06] ---


class _S3SoLeitura:
    def __init__(self, objetos: dict[str, bytes]):
        self.objetos = objetos
        self.chamadas: list[tuple[str, str]] = []

    def get_object(self, Bucket, Key):
        self.chamadas.append(("get_object", Key))
        corpo = self.objetos[Key]
        return {"Body": type("Corpo", (), {"read": lambda self: corpo})()}

    def _proibido(self, *args, **kwargs):
        raise AssertionError("o painel so le com get_object")

    put_object = delete_object = copy_object = list_objects_v2 = _proibido


def test_leitura_da_carteira_so_com_get(gold, monkeypatch):
    objetos = {chave_gold(t): gold[t] for t in CONTRATO_GOLD} | {CHAVE_CARTEIRA: gold["carteira"]}
    s3 = _S3SoLeitura(objetos)
    assert leitura.ler_carteira(s3, "tcg") == gold["carteira"]
    assert s3.chamadas == [("get_object", CHAVE_CARTEIRA)]

    # baixar_gold_publicada: as seis tabelas da gold mais "carteira", na mesma leitura (sem .env nem bucket)
    s3 = _S3SoLeitura(objetos)
    monkeypatch.setattr(leitura, "carregar_env_local", lambda: None)
    monkeypatch.setattr(leitura, "carregar_config", lambda: SimpleNamespace(bucket="tcg"))
    monkeypatch.setattr(leitura, "criar_cliente_s3", lambda config: s3)
    assert leitura.baixar_gold_publicada() == gold
    assert sorted(s3.chamadas) == sorted(
        [("get_object", chave_gold(t)) for t in CONTRATO_GOLD] + [("get_object", CHAVE_CARTEIRA)]
    )
    for fonte in [*(RAIZ / "src" / "painel").glob("*.py"), APP]:
        texto = fonte.read_text(encoding="utf-8")
        assert not re.search(r"put_object|delete_object|copy_object|upload_|\.copy\(", texto), fonte
        assert not re.search(r"from gold\.carteira import .*(valores_diarios|metricas|compor_carteiras)", texto), fonte


# --- consultas puras [RF-46, RF-47] ---


def test_marca_so_no_dia_em_que_a_contagem_aumenta(con):
    sem_taxa = {(l.data, l.carteira): l.preco_carregado for l in consultas.serie_carteira(con, 0.0)}
    assert [d for (d, c), m in sem_taxa.items() if m] == [date(2026, 11, 20)]  # 0,0,0,1,1: so em 20/11
    assert {c for (d, c), m in sem_taxa.items() if m} == {"propria"}
    com_taxa = {(l.data, l.carteira): l.preco_carregado for l in consultas.serie_carteira(con, 0.15)}
    # 1,1,1,2,2: em d0 (maior que zero) e em 20/11; 18/11 e 21/11, com a contagem igual, sem marca
    assert sorted(d for (d, c), m in com_taxa.items() if m) == [D0, date(2026, 11, 20)]
    assert all(c == "propria" for (d, c), m in com_taxa.items() if m)


def test_series_das_cinco_carteiras_com_e_sem_taxa(con, app):
    for taxa in (0.0, 0.15):
        serie = consultas.serie_carteira(con, taxa)
        assert [(l.data, l.carteira) for l in serie] == [(d, c) for d in DIAS for c in CARTEIRAS]
        for l in serie:
            assert l.valor_brl == pytest.approx(VALORES[(l.carteira, taxa)][DIAS.index(l.data)])

    at = app.run()
    assert not at.exception
    for rotulo, taxa in ((None, 0.15), ("sem taxa de venda (0%)", 0.0)):
        if rotulo:
            (seletor,) = [r for r in at.radio if r.label.startswith("Taxa de venda")]
            at = seletor.set_value(taxa).run()
            assert not at.exception
        df = _diaria(at)
        assert len(df) == len(DIAS) * len(CARTEIRAS)
        assert list(dict.fromkeys(df["Carteira"])) == list(CARTEIRAS)
        for _, linha in df.iterrows():
            assert linha["Valor (R$)"] == pytest.approx(VALORES[(linha["Carteira"], taxa)][DIAS.index(linha["Data"])])
        spec, dados = _grafico_carteira(at)
        linhas = max(dados, key=len)
        assert len(linhas) == len(DIAS) * len(CARTEIRAS)  # uma linha por carteira, de d0 ao ultimo dia
        assert set(linhas["Carteira"]) == set(CARTEIRAS)
        assert sorted(pd.to_datetime(linhas["Data"]).dt.date.unique()) == DIAS


def test_metricas_exibidas(con, app):
    for taxa in (0.0, 0.15):
        metricas = consultas.metricas_carteira(con, taxa)
        assert [m.carteira for m in metricas] == list(CARTEIRAS)
        esperado = con.execute(
            "SELECT carteira, valor_brl, retorno_acumulado, excesso_cdi, perda_maxima, dias_preco_carregado "
            "FROM carteira WHERE data = ? AND taxa_venda = ?", [ULTIMO, taxa]
        ).fetchall()
        esperado = {linha[0]: linha[1:] for linha in esperado}
        for m in metricas:
            assert m.data == ULTIMO
            assert (m.valor_brl, m.retorno_acumulado, m.excesso_cdi, m.perda_maxima, m.dias_preco_carregado) == \
                esperado[m.carteira]
    propria = {m.carteira: m for m in consultas.metricas_carteira(con, 0.15)}["propria"]
    assert propria.retorno_acumulado == METRICA_PROPRIA_15["retorno_acumulado"]  # o valor do Parquet, sem conta
    assert propria.dias_preco_carregado == 2

    at = app.run()
    assert not at.exception
    df = _tabela(at, "Excesso sobre o CDI")
    assert list(df["Carteira"]) == list(CARTEIRAS)
    linha = df[df["Carteira"] == "propria"].iloc[0]
    assert linha["Valor (R$)"] == pytest.approx(867.0)
    assert linha["Retorno acumulado"] == pytest.approx(METRICA_PROPRIA_15["retorno_acumulado"])
    assert linha["Excesso sobre o CDI"] == pytest.approx(METRICA_PROPRIA_15["excesso_cdi"])
    assert linha["Perda máxima"] == pytest.approx(METRICA_PROPRIA_15["perda_maxima"])
    assert linha["Dias com preço carregado"] == 2
    assert pd.Timestamp(linha["Último dia"]).date() == ULTIMO


# --- pagina (AppTest) [RF-46, RF-47] ---


def test_dias_com_preco_carregado_marcados(app):
    at = app.run()
    assert not at.exception
    df = _diaria(at)  # padrao 15%: propria em d0 e em 20/11
    marcados = sorted((l["Data"], l["Carteira"]) for _, l in df.iterrows() if l["Preço carregado"])
    assert marcados == [(D0, "propria"), (date(2026, 11, 20), "propria")]
    _, dados = _grafico_carteira(at)
    pontos = [d for d in dados if len(d) < len(DIAS) * len(CARTEIRAS)]
    assert len(pontos) == 1  # camada so com os dias marcados, sobre a linha da carteira
    assert sorted(zip(pd.to_datetime(pontos[0]["Data"]).dt.date, pontos[0]["Carteira"])) == marcados
    assert list(pontos[0]["Valor (R$)"]) == pytest.approx([850.0, 841.5])

    (seletor,) = [r for r in at.radio if r.label.startswith("Taxa de venda")]
    at = seletor.set_value(0.0).run()
    df = _diaria(at)
    assert [(l["Data"], l["Carteira"]) for _, l in df.iterrows() if l["Preço carregado"]] == \
        [(date(2026, 11, 20), "propria")]


def test_escolha_da_taxa_visivel(app):
    at = app.run()
    assert not at.exception
    (seletor,) = [r for r in at.radio if r.label.startswith("Taxa de venda")]
    assert seletor.value == 0.15  # padrao: 15% (ADR 0004)
    com_taxa = "com taxa de venda de 15% (hipótese, validação pendente; ADR 0004)"
    assert seletor.format_func(0.15) == com_taxa
    assert seletor.format_func(0.0) == "sem taxa de venda (0%)"
    spec, _ = _grafico_carteira(at)
    assert com_taxa in json.dumps(spec, ensure_ascii=False)  # no titulo do grafico
    assert com_taxa in " ".join(str(c.value) for c in at.caption)  # na legenda das tabelas

    at = seletor.set_value(0.0).run()
    spec, _ = _grafico_carteira(at)
    assert "sem taxa de venda (0%)" in json.dumps(spec, ensure_ascii=False)
    assert "sem taxa de venda (0%)" in " ".join(str(c.value) for c in at.caption)


def test_nota_selado_e_cesta_raras_em_caixa(app):
    at = app.run()
    assert not at.exception
    nota = " ".join(str(i.value) for i in at.info)
    for trecho in ("630687", "R$ 1.503,95", "R$ 245,81", "R$ 3.477,66", "unidades inteiras", "R$ 1.000,00 em caixa",
                   "CDI", '"selado"', '"cesta_raras"', "ADR 0002", "ADR 0003", "T-44_primeira_gold.md"):
        assert trecho in nota, trecho
    legendas = " ".join(str(c.value) for c in at.caption)
    assert "sempre em reais" in legendas
    assert "chave em dólar" in legendas and "filtro de preço mínimo" in legendas and "não se aplicam" in legendas

    # regra B: a chave em dolar e o filtro de preco minimo nao mudam o painel da carteira
    antes = _diaria(at)
    at.toggle[0].set_value(True)
    at.number_input[0].set_value(100.0)
    at = at.run()
    assert not at.exception
    pd.testing.assert_frame_equal(_diaria(at), antes)
