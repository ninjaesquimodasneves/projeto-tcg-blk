"""Leitor da gold publicada: so get_object, sem list, put, delete nem copy [RF-38, RF-46, RNF-06].

Le as seis tabelas de gold/group_id=24325/ nas chaves de gold.parquet.chave_gold e o carteira.parquet de
gold.contrato.CHAVE_CARTEIRA (T-52, regra A) e devolve os bytes de cada Parquet. Gold e carteira saem na
mesma publicacao (RF-50), entao uma falha em qualquer uma segue o adendo de 2026-11-27 ao RF-38.

Placar da turma (T-53, RF-49; terceiro adendo de 2026-11-30): lista gold_turma/carteira/ (so list_objects_v2,
paginado, por gold.leitura._listar) e baixa com get_object so as chaves gold_turma/carteira/group_id=<id>/
carteira.parquet com <id> inteiro simples (G1); as outras sao ignoradas com aviso e a chave. Uma falha no
get_object deixa o arquivo fora como "ilegivel", so com a classe do erro (G2); uma falha na listagem levanta
ErroListagemSilver (prefixo e classe), que o dashboard mostra so na secao do placar. A leitura do placar e
separada de baixar_gold_publicada, com cache proprio, para nao derrubar a pagina. O cache (st.cache_data, ttl de 1 h; hipotese, validacao pendente) fica no dashboard/app.py,
para este modulo ser testado sem Streamlit.
"""

from dataclasses import dataclass, field

from coleta.config import carregar_config, carregar_env_local
from coleta.gravador import criar_cliente_s3
from gold.contrato import CHAVE_CARTEIRA, CONTRATO_GOLD
from gold.leitura import _INTEIRO_SIMPLES, _PREFIXO_GRUPO, _listar
from gold.parquet import chave_gold

TABELAS = tuple(CONTRATO_GOLD)
PREFIXO_CARTEIRAS = "gold_turma/carteira/"
ARQUIVO_CARTEIRA = "carteira.parquet"


@dataclass(frozen=True)
class LeituraPlacar:
    arquivos: dict[int, bytes]  # group_id do caminho -> bytes do carteira.parquet
    avisos: list[str] = field(default_factory=list)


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


def group_id_da_chave_carteira(chave: str) -> int | None:
    """group_id de gold_turma/carteira/group_id=<id>/carteira.parquet; None fora desse padrao (G1)."""
    segmentos = chave.split("/")
    if len(segmentos) != 4 or segmentos[:2] != ["gold_turma", "carteira"] or segmentos[3] != ARQUIVO_CARTEIRA:
        return None
    if not segmentos[2].startswith(_PREFIXO_GRUPO):
        return None
    valor = segmentos[2].removeprefix(_PREFIXO_GRUPO)
    return int(valor) if _INTEIRO_SIMPLES.fullmatch(valor) else None


def ler_carteiras_da_turma(s3, bucket: str) -> LeituraPlacar:
    """carteira.parquet de cada colecao em gold_turma/carteira/, so com list_objects_v2 e get_object."""
    arquivos, avisos = {}, []
    for chave in sorted(_listar(s3, bucket, PREFIXO_CARTEIRAS)):  # falha: ErroListagemSilver
        group_id = group_id_da_chave_carteira(chave)
        if group_id is None:
            avisos.append(f"Placar: chave fora do padrão ignorada: {chave}")
            continue
        try:
            arquivos[group_id] = s3.get_object(Bucket=bucket, Key=chave)["Body"].read()
        except Exception as erro:  # so a classe: o texto pode trazer dados sensiveis
            avisos.append(f"group_id {group_id}: arquivo ilegível ({type(erro).__name__}); fora do placar.")
    return LeituraPlacar(arquivos=arquivos, avisos=avisos)


def baixar_placar_da_turma() -> LeituraPlacar:
    """carteira.parquet de todas as colecoes, com a configuracao do ambiente (separada da gold)."""
    carregar_env_local()
    config = carregar_config()
    return ler_carteiras_da_turma(criar_cliente_s3(config), config.bucket)
