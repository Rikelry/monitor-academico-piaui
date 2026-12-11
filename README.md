# Monitor Acadêmico do Piauí

Sistema de coleta automatizada de publicações institucionais dos portais da Universidade Federal do Piauí (UFPI), Universidade Estadual do Piauí (UESPI) e Instituto Federal do Piauí (IFPI).

O projeto utiliza técnicas de web scraping para identificar notícias e publicações disponíveis publicamente, extrair informações relevantes, validar os dados coletados e exportá-los nos formatos JSON e CSV.

## Objetivos

- Automatizar a coleta de publicações institucionais.
- Respeitar as regras de acesso definidas nos arquivos `robots.txt`.
- Extrair títulos, URLs, resumos e datas das publicações.
- Utilizar Selenium como alternativa quando a coleta HTTP convencional apresentar falhas elegíveis.
- Validar os dados com Pydantic.
- Exportar os resultados em formatos estruturados.
- Garantir a resiliência do sistema diante de falhas individuais nos portais.

## Instituições monitoradas

| Instituição | Portal |
|---|---|
| UFPI | https://ufpi.br/ |
| UESPI | https://uespi.br/ |
| IFPI | https://www.ifpi.edu.br/noticias |

## Tecnologias utilizadas

- **Python:** linguagem de programação.
- **HTTPX:** realização de requisições HTTP.
- **BeautifulSoup4:** análise e extração de informações do HTML.
- **Selenium:** coleta alternativa com navegador Firefox em modo headless.
- **Pydantic v2:** validação e estruturação dos dados.
- **Pytest:** execução dos testes automatizados.
- **Sphinx:** geração da documentação técnica.
- **Ruff:** análise e padronização do código.
- **uv:** gerenciamento do ambiente e das dependências.

## Estrutura do projeto

```text
monitor-academico-piaui/
├── dados/
│   ├── ies_piaui_dados.csv
│   └── ies_piaui_dados.json
├── docs/
│   ├── _static/
│   ├── conf.py
│   ├── index.rst
│   └── modules.rst
├── src/
│   └── monitor_academico_piaui/
│       ├── __init__.py
│       ├── __main__.py
│       ├── collector.py
│       ├── config.py
│       ├── exporters.py
│       ├── governance.py
│       ├── http_client.py
│       ├── logging_config.py
│       ├── models.py
│       ├── scraper.py
│       └── selenium_fallback.py
├── tests/
├── pyproject.toml
├── uv.lock
└── README.md
```

### Responsabilidades dos módulos

| Módulo | Responsabilidade |
|---|---|
| `collector.py` | Coordena a coleta nos portais e o enriquecimento das publicações. |
| `config.py` | Centraliza as configurações do sistema. |
| `exporters.py` | Exporta os dados para JSON e CSV. |
| `governance.py` | Consulta e interpreta as regras dos arquivos `robots.txt`. |
| `http_client.py` | Configura o cliente HTTP e registra os tempos das requisições. |
| `logging_config.py` | Configura o sistema de logs. |
| `models.py` | Define e valida o modelo de publicação com Pydantic. |
| `scraper.py` | Extrai informações das páginas HTML. |
| `selenium_fallback.py` | Realiza a coleta alternativa utilizando Firefox headless. |
| `__main__.py` | Disponibiliza o ponto de entrada da aplicação. |

## Requisitos

- Python 3.15 ou superior.
- [uv](https://docs.astral.sh/uv/).
- Mozilla Firefox instalado para utilização do Selenium.

O Selenium utiliza o Selenium Manager para auxiliar no gerenciamento do WebDriver.

## Instalação

Clone o repositório:

```bash
git clone https://github.com/Rikelry/monitor-academico-piaui
```

Acesse o diretório:

```bash
cd monitor-academico-piaui
```

Instale as dependências:

```bash
uv sync
```

## Execução

Execute o coletor com:

```bash
uv run monitor-academico-piaui
```

Durante a execução, o sistema:

1. Consulta o `robots.txt` de cada portal.
2. Verifica se a coleta é permitida.
3. Realiza as requisições HTTP utilizando HTTPX.
4. Extrai as publicações com BeautifulSoup4.
5. Utiliza Selenium como alternativa em falhas de conexão, timeout, problemas específicos de certificado SSL ou ausência de resultados no HTML estático.
6. Valida os registros com Pydantic.
7. Busca informações complementares das publicações.
8. Remove registros duplicados.
9. Exporta os resultados para JSON e CSV.

As mensagens de execução são registradas no terminal, permitindo acompanhar o andamento da coleta e identificar eventuais falhas.

## Arquivos gerados

Os resultados são armazenados no diretório `dados/`.

- `ies_piaui_dados.json`: dados estruturados em JSON, com indentação de dois espaços.
- `ies_piaui_dados.csv`: dados organizados em colunas para utilização em planilhas e outras ferramentas.

Ambos os arquivos utilizam codificação UTF-8.

Cada publicação possui os seguintes campos:

| Campo | Descrição |
|---|---|
| `instituicao` | Instituição responsável pela publicação. |
| `titulo` | Título da publicação. |
| `url` | Endereço da publicação original. |
| `resumo` | Resumo ou trecho do conteúdo, quando disponível. |
| `data` | Data da publicação, quando disponível. |

## Testes automatizados

Para executar todos os testes:

```bash
uv run pytest -v
```

O conjunto de testes verifica:

- Validação dos modelos de dados.
- Extração de publicações e detalhes.
- Consulta e interpretação do `robots.txt`.
- Configuração do cliente HTTP.
- Funcionamento do fallback com Selenium.
- Exportação dos arquivos JSON e CSV.
- Isolamento de falhas entre os portais.
- Remoção de publicações duplicadas.

## Documentação técnica

O projeto utiliza Sphinx para gerar a documentação técnica a partir das docstrings dos módulos.

Para gerar a documentação em HTML:

```bash
uv run sphinx-build -W -b html docs docs/_build/html
```

Para abrir a documentação no navegador:

```bash
xdg-open docs/_build/html/index.html
```

## Governança e limitações

O sistema identifica-se por meio de um User-Agent próprio e consulta o arquivo `robots.txt` antes de acessar os portais e as páginas das publicações.

As requisições utilizam timeout configurado e intervalo entre acessos para evitar sobrecarregar os servidores.

A validação de certificados SSL permanece habilitada no HTTPX. Em situações específicas de falha na validação do certificado, o sistema utiliza Selenium como alternativa, sem desabilitar a verificação SSL do cliente HTTP.

A disponibilidade dos portais, sua estrutura HTML e suas regras de acesso podem mudar. Por isso, os seletores utilizados na extração podem exigir manutenção.

## Status do projeto

Projeto acadêmico com coleta implementada para UFPI, UESPI e IFPI, validação dos registros, tratamento de falhas e exportação dos resultados.

Os testes automatizados e a geração da documentação técnica fazem parte do processo de verificação do projeto.

## Finalidade

Projeto desenvolvido para fins educacionais, como atividade prática de desenvolvimento em Python e aplicação de técnicas de web scraping.
<!-- Depois analisaremos os testes, pyproject.toml, README e documentação. -->
