"""T-54 (correção de apresentação): datas, moedas e cores do dashboard [RF-38, RF-42, RF-46].

Só apresentação, sem mudar consulta nem regra: datas das tabelas em DD/MM/AAAA, eixos de data sem horas,
valores em reais e em dólar, índices base 100 e PTAX de venda com vírgula decimal e ponto de milhar, e cores
sem repetição nas raridades da P4.
Gold sintética de tests/unidade/gold_sintetica.py (com dez raridades, inclusive "Black White Rare" e
"Uncommon") e um carteira.parquet com valores acima de R$ 1.000; sem rede, sem .env e sem bucket.
"""

import io
import json
import re
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
import pyarrow as pa
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from gold.carteira import CARTEIRAS
from gold.contrato import CONTRATO_CARTEIRA
from gold_sintetica import gravar_gold
from painel import formato, leitura

APP = Path(__file__).resolve().parents[2] / "dashboard" / "app.py"
DATAS = [f"2026-11-{d}" for d in range(10, 22)]
BLK = 24325
RARIDADES = ["Common", "Uncommon", "Rare", "Double Rare", "Ultra Rare", "Illustration Rare",
             "Special Illustration Rare", "Black White Rare", "ACE SPEC Rare", "Hyper Rare"]


# --- funções de formato ---


@pytest.mark.parametrize(
    ("valor", "simbolo", "esperado"),
    [
        (1234.56, "R$", "R$ 1.234,56"),
        (17.24, "US$", "US$ 17,24"),
        (1234567.891, "R$", "R$ 1.234.567,89"),
        (0.5, "R$", "R$ 0,50"),
        (-1234.5, "R$", "-R$ 1.234,50"),
        (-0.001, "US$", "US$ 0,00"),  # arredonda para zero sem sinal
        (None, "R$", ""),
        (pd.NA, "R$", ""),
        (float("nan"), "US$", ""),
    ],
)
def test_moeda_com_virgula_decimal_e_ponto_de_milhar(valor, simbolo, esperado):
    assert formato.formatar_moeda(valor, simbolo) == esperado


@pytest.mark.parametrize(
    ("valor", "casas", "esperado"),
    [
        (100.0, 2, "100,00"),
        (103.456, 2, "103,46"),
        (1234.5, 2, "1.234,50"),
        (-0.004, 2, "0,00"),
        (5.25, 4, "5,2500"),
        (5.43219, 4, "5,4322"),
        (None, 2, ""),
        (pd.NA, 4, ""),
    ],
)
def test_numero_com_virgula_decimal(valor, casas, esperado):
    assert formato.formatar_numero(valor, casas) == esperado


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        (date(2025, 7, 18), "18/07/2025"),
        (date(2026, 11, 21), "21/11/2026"),
        (pd.Timestamp("2026-01-05"), "05/01/2026"),
        (None, ""),
        (pd.NaT, ""),
    ],
)
def test_data_em_dd_mm_aaaa(valor, esperado):
    """Adendo de 2026-12-01 ao RF-36: datas da linha do lancamento em DD/MM/AAAA; nulo vira texto vazio."""
    assert formato.formatar_data(valor) == esperado


def test_cores_das_raridades_sem_repeticao():
    escala = formato.escala_raridades(RARIDADES + ["Uncommon", "(sem raridade)"])
    dominio, cores = escala.to_dict()["domain"], escala.to_dict()["range"]
    assert sorted(dominio) == sorted(set(RARIDADES + ["(sem raridade)"]))
    assert len(cores) == len(dominio) and len(set(cores)) == len(cores)
    # mais raridades do que a paleta fixa: as cores continuam distintas
    muitas = formato.escala_raridades([f"Raridade {i}" for i in range(35)]).to_dict()["range"]
    assert len(muitas) == 35 and len({c.lower() for c in muitas}) == 35


def test_eixo_de_datas_sem_horas():
    for datas in ([date(2026, 11, 17)], [date(2026, 11, d) for d in range(10, 22)],
                  pd.to_datetime(["2026-07-18", "2026-11-30"])):
        eixo = formato.eixo_datas(datas).to_dict()
        assert eixo["format"] == "%d/%m/%Y"
        assert eixo["tickCount"]["interval"] == "day" and eixo["tickCount"]["step"] >= 1
    assert formato.eixo_datas([]).to_dict()["tickCount"] == {"interval": "day", "step": 1}
    longa = formato.eixo_datas(pd.to_datetime(["2026-07-18", "2026-11-30"])).to_dict()["tickCount"]["step"]
    assert longa > 1  # periodo longo: um rotulo a cada varios dias, nunca fracao de dia


# --- página (AppTest) ---


def _gravar(diretorio):
    produtos, precos = [], []
    for i, raridade in enumerate(RARIDADES):
        pid = 1000 + i
        produtos.append((BLK, pid, f"Produto {pid}", "carta", raridade, None, None, None))
        precos += [(d, BLK, pid, "Normal", 300.0 + i * 10 + n) for n, d in enumerate(DATAS)]
    produtos.append((BLK, 2000, "Booster Box", "selado", None, None, None, None))
    precos += [(d, BLK, 2000, "Normal", 150.0) for d in DATAS]
    gold = gravar_gold(diretorio, produtos=produtos, datas=DATAS, ptax={d: 5.25 for d in DATAS}, precos=precos)
    return gold | {"carteira": _carteira(diretorio)}


def _carteira(diretorio) -> bytes:
    linhas = [
        (date.fromisoformat(d), BLK, c, 1234.56 + n, (1234.56 + n) / 1000 - 1, t, 0.0, 0.0, 0)
        for n, d in enumerate(DATAS) for c in CARTEIRAS for t in (0.0, 0.15)
    ]
    con = duckdb.connect()
    con.execute("CREATE TABLE carteira (" + ", ".join(f"{n} {t}" for n, t in CONTRATO_CARTEIRA["carteira"]) + ")")
    con.executemany(f"INSERT INTO carteira VALUES ({', '.join('?' * 9)})", linhas)
    caminho = diretorio / "carteira_formato.parquet"
    con.execute(f"COPY carteira TO '{caminho}' (FORMAT parquet)")
    con.close()
    return caminho.read_bytes()


@pytest.fixture
def app(tmp_path, monkeypatch):
    gold = _gravar(tmp_path)
    st.cache_data.clear()
    monkeypatch.setattr(leitura, "baixar_gold_publicada", lambda: gold)
    yield AppTest.from_file(str(APP), default_timeout=60)
    st.cache_data.clear()


def _config(df) -> dict:
    return json.loads(df.proto.columns or "{}")


def _exibido(df) -> pd.DataFrame | None:
    """Valores exibidos pelo Styler (None quando a tabela não usa Styler)."""
    bruto = df.proto.arrow_data.styler.display_values
    return pa.ipc.open_stream(io.BytesIO(bruto)).read_all().to_pandas() if bruto else None


def _moedas(df, simbolo) -> list[str]:
    return [c for c in df.value.columns if c.endswith(f"({simbolo})") and pd.api.types.is_numeric_dtype(df.value[c])]


@pytest.mark.parametrize("em_dolar", [False, True])
def test_datas_das_tabelas_so_com_o_dia(app, em_dolar):
    at = app.run()
    if em_dolar:
        at = at.sidebar.toggle[0].set_value(True).run()
    assert not at.exception
    vistas = 0
    for df in at.dataframe:
        for coluna in df.value.columns:
            serie = df.value[coluna].dropna()
            e_data = coluna in {"data", "Data", "Dia", "Último dia"} or pd.api.types.is_datetime64_any_dtype(
                df.value[coluna]
            ) or (len(serie) and all(isinstance(v, date) for v in serie))
            if e_data:
                vistas += 1
                tipo = _config(df).get(coluna, {}).get("type_config", {})
                assert tipo == {"type": "date", "format": "DD/MM/YYYY"}, (coluna, _config(df).get(coluna))
    assert vistas == 6  # serie diaria, P2, P3, resumo da P4 e as duas tabelas das carteiras


@pytest.mark.parametrize(("em_dolar", "simbolo"), [(False, "R$"), (True, "US$")])
def test_valores_em_moeda_com_virgula_decimal(app, em_dolar, simbolo):
    at = app.run()
    if em_dolar:
        at = at.sidebar.toggle[0].set_value(True).run()
    assert not at.exception
    vistas = 0
    for df in at.dataframe:
        # as carteiras ficam em reais nas duas posições da chave
        moedas = {c: simbolo for c in _moedas(df, simbolo)} | {c: "R$" for c in _moedas(df, "R$")}
        for coluna, sim in moedas.items():
            padrao = re.compile(rf"^-?{re.escape(sim)} \d{{1,3}}(\.\d{{3}})*,\d{{2}}$")
            vistas += 1
            assert "format" not in _config(df).get(coluna, {}).get("type_config", {}), coluna
            exibido = _exibido(df)
            assert exibido is not None, coluna
            valores = [v for v in exibido[coluna] if v]
            assert valores, coluna
            for texto in valores:
                assert padrao.match(texto), (coluna, texto)
    # serie diaria (1), P1 (2 tabelas x 2 colunas), P2 (2), P3 (1), P4 (2) e carteiras (2, sempre em reais)
    assert vistas == 12
    # milhar com ponto: o selado vale US$ 150 x 5,25 = R$ 787,50; as raras somadas passam de R$ 1.000
    textos = [v for df in at.dataframe if _exibido(df) is not None for c in _exibido(df).columns
              for v in _exibido(df)[c] if isinstance(v, str)]
    assert any(re.search(r"\d\.\d{3},\d{2}$", t) for t in textos)


@pytest.mark.parametrize("em_dolar", [False, True])
def test_indices_e_ptax_com_virgula_decimal(app, em_dolar):
    at = app.run()
    if em_dolar:
        at = at.sidebar.toggle[0].set_value(True).run()
    assert not at.exception
    casas = {}
    for df in at.dataframe:
        colunas = [c for c in df.value.columns if c.endswith("(índice)") or c == "PTAX de venda"]
        exibido = _exibido(df) if colunas else None
        for coluna in colunas:
            n = 4 if coluna == "PTAX de venda" else 2
            casas[coluna] = n
            assert exibido is not None, coluna
            valores = [v for v in exibido[coluna] if v]
            assert valores, coluna
            for texto in valores:
                assert re.fullmatch(rf"-?\d{{1,3}}(\.\d{{3}})*,\d{{{n}}}", texto), (coluna, texto)
    # P2: selados e raras; P3: a colecao, a PTAX em indice e a PTAX de venda
    assert casas == {"Selados (índice)": 2, "Raras (índice)": 2, "BLK (índice)": 2, "PTAX (índice)": 2,
                     "PTAX de venda": 4}
    textos = [v for df in at.dataframe if _exibido(df) is not None for v in _exibido(df).get("PTAX de venda", [])]
    assert "5,2500" in textos and "100,00" in [v for df in at.dataframe if _exibido(df) is not None
                                               for v in _exibido(df).get("PTAX (índice)", [])]


def test_eixos_de_data_sem_horas(app):
    at = app.run()
    assert not at.exception
    temporais = 0
    for grafico in at.get("vega_lite_chart"):
        spec = json.loads(grafico.proto.spec)
        for camada in [spec, *spec.get("layer", [])]:
            x = camada.get("encoding", {}).get("x", {})
            if x.get("type") == "temporal":
                temporais += 1
                assert x["axis"]["format"] == "%d/%m/%Y", x
                assert x["axis"]["tickCount"]["interval"] == "day", x
        assert spec.get("config", {}).get("locale", {}).get("number", {}).get("decimal") == ",", spec.get("config")
    assert temporais >= 4  # serie diaria, P2, P3 e carteiras


def test_cores_da_p4_sem_repeticao(app):
    at = app.run()
    assert not at.exception
    (spec,) = [json.loads(g.proto.spec) for g in at.get("vega_lite_chart") if '"Raridade"' in g.proto.spec]
    escala = spec["encoding"]["color"]["scale"]
    assert {"Black White Rare", "Uncommon"} <= set(escala["domain"])
    assert len(escala["range"]) == len(escala["domain"]) == len(set(escala["range"]))
