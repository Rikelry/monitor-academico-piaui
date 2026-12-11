import ssl
from unittest.mock import patch

import httpx

from monitor_academico_piaui.collector import (
    coletar_portal,
    coletar_todas,
)
from monitor_academico_piaui.models import PublicacaoIES


def criar_portal_uespi():
    return {
        "instituicao": "UESPI",
        "url": "https://uespi.br/",
        "seletor_artigos": "article.eael-grid-post",
        "seletor_titulo": ".eael-entry-title a",
    }


def criar_html_homepage_uespi():
    return """
    <article class="eael-grid-post">
        <h5 class="eael-entry-title">
            <a href="https://uespi.br/noticia-teste">
                Notícia de teste
            </a>
        </h5>
    </article>
    """


def criar_html_detalhes_uespi():
    return """
    <span class="entry-date">
        <a><time>dez 7, 2026</time></a>
    </span>

    <div class="entry-content">
        <p>Por Autor de Teste</p>
        <p>Este é o resumo da notícia de teste.</p>
    </div>
    """


def criar_resposta(url, conteudo, status=200):
    return httpx.Response(
        status,
        text=conteudo,
        request=httpx.Request("GET", url),
    )


def test_portal_bloqueado_nao_e_acessado():
    portal = criar_portal_uespi()

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=False,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
    ):
        resultado = coletar_portal(portal)

    assert resultado == []
    cliente_mock.assert_not_called()


def test_usar_selenium_quando_httpx_falhar():
    portal = {
        "instituicao": "IFPI",
        "url": "https://www.ifpi.edu.br/",
        "seletor_artigos": "#tile_banner_rotativo li",
        "seletor_titulo": "a.banner[href]",
    }

    html = """
    <ul id="tile_banner_rotativo">
        <li>
            <a class="banner" href="https://www.ifpi.edu.br/noticia">
                <span class="title">Notícia do IFPI</span>
            </a>
        </li>
    </ul>
    """

    resposta_detalhes = criar_resposta(
        "https://www.ifpi.edu.br/noticia",
        """
        <div class="newsLeftPane">
            <p>Resumo da notícia.</p>
        </div>
        """,
    )

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.obter_html_com_selenium",
            return_value=html,
        ) as selenium_mock,
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        cliente_mock.return_value.__enter__.return_value.get.side_effect = [
            httpx.ConnectError("Falha de conexão"),
            resposta_detalhes,
        ]

        resultado = coletar_portal(portal)

    assert len(resultado) == 1
    assert resultado[0].instituicao == "IFPI"
    assert resultado[0].titulo == "Notícia do IFPI"

    selenium_mock.assert_called_once()


def test_usar_selenium_quando_certificado_ssl_falhar():
    portal = {
        "instituicao": "UFPI",
        "url": "https://ufpi.br/",
        "seletor_artigos": "article",
        "seletor_titulo": "h2 a[href]",
    }

    erro_ssl = ssl.SSLCertVerificationError(
        1,
        "certificate verify failed",
    )

    erro_conexao = httpx.ConnectError(
        "Falha de certificado SSL",
        request=httpx.Request("GET", portal["url"]),
    )
    erro_conexao.__cause__ = erro_ssl

    html_teste = """
    <html>
        <body>
            <article>
                <h2>
                    <a href="/noticia-teste">
                        Notícia de teste
                    </a>
                </h2>
            </article>
        </body>
    </html>
    """

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.obter_html_com_selenium",
            return_value=html_teste,
        ) as selenium_mock,
        patch(
            "monitor_academico_piaui.collector.enriquecer_publicacoes",
            side_effect=lambda publicacoes, url_base: publicacoes,
        ),
    ):
        cliente_mock.return_value.__enter__.return_value.get.side_effect = (
            erro_conexao
        )

        resultado = coletar_portal(portal)

    selenium_mock.assert_called_once_with(
        portal["url"],
        portal["seletor_artigos"],
    )

    assert len(resultado) == 1
    assert resultado[0].instituicao == "UFPI"



def test_nao_usar_selenium_quando_http_403():
    portal = criar_portal_uespi()

    resposta = criar_resposta(
        portal["url"],
        "",
        status=403,
    )

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.obter_html_com_selenium"
        ) as selenium_mock,
    ):
        cliente_mock.return_value.__enter__.return_value.get.return_value = (
            resposta
        )

        resultado = coletar_portal(portal)

    assert resultado == []
    selenium_mock.assert_not_called()


def test_extrair_detalhes_das_publicacoes():
    portal = criar_portal_uespi()

    resposta_homepage = criar_resposta(
        portal["url"],
        criar_html_homepage_uespi(),
    )

    resposta_detalhes = criar_resposta(
        "https://uespi.br/noticia-teste",
        criar_html_detalhes_uespi(),
    )

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ) as robots_mock,
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        cliente_mock.return_value.__enter__.return_value.get.side_effect = [
            resposta_homepage,
            resposta_detalhes,
        ]

        resultado = coletar_portal(portal)

    assert len(resultado) == 1
    assert resultado[0].titulo == "Notícia de teste"
    assert resultado[0].resumo == "Este é o resumo da notícia de teste."
    assert resultado[0].data == "dez 7, 2026"

    assert robots_mock.call_count == 2


def test_preservar_publicacao_quando_noticia_for_bloqueada():
    portal = criar_portal_uespi()

    resposta_homepage = criar_resposta(
        portal["url"],
        criar_html_homepage_uespi(),
    )

    with (
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            side_effect=[True, False],
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
    ):
        cliente_mock.return_value.__enter__.return_value.get.return_value = (
            resposta_homepage
        )

        resultado = coletar_portal(portal)

    assert len(resultado) == 1
    assert resultado[0].titulo == "Notícia de teste"
    assert resultado[0].resumo is None
    assert resultado[0].data is None

    # Apenas a página inicial foi consultada.
    assert (
        cliente_mock.return_value.__enter__.return_value.get.call_count
        == 1
    )


def test_preservar_publicacao_quando_detalhes_falharem():
    portal = criar_portal_uespi()

    resposta_homepage = criar_resposta(
        portal["url"],
        criar_html_homepage_uespi(),
    )

    resposta_erro = criar_resposta(
        "https://uespi.br/noticia-teste",
        "",
        status=500,
    )

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        cliente_mock.return_value.__enter__.return_value.get.side_effect = [
            resposta_homepage,
            resposta_erro,
        ]

        resultado = coletar_portal(portal)

    assert len(resultado) == 1
    assert resultado[0].titulo == "Notícia de teste"
    assert resultado[0].resumo is None
    assert resultado[0].data is None


def test_coletar_todas_isola_falhas():
    publicacao = PublicacaoIES(
        instituicao="UESPI",
        titulo="Notícia de teste",
        url="https://uespi.br/noticia",
    )

    with (
        patch(
            "monitor_academico_piaui.collector.coletar_portal",
            side_effect=[
                RuntimeError("Falha na UFPI"),
                [publicacao],
                [],
            ],
        ) as coletar_mock,
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        resultado = coletar_todas()

    assert len(resultado) == 1
    assert resultado[0].instituicao == "UESPI"
    assert coletar_mock.call_count == 3


def test_remover_publicacoes_duplicadas():

    publicacao = PublicacaoIES(
        instituicao="IFPI",
        titulo="Notícia de teste",
        url="https://www.ifpi.edu.br/noticia",
    )

    with (
        patch(
            "monitor_academico_piaui.collector.coletar_portal",
            return_value=[publicacao, publicacao],
        ),
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        resultado = coletar_todas()

    assert len(resultado) == 1


def test_usar_selenium_quando_html_estatico_nao_tiver_publicacoes():
    portal = criar_portal_uespi()

    # HTTPX consegue acessar o portal, mas não encontra publicações.
    html_estatico = """
    <html>
        <body>
            <h1>Portal da UESPI</h1>
        </body>
    </html>
    """

    # Selenium encontra uma publicação após carregar o JavaScript.
    html_dinamico = criar_html_homepage_uespi()

    resposta_homepage = criar_resposta(
        portal["url"],
        html_estatico,
    )

    resposta_detalhes = criar_resposta(
        "https://uespi.br/noticia-teste",
        criar_html_detalhes_uespi(),
    )

    with (
        patch(
            "monitor_academico_piaui.collector.verificar_robots",
            return_value=True,
        ),
        patch(
            "monitor_academico_piaui.collector.criar_cliente"
        ) as cliente_mock,
        patch(
            "monitor_academico_piaui.collector.obter_html_com_selenium",
            return_value=html_dinamico,
        ) as selenium_mock,
        patch(
            "monitor_academico_piaui.collector.time.sleep"
        ),
    ):
        cliente_mock.return_value.__enter__.return_value.get.side_effect = [
            resposta_homepage,
            resposta_detalhes,
        ]

        resultado = coletar_portal(portal)

    assert len(resultado) == 1
    assert resultado[0].titulo == "Notícia de teste"
    assert str(resultado[0].url) == "https://uespi.br/noticia-teste"

    selenium_mock.assert_called_once_with(
        portal["url"],
        portal["seletor_artigos"],
    )
