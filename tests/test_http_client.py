from monitor_academico_piaui.config import TIMEOUT, USER_AGENT
from monitor_academico_piaui.http_client import criar_cliente


def test_criar_cliente():
    with criar_cliente() as cliente:
        assert cliente.timeout.connect == TIMEOUT
        assert cliente.follow_redirects is True
        assert cliente.headers["User-Agent"] == USER_AGENT

