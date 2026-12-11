"""
Configuração e instrumentação do cliente HTTP.

Este módulo fornece a criação de clientes HTTPX com configurações
padronizadas de timeout, redirecionamentos e identificação do
coletor por meio do User-Agent.

Também implementa hooks para registrar o início e o término
das requisições, permitindo acompanhar seus tempos de resposta.
"""

import logging
import time

import httpx

from monitor_academico_piaui.config import TIMEOUT, USER_AGENT


logger = logging.getLogger(__name__)


def registrar_inicio_requisicao(
    request: httpx.Request,
) -> None:
    """
    Registra o instante de início de uma requisição HTTP.

    Utiliza time.perf_counter() para obter uma referência de tempo
    de alta resolução e armazena o valor nas extensões da requisição.

    Args:
        request: Objeto de requisição HTTPX que será instrumentado.

    Returns:
        None.
    """
    request.extensions["inicio_requisicao"] = time.perf_counter()


def registrar_fim_requisicao(
    response: httpx.Response,
) -> None:
    """
    Calcula e registra a duração de uma requisição HTTP.

    Recupera o instante inicial armazenado nas extensões da requisição
    e calcula o tempo transcorrido até a execução do hook de resposta.

    O resultado é registrado no logger com a URL requisitada,
    o código de status HTTP e a duração em segundos.

    Args:
        response: Resposta HTTPX associada à requisição concluída.

    Returns:
        None. Se não houver registro do instante inicial, a função
        encerra sem produzir um log.
    """
    inicio = response.request.extensions.get("inicio_requisicao")

    if inicio is None:
        return

    duracao = time.perf_counter() - inicio

    logger.info(
        "Requisição concluída: %s | Status: %d | Tempo: %.2fs",
        response.request.url,
        response.status_code,
        duracao,
    )


def criar_cliente() -> httpx.Client:
    """
    Cria um cliente HTTPX com as configurações do projeto.

    Configura o timeout, habilita o acompanhamento de redirecionamentos,
    define o User-Agent institucional e registra hooks executados 
    automaticamente no início e no término das requisições.

    Returns:
        Cliente HTTPX configurado para realizar requisições aos
        portais institucionais.
    """
    return httpx.Client(
        timeout=TIMEOUT,
        follow_redirects=True,
        headers={
            "User-Agent": USER_AGENT,
        },
        event_hooks={
            "request": [registrar_inicio_requisicao],
            "response": [registrar_fim_requisicao],
        },
    )
