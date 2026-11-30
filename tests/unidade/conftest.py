"""Fixtures comuns dos testes de unidade [T-53, regra G8 do plano].

O placar da turma (RF-49) e lido por painel.leitura.baixar_placar_da_turma, separada de
baixar_gold_publicada. Os AppTests da T-46 a T-52 substituem so baixar_gold_publicada; sem esta fixture,
a pagina carregaria a configuracao do ambiente e tentaria ler o bucket. Aqui o placar vira vazio em todos
os testes de unidade, e quem precisa da funcao original a pede pela fixture baixar_placar_original.
"""

import pytest

from painel import leitura

_ORIGINAL = getattr(leitura, "baixar_placar_da_turma", None)


@pytest.fixture(autouse=True)
def _placar_vazio(monkeypatch):
    def vazio():
        return leitura.LeituraPlacar(arquivos={}, avisos=[])

    monkeypatch.setattr(leitura, "baixar_placar_da_turma", vazio, raising=False)


@pytest.fixture
def baixar_placar_original():
    """A baixar_placar_da_turma real (o teste troca a configuracao e o cliente S3 antes de chamar)."""
    return _ORIGINAL
