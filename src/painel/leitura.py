"""Leitor da gold publicada: so get_object, sem list, put, delete nem copy [RF-38, RF-46, RNF-06].

Le as seis tabelas de gold/group_id=24325/ nas chaves de gold.parquet.chave_gold e o carteira.parquet de
gold.contrato.CHAVE_CARTEIRA (T-52, regra A) e devolve os bytes de cada Parquet. Gold e carteira saem na
mesma publicacao (RF-50), entao uma falha em qualquer uma segue o adendo de 2026-11-27 ao RF-38. O cache (st.cache_data, ttl de 1 h; hipotese, validacao pendente) fica no dashboard/app.py,
para este modulo ser testado sem Streamlit.
"""

from coleta.config import carregar_config, carregar_env_local
from coleta.gravador import criar_cliente_s3
from gold.contrato import CHAVE_CARTEIRA, CONTRATO_GOLD
from gold.parquet import chave_gold

TABELAS = tuple(CONTRATO_GOLD)


def ler_gold(s3, bucket: str) -> dict[str, bytes]:
    """Um get_object por tabela da gold desta colecao; nenhuma outra chamada ao S3."""
    return {tabela: s3.get_object(Bucket=bucket, Key=chave_gold(tabela))["Body"].read() for tabela in TABELAS}


def ler_carteira(s3, bucket: str) -> bytes:
    """Um unico get_object no carteira.parquet publicado (RF-48); nenhuma outra chamada ao S3."""
    return s3.get_object(Bucket=bucket, Key=CHAVE_CARTEIRA)["Body"].read()


def baixar_gold_publicada() -> dict[str, bytes]:
    """Seis tabelas da gold mais "carteira", com a configuracao do ambiente (mesma leitura da gold e da silver)."""
    carregar_env_local()
    config = carregar_config()
    s3 = criar_cliente_s3(config)
    return ler_gold(s3, config.bucket) | {"carteira": ler_carteira(s3, config.bucket)}
