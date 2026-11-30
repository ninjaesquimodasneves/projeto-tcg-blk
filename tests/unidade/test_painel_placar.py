"""T-53: placar da turma [RF-27, RF-49; terceiro adendo de 2026-11-30 ao RF-49].

Carteiras sinteticas de tres group_id gravadas em Parquet local, cada uma no caminho que espelha a chave
gold_turma/carteira/group_id=<id>/carteira.parquet; sem rede, sem .env e sem bucket.
- 24325 (BLK): 17/11 a 21/11, contrato comum mais as tres extras desta colecao.
- 24269 (DRI): 17/11 a 20/11 (ultimo dia em comum = 20/11), contrato comum mais uma coluna extra propria.
- 24380 (XYZ): taxa_venda FLOAT, fora do contrato.
- 23237 (MEW): 17/11 a 20/11, valida; nos testes de exclusao, mantem o placar com outra carteira alem da 24325
  (quarto adendo de 2026-11-30: o dia comparado exige a 24325 e pelo menos uma outra carteira aprovada).
"""

import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import duckdb
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from gold.contrato import CONTRATO_CARTEIRA
from gold.leitura import ErroListagemSilver
from gold_sintetica import gravar_gold
from painel import consultas, leitura

RAIZ = Path(__file__).resolve().parents[2]
APP = RAIZ / "dashboard" / "app.py"
BLK, DRI, XYZ = 24325, 24269, 24380
COLECOES = [
    (BLK, "SV: Black Bolt", "BLK", "2025-07-18", "Gabriel_Cabral", "SV"),
    (DRI, "SV10: Destined Rivals", "DRI", "2025-05-30", "Colega", "SV"),
    (XYZ, "Colecao XYZ", "XYZ", "2025-03-28", "Colega 2", "SV"),
]
SIGLAS = {BLK: "BLK", DRI: "DRI", XYZ: "XYZ"}
MEW = 23237  # terceira colecao valida, de 17/11 a 20/11 (quarto adendo de 2026-11-30 ao RF-49)
SIGLAS_4 = SIGLAS | {MEW: "MEW"}
CARTEIRAS = ("selado", "cesta_raras", "propria", "dolar", "cdi")
COMUM = CONTRATO_CARTEIRA["carteira"][:6]
EXTRAS_BLK = CONTRATO_CARTEIRA["carteira"][6:]
DIA = {d: date(2026, 11, d) for d in range(10, 25)}


def retorno(g: int, carteira: str, taxa: float, d: int) -> float:
    """Retorno sintetico distinto por colecao, carteira, taxa e dia."""
    posicao = CARTEIRAS.index(carteira) if carteira in CARTEIRAS else 7
    return round((posicao + 1) / 100 + d / 1000 - taxa / 10 + (g % 7) / 10000, 6)


def linhas(g: int, dias, carteiras=CARTEIRAS, taxas=(0.0, 0.15), extras=()) -> list[tuple]:
    return [
        (DIA[d], g, c, 1000.0, retorno(g, c, t, d), t, *extras)
        for d in dias
        for c in carteiras
        for t in taxas
    ]


def parquet(diretorio: Path, g: int, colunas, dados) -> bytes:
    """Grava um carteira.parquet com o esquema dado em <diretorio>/<g>/ e devolve os bytes."""
    con = duckdb.connect()
    con.execute("CREATE TABLE t (" + ", ".join(f"{n} {t}" for n, t in colunas) + ")")
    if dados:
        con.executemany(f"INSERT INTO t VALUES ({', '.join('?' * len(colunas))})", dados)
    caminho = Path(diretorio) / f"origem_{g}_{len(list(Path(diretorio).glob('origem_*')))}.parquet"
    con.execute(f"COPY t TO '{caminho}' (FORMAT parquet)")
    con.close()
    return caminho.read_bytes()


def arquivos_base(diretorio: Path) -> dict[int, bytes]:
    return {
        BLK: parquet(diretorio, BLK, COMUM + EXTRAS_BLK, linhas(BLK, range(17, 22), extras=(0.0, 0.0, 0))),
        DRI: parquet(diretorio, DRI, COMUM + (("observacao", "VARCHAR"),),
                     linhas(DRI, range(17, 21), carteiras=("selado", "propria", "cdi"), extras=("da colega",))),
        XYZ: parquet(diretorio, XYZ, COMUM[:5] + (("taxa_venda", "FLOAT"),), linhas(XYZ, range(17, 22))),
    }


def mew(diretorio: Path) -> dict[int, bytes]:
    return {MEW: parquet(diretorio, MEW, COMUM, linhas(MEW, range(17, 21)))}


def avisos(resultado) -> str:
    return " | ".join(resultado.avisos)


@pytest.fixture
def arquivos(tmp_path) -> dict[int, bytes]:
    return arquivos_base(tmp_path)


# --- consultas [RF-27, RF-49] ---


def test_tres_arquivos_um_fora_do_contrato_fica_fora_com_aviso(arquivos):
    resultado = consultas.placar(arquivos, SIGLAS)
    assert {l.group_id for l in resultado.linhas} == {BLK, DRI}
    texto = avisos(resultado)
    assert "XYZ (24380)" in texto and "fora do contrato" in texto and "taxa_venda" in texto
    assert "esperado DOUBLE, encontrado FLOAT" in texto


def test_ultimo_dia_em_comum(arquivos, tmp_path):
    resultado = consultas.placar(arquivos, SIGLAS)
    assert resultado.dia == DIA[20]  # a DRI termina em 20/11; a XYZ, fora do contrato, nao conta
    propria = {(l.group_id, l.carteira): l for l in resultado.linhas}[(BLK, "propria")]
    assert propria.retorno_sem_taxa == pytest.approx(retorno(BLK, "propria", 0.0, 20))
    so_blk = consultas.placar({BLK: arquivos[BLK]}, SIGLAS)  # sem outra carteira: aviso e nenhuma tabela
    assert so_blk.dia is None and so_blk.linhas == []
    assert "sem dia em comum" in avisos(so_blk)
    # dias sem intersecao: sem dia em comum, aviso e nenhuma linha
    disjunto = parquet(tmp_path, DRI, COMUM, linhas(DRI, range(10, 13)))
    sem_dia = consultas.placar({BLK: arquivos[BLK], DRI: disjunto}, SIGLAS)
    assert sem_dia.dia is None and sem_dia.linhas == []
    assert "sem dia em comum" in avisos(sem_dia)


def test_com_e_sem_taxa(tmp_path):
    dri = (
        linhas(DRI, range(17, 21), carteiras=("selado", "cdi"))
        + linhas(DRI, range(17, 21), carteiras=("propria",), taxas=(0.0, 0.15000000000000002))  # tolerancia 1e-9
        + linhas(DRI, range(17, 21), carteiras=("zeta",), taxas=(0.0, 0.10))  # 10%: fora; sem linha a 15%
    )
    arquivos = {
        BLK: parquet(tmp_path, BLK, COMUM, linhas(BLK, range(17, 21))),
        DRI: parquet(tmp_path, DRI, COMUM, dri),
    }
    resultado = consultas.placar(arquivos, SIGLAS)
    por_par = {(l.group_id, l.carteira): l for l in resultado.linhas}
    for c in CARTEIRAS:
        assert por_par[(BLK, c)].retorno_sem_taxa == pytest.approx(retorno(BLK, c, 0.0, 20))
        assert por_par[(BLK, c)].retorno_com_taxa == pytest.approx(retorno(BLK, c, 0.15, 20))
    assert por_par[(DRI, "propria")].retorno_com_taxa == pytest.approx(retorno(DRI, "propria", 0.15000000000000002, 20))
    zeta = por_par[(DRI, "zeta")]
    assert zeta.retorno_sem_taxa == pytest.approx(retorno(DRI, "zeta", 0.0, 20))
    assert zeta.retorno_com_taxa is None  # a linha de 10% nao entra
    texto = avisos(resultado)
    assert "DRI (24269)" in texto and "zeta" in texto
    # ordem (G7): 24325 primeiro; carteiras da regra F e depois as outras em ordem alfabetica
    assert [(l.group_id, l.carteira) for l in resultado.linhas] == [(BLK, c) for c in CARTEIRAS] + [
        (DRI, "selado"), (DRI, "propria"), (DRI, "cdi"), (DRI, "zeta")
    ]


def test_group_id_do_arquivo_com_hive_desligado(tmp_path):
    blk = parquet(tmp_path, BLK, COMUM, linhas(BLK, range(17, 21)))
    outra = mew(tmp_path)
    # sem coluna group_id: com hive_partitioning ligado, o DuckDB a criaria a partir do caminho
    sem_coluna = parquet(tmp_path, DRI, COMUM[:1] + COMUM[2:], [l[:1] + l[2:] for l in linhas(DRI, range(17, 21))])
    resultado = consultas.placar({BLK: blk, DRI: sem_coluna} | outra, SIGLAS_4)
    assert {l.group_id for l in resultado.linhas} == {BLK, MEW} and resultado.dia == DIA[20]
    assert "DRI (24269)" in avisos(resultado) and "group_id" in avisos(resultado)
    # group_id do arquivo diferente do caminho, ou nulo: fora do contrato
    for valor in (XYZ, None):
        outro = parquet(tmp_path, DRI, COMUM, [(l[0], valor, *l[2:]) for l in linhas(DRI, range(17, 21))])
        resultado = consultas.placar({BLK: blk, DRI: outro} | outra, SIGLAS_4)
        assert {l.group_id for l in resultado.linhas} == {BLK, MEW} and resultado.dia == DIA[20], valor
        assert "group_id do arquivo diferente do caminho ou nulo" in avisos(resultado)
    # group_id BIGINT no arquivo: fora (o contrato exige INTEGER)
    bigint = parquet(tmp_path, DRI, (COMUM[0], ("group_id", "BIGINT"), *COMUM[2:]), linhas(DRI, range(17, 21)))
    assert "esperado INTEGER, encontrado BIGINT" in avisos(consultas.placar({BLK: blk, DRI: bigint}, SIGLAS))


def test_colunas_extras_aceitas(arquivos):
    resultado = consultas.placar(arquivos, SIGLAS)
    assert {BLK, DRI} <= {l.group_id for l in resultado.linhas}  # extras da 24325 e "observacao" da DRI
    assert "BLK (24325)" not in avisos(resultado) and "DRI (24269)" not in avisos(resultado)


def test_arquivo_ilegivel_fica_fora_com_aviso(arquivos, tmp_path):
    resultado = consultas.placar(arquivos | {DRI: b"isto nao e um parquet"} | mew(tmp_path), SIGLAS_4)
    assert {l.group_id for l in resultado.linhas} == {BLK, MEW}
    texto = avisos(resultado)
    assert "DRI (24269)" in texto and "ilegível" in texto
    assert resultado.dia == DIA[20]
    # get_object que falha (G2): fora como ilegivel, so com a classe do erro
    s3 = _S3Placar({_chave(g): corpo for g, corpo in arquivos.items()}, falhar_get={_chave(DRI)})
    lido = leitura.ler_carteiras_da_turma(s3, "tcg")
    assert set(lido.arquivos) == {BLK, XYZ}
    texto = " | ".join(lido.avisos)
    assert "group_id 24269" in texto and "ilegível" in texto and "ConnectionError" in texto
    assert "endpoint-secreto" not in texto and "texto-que-nao-pode-aparecer" not in texto


def test_colecao_fora_da_gold_fica_fora(arquivos, tmp_path):
    sem_dri = {g: s for g, s in SIGLAS_4.items() if g != DRI}  # DRI fora da dim_colecao (RF-28)
    resultado = consultas.placar(arquivos | mew(tmp_path), sem_dri)
    assert {l.group_id for l in resultado.linhas} == {BLK, MEW}
    assert "group_id 24269" in avisos(resultado) and "fora da gold" in avisos(resultado)
    assert resultado.dia == DIA[20]


def test_grao_quebrado_fica_fora(tmp_path):
    blk = parquet(tmp_path, BLK, COMUM, linhas(BLK, range(17, 21)))
    base = linhas(DRI, range(17, 21))
    casos = {
        "linha repetida": base + base[:1],
        "carteira nula": base + [(DIA[20], DRI, None, 1000.0, 0.0, 0.0)],
        "data nula": base + [(None, DRI, "extra", 1000.0, 0.0, 0.0)],
        "taxa nula": base + [(DIA[20], DRI, "extra", 1000.0, 0.0, None)],
    }
    for nome, dados in casos.items():
        resultado = consultas.placar({BLK: blk, DRI: parquet(tmp_path, DRI, COMUM, dados)} | mew(tmp_path), SIGLAS_4)
        assert {l.group_id for l in resultado.linhas} == {BLK, MEW} and resultado.dia == DIA[20], nome
        assert "DRI (24269)" in avisos(resultado) and "grão quebrado" in avisos(resultado), nome


def test_arquivo_sem_linhas_fica_fora(arquivos, tmp_path):
    vazio = parquet(tmp_path, DRI, COMUM, [])
    resultado = consultas.placar(arquivos | {DRI: vazio} | mew(tmp_path), SIGLAS_4)
    assert {l.group_id for l in resultado.linhas} == {BLK, MEW}
    assert "DRI (24269)" in avisos(resultado) and "sem linhas" in avisos(resultado)
    assert resultado.dia == DIA[20]  # o arquivo vazio nao entra no calculo do dia comparado


# --- dia comparado (quarto adendo de 2026-11-30 ao RF-49) ---


def test_carteira_desatualizada_fica_fora_com_aviso_do_ultimo_dia(tmp_path):
    arquivos = {
        BLK: parquet(tmp_path, BLK, COMUM, linhas(BLK, range(10, 22))),
        MEW: parquet(tmp_path, MEW, COMUM, linhas(MEW, range(10, 21))),  # termina em 20/11
        DRI: parquet(tmp_path, DRI, COMUM, linhas(DRI, range(10, 16))),  # desatualizada: termina em 15/11
    }
    resultado = consultas.placar(arquivos, SIGLAS_4)
    assert resultado.dia == DIA[20]  # mais recente na 24325 e em pelo menos uma outra (MEW)
    assert {l.group_id for l in resultado.linhas} == {BLK, MEW}
    propria = {(l.group_id, l.carteira): l for l in resultado.linhas}[(BLK, "propria")]
    assert propria.retorno_sem_taxa == pytest.approx(retorno(BLK, "propria", 0.0, 20))
    texto = avisos(resultado)
    assert "DRI (24269)" in texto and "último dia 15/11/2026" in texto
    # com outra colecao em 21/11, o dia comparado passa a 21/11 e a MEW (ate 20/11) tambem sai, com aviso
    arquivos[XYZ] = parquet(tmp_path, XYZ, COMUM, linhas(XYZ, range(19, 22)))
    resultado = consultas.placar(arquivos, SIGLAS_4)
    assert resultado.dia == DIA[21]
    assert {l.group_id for l in resultado.linhas} == {BLK, XYZ}
    texto = avisos(resultado)
    assert "MEW (23237)" in texto and "último dia 20/11/2026" in texto
    assert "DRI (24269)" in texto and "último dia 15/11/2026" in texto


def test_nenhuma_outra_carteira_com_dia_em_comum(tmp_path):
    blk = parquet(tmp_path, BLK, COMUM, linhas(BLK, range(17, 22)))
    dri = parquet(tmp_path, DRI, COMUM, linhas(DRI, range(10, 13)))
    for arquivos in ({BLK: blk, DRI: dri}, {BLK: blk}):
        resultado = consultas.placar(arquivos, SIGLAS)
        assert resultado.dia is None and resultado.linhas == [], set(arquivos)
        assert "sem dia em comum" in avisos(resultado), set(arquivos)
    assert "último dia 12/11/2026" in avisos(consultas.placar({BLK: blk, DRI: dri}, SIGLAS))


def test_carteira_da_24325_fora_do_placar(tmp_path):
    outras = {
        DRI: parquet(tmp_path, DRI, COMUM, linhas(DRI, range(17, 21))),
        MEW: parquet(tmp_path, MEW, COMUM, linhas(MEW, range(17, 21))),
    }
    casos = {
        "ilegível": ({BLK: b"isto nao e um parquet"}, SIGLAS_4),
        "sem linhas": ({BLK: parquet(tmp_path, BLK, COMUM, [])}, SIGLAS_4),
        "fora do contrato": ({BLK: parquet(tmp_path, BLK, COMUM[:5] + (("taxa_venda", "FLOAT"),),
                                           linhas(BLK, range(17, 21)))}, SIGLAS_4),
        "fora da gold": ({BLK: parquet(tmp_path, BLK, COMUM, linhas(BLK, range(17, 21)))},
                         {g: s for g, s in SIGLAS_4.items() if g != BLK}),
        "sem arquivo": ({}, SIGLAS_4),
    }
    for nome, (blk, siglas) in casos.items():
        resultado = consultas.placar(outras | blk, siglas)
        assert resultado.dia is None and resultado.linhas == [], nome  # aviso e nenhuma tabela
        assert "sem dia em comum" in avisos(resultado), nome


# --- leitura (G1, G2) [RF-49, RNF-06] ---


class _S3Placar:
    """list_objects_v2 paginado (uma chave por pagina) e get_object; o resto e proibido."""

    def __init__(self, objetos: dict[str, bytes], falhar_get: set[str] = frozenset()):
        self.objetos = objetos
        self.falhar_get = falhar_get
        self.chamadas: list[tuple[str, str]] = []

    def list_objects_v2(self, Bucket, Prefix, ContinuationToken=None):
        self.chamadas.append(("list_objects_v2", Prefix))
        chaves = sorted(k for k in self.objetos if k.startswith(Prefix))
        i = int(ContinuationToken or 0)
        resposta = {"Contents": [{"Key": k} for k in chaves[i:i + 1]], "IsTruncated": i + 1 < len(chaves)}
        if resposta["IsTruncated"]:
            resposta["NextContinuationToken"] = str(i + 1)
        return resposta

    def get_object(self, Bucket, Key):
        self.chamadas.append(("get_object", Key))
        if Key in self.falhar_get:
            raise ConnectionError("https://endpoint-secreto.example texto-que-nao-pode-aparecer")
        corpo = self.objetos[Key]
        return {"Body": type("Corpo", (), {"read": lambda self: corpo})()}

    def _proibido(self, *args, **kwargs):
        raise AssertionError("o placar so le com list e get")

    put_object = delete_object = copy_object = _proibido


def _chave(g) -> str:
    return f"gold_turma/carteira/group_id={g}/carteira.parquet"


def test_leitura_do_placar_so_com_list_e_get(arquivos, monkeypatch, baixar_placar_original):
    objetos = {_chave(g): corpo for g, corpo in arquivos.items()} | {"gold/group_id=24325/dim_data.parquet": b"x"}
    s3 = _S3Placar(objetos)
    lido = leitura.ler_carteiras_da_turma(s3, "tcg")
    assert lido.arquivos == arquivos and lido.avisos == []
    assert {c for c in s3.chamadas if c[0] == "list_objects_v2"} == {("list_objects_v2", "gold_turma/carteira/")}
    assert sorted(k for op, k in s3.chamadas if op == "get_object") == sorted(_chave(g) for g in arquivos)

    s3 = _S3Placar(objetos)
    monkeypatch.setattr(leitura, "carregar_env_local", lambda: None)
    monkeypatch.setattr(leitura, "carregar_config", lambda: SimpleNamespace(bucket="tcg"))
    monkeypatch.setattr(leitura, "criar_cliente_s3", lambda config: s3)
    assert baixar_placar_original().arquivos == arquivos
    for fonte in [*(RAIZ / "src" / "painel").glob("*.py"), APP]:
        texto = fonte.read_text(encoding="utf-8")
        assert not re.search(r"put_object|delete_object|copy_object|upload_|\.copy\(", texto), fonte


def test_chave_fora_do_padrao_ignorada_com_aviso(arquivos):
    fora = [
        "gold_turma/carteira/group_id=24269/outro.parquet",
        "gold_turma/carteira/group_id=024325/carteira.parquet",
        "gold_turma/carteira/group_id=abc/carteira.parquet",
        "gold_turma/carteira/group_id=24269/sub/carteira.parquet",
        "gold_turma/carteira/carteira.parquet",
        "gold_turma/carteira/group_id=24269/carteira.csv",
        "gold_turma/carteira/group_id=24269/../carteira.parquet",
        "gold_turma/carteira/group_id=1/group_id=2/carteira.parquet",
    ]
    objetos = {_chave(g): corpo for g, corpo in arquivos.items()} | {k: b"x" for k in fora}
    s3 = _S3Placar(objetos)
    lido = leitura.ler_carteiras_da_turma(s3, "tcg")
    assert lido.arquivos == arquivos  # nenhuma colecao sai por causa das chaves ignoradas
    texto = " | ".join(lido.avisos)
    for chave in fora:
        assert chave in texto, chave
        assert ("get_object", chave) not in s3.chamadas, chave
    assert "chave fora do padrão" in texto


# --- pagina (AppTest) [RF-49] ---


@pytest.fixture
def gold(tmp_path) -> dict[str, bytes]:
    datas = [DIA[d].isoformat() for d in range(17, 22)]
    precos = [(d, g, 1, "Normal", 10.0) for d in datas for g in (BLK, DRI, XYZ)]
    produtos = [(g, 1, "Carta 1", "carta", "Rare", None, None, None) for g in (BLK, DRI, XYZ)]
    return gravar_gold(tmp_path, produtos=produtos, datas=datas, ptax={d: 5.0 for d in datas},
                       precos=precos, colecoes=COLECOES)


@pytest.fixture
def app(gold, arquivos, monkeypatch):
    st.cache_data.clear()
    monkeypatch.setattr(leitura, "baixar_gold_publicada", lambda: gold)
    monkeypatch.setattr(leitura, "baixar_placar_da_turma",
                        lambda: leitura.LeituraPlacar(arquivos=arquivos, avisos=["aviso da leitura"]))
    yield AppTest.from_file(str(APP), default_timeout=60)
    st.cache_data.clear()


def _placar(at) -> pd.DataFrame:
    (df,) = [d.value for d in at.dataframe if "Retorno sem taxa (0%)" in d.value.columns]
    return df


def test_24325_destacada(app):
    at = app.run()
    assert not at.exception
    df = _placar(at)
    assert list(df.columns) == ["Coleção", "Carteira", "Retorno sem taxa (0%)",
                                "Retorno com taxa de 15% (hipótese, validação pendente; ADR 0004)"]
    destacadas = [c for c in df["Coleção"] if "esta coleção" in c]
    assert destacadas == ["BLK (24325) — esta coleção"] * len(CARTEIRAS)
    assert list(df["Coleção"][: len(CARTEIRAS)]) == destacadas  # a 24325 primeiro
    assert set(df["Coleção"]) == {"BLK (24325) — esta coleção", "DRI (24269)"}
    (elemento,) = [d for d in at.dataframe if "Retorno sem taxa (0%)" in d.value.columns]
    assert "font-weight" in str(elemento.proto)  # linha em negrito pelo Styler
    avisos_pagina = " ".join(str(w.value) for w in at.warning)
    assert "aviso da leitura" in avisos_pagina and "XYZ (24380)" in avisos_pagina
    assert "Dia comparado: 20/11/2026" in " ".join(str(c.value) for c in at.caption)


def test_falha_na_listagem_so_no_placar(gold, monkeypatch):
    def falhar():
        try:
            raise RuntimeError("https://endpoint-secreto.example texto-que-nao-pode-aparecer")
        except RuntimeError as erro:
            raise ErroListagemSilver("gold_turma/carteira/", erro) from None

    st.cache_data.clear()
    monkeypatch.setattr(leitura, "baixar_gold_publicada", lambda: gold)
    monkeypatch.setattr(leitura, "baixar_placar_da_turma", falhar)
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    st.cache_data.clear()
    assert not at.exception
    erros = " ".join(str(e.value) for e in at.error)
    assert "gold_turma/carteira/" in erros and "RuntimeError" in erros
    tudo = " ".join(str(el.value) for el in [*at.error, *at.warning, *at.markdown, *at.caption])
    assert "endpoint-secreto" not in tudo and "texto-que-nao-pode-aparecer" not in tudo
    # o resto do dashboard continua exibido
    cabecalhos = [str(h.value) for h in at.header]
    assert any(h.startswith("P5") for h in cabecalhos) and "Carteiras de R$ 1.000" in cabecalhos
    assert "Placar da turma" in cabecalhos
    assert not [d for d in at.dataframe if "Retorno sem taxa (0%)" in d.value.columns]
