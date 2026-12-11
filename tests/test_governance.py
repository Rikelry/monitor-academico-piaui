import httpx
import pytest

from unittest.mock import Mock, patch

from monitor_academico_piaui.governance import (
    _CACHE_ROBOTS,
    verificar_robots,
)


@pytest.fixture(autouse=True)
def limpar_cache_robots():
    _CACHE_ROBOTS.clear()
    yield
    _CACHE_ROBOTS.clear()


def test_acesso_permitido():
    resposta = Mock()
    resposta.status_code = 200
    resposta.text = "User-agent: *\nAllow: /"

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is True


def test_acesso_bloqueado():
    resposta = Mock()
    resposta.status_code = 200
    resposta.text = "User-agent: *\nDisallow: /"

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is False


def test_falha_na_consulta():
    with patch(
        "monitor_academico_piaui.governance.httpx.Client"
    ) as cliente:
        cliente.return_value.__enter__.return_value.get.side_effect = (
            httpx.ConnectError("Falha de conexão")
        )

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is False


def test_robots_nao_encontrado_permite_acesso():
    resposta = Mock()
    resposta.status_code = 404

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is True


def test_erro_servidor_bloqueia_acesso():
    resposta = Mock()
    resposta.status_code = 503
    resposta.raise_for_status.side_effect = httpx.HTTPStatusError(
        "Erro do servidor",
        request=httpx.Request(
            "GET",
            "https://exemplo.edu.br/robots.txt",
        ),
        response=httpx.Response(503),
    )

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is False


def test_reutilizar_cache_robots():
    resposta = Mock()
    resposta.status_code = 200
    resposta.text = "User-agent: *\nAllow: /"

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        primeiro_resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticia-1",
        )

        segundo_resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticia-2",
        )

    assert primeiro_resultado is True
    assert segundo_resultado is True

    # O robots.txt deve ter sido baixado apenas uma vez.
    assert cliente.return_value.__enter__.return_value.get.call_count == 1


def test_nao_armazenar_falha_de_conexao():
    resposta = Mock()
    resposta.status_code = 200
    resposta.text = "User-agent: *\nAllow: /"

    with patch(
        "monitor_academico_piaui.governance.httpx.Client"
    ) as cliente:
        requisicao = (
            cliente.return_value.__enter__.return_value.get
        )

        requisicao.side_effect = [
            httpx.ConnectError("Falha temporária"),
            resposta,
        ]

        primeiro_resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticia",
        )

        segundo_resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticia",
        )

    assert primeiro_resultado is False
    assert segundo_resultado is True
    assert requisicao.call_count == 2


@pytest.mark.parametrize("status_code", [401, 403])
def test_acesso_negado_ao_robots_bloqueia(status_code):
    """Respostas HTTP 401 e 403 devem bloquear a coleta."""

    resposta = Mock()
    resposta.status_code = status_code

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is False


def test_robots_permanentemente_indisponivel_permite_acesso():
    """HTTP 410 indica ausência permanente do robots.txt."""

    resposta = Mock()
    resposta.status_code = 410

    with patch("monitor_academico_piaui.governance.httpx.Client") as cliente:
        cliente.return_value.__enter__.return_value.get.return_value = resposta

        resultado = verificar_robots(
            "https://exemplo.edu.br/",
            "https://exemplo.edu.br/noticias",
        )

    assert resultado is True
