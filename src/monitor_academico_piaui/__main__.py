"""
Ponto de entrada para execução do Monitor Acadêmico Piauí.

Este módulo coordena a execução do sistema: configura os logs,
inicia a coleta das publicações institucionais e exporta os
resultados nos formatos JSON e CSV.

Permite executar o projeto por meio do comando:

    uv run python -m monitor_academico_piaui
"""

import logging

from monitor_academico_piaui.collector import coletar_todas
from monitor_academico_piaui.exporters import (
    exportar_csv,
    exportar_json,
)
from monitor_academico_piaui.logging_config import configurar_logging


logger = logging.getLogger(__name__)


def main() -> None:
    configurar_logging()

    logger.info("Iniciando Monitor Acadêmico do Piauí.")

    try:
        publicacoes = coletar_todas()

        exportar_json(publicacoes)
        exportar_csv(publicacoes)

        logger.info(
            "Arquivos exportados com sucesso. Total de publicações: %d",
            len(publicacoes),
        )

    except OSError:
        logger.exception("Erro ao gravar os arquivos de exportação.")
        raise


if __name__ == "__main__":
    main()
