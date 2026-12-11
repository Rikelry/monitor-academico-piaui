from monitor_academico_piaui.scraper import (
    extrair_publicacoes_uespi, 
    extrair_publicacoes_ifpi,
    extrair_detalhes_publicacao,
    extrair_publicacoes,
)


def test_extrair_publicacoes_uespi():
    html = """
    <html>
        <body>
            <div class="eael-entry-wrapper">
                <header class="eael-entry-header">
                    <h5 class="eael-entry-title">
                        <a class="eael-grid-post-link" href="https://uespi.br/noticia-1/">
                            Primeira notícia
                        </a>
                    </h5>
                </header>
            </div>

            <div class="eael-entry-wrapper">
                <header class="eael-entry-header">
                    <h5 class="eael-entry-title">
                        <a class="eael-grid-post-link" href="https://uespi.br/noticia-2/">
                            Segunda notícia
                        </a>
                    </h5>
                </header>
            </div>
        </body>
    </html>
    """

    publicacoes = extrair_publicacoes_uespi(html)

    assert len(publicacoes) == 2
    assert publicacoes[0].instituicao == "UESPI"
    assert publicacoes[0].titulo == "Primeira notícia"
    assert str(publicacoes[0].url) == "https://uespi.br/noticia-1/"
    assert publicacoes[1].titulo == "Segunda notícia"


def test_ignorar_artigos_incompletos():
    html = """
    <html>
        <body>
            <div class="eael-entry-wrapper">
                <h5 class="eael-entry-title">
                    <a class="eael-grid-post-link"
                    href="https://uespi.br/noticia-valida/">
                        Notícia válida
                    </a>
                </h5>
            </div>

            <div class="eael-entry-wrapper">
                <h5 class="eael-entry-title"></h5>
            </div>

            <div class="eael-entry-wrapper">
                <h5 class="eael-entry-title">
                    <a class="eael-grid-post-link">
                        Notícia sem link
                    </a>
                </h5>
            </div>
        </body>
    </html>
    """

    publicacoes = extrair_publicacoes_uespi(html)

    assert len(publicacoes) == 1
    assert publicacoes[0].titulo == "Notícia válida"


def test_extrair_publicacoes_ifpi():
    html = """
    <html>
        <body>
            <div class="tileContent">
                <h2 class="tileHeadline">
                    <a class="summary url" href="https://www.ifpi.edu.br/noticias/noticia-1">
                        Primeira notícia do IFPI
                    </a>
                </h2>
            </div>

            <div class="tileContent">
                <h2 class="tileHeadline">
                    <a class="summary url" href="https://www.ifpi.edu.br/noticias/noticia-2">
                        Segunda notícia do IFPI
                    </a>
                </h2>
            </div>
        </body>
    </html>
    """

    publicacoes = extrair_publicacoes_ifpi(html)

    assert len(publicacoes) == 2
    assert publicacoes[0].instituicao == "IFPI"
    assert publicacoes[0].titulo == "Primeira notícia do IFPI"
    assert str(publicacoes[0].url) == ("https://www.ifpi.edu.br/noticias/noticia-1")
    assert publicacoes[1].titulo == "Segunda notícia do IFPI"


def test_extrair_detalhes_uespi():
    html = """
    <article>
        <span class="entry-date">
            <a>
                <time datetime="">dez 7,2026</time>
            </a>
        </span>

        <div class="entry-content">
            <p>Por Edmilson Silva</p>
            <p>Resumo da notícia da UESPI.</p>
            <p>Segundo parágrafo da notícia.</p>
        </div>
    </article>
    """

    detalhes = extrair_detalhes_publicacao(html, "UESPI")

    assert detalhes["data"] == "dez 7,2026"
    assert detalhes["resumo"] == "Resumo da notícia da UESPI."


def test_extrair_detalhes_ifpi():
    html = """
    <article>
        <p class="section">Notícias</p>

        <div class="documentByLine">
            <span property="rnews:datePublished">
                04/12/2026 19h17
            </span>
        </div>

        <div class="newsLeftPane">
            <div class="newsImageContainer">
                <p class="discreet">Legenda da imagem</p>
            </div>

            <div>
                <p>
                    O IFPI conquistou destaque em uma competição nacional.
                </p>

                <p>
                    A instituição foi reconhecida pelo resultado alcançado.
                </p>
            </div>
        </div>
    </article>
    """

    resultado = extrair_detalhes_publicacao(
        html=html,
        instituicao="IFPI",
    )

    assert resultado["data"] == "04/12/2026 19h17"
    assert resultado["resumo"] == (
        "O IFPI conquistou destaque em uma competição nacional."
    )


def test_converter_url_relativa_para_absoluta():
    html = """
    <article class="eael-grid-post">
        <h5 class="eael-entry-title">
            <a href="/noticias/edital-2026">
                Edital 2026
            </a>
        </h5>
    </article>
    """

    publicacoes = extrair_publicacoes(
        html=html,
        instituicao="UESPI",
        seletor_artigos="article.eael-grid-post",
        seletor_titulo=".eael-entry-title a",
        url_base="https://uespi.br/",
    )

    assert len(publicacoes) == 1
    assert str(publicacoes[0].url) == (
        "https://uespi.br/noticias/edital-2026"
    )


def test_extrair_publicacoes_ufpi():
    from monitor_academico_piaui.scraper import extrair_publicacoes_ufpi

    html = """
    <div class="text-overlay">
        <h2 class="newsflash-title">
            <a href="/noticias/edital">Edital da UFPI</a>
        </h2>
    </div>
    """

    publicacoes = extrair_publicacoes_ufpi(html)

    assert len(publicacoes) == 1
    assert publicacoes[0].instituicao == "UFPI"
    assert publicacoes[0].titulo == "Edital da UFPI"
    assert str(publicacoes[0].url) == "https://ufpi.br/noticias/edital"


def test_respeitar_limite_de_registros():
    from monitor_academico_piaui.config import LIMITE_REGISTROS

    artigos = "".join(
        f"""
        <div class="artigo">
            <a href="/noticia-{i}">Notícia {i}</a>
        </div>
        """
        for i in range(LIMITE_REGISTROS + 3)
    )

    publicacoes = extrair_publicacoes(
        html=artigos,
        instituicao="UESPI",
        seletor_artigos=".artigo",
        seletor_titulo="a",
        url_base="https://uespi.br/",
    )

    assert len(publicacoes) == LIMITE_REGISTROS


def test_rejeitar_url_com_esquema_invalido():
    html = """
    <div class="artigo">
        <a href="javascript:alert('teste')">Link inválido</a>
    </div>
    """

    publicacoes = extrair_publicacoes(
        html=html,
        instituicao="UESPI",
        seletor_artigos=".artigo",
        seletor_titulo="a",
        url_base="https://uespi.br/",
    )

    assert publicacoes == []


def test_detalhes_ufpi_nao_implementados():
    html = """
    <html>
        <body>
            <p>Notícia da UFPI.</p>
        </body>
    </html>
    """

    detalhes = extrair_detalhes_publicacao(html, "UFPI")

    assert detalhes["resumo"] is None
    assert detalhes["data"] is None


def test_ignorar_artigo_sem_elemento_titulo():
    html = """
    <div class="artigo">
        <p>Conteúdo sem link de notícia.</p>
    </div>
    """

    publicacoes = extrair_publicacoes(
        html=html,
        instituicao="UESPI",
        seletor_artigos=".artigo",
        seletor_titulo="a",
        url_base="https://uespi.br/",
    )

    assert publicacoes == []
