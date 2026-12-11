"""
Modelos de dados utilizados pelo Monitor Acadêmico Piauí.

Este módulo define os modelos Pydantic responsáveis pela estruturação
e validação dos dados das publicações institucionais coletadas nos
portais oficiais da UFPI, UESPI e IFPI.
"""

from pydantic import BaseModel, HttpUrl, field_validator


class PublicacaoIES(BaseModel):
    """
    Representa uma publicação institucional coletada de um portal.

    O modelo utiliza Pydantic v2 para validar, normalizar e estruturar
    os dados das publicações obtidas nos portais da UFPI, UESPI e IFPI.

    Os campos obrigatórios são validados para impedir registros sem
    identificação institucional, título ou URL válida.

    Attributes:
        instituicao: Identificação da instituição responsável.
            Campo obrigatório.
        titulo: Título da publicação. Campo obrigatório.
        url: Endereço HTTP ou HTTPS da publicação, validado
            por meio do tipo HttpUrl.
        resumo: Resumo ou descrição da publicação. Campo opcional.
        data: Data associada à publicação. Campo opcional.

    Example:
        >>> publicacao = PublicacaoIES(
        ...     instituicao="UFPI",
        ...     titulo="Processo seletivo",
        ...     url="https://ufpi.br/noticias/processo-seletivo",
        ...     resumo="Informações sobre o processo seletivo.",
        ...     data="11/12/2026",
        ... )
        >>> publicacao.instituicao
        'UFPI'
    """

    instituicao: str
    titulo: str
    url: HttpUrl
    resumo: str | None = None
    data: str | None = None

    @field_validator(
        "instituicao",
        "titulo",
        "resumo",
        "data",
        mode="before",
    )
    @classmethod
    def limpar_textos(cls, valor: object) -> object:
        """
        Normaliza os campos textuais antes da validação do modelo.

        Remove espaços em branco das extremidades das strings e
        converte valores textuais vazios em None.

        O validador é executado antes da validação padrão do Pydantic,
        conforme configurado por mode="before".

        Campos obrigatórios que resultarem em None serão rejeitados
        pela validação padrão do modelo.

        Args:
            cls: Classe do modelo Pydantic.
            valor: Valor recebido para validação.

        Returns:
            String sem espaços excedentes ou None quando o valor
            for uma string vazia após a normalização.

            Valores que não sejam strings são retornados sem alteração.
        """

        if isinstance(valor, str):
            valor = valor.strip()

            if not valor:
                return None

        return valor
