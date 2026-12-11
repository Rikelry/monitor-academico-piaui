"""
Exportação de publicações para arquivos JSON e CSV.

Este módulo disponibiliza funções para persistir as publicações
coletadas em formatos estruturados, facilitando o armazenamento,
a consulta e o processamento posterior dos dados.

Os arquivos são gravados utilizando codificação UTF-8, e os
diretórios de destino são criados automaticamente quando necessário.
"""

import csv
import json
from pathlib import Path

from monitor_academico_piaui.config import ARQUIVO_CSV, ARQUIVO_JSON
from monitor_academico_piaui.models import PublicacaoIES


def exportar_json(
    publicacoes: list[PublicacaoIES],
    caminho: Path | None = None,
) -> None:
    """
    Exporta publicações para um arquivo JSON.

    Converte os objetos PublicacaoIES em dicionários serializáveis
    e grava a coleção em formato JSON, com indentação para facilitar
    a leitura e preservar caracteres Unicode.

    O diretório de destino é criado automaticamente caso não exista.

    Args:
        publicacoes: Lista de publicações que serão exportadas.
        caminho: Caminho do arquivo de destino. Quando não informado,
            utiliza o caminho padrão definido no módulo de configuração.

    Returns:
        None.

    Raises:
        OSError: Caso ocorra uma falha na criação do diretório ou
            na gravação do arquivo.
        TypeError: Caso os dados não possam ser serializados em JSON.
    """

    if caminho is None:
        caminho = ARQUIVO_JSON

    caminho.parent.mkdir(parents=True, exist_ok=True)

    dados = [publicacao.model_dump(mode="json") for publicacao in publicacoes]

    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(
            dados,
            arquivo,
            ensure_ascii=False,
            indent=2,
        )


def exportar_csv(
    publicacoes: list[PublicacaoIES],
    caminho: Path | None = None,
) -> None:
    """
    Exporta publicações para um arquivo CSV.

    Grava os registros utilizando codificação UTF-8, com cabeçalho
    e delimitador padrão (vírgula). Os campos seguem a estrutura
    definida pelo modelo PublicacaoIES.

    O diretório de destino é criado automaticamente caso não exista.

    Args:
        publicacoes: Lista de publicações que serão exportadas.
        caminho: Caminho do arquivo de destino. Quando não informado,
            utiliza o caminho padrão definido na configuração.

    Returns:
        None.

    Raises:
        OSError: Caso ocorra uma falha na criação do diretório
            ou na gravação do arquivo.
    """

    if caminho is None:
        caminho = ARQUIVO_CSV

    caminho.parent.mkdir(parents=True, exist_ok=True)

    campos = [
        "instituicao",
        "titulo",
        "url",
        "resumo",
        "data",
    ]

    with caminho.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos,
        )

        escritor.writeheader()

        for publicacao in publicacoes:
            escritor.writerow(publicacao.model_dump(mode="json"))
