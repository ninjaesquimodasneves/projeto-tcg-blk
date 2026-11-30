"""T-51: P5, retorno contra volatilidade das cartas da turma [RF-38, RF-43].

Inclui o adendo de 2026-11-30 ao RF-43 (moeda escolhida; retorno simples e acumulado do primeiro ao ultimo dia
com preco; desvio-padrao amostral; preco zero; contagem dos pares fora e aviso por colecao sem carta). O Code
Card nao sai da P5 (o RF-38 o tira so de P1, P3 e P4). Gold sintetica de tests/unidade/gold_sintetica.py;
sem rede e sem bucket.
- PTAX so a partir de 17/11 (antes, preco em reais nulo, risco da ADR 0001).
- 24325 (BLK): 17/11 a 25/11, sem nenhuma linha em 20/11 (lacuna). 24269 (DRI): 12/11 a 19/11.
"""

import json
import math
from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from gold_sintetica import gravar_gold
from painel import consultas, leitura

APP = Path(__file__).resolve().parents[2] / "dashboard" / "app.py"
DATAS = [f"2026-11-{d}" for d in range(12, 26)]
PTAX = {f"2026-11-{d}": None for d in range(12, 17)} | {
    "2026-11-17": 5.0, "2026-11-18": 5.2, "2026-11-19": 5.3, "2026-11-20": 5.3, "2026-11-21": 5.5,
    "2026-11-22": 5.5, "2026-11-23": 5.4, "2026-11-24": 5.6, "2026-11-25": 5.7,
}
COLECOES = [
    (24325, "SV: Black Bolt", "BLK", "2025-07-18", "Gabriel_Cabral", "SV"),
    (24269, "SV10: Destined Rivals", "DRI", "2025-05-30", "Colega", "SV"),
]
BLK, DRI = 24325, 24269
DIAS_BLK = (17, 18, 19, 21, 22, 23, 24, 25)  # 20/11 sem nenhuma linha


def _constante(valor, dias=DIAS_BLK):
    return {d: valor for d in dias}


# (group_id, product_id, tipo, raridade, {acabamento: {dia: preco em US$}})
PRODUTOS = [
    # caso conferido a mao: retornos 0,1; -0,1; (lacuna 19 -> 21); 0,1; -0,1; 0; 0,1
    (BLK, 1001, "carta", "Rare",
     {"Normal": {17: 10.0, 18: 11.0, 19: 9.9, 21: 10.0, 22: 11.0, 23: 9.9, 24: 9.9, 25: 10.89}}),
    # nulo em 22/11: so 4 retornos (17-18, 18-19, 23-24, 24-25), fora
    (BLK, 1002, "carta", "Rare", {"Normal": _constante(20.0) | {22: None}}),
    # sem linha em 25/11: 5 retornos, entra
    (BLK, 1003, "carta", "Ultra Rare", {"Holofoil": {d: 20.0 for d in DIAS_BLK if d != 25}}),
    (BLK, 1004, "carta", "Rare", {"Normal": _constante(50.0) | {17: 4.99}}),  # US$ 4,99 no primeiro dia
    (BLK, 1005, "carta", "Code Card", {"Normal": _constante(6.0)}),  # Code Card fica na P5 (RF-38)
    (BLK, 1006, "carta", "Rare", {"Normal": _constante(5.0)}),  # US$ 5,00 nao e "acima de US$ 5"
    (BLK, 1007, "selado", None, {"Normal": _constante(100.0)}),  # selado nao e carta
    (BLK, 1008, "carta", "Rare", {"Normal": {d: 30.0 for d in DIAS_BLK if d != 17}}),  # sem linha no primeiro dia
    # DRI comeca em 12/11; em reais so tem preco de 17/11 a 19/11 (2 retornos)
    (DRI, 3001, "carta", "Rare",
     {"Normal": {12: 30.0, 13: 33.0, 14: 30.0, 15: 30.0, 16: 30.0, 17: 30.0, 18: 30.0, 19: 36.0}}),
    (DRI, 3002, "carta", "Rare", {"Normal": {d: 50.0 for d in range(13, 20)} | {12: 4.0}}),  # US$ 4 no 1o dia
    (DRI, 3003, "carta", "Rare", {"Normal": {d: 50.0 for d in range(13, 20)}}),  # sem linha em 12/11
]


def _gravar(diretorio, produtos=PRODUTOS, ptax=PTAX):
    dim, precos = [], []
    for g, pid, tipo, raridade, acabamentos in produtos:
        dim.append((g, pid, f"Produto {pid}", tipo, raridade, None,
                    f"https://img.exemplo/{pid}.jpg", f"https://www.tcgplayer.com/product/{pid}"))
        for acabamento, por_dia in acabamentos.items():
            precos += [(f"2026-11-{d}", g, pid, acabamento, v) for d, v in por_dia.items()]
    return gravar_gold(diretorio, produtos=dim, datas=DATAS, ptax=ptax, precos=precos, colecoes=COLECOES)


@pytest.fixture
def gold(tmp_path):
    return _gravar(tmp_path)


@pytest.fixture
def con(gold):
    conexao = consultas.conectar(gold)
    yield conexao
    conexao.close()


def _por_par(resultado):
    return {(l.group_id, l.product_id, l.acabamento): l for l in resultado.linhas}


def _colecoes(resultado):
    return {c.group_id: c for c in resultado.colecoes}


# --- consulta pura [RF-43; adendo de 2026-11-30] ---


def test_desvio_padrao_conferido_a_mao(con):
    linha = _por_par(consultas.retorno_volatilidade_p5(con, "usd"))[(BLK, 1001, "Normal")]
    assert linha.retornos == pytest.approx((0.1, -0.1, 0.1, -0.1, 0.0, 0.1))
    # a mao: soma = 0,1; soma dos quadrados = 0,05; SQ = 0,05 - 0,1^2/6 = 0,29/6; amostral = SQ/5 = 0,29/30
    assert linha.volatilidade == pytest.approx(math.sqrt(0.29 / 30))
    assert linha.volatilidade == pytest.approx(0.0983192, abs=1e-7)


def test_lacuna_sem_retorno(con):
    linha = _por_par(consultas.retorno_volatilidade_p5(con, "usd"))[(BLK, 1001, "Normal")]
    assert len(linha.retornos) == 6  # 8 dias com preco, 19/11 -> 21/11 nao vira retorno
    assert all(abs(r - (10.0 / 9.9 - 1)) > 1e-9 for r in linha.retornos)
    # 1003 sem linha no ultimo dia: 5 retornos, sem preencher 25/11
    assert len(_por_par(consultas.retorno_volatilidade_p5(con, "usd"))[(BLK, 1003, "Holofoil")].retornos) == 5


def test_carta_com_4_retornos_fora(con):
    for moeda in ("usd", "brl"):
        resultado = consultas.retorno_volatilidade_p5(con, moeda)
        assert (BLK, 1002, "Normal") not in _por_par(resultado)
        assert (BLK, 1003, "Holofoil") in _por_par(resultado)  # 5 retornos: entra


def test_carta_de_4_99_fora(con):
    pares = _por_par(consultas.retorno_volatilidade_p5(con, "usd"))
    assert (BLK, 1004, "Normal") not in pares
    assert (BLK, 1006, "Normal") not in pares  # US$ 5,00: nao e acima de US$ 5


def test_so_acima_de_5_no_primeiro_dia_de_cada_colecao(con):
    pares = set(_por_par(consultas.retorno_volatilidade_p5(con, "usd")))
    assert pares == {
        (BLK, 1001, "Normal"), (BLK, 1003, "Holofoil"), (BLK, 1005, "Normal"),  # Code Card de US$ 6 entra
        (DRI, 3001, "Normal"),
    }
    # 1007 selado; 1008 e 3003 sem linha no primeiro dia da propria colecao; 3002 com US$ 4 em 12/11


def test_retorno_acumulado_do_primeiro_ao_ultimo_dia_com_preco(con):
    usd = _por_par(consultas.retorno_volatilidade_p5(con, "usd"))
    assert usd[(BLK, 1001, "Normal")].retorno_acumulado == pytest.approx(10.89 / 10.0 - 1)
    assert usd[(BLK, 1003, "Holofoil")].retorno_acumulado == pytest.approx(0.0)  # 17/11 a 24/11
    assert usd[(DRI, 3001, "Normal")].retorno_acumulado == pytest.approx(36.0 / 30.0 - 1)
    brl = _por_par(consultas.retorno_volatilidade_p5(con, "brl"))
    assert brl[(BLK, 1001, "Normal")].retorno_acumulado == pytest.approx(10.89 * 5.7 / (10.0 * 5.0) - 1)
    assert brl[(BLK, 1003, "Holofoil")].retorno_acumulado == pytest.approx(5.6 / 5.0 - 1)
    assert brl[(BLK, 1001, "Normal")].retornos[0] == pytest.approx(11.0 * 5.2 / (10.0 * 5.0) - 1)


def test_colega_antes_de_17_11_sem_retorno_em_reais(con):
    usd = _por_par(consultas.retorno_volatilidade_p5(con, "usd"))
    assert len(usd[(DRI, 3001, "Normal")].retornos) == 7  # 12/11 a 19/11 em dolar
    brl = consultas.retorno_volatilidade_p5(con, "brl")
    assert all(l.group_id != DRI for l in brl.linhas)  # em reais, so 17/11 a 19/11: 2 retornos
    assert _colecoes(brl)[DRI].cartas == 0 and _colecoes(brl)[DRI].fora == 1


def test_preco_zero_sem_divisao_por_zero(tmp_path):
    ptax = PTAX | {"2026-11-17": None}  # em reais, o primeiro dia com preco e 18/11, com zero
    # sem lacuna em 20/11: em reais, 6 retornos de 19/11 a 25/11, fora so pelo zero no primeiro dia com preco
    produtos = [(BLK, 2001, "carta", "Rare", {"Normal": {d: 10.0 for d in range(17, 26)} | {18: 0.0}})]
    con = consultas.conectar(_gravar(tmp_path, produtos, ptax))
    try:
        usd = consultas.retorno_volatilidade_p5(con, "usd")
        brl = consultas.retorno_volatilidade_p5(con, "brl")
    finally:
        con.close()
    (linha,) = usd.linhas
    # 17 -> 18: zero no dia atual, -100%; 18 -> 19: zero no dia anterior, sem retorno; 19 a 25: 6 retornos
    assert linha.retornos == pytest.approx((-1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
    assert linha.retorno_acumulado == pytest.approx(0.0)
    assert all(math.isfinite(r) for r in linha.retornos)
    assert brl.linhas == []  # zero no primeiro dia com preco: sem retorno acumulado, fora
    assert _colecoes(brl)[BLK].fora == 1


def test_filtro_de_preco_minimo(con):
    resultado = consultas.retorno_volatilidade_p5(con, "usd", minimo_usd=10.0)
    assert set(_por_par(resultado)) == {(BLK, 1001, "Normal"), (BLK, 1003, "Holofoil"), (DRI, 3001, "Normal")}
    resultado = consultas.retorno_volatilidade_p5(con, "usd", minimo_usd=15.0)
    assert set(_por_par(resultado)) == {(BLK, 1003, "Holofoil"), (DRI, 3001, "Normal")}
    assert _colecoes(resultado)[BLK].fora == 1  # 1002 (US$ 20, 4 retornos); 1001 e 1005 sairam pelo filtro


def test_contagem_e_aviso_por_colecao(con, app):
    usd = _colecoes(consultas.retorno_volatilidade_p5(con, "usd"))
    assert (usd[BLK].cartas, usd[BLK].fora) == (3, 1)  # 1002 fora; 1004, 1006, 1007, 1008 nao contam
    assert (usd[DRI].cartas, usd[DRI].fora) == (1, 0)
    at = app.run()
    assert not at.exception
    avisos = " ".join(str(w.value) for w in at.warning)
    assert "DRI (24269): nenhuma carta com pelo menos 5 retornos diários" in avisos
    legendas = " ".join(str(c.value) for c in at.caption)
    assert "Pares fora por menos de 5 retornos diários ou preço zero no primeiro dia: BLK: 1; DRI: 1." in legendas


# --- pagina (AppTest) [RF-38, RF-43] ---


@pytest.fixture
def app(gold, monkeypatch):
    st.cache_data.clear()
    monkeypatch.setattr(leitura, "baixar_gold_publicada", lambda: gold)
    yield AppTest.from_file(str(APP), default_timeout=60)
    st.cache_data.clear()


def _tabela_p5(at) -> pd.DataFrame:
    (df,) = [d.value for d in at.dataframe if "Volatilidade" in d.value.columns]
    return df


def _dispersao(at) -> dict:
    graficos = [json.loads(g.proto.spec) for g in at.get("vega_lite_chart")]
    (spec,) = [g for g in graficos if g.get("mark", {}).get("type") == "point"]
    return spec


def test_dispersao_uma_cor_por_colecao(app):
    at = app.run()
    assert not at.exception
    at = at.toggle[0].set_value(True).run()  # em dolar, as duas colecoes tem cartas
    assert not at.exception
    spec = _dispersao(at)
    assert spec["encoding"]["color"]["field"] == "Coleção"
    assert spec["encoding"]["x"]["field"] == "Volatilidade"
    assert spec["encoding"]["y"]["field"] == "Retorno acumulado"
    df = _tabela_p5(at)
    assert set(df["Coleção"]) == {"BLK (24325)", "DRI (24269)"}
    # regra 8 (apresentacao): retorno acumulado decrescente, desempate por group_id, product_id e acabamento
    assert list(df["Produto"]) == ["Produto 3001", "Produto 1001", "Produto 1003", "Produto 1005"]


def test_carta_citada_com_imagem_e_link(app):
    at = app.run()
    assert not at.exception
    df = _tabela_p5(at)
    assert len(df) == 3  # em reais, so a BLK
    for _, linha in df.iterrows():
        pid = int(linha["Produto"].split()[-1])
        assert linha["Imagem"] == f"https://img.exemplo/{pid}.jpg"
        assert linha["Página do produto"] == f"https://www.tcgplayer.com/product/{pid}"
