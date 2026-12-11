"""
Coleta alternativa de HTML utilizando Selenium e Firefox.

Este módulo fornece um mecanismo alternativo de obtenção do HTML
de páginas institucionais por meio de um navegador Firefox em modo
headless.

A implementação utiliza espera explícita para aguardar a presença
de um elemento da página antes de retornar seu conteúdo. O navegador
é encerrado ao final da operação, inclusive quando ocorre uma falha.
"""

import logging

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from monitor_academico_piaui.config import SELENIUM_WAIT_SECONDS


logger = logging.getLogger(__name__)


def obter_html_com_selenium(
    url: str,
    seletor_espera: str = "body",
) -> str:
    """
    Obtém o HTML renderizado de uma página utilizando Firefox headless.

    Inicializa o Firefox em modo headless, acessa a URL informada
    e aguarda explicitamente a presença de um elemento identificado
    por um seletor CSS.

    O tempo máximo de espera é definido pela constante
    SELENIUM_WAIT_SECONDS. Após a operação, o navegador é encerrado
    no bloco finally, inclusive quando ocorre uma exceção durante
    a inicialização, navegação ou espera pelo elemento.

    Args:
        url: Endereço da página que será acessada.
        seletor_espera: Seletor CSS do elemento cuja presença deve
            ser aguardada. Por padrão, utiliza o elemento body.

    Returns:
        Código-fonte HTML renderizado pelo navegador após a presença
        do elemento esperado.

    Raises:
        WebDriverException: Pode ocorrer durante a inicialização
            do navegador ou a navegação.
        TimeoutException: Caso o elemento esperado não apareça
            dentro do tempo configurado.
    """

    opcoes = Options()
    opcoes.add_argument("--headless")

    driver = None

    try:
        logger.info("Iniciando Firefox headless para acessar: %s", url)

        driver = webdriver.Firefox(options=opcoes)

        driver.get(url)

        WebDriverWait(
            driver,
            SELENIUM_WAIT_SECONDS,
        ).until(EC.presence_of_element_located((By.CSS_SELECTOR, seletor_espera)))

        logger.info("Página carregada com Selenium: %s", url)

        return driver.page_source

    finally:
        if driver is not None:
            try:
                driver.quit()
                logger.info("Firefox encerrado.")
            except Exception:
                logger.exception("Falha ao encerrar o Firefox.")
