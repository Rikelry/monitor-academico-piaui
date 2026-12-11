"""
Orquestra a coleta de publicações dos portais institucionais.

Este módulo coordena o processo de coleta das publicações da UFPI,
UESPI e IFPI. Também realiza a verificação das permissões de acesso,
gerencia tentativas alternativas com Selenium, enriquece os dados
extraídos e remove publicações duplicadas.
"""

import logging
import time
import httpx
import ssl

from monitor_academico_piaui.config import INTERVALO_REQUISICOES
from monitor_academico_piaui.governance import verificar_robots
from monitor_academico_piaui.http_client import criar_cliente
from monitor_academico_piaui.models import PublicacaoIES
from monitor_academico_piaui.selenium_fallback import obter_html_com_selenium
from monitor_academico_piaui.scraper import (
    extrair_publicacoes,
    extrair_detalhes_publicacao,
)

logger = logging.getLogger(__name__)


def eh_erro_certificado_ssl(erro: BaseException) -> bool:
    """
    Identifica erros relacionados à validação de certificados SSL.

    Percorre a cadeia de exceções, incluindo os atributos ``__cause__``
    e ``__context__``, para localizar uma eventual exceção 
    SSLCertVerificationError.

    Args:
        erro: Exceção original que será analisada.

    Returns:
        True se um erro de validação de certificado SSL for encontrado;
        False caso contrário.
    """

    pendentes = [erro]
    visitados = set()

    while pendentes:
        atual = pendentes.pop()

        if id(atual) in visitados:
            continue

        visitados.add(id(atual))

        if isinstance(atual, ssl.SSLCertVerificationError):
            return True

        if atual.__cause__ is not None:
            pendentes.append(atual.__cause__)

        if atual.__context__ is not None:
            pendentes.append(atual.__context__)

    return False


def enriquecer_publicacoes(
    publicacoes: list[PublicacaoIES],
    url_base: str,
) -> list[PublicacaoIES]:
    """
    Obtém informações complementares das publicações coletadas.

    Acessa individualmente as páginas das publicações permitidas pelo
    robots.txt para tentar extrair resumo e data.

    Respeita o intervalo configurado entre as requisições. Quando
    resumo e data não são encontrados no HTML estático, utiliza
    Selenium como alternativa.

    Também tenta acessar a página com Selenium em caso de falhas
    de conexão ou timeout do HTTPX. Se as tentativas falharem,
    preserva os dados originais da publicação.

    Args:
        publicacoes: Lista de publicações previamente coletadas.
        url_base: Endereço-base do portal utilizado na verificação
            das permissões de acesso.

    Returns:
        Lista de publicações com os detalhes encontrados.
        Publicações cujas páginas não puderam ser acessadas
        permanecem na lista sem enriquecimento.
    """
    publicacoes_atualizadas = []

    with criar_cliente() as cliente:
        for publicacao in publicacoes:
            url_noticia = str(publicacao.url)

            # Verifica se a página individual pode ser acessada.
            if not verificar_robots(url_base, url_noticia):
                logger.warning(
                    "Acesso à notícia não permitido: %s",
                    url_noticia,
                )
                publicacoes_atualizadas.append(publicacao)
                continue

            # Respeita o intervalo entre as requisições.
            time.sleep(INTERVALO_REQUISICOES)

            try:
                resposta = cliente.get(url_noticia)
                resposta.raise_for_status()

                detalhes = extrair_detalhes_publicacao(
                    html=resposta.text,
                    instituicao=publicacao.instituicao,
                )

                # Se nenhum detalhe foi encontrado no HTML estático,
                # tenta obter o conteúdo com Selenium.
                if not detalhes["resumo"] and not detalhes["data"]:
                    logger.warning(
                        "Detalhes não encontrados no HTML estático. "
                        "Tentando Selenium: %s",
                        url_noticia,
                    )

                    html = obter_html_com_selenium(url_noticia)

                    detalhes = extrair_detalhes_publicacao(
                        html=html,
                        instituicao=publicacao.instituicao,
                    )

                publicacao = publicacao.model_copy(
                    update={
                        "resumo": detalhes["resumo"],
                        "data": detalhes["data"],
                    }
                )

                logger.info(
                    "Detalhes extraídos: %s",
                    url_noticia,
                )

            except (httpx.ConnectError, httpx.TimeoutException) as erro:
                logger.warning(
                    "Falha de conexão ao acessar %s. Tentando Selenium: %s",
                    url_noticia,
                    erro,
                )

                try:
                    html = obter_html_com_selenium(url_noticia)

                    detalhes = extrair_detalhes_publicacao(
                        html=html,
                        instituicao=publicacao.instituicao,
                    )

                    publicacao = publicacao.model_copy(
                        update={
                            "resumo": detalhes["resumo"],
                            "data": detalhes["data"],
                        }
                    )

                except Exception:
                    logger.exception(
                        "Falha também no Selenium para %s.",
                        url_noticia,
                    )

            except httpx.HTTPError as erro:
                logger.warning(
                    "Não foi possível obter os detalhes de %s: %s",
                    url_noticia,
                    erro,
                )

            except Exception:
                logger.exception(
                    "Erro ao extrair detalhes de %s.",
                    url_noticia,
                )

            publicacoes_atualizadas.append(publicacao)

    return publicacoes_atualizadas


#: Configurações dos portais institucionais monitorados.
#:
#: Cada entrada contém o nome da instituição, a URL principal
#: e os seletores CSS utilizados para localizar publicações e títulos.
PORTAIS = [
    {
        "instituicao": "UFPI",
        "url": "https://ufpi.br/",
        "seletor_artigos": "div.text-overlay",
        "seletor_titulo": "h2.newsflash-title a[href]",
    },
    {
        "instituicao": "UESPI",
        "url": "https://uespi.br/",
        "seletor_artigos": "div.eael-entry-wrapper",
        "seletor_titulo": "a.eael-grid-post-link[href]",
    },
    {
        "instituicao": "IFPI",
        "url": "https://www.ifpi.edu.br/noticias",
        "seletor_artigos": "div.tileContent",
        "seletor_titulo": "h2.tileHeadline a.summary.url[href]",
    },
]


def coletar_portal(portal: dict) -> list[PublicacaoIES]:
    """
    Coleta publicações de um portal institucional.

    Verifica inicialmente as permissões de acesso pelo robots.txt.
    Tenta obter o conteúdo utilizando HTTPX e utiliza Selenium como
    alternativa em caso de falhas de conexão, timeout ou ausência
    de publicações no HTML estático.

    Falhas de validação de certificados SSL são identificadas
    separadamente e também acionam o fallback com Selenium.
    Outros erros HTTP, como respostas de erro do servidor,
    não acionam essa alternativa.

    Após obter o HTML, extrai e valida as publicações e tenta
    enriquecer cada registro com informações complementares.

    Args:
        portal: Dicionário contendo a instituição, sua URL e os
            seletores CSS utilizados na extração.

    Returns:
        Lista de publicações válidas encontradas no portal.
        Retorna uma lista vazia quando o acesso não é permitido
        ou quando ocorre uma falha que impede a coleta.
    """
    instituicao = portal["instituicao"]
    url = portal["url"]

    logger.info("Iniciando coleta: %s", instituicao)

    # Verifica as permissões antes de acessar o portal.
    if not verificar_robots(url, url):
        logger.warning("Coleta não autorizada para %s.", instituicao)
        return []

    html = None
    usou_selenium = False

    # Primeira tentativa: HTTPX.
    try:
        with criar_cliente() as cliente:
            resposta = cliente.get(url)
            resposta.raise_for_status()
            html = resposta.text

    except httpx.ConnectError as erro:
        if eh_erro_certificado_ssl(erro):
            logger.warning(
                "Falha na validação SSL de %s. "
                "Tentando Selenium com validação de certificados do navegador: %s",
                instituicao,
                erro,
            )
        else:
            logger.warning(
                "Falha de conexão HTTPX em %s. Tentando Selenium: %s",
                instituicao,
                erro,
            )

        try:
            html = obter_html_com_selenium(
                url,
                portal["seletor_artigos"],
            )
            usou_selenium = True

        except Exception:
            logger.exception(
                "Falha também no Selenium para %s.",
                instituicao,
            )
            return []

    except httpx.TimeoutException as erro:
        logger.warning(
            "Timeout HTTPX em %s. Tentando Selenium: %s",
            instituicao,
            erro,
        )

        try:
            html = obter_html_com_selenium(
                url,
                portal["seletor_artigos"],
            )
            usou_selenium = True

        except Exception:
            logger.exception(
                "Falha também no Selenium para %s.",
                instituicao,
            )
            return []

    except httpx.HTTPError as erro:
        logger.error(
            "Erro HTTP em %s. Selenium não será utilizado: %s",
            instituicao,
            erro,
        )
        return []

    # Extrai e valida as publicações.
    publicacoes = extrair_publicacoes(
        html=html,
        instituicao=instituicao,
        seletor_artigos=portal["seletor_artigos"],
        seletor_titulo=portal["seletor_titulo"],
        url_base=url,
    )

    # Se o HTML estático não apresentar publicações, tenta Selenium.
    if not publicacoes and not usou_selenium:
        logger.warning(
            "Nenhuma publicação encontrada em HTML estático para %s. "
            "Tentando Selenium.",
            instituicao,
        )

        try:
            html = obter_html_com_selenium(
                url,
                portal["seletor_artigos"],
            )

            publicacoes = extrair_publicacoes(
                html=html,
                instituicao=instituicao,
                seletor_artigos=portal["seletor_artigos"],
                seletor_titulo=portal["seletor_titulo"],
                url_base=url,
            )

        except Exception:
            logger.exception(
                "Falha no fallback Selenium para %s.",
                instituicao,
            )

    publicacoes = enriquecer_publicacoes(
        publicacoes=publicacoes,
        url_base=url,
    )

    logger.info(
        "%s: %d publicação(ões) coletada(s).",
        instituicao,
        len(publicacoes),
    )

    return publicacoes


def coletar_todas() -> list[PublicacaoIES]:
    """
    Executa a coleta dos portais institucionais cadastrados.

    Processa cada portal de forma independente, permitindo que uma
    falha em uma instituição não interrompa a coleta das demais.

    Respeita o intervalo configurado entre as instituições e remove
    registros duplicados utilizando a URL da publicação como critério.

    Returns:
        Lista consolidada de publicações únicas das instituições
        cadastradas em PORTAIS.
    """

    todas_publicacoes = []

    for indice, portal in enumerate(PORTAIS):
        try:
            publicacoes = coletar_portal(portal)
            todas_publicacoes.extend(publicacoes)

        except Exception:
            logger.exception(
                "Erro inesperado durante a coleta de %s.",
                portal["instituicao"],
            )

        # Aguarda antes de iniciar a próxima instituição.
        if indice < len(PORTAIS) - 1:
            time.sleep(INTERVALO_REQUISICOES)

    # Remove duplicatas pela URL.
    publicacoes_unicas = []
    urls_processadas = set()

    for publicacao in todas_publicacoes:
        url = str(publicacao.url)

        if url not in urls_processadas:
            publicacoes_unicas.append(publicacao)
            urls_processadas.add(url)

    resultado = publicacoes_unicas

    logger.info(
        "Coleta finalizada. Total de publicações únicas: %d.",
        len(resultado),
    )

    return resultado
