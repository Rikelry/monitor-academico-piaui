"""
Gerenciamento das políticas de acesso dos portais institucionais.

Este módulo consulta e interpreta arquivos robots.txt para verificar
se o coletor possui permissão para acessar páginas dos portais.

As regras são interpretadas por RobotFileParser e armazenadas em cache
durante a execução, evitando consultas HTTP desnecessárias.

Em caso de falha na verificação das permissões, o acesso é bloqueado
preventivamente, respeitando uma política de coleta conservadora.
"""

import logging
import ssl
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup

from monitor_academico_piaui.config import (
    TIMEOUT,
    USER_AGENT,
)
from monitor_academico_piaui.selenium_fallback import obter_html_com_selenium

import httpx


logger = logging.getLogger(__name__)


#: Cache das regras de acesso consultadas durante a execução.
#:
#: As chaves são tuplas contendo a URL do robots.txt e o User-Agent.
#: Os valores armazenam um RobotFileParser ou um booleano que
#: representa uma decisão de acesso quando o arquivo está indisponível
#: ou quando não foi possível obter suas regras.
_CACHE_ROBOTS: dict[tuple[str, str], RobotFileParser | bool] = {}


def _eh_erro_certificado_ssl(erro: Exception) -> bool:
    """
    Identifica se uma exceção HTTPX foi causada por erro de certificado SSL.
    """

    atual = erro

    while atual is not None:
        if isinstance(atual, ssl.SSLCertVerificationError):
            return True

        atual = atual.__cause__ or atual.__context__

    return False


def _interpretar_robots_do_selenium(robots_url: str) -> RobotFileParser:
    """
    Obtém o conteúdo do robots.txt via Selenium e o interpreta.

    Usado apenas como fallback quando o HTTPX falha por erro de
    certificado SSL. O conteúdo carregado pelo navegador é extraído
    do body e entregue ao RobotFileParser.

    Levanta exceção se o Selenium falhar ou se o conteúdo obtido
    não parecer um robots.txt válido.
    """

    html = obter_html_com_selenium(
        robots_url,
        seletor_espera="body",
    )

    soup = BeautifulSoup(html, "html.parser")
    conteudo = soup.get_text()

    parser = RobotFileParser()
    parser.parse(conteudo.splitlines())

    return parser


def verificar_robots(url_base: str, url_destino: str) -> bool:
    """
    Verifica se o acesso a uma URL é permitido pelo robots.txt.

    Consulta o arquivo robots.txt utilizando HTTPX e interpreta suas
    regras por meio de RobotFileParser.

    As regras consultadas são armazenadas em cache para evitar
    requisições repetidas durante a execução do coletor.

    Adota uma política conservadora: quando não é possível verificar
    as permissões de acesso, a coleta é bloqueada preventivamente.

    Respostas HTTP 404 e 410 são interpretadas como ausência do arquivo
    robots.txt. Respostas de acesso negado e demais falhas HTTP não
    autorizam a coleta.

    Quando o HTTPX falha por erro de certificado SSL, tenta obter o
    robots.txt via Selenium. Se o fallback também falhar, a coleta é
    bloqueada.

    Args:
        url_base: URL principal do portal institucional.
        url_destino: URL específica cujo acesso será verificado.

    Returns:
        True se o acesso for permitido pelo robots.txt ou se o arquivo
        estiver ausente (HTTP 404 ou 410).

        False se o acesso estiver bloqueado pelas regras ou se ocorrer
        alguma falha que impeça a verificação das permissões.
    """

    robots_url = urljoin(url_base, "/robots.txt")
    chave_cache = (robots_url, USER_AGENT)

    try:
        # Verifica se as regras já foram consultadas anteriormente.
        if chave_cache in _CACHE_ROBOTS:
            regras = _CACHE_ROBOTS[chave_cache]

        else:
            regras = None
            resposta = None

            try:
                with httpx.Client(
                    timeout=TIMEOUT,
                    follow_redirects=True,
                    headers={"User-Agent": USER_AGENT},
                ) as client:
                    resposta = client.get(robots_url)

            except httpx.ConnectError as erro:
                if not _eh_erro_certificado_ssl(erro):
                    raise

                logger.warning(
                    "Falha de certificado SSL ao consultar %s. "
                    "Tentando obter robots.txt pelo Selenium.",
                    robots_url,
                )

                # Fallback: obtém o robots.txt pelo navegador.
                # Se o Selenium falhar, a exceção propaga e a coleta
                # é bloqueada pelo handler externo.
                parser = _interpretar_robots_do_selenium(robots_url)

                regras = parser
                _CACHE_ROBOTS[chave_cache] = regras

            if regras is None:
                status = resposta.status_code

                # Ausência do robots.txt: não existem regras publicadas
                # nesse endereço, conforme a política adotada pelo coletor.
                if status in (404, 410):
                    logger.warning(
                        "robots.txt não encontrado (HTTP %d): %s",
                        status,
                        robots_url,
                    )

                    regras = True

                # Acesso negado: não presumir autorização para coleta.
                elif status in (401, 403):
                    logger.warning(
                        "Acesso negado ao robots.txt (HTTP %d): %s",
                        status,
                        robots_url,
                    )

                    regras = False

                else:
                    # Outras respostas HTTP malsucedidas geram exceção.
                    resposta.raise_for_status()

                    parser = RobotFileParser()
                    parser.parse(resposta.text.splitlines())

                    regras = parser

                _CACHE_ROBOTS[chave_cache] = regras

        # Interpreta a decisão armazenada no cache.
        if regras is True:
            permitido = True

        elif regras is False:
            permitido = False

        else:
            permitido = regras.can_fetch(USER_AGENT, url_destino)

        if permitido:
            logger.info(
                "Acesso permitido pelo robots.txt: %s",
                url_destino,
            )
        else:
            logger.warning(
                "Acesso bloqueado pelo robots.txt: %s",
                url_destino,
            )

        return permitido

    except httpx.HTTPError as erro:
        logger.error(
            "Falha HTTP ao consultar robots.txt de %s: %s",
            url_base,
            erro,
        )

        return False

    except Exception:
        logger.exception(
            "Erro inesperado ao verificar robots.txt de %s",
            url_base,
        )

        return False
