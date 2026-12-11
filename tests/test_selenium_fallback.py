from unittest.mock import MagicMock, patch

import pytest

from monitor_academico_piaui.selenium_fallback import (
    obter_html_com_selenium,
)


def test_obter_html_com_selenium():
    url = "https://www.ifpi.edu.br/"
    html_esperado = "<html><body>Notícias do IFPI</body></html>"

    driver_mock = MagicMock()
    driver_mock.page_source = html_esperado

    with (
        patch(
            "monitor_academico_piaui.selenium_fallback.webdriver.Firefox",
            return_value=driver_mock,
        ),
        patch(
            "monitor_academico_piaui.selenium_fallback.WebDriverWait"
        ) as wait_mock,
    ):
        resultado = obter_html_com_selenium(url, "div.tile")

    assert resultado == html_esperado
    driver_mock.get.assert_called_once_with(url)
    driver_mock.quit.assert_called_once()
    wait_mock.return_value.until.assert_called_once()


def test_encerrar_navegador_quando_ocorrer_erro():
    url = "https://www.ifpi.edu.br/"

    driver_mock = MagicMock()
    driver_mock.get.side_effect = RuntimeError("Erro de navegação")

    with patch(
        "monitor_academico_piaui.selenium_fallback.webdriver.Firefox",
        return_value=driver_mock,
    ):
        with pytest.raises(RuntimeError):
            obter_html_com_selenium(url)

    driver_mock.quit.assert_called_once()


def test_utilizar_seletor_personalizado():
    driver_mock = MagicMock()
    driver_mock.page_source = "<html></html>"

    with (
        patch(
            "monitor_academico_piaui.selenium_fallback.webdriver.Firefox",
            return_value=driver_mock,
        ),
        patch(
            "monitor_academico_piaui.selenium_fallback.WebDriverWait"
        ) as wait_mock,
        patch(
            "monitor_academico_piaui.selenium_fallback.EC.presence_of_element_located"
        ) as condicao_mock,
    ):
        obter_html_com_selenium(
            "https://www.ifpi.edu.br/",
            "div.tileContent",
        )

    condicao_mock.assert_called_once_with(
        ("css selector", "div.tileContent")
    )

    wait_mock.return_value.until.assert_called_once_with(
        condicao_mock.return_value
    )


def test_falha_na_inicializacao_do_firefox():
    with patch(
        "monitor_academico_piaui.selenium_fallback.webdriver.Firefox",
        side_effect=RuntimeError("Firefox indisponível"),
    ):
        with pytest.raises(RuntimeError):
            obter_html_com_selenium("https://www.ifpi.edu.br/")


def test_falha_ao_encerrar_navegador():
    driver_mock = MagicMock()
    driver_mock.page_source = "<html></html>"
    driver_mock.quit.side_effect = RuntimeError("Erro ao encerrar")

    with (
        patch(
            "monitor_academico_piaui.selenium_fallback.webdriver.Firefox",
            return_value=driver_mock,
        ),
        patch(
            "monitor_academico_piaui.selenium_fallback.WebDriverWait"
        ),
    ):
        resultado = obter_html_com_selenium("https://www.ifpi.edu.br/")

    assert resultado == "<html></html>"
    driver_mock.quit.assert_called_once()
