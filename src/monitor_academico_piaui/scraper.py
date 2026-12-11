"""
Extração e interpretação de publicações institucionais.

Este módulo utiliza BeautifulSoup para analisar o HTML dos portais
institucionais e localizar publicações por meio de seletores CSS.

Também extrai informações complementares, como resumo e data,
das páginas individuais de notícias.
"""

from bs4 import BeautifulSoup
from urllib.parse import urljoin

from monitor_academico_piaui.config import LIMITE_REGISTROS
from monitor_academico_piaui.models import PublicacaoIES
from pydantic import ValidationError


def extrair_publicacoes(
    html: str,
    instituicao: str,
    seletor_artigos: str,
    seletor_titulo: str,
    url_base: str,
) -> list[PublicacaoIES]:
    """
    Extrai publicações de uma página HTML usando seletores CSS.

    Analisa os elementos identificados pelo seletor de artigos e
    procura, em cada um deles, o elemento que contém o título e o link
    da publicação.

    Publicações sem título ou URL são ignoradas. Os dados passam
    pela validação do modelo PublicacaoIES, e a extração é interrompida
    ao atingir o limite de registros configurado no projeto.

    URLs relativas são convertidas em URLs absolutas utilizando
    urljoin() e o endereço-base do portal.

    Args:
        html: Conteúdo HTML da página que será analisada.
        instituicao: Sigla da instituição responsável pelas publicações.
        seletor_artigos: Seletor CSS utilizado para localizar os artigos.
        seletor_titulo: Seletor CSS utilizado para localizar o título
            e o link dentro de cada artigo.
        url_base: Endereço-base utilizado para construir URLs absolutas.

    Returns:
        Lista de objetos PublicacaoIES com os dados extraídos e
        validados. Retorna uma lista vazia quando nenhum registro válido
        é encontrado.
    """

    soup = BeautifulSoup(html, "html.parser")

    artigos = soup.select(seletor_artigos)

    publicacoes = []

    for artigo in artigos:
        elemento_titulo = artigo.select_one(seletor_titulo)

        if not elemento_titulo:
            continue

        titulo = elemento_titulo.get_text(strip=True)
        href = elemento_titulo.get("href")

        if not titulo or not href:
            continue

        url = urljoin(url_base, href)

        if not url.startswith(("http://", "https://")):
            continue

        try:
            publicacao = PublicacaoIES(
                instituicao=instituicao,
                titulo=titulo,
                url=url,
            )
        except ValidationError:
            continue

        publicacoes.append(publicacao)

        if len(publicacoes) >= LIMITE_REGISTROS:
            break

    return publicacoes


def extrair_publicacoes_uespi(html: str) -> list[PublicacaoIES]:
    """
    Extrai publicações da página inicial da UESPI.

    Utiliza os seletores CSS específicos da estrutura de notícias
    do portal da Universidade Estadual do Piauí.

    Args:
        html: Conteúdo HTML da página inicial da UESPI.

    Returns:
        Lista de publicações da UESPI validadas pelo modelo
        PublicacaoIES.
    """

    return extrair_publicacoes(
        html=html,
        instituicao="UESPI",
        seletor_artigos="div.eael-entry-wrapper",
        seletor_titulo="a.eael-grid-post-link[href]",
        url_base="https://uespi.br/",
    )


def extrair_publicacoes_ifpi(html: str) -> list[PublicacaoIES]:
    """
    Extrai publicações da página inicial do IFPI.

    Utiliza os seletores CSS específicos da estrutura de notícias
    do portal do Instituto Federal do Piauí.

    Args:
        html: Conteúdo HTML da página inicial do IFPI.

    Returns:
        Lista de publicações do IFPI validadas pelo modelo
        PublicacaoIES.
    """

    return extrair_publicacoes(
        html=html,
        instituicao="IFPI",
        seletor_artigos="div.tileContent",
        seletor_titulo="h2.tileHeadline a.summary.url[href]",
        url_base="https://www.ifpi.edu.br/noticias",
    )


def extrair_publicacoes_ufpi(html: str) -> list[PublicacaoIES]:
    """
    Extrai publicações da página inicial da UFPI.

    Utiliza seletores CSS específicos da estrutura de notícias
    do portal da Universidade Federal do Piauí.

    Args:
        html: Conteúdo HTML da página inicial da UFPI.

    Returns:
        Lista de publicações da UFPI validadas pelo modelo
        PublicacaoIES.
    """

    return extrair_publicacoes(
        html=html,
        instituicao="UFPI",
        seletor_artigos="div.text-overlay",
        seletor_titulo="h2.newsflash-title a[href]",
        url_base="https://ufpi.br/",
    )


def extrair_detalhes_publicacao(
    html: str,
    instituicao: str,
) -> dict[str, str | None]:
    """
    Extrai o resumo e a data de uma notícia individual.

    A extração utiliza seletores específicos para cada portal.
    Na UESPI, procura a data e o primeiro parágrafo válido do conteúdo.
    No IFPI, procura a data e o primeiro parágrafo válido da área
    principal da notícia.

    Parágrafos vazios, identificação de autoria e textos de imagem
    são ignorados conforme as regras específicas de cada instituição.

    Args:
        html: Conteúdo HTML da página individual da notícia.
        instituicao: Sigla da instituição responsável pela notícia.
            Atualmente, a extração específica de detalhes está implementada
            para UESPI e IFPI. Para UFPI e instituições não tratadas,
            os valores permanecem None.

    Returns:
        Dicionário com as chaves ``resumo`` e ``data``. Os valores
        são strings quando encontrados ou None quando não disponíveis.
        Para instituições não tratadas, ambos os valores permanecem None.
    """

    soup = BeautifulSoup(html, "html.parser")

    resumo = None
    data = None

    if instituicao == "UESPI":
        elemento_data = soup.select_one("span.entry-date time")

        if elemento_data:
            data = elemento_data.get_text(" ", strip=True) or None

        paragrafos = soup.select(".entry-content p")

        for paragrafo in paragrafos:
            texto = paragrafo.get_text(" ", strip=True)

            # Ignora parágrafos vazios e a identificação do autor.
            if texto and not texto.lower().startswith("por "):
                resumo = texto
                break

    elif instituicao == "IFPI":
        elemento_data = soup.select_one('span[property="rnews:datePublished"]')

        if elemento_data:
            data = elemento_data.get_text(" ", strip=True) or None

        # Busca o conteúdo principal da notícia.
        conteudo = soup.select_one(".newsLeftPane")

        if conteudo:
            paragrafos = conteudo.select("p")

            for paragrafo in paragrafos:
                # Ignora legendas e textos de imagens.
                if paragrafo.find_parent(class_="newsImageContainer"):
                    continue

                texto = paragrafo.get_text(" ", strip=True)

                # Ignora parágrafos vazios ou genéricos.
                if texto and texto.lower() != "notícias":
                    resumo = texto
                    break

    return {
        "resumo": resumo,
        "data": data,
    }
