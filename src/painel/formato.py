"""Formatos de apresentação do dashboard (correção da T-54; só apresentação, sem consulta nem regra).

- Datas das tabelas em DD/MM/AAAA (st.column_config.DateColumn) e eixos de data com rótulo DD/MM/AAAA e
  marcas só em dias inteiros, nunca em horas.
- Valores em reais e em dólar com vírgula decimal e ponto de milhar ("R$ 1.234,56", "US$ 17,24"), pelo
  pandas Styler nas tabelas e pelo locale numérico pt-BR nos gráficos (Vega-Lite config.locale).
- Índices base 100 (P2 e P3) com duas casas e PTAX de venda (P3) com quatro casas, também com vírgula decimal e
  ponto de milhar.
- Raridades da P4 com uma cor por raridade, sem repetição.
- Datas em texto (linha do lançamento, adendo de 2026-12-01 ao RF-36) em DD/MM/AAAA.
"""

import colorsys
import math
from collections.abc import Iterable

import altair as alt
import pandas as pd

FORMATO_DATA_TABELA = "DD/MM/YYYY"  # sintaxe do st.column_config.DateColumn
FORMATO_DATA_EIXO = "%d/%m/%Y"  # sintaxe do d3-time-format
FORMATO_DATA_TEXTO = "%d/%m/%Y"  # sintaxe do strftime
CASAS_INDICE = 2  # escolha de apresentação (hipótese, validação pendente)
CASAS_PTAX = 4  # a PTAX é publicada pelo Banco Central com quatro casas decimais
MAX_MARCAS_EIXO = 10  # escolha de apresentação (hipótese, validação pendente)
DIA_MS = 86_400_000

# Vega-Lite config.locale (d3-format): vírgula decimal e ponto de milhar nos eixos e nas dicas dos gráficos
LOCALE_PT_BR = {"number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["R$ ", ""]}}

# Paleta category20 do d3 (Tableau), com os tons escuros antes dos claros; 20 cores distintas
PALETA_20 = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
    "#aec7e8", "#ffbb78", "#98df8a", "#ff9896", "#c5b0d5", "#c49c94", "#f7b6d2", "#c7c7c7", "#dbdb8d", "#9edae5",
]


def formatar_numero(valor, casas: int = 2) -> str:
    """Número com vírgula decimal e ponto de milhar, com `casas` decimais; nulo vira texto vazio."""
    if valor is None or pd.isna(valor):
        return ""
    arredondado = round(float(valor), casas)
    if arredondado == 0:
        arredondado = 0.0  # sem "-0,00"
    return f"{arredondado:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def formatar_data(valor) -> str:
    """Data em DD/MM/AAAA; nulo vira texto vazio."""
    if valor is None or pd.isna(valor):
        return ""
    return valor.strftime(FORMATO_DATA_TEXTO)


def formatar_moeda(valor, simbolo: str) -> str:
    """Valor em moeda com vírgula decimal e ponto de milhar; nulo vira texto vazio."""
    texto = formatar_numero(valor, 2)
    if not texto:
        return ""
    return f"-{simbolo} {texto[1:]}" if texto.startswith("-") else f"{simbolo} {texto}"


def estilo_moeda(tabela: pd.DataFrame, colunas: Iterable[str], simbolo: str, numeros: dict[str, int] | None = None):
    """Styler que exibe as colunas de moeda com formatar_moeda e as de `numeros` (coluna -> casas decimais) com
    formatar_numero; os valores da tabela continuam numéricos."""
    formatos = {c: (lambda v, s=simbolo: formatar_moeda(v, s)) for c in colunas}
    formatos |= {c: (lambda v, k=casas: formatar_numero(v, k)) for c, casas in (numeros or {}).items()}
    presentes = {c: f for c, f in formatos.items() if c in tabela.columns}  # a P1 muda de colunas com a moeda
    return tabela.style.format(presentes, na_rep="")


def eixo_datas(datas: Iterable) -> alt.Axis:
    """Eixo de datas com rótulo DD/MM/AAAA e marcas a cada `step` dias inteiros (até MAX_MARCAS_EIXO marcas)."""
    dias = pd.to_datetime(pd.Series(list(datas), dtype="object")).dropna()
    extensao = (dias.max() - dias.min()).days if len(dias) else 0
    passo = max(1, math.ceil((extensao + 1) / MAX_MARCAS_EIXO))
    return alt.Axis(format=FORMATO_DATA_EIXO, tickCount={"interval": "day", "step": passo}, labelOverlap=True)


def cores_distintas(n: int) -> list[str]:
    """n cores sem repetição: a PALETA_20 e, além dela, matizes igualmente espaçados."""
    if n <= len(PALETA_20):
        return PALETA_20[:n]
    return [
        "#{:02x}{:02x}{:02x}".format(*(round(c * 255) for c in colorsys.hls_to_rgb(i / n, 0.5, 0.65)))
        for i in range(n)
    ]


def escala_raridades(raridades: Iterable[str]) -> alt.Scale:
    """Escala de cores com uma cor distinta por raridade, em ordem alfabética das raridades."""
    dominio = sorted(set(raridades))
    return alt.Scale(domain=dominio, range=cores_distintas(len(dominio)))


def com_locale(grafico):
    """Gráfico com o locale numérico pt-BR (vírgula decimal, ponto de milhar)."""
    return grafico.configure(locale=LOCALE_PT_BR)
