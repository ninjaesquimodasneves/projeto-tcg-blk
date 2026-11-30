"""Consultas puras do painel em DuckDB sobre os Parquet da gold [RF-36, RF-38; adendo de 2026-11-27].

Nenhuma funcao aqui usa Streamlit: a pagina so exibe o que estas funcoes devolvem.
- Primeiro e ultimo dia de uma colecao: menor e maior data da sua fato_preco_diario (convencao do RF-38).
- Filtro de preco minimo: por par (group_id, product_id, acabamento), pelo market_price_usd do primeiro
  dia da colecao; US$ 0,00 desliga o filtro; com minimo > 0 fica o par com preco >= minimo, e o par com
  preco nulo ou sem linha no primeiro dia sai.
- Serie diaria: datas de calendario da dim_data entre o primeiro e o ultimo dia da colecao; media so dos
  precos nao nulos da moeda escolhida; dia sem nenhum preco nao nulo (inclusive sem linha) e nulo.
- Dias desde o lancamento: data - data_lancamento na consulta, sem coluna na gold (RF-36).
- P1 (RF-39, segundo adendo de 2026-11-27): cartas da 24325 sem "Code Card", por par, com preco > US$ 1
  no primeiro dia e preco nao nulo no primeiro e no ultimo dia, decompostas por gold.decomposicao (RF-37);
  dois rankings independentes de ate 10 linhas por r_brl, com desempate por product_id e acabamento.
- P2 (RF-40, terceiro adendo de 2026-11-27): so a 24325; media dos selados por par com preco no dia; soma
  das raras ("Double Rare em diante") sobre um conjunto fixo de exemplares (acabamento de menor preco do
  primeiro dia, filtro de preco minimo depois) com market_price_usd nao nulo em todos os dias com linha da
  colecao; base 100 no primeiro dia da moeda escolhida; sem indice com valor nulo ou zero no primeiro dia.
- P3 (RF-41, quarto adendo de 2026-11-27): por colecao exibida, soma de um exemplar de cada carta sem
  "Code Card" (exemplar e filtro como na P2), com conjunto fixo entre o dia base e o ultimo dia da colecao;
  dia base = primeira data em que todas as colecoes exibidas tem valor em reais (fixo nas duas moedas);
  PTAX de venda da fato_cambio_diario em todos os dias de calendario, na mesma base.
- P4 (RF-42, quinto adendo de 2026-11-27): por colecao aprovada, valor no ultimo dia do exemplar do
  primeiro dia de cada carta sem "Code Card" (sem preco no ultimo dia, fica fora), na moeda escolhida;
  participacao por raridade ("(sem raridade)" para nula) e cartas ate 80% em ordem decrescente de valor.
- P5 (RF-43, adendo de 2026-11-30): pares de carta de cada colecao aprovada (Code Card incluido, RF-38) com
  market_price_usd > US$ 5 no primeiro dia da colecao, mais o filtro de preco minimo; na moeda escolhida,
  retorno diario simples so entre dias de calendario seguidos com preco nos dois (preco zero no dia anterior
  nao gera retorno), retorno acumulado do primeiro ao ultimo dia com preco e desvio-padrao amostral dos
  retornos diarios; so pares com pelo menos 5 retornos e primeiro preco diferente de zero.
- Carteiras (RF-46 e RF-47, segundo adendo de 2026-11-30): so leitura do carteira.parquet (RF-48), sempre em
  reais, sem recalcular nada; uma taxa_venda por vez; marca de preco carregado quando dias_preco_carregado(D)
  e maior que o do dia anterior da mesma carteira e taxa_venda, ou, em d0, maior que zero; metricas do ultimo
  dia do carteira.parquet como estao gravadas. Ordem das carteiras: gold.carteira.CARTEIRAS (regra F).
- Placar da turma (RF-49, terceiro adendo de 2026-11-30): cada carteira.parquet conferido como no RF-27
  (DESCRIBE com hive_partitioning desligado, contrato comum de seis colunas do RF-48 com nome e tipo exatos e
  extras aceitas, group_id do arquivo igual ao do caminho, nulo conta como diferente); fora do placar, com
  aviso: colecao fora da gold (RF-28), arquivo ilegivel, fora do contrato, grao quebrado e sem linhas.
  Dia comparado (quarto adendo de 2026-11-30): o mais recente presente na carteira da 24325 e em pelo menos
  uma outra aprovada; as aprovadas sem linha nesse dia saem com aviso do ultimo dia; retorno_acumulado
  gravado com taxa_venda 0 e 0,15 (tolerancia de 1e-9), sem recalcular. Ordem: a 24325 primeiro, depois por group_id; carteiras de
  CARTEIRAS primeiro e as outras em ordem alfabetica (G7, so apresentacao).
"""

import math
import statistics
import tempfile
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import duckdb

from gold.carteira import CARTEIRAS
from gold.contrato import CONTRATO_CARTEIRA
from gold.leitura import _group_id_diferente
from gold.decomposicao import decompor
from silver.parquet import ler_esquema

COLUNA_PRECO = {"brl": "market_price_brl", "usd": "market_price_usd"}

Par = tuple[int, int, str]


def conectar(gold: Mapping[str, bytes]) -> duckdb.DuckDBPyConnection:
    """DuckDB em memoria com uma tabela por Parquet da gold (group_id lido do arquivo, nao do caminho)."""
    con = duckdb.connect()
    with tempfile.TemporaryDirectory() as diretorio:
        for tabela, corpo in gold.items():
            caminho = Path(diretorio) / f"{tabela}.parquet"
            caminho.write_bytes(corpo)
            con.execute(
                f'CREATE TABLE "{tabela}" AS SELECT * FROM read_parquet(?, hive_partitioning = false)',
                [str(caminho)],
            )
    return con


def pares_acima_do_minimo(con, group_id: int, minimo_usd: float) -> list[Par]:
    """Pares da colecao que passam no filtro de preco minimo em dolar do primeiro dia (RF-38)."""
    if minimo_usd <= 0:
        sql = "SELECT DISTINCT group_id, product_id, acabamento FROM fato_preco_diario WHERE group_id = ?"
        parametros = [group_id]
    else:
        sql = """
            SELECT group_id, product_id, acabamento FROM fato_preco_diario
            WHERE group_id = ?
              AND data = (SELECT min(data) FROM fato_preco_diario WHERE group_id = ?)
              AND market_price_usd >= ?
        """
        parametros = [group_id, group_id, minimo_usd]
    return sorted(tuple(linha) for linha in con.execute(sql, parametros).fetchall())


AGREGACOES = {
    "media": "avg({coluna})",
    # soma so quando todos os pares escolhidos tem preco no dia; senao nulo, nunca soma parcial (RF-40)
    "soma": "CASE WHEN count({coluna}) = (SELECT count(*) FROM _pares) THEN sum({coluna}) END",
}


def serie_diaria(
    con,
    group_id: int,
    moeda: str,
    minimo_usd: float = 0.0,
    pares: Iterable[Par] | None = None,
    agregacao: str = "media",
) -> list[tuple[date, float | None]]:
    """Media (ou soma) diaria do preco dos pares na moeda escolhida, com o dia sem preco como nulo (RF-38)."""
    if moeda not in COLUNA_PRECO:
        raise ValueError(f"moeda deve ser 'brl' ou 'usd': {moeda!r}")
    if agregacao not in AGREGACOES:
        raise ValueError(f"agregacao deve ser 'media' ou 'soma': {agregacao!r}")
    escolhidos = set(pares_acima_do_minimo(con, group_id, minimo_usd))
    if pares is not None:
        escolhidos &= set(pares)
    con.execute("CREATE OR REPLACE TEMP TABLE _pares (group_id INTEGER, product_id INTEGER, acabamento VARCHAR)")
    if escolhidos:
        con.executemany("INSERT INTO _pares VALUES (?, ?, ?)", sorted(escolhidos))
    coluna = COLUNA_PRECO[moeda]
    expressao = AGREGACOES[agregacao].format(coluna=f"f.{coluna}")
    linhas = con.execute(
        f"""
        WITH limites AS (
            SELECT min(data) AS inicio, max(data) AS fim FROM fato_preco_diario WHERE group_id = ?
        ),
        media AS (
            SELECT f.data, {expressao} AS valor
            FROM fato_preco_diario f
            JOIN _pares p USING (group_id, product_id, acabamento)
            GROUP BY f.data
        )
        SELECT d.data, m.valor
        FROM dim_data d CROSS JOIN limites l
        LEFT JOIN media m ON m.data = d.data
        WHERE d.data BETWEEN l.inicio AND l.fim
        ORDER BY d.data
        """,
        [group_id],
    ).fetchall()
    return [(data, None if valor is None else float(valor)) for data, valor in linhas]


def dias_desde_o_lancamento(con, group_id: int) -> list[tuple[date, int]]:
    """Dias desde o lancamento de cada data da fato_preco_diario da colecao, calculados na consulta (RF-36)."""
    return con.execute(
        """
        SELECT DISTINCT f.data, (f.data - c.data_lancamento) AS dias
        FROM fato_preco_diario f JOIN dim_colecao c USING (group_id)
        WHERE f.group_id = ?
        ORDER BY f.data
        """,
        [group_id],
    ).fetchall()


GROUP_ID_P1 = 24325
LIMITE_P1_USD = 1.0  # "acima de US$ 1" no primeiro dia (RF-39)
TAMANHO_RANKING = 10


@dataclass(frozen=True)
class LinhaP1:
    product_id: int
    acabamento: str
    nome: str
    numero: str | None
    image_url: str | None
    url: str | None
    usd_d0: float
    usd_d1: float
    brl_d0: float
    brl_d1: float
    r_usd: float
    r_brl: float
    efeito_carta: float
    efeito_cambio: float
    efeito_cruzado: float


def ranking_p1(con, minimo_usd: float = 0.0) -> tuple[list[LinhaP1], list[LinhaP1]]:
    """P1: (maiores r_brl, menores r_brl), cada um com ate 10 pares, entre o primeiro e o ultimo dia."""
    elegiveis = set(pares_acima_do_minimo(con, GROUP_ID_P1, minimo_usd))
    linhas = con.execute(
        """
        WITH limites AS (
            SELECT min(data) AS d0, max(data) AS d1 FROM fato_preco_diario WHERE group_id = ?
        )
        SELECT p.group_id, p.product_id, f0.acabamento, p.nome, p.numero, p.image_url, p.url,
               f0.market_price_usd, f1.market_price_usd, f0.market_price_brl, f1.market_price_brl,
               f0.ptax_venda_aplicada, f1.ptax_venda_aplicada
        FROM limites l
        JOIN fato_preco_diario f0 ON f0.group_id = ? AND f0.data = l.d0
        JOIN fato_preco_diario f1
          ON f1.group_id = f0.group_id AND f1.product_id = f0.product_id
         AND f1.acabamento = f0.acabamento AND f1.data = l.d1
        JOIN dim_produto p ON p.group_id = f0.group_id AND p.product_id = f0.product_id
        WHERE p.tipo_produto = 'carta'
          AND p.raridade IS DISTINCT FROM 'Code Card'
          AND f0.market_price_usd > ?
          AND f1.market_price_usd IS NOT NULL
        """,
        [GROUP_ID_P1, GROUP_ID_P1, LIMITE_P1_USD],
    ).fetchall()
    pares: list[LinhaP1] = []
    for group_id, pid, acabamento, nome, numero, image_url, url, usd0, usd1, brl0, brl1, ptax0, ptax1 in linhas:
        if (group_id, pid, acabamento) not in elegiveis:
            continue
        decomposicao = decompor(usd0, usd1, ptax0, ptax1)
        if decomposicao is None:  # sem decomposicao (RF-37): o par fica fora, sem inventar preco
            continue
        pares.append(
            LinhaP1(
                product_id=pid, acabamento=acabamento, nome=nome, numero=numero, image_url=image_url, url=url,
                usd_d0=usd0, usd_d1=usd1, brl_d0=brl0, brl_d1=brl1,
                r_usd=decomposicao.r_usd, r_brl=decomposicao.r_brl,
                efeito_carta=decomposicao.efeito_carta, efeito_cambio=decomposicao.efeito_cambio,
                efeito_cruzado=decomposicao.efeito_cruzado,
            )
        )
    maiores = sorted(pares, key=lambda l: (-l.r_brl, l.product_id, l.acabamento))[:TAMANHO_RANKING]
    menores = sorted(pares, key=lambda l: (l.r_brl, l.product_id, l.acabamento))[:TAMANHO_RANKING]
    return maiores, menores


GROUP_ID_P2 = 24325
RARIDADES_P2 = ("Double Rare", "Ultra Rare", "Illustration Rare", "Special Illustration Rare", "Black White Rare")


def exemplares(con, group_id: int) -> dict[int, Par]:
    """Um par por carta: acabamento de menor market_price_usd nao nulo no primeiro dia da colecao, com
    desempate por acabamento crescente; carta sem preco no primeiro dia nao tem exemplar (RF-40)."""
    linhas = con.execute(
        """
        SELECT f.product_id, f.acabamento
        FROM fato_preco_diario f
        JOIN dim_produto p USING (group_id, product_id)
        WHERE f.group_id = ?
          AND f.data = (SELECT min(data) FROM fato_preco_diario WHERE group_id = ?)
          AND p.tipo_produto = 'carta'
          AND f.market_price_usd IS NOT NULL
        QUALIFY row_number() OVER (PARTITION BY f.product_id ORDER BY f.market_price_usd, f.acabamento) = 1
        """,
        [group_id, group_id],
    ).fetchall()
    return {pid: (group_id, pid, acabamento) for pid, acabamento in linhas}


@dataclass(frozen=True)
class LinhaP2:
    data: date
    selados: float | None
    raras: float | None
    indice_selados: float | None
    indice_raras: float | None


@dataclass(frozen=True)
class ResultadoP2:
    linhas: list[LinhaP2]
    cartas_fora_sem_preco: int
    sem_indice_selados: bool
    sem_indice_raras: bool


def _base_100(valores: list[float | None]) -> list[float | None] | None:
    """Indice com base 100 no primeiro dia; None quando o primeiro valor e nulo ou zero (sem dividir)."""
    if not valores or valores[0] is None or valores[0] == 0:
        return None
    return [None if v is None else v / valores[0] * 100 for v in valores]


def serie_p2(con, moeda: str, minimo_usd: float = 0.0) -> ResultadoP2:
    """P2: selados (media) contra cartas "Double Rare em diante" (soma), em base 100, so da 24325."""
    g = GROUP_ID_P2
    selados = [
        tuple(l) for l in con.execute(
            """
            SELECT DISTINCT f.group_id, f.product_id, f.acabamento
            FROM fato_preco_diario f JOIN dim_produto p USING (group_id, product_id)
            WHERE f.group_id = ? AND p.tipo_produto = 'selado'
            """,
            [g],
        ).fetchall()
    ]
    lista = [
        pid for (pid,) in con.execute(
            "SELECT product_id FROM dim_produto WHERE group_id = ? AND tipo_produto = 'carta' AND raridade IN ?",
            [g, list(RARIDADES_P2)],
        ).fetchall()
    ]
    por_carta = exemplares(con, g)
    acima = set(pares_acima_do_minimo(con, g, minimo_usd))  # exemplar primeiro, filtro depois
    candidatos = [por_carta[pid] for pid in lista if pid in por_carta and por_carta[pid] in acima]
    # dias com alguma linha da colecao; o dia sem nenhuma linha (lacuna) nao entra na exigencia
    completos = {
        (grupo, pid, acabamento)
        for grupo, pid, acabamento in con.execute(
            """
            SELECT group_id, product_id, acabamento FROM fato_preco_diario
            WHERE group_id = ? AND market_price_usd IS NOT NULL
            GROUP BY ALL
            HAVING count(DISTINCT data) = (SELECT count(DISTINCT data) FROM fato_preco_diario WHERE group_id = ?)
            """,
            [g, g],
        ).fetchall()
    }
    conjunto = [par for par in candidatos if par in completos]
    sem_exemplar = sum(1 for pid in lista if pid not in por_carta)
    fora = sem_exemplar + len(candidatos) - len(conjunto)

    serie_selados = serie_diaria(con, g, moeda, minimo_usd, pares=selados)
    serie_raras = serie_diaria(con, g, moeda, 0.0, pares=conjunto, agregacao="soma")
    valores_selados = [v for _, v in serie_selados]
    valores_raras = [v for _, v in serie_raras]
    indice_selados = _base_100(valores_selados)
    indice_raras = _base_100(valores_raras)
    linhas = [
        LinhaP2(
            data=d,
            selados=valores_selados[i],
            raras=valores_raras[i],
            indice_selados=None if indice_selados is None else indice_selados[i],
            indice_raras=None if indice_raras is None else indice_raras[i],
        )
        for i, (d, _) in enumerate(serie_selados)
    ]
    return ResultadoP2(
        linhas=linhas,
        cartas_fora_sem_preco=fora,
        sem_indice_selados=indice_selados is None,
        sem_indice_raras=indice_raras is None,
    )


@dataclass(frozen=True)
class ColecaoP3:
    group_id: int
    sigla: str
    tem_valor_em_reais: bool


def colecoes_p3(con) -> list[ColecaoP3]:
    """Colecoes aprovadas (dim_colecao), a 24325 primeiro; tem_valor_em_reais marca o padrao do seletor."""
    linhas = con.execute(
        """
        SELECT c.group_id, c.sigla,
               EXISTS (
                   SELECT 1 FROM fato_preco_diario f JOIN dim_produto p USING (group_id, product_id)
                   WHERE f.group_id = c.group_id AND p.tipo_produto = 'carta'
                     AND p.raridade IS DISTINCT FROM 'Code Card' AND f.market_price_brl IS NOT NULL
               )
        FROM dim_colecao c
        ORDER BY c.group_id <> ?, c.group_id
        """,
        [GROUP_ID_P2],
    ).fetchall()
    return [ColecaoP3(g, sigla, bool(tem)) for g, sigla, tem in linhas]


@dataclass(frozen=True)
class LinhaP3:
    data: date
    valores: dict[int, float | None]
    indices: dict[int, float | None]
    ptax: float | None
    indice_ptax: float | None


@dataclass(frozen=True)
class ResultadoP3:
    colecoes: list[int]
    dia_base: date | None
    linhas: list[LinhaP3]
    cartas_fora: dict[int, int]


@dataclass
class _ColecaoP3:
    lista: list[int]
    candidatos: list[Par]
    sem_exemplar: int
    dias: list[date]
    precos: dict[Par, dict[date, tuple[float | None, float | None]]]

    def conjunto(self, inicio: date) -> list[Par]:
        """Exemplares com market_price_usd nao nulo em todos os dias com linha da colecao desde inicio."""
        dias = [d for d in self.dias if d >= inicio]
        return [
            par for par in self.candidatos
            if all(self.precos[par].get(d, (None, None))[0] is not None for d in dias)
        ]

    def tem_valor_em_reais(self, dia: date) -> bool:
        conjunto = self.conjunto(dia)
        return dia in self.dias and bool(conjunto) and all(self.precos[par][dia][1] is not None for par in conjunto)


def _colecao_p3(con, g: int, minimo_usd: float) -> _ColecaoP3:
    lista = [
        pid for (pid,) in con.execute(
            "SELECT product_id FROM dim_produto WHERE group_id = ? AND tipo_produto = 'carta' "
            "AND raridade IS DISTINCT FROM 'Code Card' ORDER BY product_id",
            [g],
        ).fetchall()
    ]
    por_carta = exemplares(con, g)
    acima = set(pares_acima_do_minimo(con, g, minimo_usd))  # exemplar primeiro, filtro depois
    candidatos = [por_carta[pid] for pid in lista if pid in por_carta and por_carta[pid] in acima]
    dias = [d for (d,) in con.execute(
        "SELECT DISTINCT data FROM fato_preco_diario WHERE group_id = ? ORDER BY data", [g]
    ).fetchall()]
    precos: dict[Par, dict[date, tuple[float | None, float | None]]] = {par: {} for par in candidatos}
    for pid, acabamento, d, usd, brl in con.execute(
        "SELECT product_id, acabamento, data, market_price_usd, market_price_brl FROM fato_preco_diario WHERE group_id = ?",
        [g],
    ).fetchall():
        if (g, pid, acabamento) in precos:
            precos[(g, pid, acabamento)][d] = (usd, brl)
    return _ColecaoP3(lista, candidatos, sum(1 for pid in lista if pid not in por_carta), dias, precos)


def serie_p3(con, moeda: str, minimo_usd: float = 0.0, colecoes: Iterable[int] | None = None) -> ResultadoP3:
    """P3: valor por colecao exibida e PTAX de venda em base 100 no primeiro dia em comum (em reais)."""
    if moeda not in COLUNA_PRECO:
        raise ValueError(f"moeda deve ser 'brl' ou 'usd': {moeda!r}")
    if colecoes is None:
        colecoes = [c.group_id for c in colecoes_p3(con) if c.tem_valor_em_reais]
    exibidas = list(dict.fromkeys(colecoes))
    dados = {g: _colecao_p3(con, g, minimo_usd) for g in exibidas}
    em_comum = sorted(set.intersection(*(set(c.dias) for c in dados.values()))) if dados else []
    dia_base = next((d for d in em_comum if all(c.tem_valor_em_reais(d) for c in dados.values())), None)

    def fora(c: _ColecaoP3, inicio: date | None) -> int:
        if inicio is None:
            inicio = c.dias[0] if c.dias else date.min
        return c.sem_exemplar + len(c.candidatos) - len(c.conjunto(inicio))

    cartas_fora = {g: fora(c, dia_base) for g, c in dados.items()}
    if dia_base is None:
        return ResultadoP3(colecoes=exibidas, dia_base=None, linhas=[], cartas_fora=cartas_fora)

    fim = max(c.dias[-1] for c in dados.values())
    calendario = con.execute(
        """
        SELECT d.data, c.ptax_venda FROM dim_data d LEFT JOIN fato_cambio_diario c USING (data)
        WHERE d.data BETWEEN ? AND ? ORDER BY d.data
        """,
        [dia_base, fim],
    ).fetchall()
    datas = [d for d, _ in calendario]
    ptax = [None if v is None else float(v) for _, v in calendario]
    valores: dict[int, list[float | None]] = {}
    indices: dict[int, list[float | None] | None] = {}
    for g, c in dados.items():
        serie = dict(serie_diaria(con, g, moeda, 0.0, pares=c.conjunto(dia_base), agregacao="soma"))
        valores[g] = [serie.get(d) for d in datas]
        indices[g] = _base_100(valores[g])
    indice_ptax = _base_100(ptax)
    linhas = [
        LinhaP3(
            data=d,
            valores={g: valores[g][i] for g in exibidas},
            indices={g: None if indices[g] is None else indices[g][i] for g in exibidas},
            ptax=ptax[i],
            indice_ptax=None if indice_ptax is None else indice_ptax[i],
        )
        for i, d in enumerate(datas)
    ]
    return ResultadoP3(colecoes=exibidas, dia_base=dia_base, linhas=linhas, cartas_fora=cartas_fora)


SEM_RARIDADE = "(sem raridade)"
LIMITE_P4 = 0.8
TOLERANCIA_P4 = 1e-9  # Verificacao do RF-42


@dataclass(frozen=True)
class RaridadeP4:
    raridade: str
    valor: float
    participacao: float


@dataclass(frozen=True)
class ColecaoP4:
    group_id: int
    sigla: str
    ultimo_dia: date | None
    total: float | None
    raridades: list[RaridadeP4]
    cartas: int
    ate_80: int | None
    cartas_fora: int
    sem_preco_em_reais: bool


def _cartas_ate_80(valores: list[tuple[int, float]]) -> int:
    """Cartas em ordem decrescente de valor (desempate por product_id) ate o acumulado >= 80% do total."""
    total = math.fsum(v for _, v in valores)
    limite = LIMITE_P4 * total - TOLERANCIA_P4 * total
    acumulado = 0.0
    for posicao, (_, valor) in enumerate(sorted(valores, key=lambda x: (-x[1], x[0])), start=1):
        acumulado += valor
        if acumulado >= limite:
            return posicao
    return len(valores)


def concentracao_p4(con, moeda: str, minimo_usd: float = 0.0) -> list[ColecaoP4]:
    """P4: participacao de cada raridade e cartas ate 80% no ultimo dia de cada colecao aprovada."""
    if moeda not in COLUNA_PRECO:
        raise ValueError(f"moeda deve ser 'brl' ou 'usd': {moeda!r}")
    resultado = []
    for colecao in colecoes_p3(con):
        g = colecao.group_id
        raridade = {
            pid: SEM_RARIDADE if r is None else r
            for pid, r in con.execute(
                "SELECT product_id, raridade FROM dim_produto WHERE group_id = ? AND tipo_produto = 'carta' "
                "AND raridade IS DISTINCT FROM 'Code Card'",
                [g],
            ).fetchall()
        }
        por_carta = exemplares(con, g)
        acima = set(pares_acima_do_minimo(con, g, minimo_usd))  # exemplar primeiro, filtro depois
        candidatos = {por_carta[pid] for pid in raridade if pid in por_carta and por_carta[pid] in acima}
        (ultimo_dia,) = con.execute("SELECT max(data) FROM fato_preco_diario WHERE group_id = ?", [g]).fetchone()
        precos = {
            (g, pid, acabamento): (usd, brl)
            for pid, acabamento, usd, brl in con.execute(
                "SELECT product_id, acabamento, market_price_usd, market_price_brl FROM fato_preco_diario "
                "WHERE group_id = ? AND data = ?",
                [g, ultimo_dia],
            ).fetchall()
        }
        indice = 0 if moeda == "usd" else 1
        valores = [
            (par[1], float(precos[par][indice]))
            for par in sorted(candidatos)
            if par in precos and precos[par][indice] is not None
        ]
        sem_exemplar = sum(1 for pid in raridade if pid not in por_carta)
        sem_preco_em_reais = (
            moeda == "brl" and not valores and any(precos.get(par, (None, None))[0] is not None for par in candidatos)
        )
        total = math.fsum(v for _, v in valores) if valores else None
        raridades: list[RaridadeP4] = []
        ate_80 = None
        if total:  # nem nulo nem zero: sem divisao por zero
            soma: dict[str, list[float]] = {}
            for pid, valor in valores:
                soma.setdefault(raridade[pid], []).append(valor)
            raridades = sorted(
                (RaridadeP4(r, math.fsum(v), math.fsum(v) / total) for r, v in soma.items()),
                key=lambda x: (-x.valor, x.raridade),
            )
            ate_80 = _cartas_ate_80(valores)
        resultado.append(
            ColecaoP4(
                group_id=g,
                sigla=colecao.sigla,
                ultimo_dia=ultimo_dia,
                total=None if sem_preco_em_reais else total,
                raridades=raridades,
                cartas=len(valores),
                ate_80=ate_80,
                cartas_fora=sem_exemplar + len(candidatos) - len(valores),
                sem_preco_em_reais=sem_preco_em_reais,
            )
        )
    return resultado


LIMITE_P5_USD = 5.0  # "acima de US$ 5" no primeiro dia da colecao (RF-43)
MINIMO_RETORNOS_P5 = 5  # hipotese, validacao pendente (RF-43)


@dataclass(frozen=True)
class LinhaP5:
    group_id: int
    sigla: str
    product_id: int
    acabamento: str
    nome: str
    image_url: str | None
    url: str | None
    retornos: tuple[float, ...]
    retorno_acumulado: float
    volatilidade: float


@dataclass(frozen=True)
class ColecaoP5:
    group_id: int
    sigla: str
    cartas: int
    fora: int


@dataclass(frozen=True)
class ResultadoP5:
    linhas: list[LinhaP5]
    colecoes: list[ColecaoP5]


def _retornos_diarios(precos: dict[date, float]) -> tuple[float, ...]:
    """Retorno simples entre dias de calendario seguidos com preco nos dois; zero no dia anterior nao gera
    retorno (sem divisao por zero); lacuna ou preco nulo interrompe a serie (adendo de 2026-11-30)."""
    retornos = []
    for dia in sorted(precos):
        anterior = precos.get(dia - timedelta(days=1))
        if anterior is not None and anterior != 0:
            retornos.append(precos[dia] / anterior - 1)
    return tuple(retornos)


def retorno_volatilidade_p5(con, moeda: str, minimo_usd: float = 0.0) -> ResultadoP5:
    """P5: retorno acumulado e volatilidade por par de carta das colecoes aprovadas, na moeda escolhida."""
    if moeda not in COLUNA_PRECO:
        raise ValueError(f"moeda deve ser 'brl' ou 'usd': {moeda!r}")
    coluna = COLUNA_PRECO[moeda]
    linhas: list[LinhaP5] = []
    colecoes: list[ColecaoP5] = []
    for colecao in colecoes_p3(con):
        g = colecao.group_id
        acima = set(pares_acima_do_minimo(con, g, minimo_usd))
        elegiveis = {
            (g, pid, acabamento): (nome, image_url, url)
            for pid, acabamento, nome, image_url, url in con.execute(
                """
                SELECT f.product_id, f.acabamento, p.nome, p.image_url, p.url
                FROM fato_preco_diario f JOIN dim_produto p USING (group_id, product_id)
                WHERE f.group_id = ?
                  AND f.data = (SELECT min(data) FROM fato_preco_diario WHERE group_id = ?)
                  AND p.tipo_produto = 'carta'
                  AND f.market_price_usd > ?
                """,
                [g, g, LIMITE_P5_USD],
            ).fetchall()
            if (g, pid, acabamento) in acima
        }
        precos: dict[Par, dict[date, float]] = {par: {} for par in elegiveis}
        for pid, acabamento, dia, valor in con.execute(
            f"SELECT product_id, acabamento, data, {coluna} FROM fato_preco_diario "
            f"WHERE group_id = ? AND {coluna} IS NOT NULL",
            [g],
        ).fetchall():
            if (g, pid, acabamento) in precos:
                precos[(g, pid, acabamento)][dia] = float(valor)
        cartas = 0
        for par, (nome, image_url, url) in elegiveis.items():
            serie = precos[par]
            retornos = _retornos_diarios(serie)
            if len(retornos) < MINIMO_RETORNOS_P5:
                continue
            primeiro, ultimo = serie[min(serie)], serie[max(serie)]
            if primeiro == 0:  # sem retorno acumulado: fora (adendo de 2026-11-30)
                continue
            cartas += 1
            linhas.append(
                LinhaP5(
                    group_id=g, sigla=colecao.sigla, product_id=par[1], acabamento=par[2], nome=nome,
                    image_url=image_url, url=url, retornos=retornos,
                    retorno_acumulado=ultimo / primeiro - 1, volatilidade=statistics.stdev(retornos),
                )
            )
        colecoes.append(ColecaoP5(group_id=g, sigla=colecao.sigla, cartas=cartas, fora=len(elegiveis) - cartas))
    linhas.sort(key=lambda l: (-l.retorno_acumulado, l.group_id, l.product_id, l.acabamento))  # regra 8
    return ResultadoP5(linhas=linhas, colecoes=colecoes)


# --- Carteiras (RF-46, RF-47; segundo adendo de 2026-11-30) ---


@dataclass(frozen=True)
class LinhaCarteira:
    data: date
    carteira: str
    valor_brl: float
    preco_carregado: bool


@dataclass(frozen=True)
class MetricaCarteira:
    data: date
    carteira: str
    valor_brl: float
    retorno_acumulado: float
    excesso_cdi: float
    perda_maxima: float
    dias_preco_carregado: int


def _ordem_carteira() -> str:
    """CASE com a posicao de cada carteira em CARTEIRAS (regra F, so apresentacao)."""
    casos = " ".join(f"WHEN '{c}' THEN {i}" for i, c in enumerate(CARTEIRAS))
    return f"CASE carteira {casos} ELSE {len(CARTEIRAS)} END"


def serie_carteira(con, taxa_venda: float) -> list[LinhaCarteira]:
    """Valor em reais de cada carteira por dia, de d0 ao ultimo dia, com a marca de preco carregado (RF-46)."""
    sql = f"""
        SELECT data, carteira, valor_brl,
               dias_preco_carregado > lag(dias_preco_carregado, 1, 0)
                   OVER (PARTITION BY carteira ORDER BY data) AS preco_carregado
        FROM carteira
        WHERE group_id = 24325 AND taxa_venda = ?
        ORDER BY data, {_ordem_carteira()}, carteira
    """
    return [
        LinhaCarteira(data=d, carteira=c, valor_brl=v, preco_carregado=bool(m))
        for d, c, v, m in con.execute(sql, [taxa_venda]).fetchall()
    ]


def metricas_carteira(con, taxa_venda: float) -> list[MetricaCarteira]:
    """Metricas do ultimo dia do carteira.parquet, por carteira, como estao gravadas (RF-47)."""
    sql = f"""
        SELECT data, carteira, valor_brl, retorno_acumulado, excesso_cdi, perda_maxima, dias_preco_carregado
        FROM carteira
        WHERE group_id = 24325 AND taxa_venda = ?
          AND data = (SELECT max(data) FROM carteira WHERE group_id = 24325 AND taxa_venda = ?)
        ORDER BY {_ordem_carteira()}, carteira
    """
    return [MetricaCarteira(*linha) for linha in con.execute(sql, [taxa_venda, taxa_venda]).fetchall()]


# --- Placar da turma (RF-27, RF-49; terceiro adendo de 2026-11-30) ---

CONTRATO_COMUM_CARTEIRA = CONTRATO_CARTEIRA["carteira"][:6]  # as seis colunas do contrato comum (RF-48)
GROUP_ID_PROPRIO = 24325
TAXA_SEM, TAXA_COM = 0.0, 0.15  # 0,15: hipotese, validacao pendente (ADR 0004)
TOLERANCIA_TAXA = 1e-9


@dataclass(frozen=True)
class LinhaPlacar:
    group_id: int
    sigla: str
    carteira: str
    retorno_sem_taxa: float | None
    retorno_com_taxa: float | None


@dataclass(frozen=True)
class ResultadoPlacar:
    dia: date | None
    linhas: list[LinhaPlacar]
    avisos: list[str]


def _motivo_fora(caminho: Path, group_id: int) -> str | None:
    """Motivo para o arquivo ficar fora do placar, ou None se ele entra (RF-27; G2 a G4)."""
    try:
        lido = dict(ler_esquema(caminho))
        divergencias = [
            f"coluna {nome} (esperado {tipo}, encontrado {lido.get(nome) or 'ausente'})"
            for nome, tipo in CONTRATO_COMUM_CARTEIRA
            if lido.get(nome) != tipo
        ]
        if divergencias:
            return "fora do contrato: " + "; ".join(divergencias)
        if _group_id_diferente(caminho, group_id):
            return "fora do contrato: group_id do arquivo diferente do caminho ou nulo"
        con = duckdb.connect()
        try:
            [(linhas, nulos, repetidas)] = con.execute(
                """
                SELECT count(*),
                       count(*) FILTER (WHERE data IS NULL OR carteira IS NULL OR taxa_venda IS NULL),
                       count(*) - count(DISTINCT (data, carteira, taxa_venda))
                FROM read_parquet(?, hive_partitioning = false)
                """,
                [str(caminho)],
            ).fetchall()
        finally:
            con.close()
    except Exception as erro:  # Parquet que o DuckDB nao le
        return f"arquivo ilegível ({type(erro).__name__})"
    if nulos or repetidas:
        return "grão quebrado (linha repetida em data, carteira e taxa_venda, ou um desses campos nulo)"
    if linhas == 0:
        return "sem linhas"
    return None


def _ordem_carteiras(nomes: Iterable[str]) -> list[str]:
    nomes = set(nomes)
    return [c for c in CARTEIRAS if c in nomes] + sorted(nomes - set(CARTEIRAS))


def placar(arquivos: Mapping[int, bytes], colecoes: Mapping[int, str]) -> ResultadoPlacar:
    """Retorno acumulado por colecao e carteira no dia comparado, sem e com taxa (RF-49; quarto adendo de 2026-11-30).

    arquivos: group_id do caminho -> bytes do carteira.parquet; colecoes: group_id -> sigla da dim_colecao.
    """
    ordem = sorted(arquivos, key=lambda g: (g != GROUP_ID_PROPRIO, g))
    rotulo = {g: f"{colecoes[g]} ({g})" if g in colecoes else f"group_id {g}" for g in ordem}
    avisos: list[str] = []
    con = duckdb.connect()
    try:
        with tempfile.TemporaryDirectory() as diretorio:
            aprovados = []
            for g in ordem:
                if g not in colecoes:
                    avisos.append(f"{rotulo[g]}: coleção fora da gold (RF-28); fora do placar.")
                    continue
                caminho = Path(diretorio) / "gold_turma" / "carteira" / f"group_id={g}" / "carteira.parquet"
                caminho.parent.mkdir(parents=True)
                caminho.write_bytes(arquivos[g])
                motivo = _motivo_fora(caminho, g)
                if motivo:
                    avisos.append(f"{rotulo[g]}: {motivo}; fora do placar.")
                    continue
                aprovados.append(g)
                con.execute(
                    f"CREATE TABLE placar_{g} AS SELECT data, carteira, retorno_acumulado, taxa_venda "
                    "FROM read_parquet(?, hive_partitioning = false)",
                    [str(caminho)],
                )
        # dia comparado (quarto adendo de 2026-11-30): o mais recente presente na carteira da 24325
        # e em pelo menos uma outra carteira aprovada; as aprovadas sem linha nesse dia ficam fora, com aviso
        datas = {g: {d for (d,) in con.execute(f"SELECT DISTINCT data FROM placar_{g}").fetchall()} for g in aprovados}
        ultimo = {g: f"{rotulo[g]} (último dia {max(datas[g]):%d/%m/%Y})" for g in aprovados}
        outros = [g for g in aprovados if g != GROUP_ID_PROPRIO]
        if GROUP_ID_PROPRIO not in datas:
            avisos.append(f"Placar sem dia em comum: a carteira de {rotulo.get(GROUP_ID_PROPRIO, f'group_id {GROUP_ID_PROPRIO}')} "
                          "está fora do placar.")
            return ResultadoPlacar(dia=None, linhas=[], avisos=avisos)
        em_comum = set().union(*(datas[GROUP_ID_PROPRIO] & datas[g] for g in outros))
        if not em_comum:
            avisos.append(f"Placar sem dia em comum entre {rotulo[GROUP_ID_PROPRIO]} e as outras carteiras"
                          + (": " + ", ".join(ultimo[g] for g in outros) if outros else "") + ".")
            return ResultadoPlacar(dia=None, linhas=[], avisos=avisos)
        dia = max(em_comum)
        for g in [g for g in outros if dia not in datas[g]]:
            avisos.append(f"{ultimo[g]}: sem linha em {dia:%d/%m/%Y}; fora do placar.")
            aprovados.remove(g)
        linhas: list[LinhaPlacar] = []
        for g in aprovados:
            por_taxa: dict[str, dict[float, float | None]] = {}
            for carteira, taxa, valor in con.execute(
                f"SELECT carteira, taxa_venda, retorno_acumulado FROM placar_{g} WHERE data = ?", [dia]
            ).fetchall():
                for alvo in (TAXA_SEM, TAXA_COM):
                    if abs(taxa - alvo) <= TOLERANCIA_TAXA:  # outras taxas nao entram (G5)
                        por_taxa.setdefault(carteira, {})[alvo] = valor
            vazias = []
            for carteira in _ordem_carteiras(por_taxa):
                sem, com = por_taxa[carteira].get(TAXA_SEM), por_taxa[carteira].get(TAXA_COM)
                vazias += [f"{carteira} {nome}" for nome, v in (("sem taxa", sem), ("com taxa de 15%", com)) if v is None]
                linhas.append(LinhaPlacar(g, colecoes[g], carteira, sem, com))
            if vazias:
                avisos.append(f"{rotulo[g]}: sem retorno em {dia:%d/%m/%Y} para " + ", ".join(vazias) + ".")
        return ResultadoPlacar(dia=dia, linhas=linhas, avisos=avisos)
    finally:
        con.close()
