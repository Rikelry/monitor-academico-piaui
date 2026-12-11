"""
Configuração do sistema de logs do Monitor Acadêmico Piauí.

Este módulo centraliza a configuração do logging utilizado pelo
projeto, definindo o nível de registro, o formato das mensagens
e a apresentação de data e horário.
"""

import logging


def configurar_logging() -> None:
    """
    Configura o sistema de logs da aplicação.

    Define o nível INFO como padrão e configura as mensagens com
    data, horário, nível de severidade, nome do módulo e conteúdo
    do registro.

    A configuração é aplicada por meio de logging.basicConfig(),
    utilizando o sistema de logging padrão do Python.

    O formato de data utilizado é dia/mês/ano, seguido do horário 
    no padrão de 24 horas.

    Returns:
        None.
    """

    logging.basicConfig(
        level=logging.INFO,
        format=("%(asctime)s | %(levelname)s | %(name)s | %(message)s"),
        datefmt="%d/%m/%Y %H:%M:%S",
    )
