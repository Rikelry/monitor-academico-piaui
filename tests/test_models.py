import pytest
from pydantic import ValidationError

from monitor_academico_piaui.models import PublicacaoIES


def test_criar_publicacao_valida():
    publicacao = PublicacaoIES(
        instituicao=" UFPI ",
        titulo=" Novo edital publicado ",
        url="https://ufpi.br/edital",
        resumo=" Confira as informações. ",
    )

    assert publicacao.instituicao == "UFPI"
    assert publicacao.titulo == "Novo edital publicado"
    assert publicacao.resumo == "Confira as informações."


def test_rejeitar_url_invalida():
    with pytest.raises(ValidationError):
        PublicacaoIES(
            instituicao="UFPI",
            titulo="Novo edital",
            url="endereco-invalido",
        )


def test_rejeitar_titulo_ausente():
    with pytest.raises(ValidationError):
        PublicacaoIES(
            instituicao="UFPI",
            titulo="",
            url="https://ufpi.br/edital",
        )


def test_rejeitar_instituicao_vazia():
    """Rejeita publicações sem identificação institucional."""

    with pytest.raises(ValidationError):
        PublicacaoIES(
            instituicao=" ",
            titulo="Novo edital",
            url="https://ufpi.br/edital",
        )


def test_rejeitar_url_vazia():
    """Rejeita URLs vazias."""

    with pytest.raises(ValidationError):
        PublicacaoIES(
            instituicao="UFPI",
            titulo="Novo edital",
            url="",
        )


def test_resumo_vazio_converte_para_none():
    """Converte resumo vazio em None."""

    publicacao = PublicacaoIES(
        instituicao="UFPI",
        titulo="Novo edital",
        url="https://ufpi.br/edital",
        resumo="   ",
    )

    assert publicacao.resumo is None


def test_data_vazia_converte_para_none():
    """Converte data vazia em None."""

    publicacao = PublicacaoIES(
        instituicao="UFPI",
        titulo="Novo edital",
        url="https://ufpi.br/edital",
        data="   ",
    )

    assert publicacao.data is None


def test_normalizar_data():
    """Remove espaços residuais da data da publicação."""

    publicacao = PublicacaoIES(
        instituicao="UFPI",
        titulo="Novo edital",
        url="https://ufpi.br/edital",
        data="  11/12/2026  ",
    )

    assert publicacao.data == "11/12/2026"
