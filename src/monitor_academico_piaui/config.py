"""
Configurações centrais do Monitor Acadêmico Piauí.

Este módulo reúne os parâmetros utilizados pelo coletor, incluindo
identificação HTTP, intervalos entre requisições, limites de coleta,
configurações do Selenium e caminhos dos arquivos exportados.
"""

from pathlib import Path


#: Diretório raiz do projeto, calculado a partir da localização deste módulo.
BASE_DIR = Path(__file__).resolve().parents[2]


#: Identificação do coletor enviada nas requisições HTTP.
#:
#: O User-Agent informa aos servidores a identidade e a finalidade
#: educacional do programa.
USER_AGENT = "MonitorAcademicoPiaui/1.0 (coletor educacional)"


#: Tempo máximo de espera para requisições HTTP, em segundos.
TIMEOUT = 15.0

#: Intervalo entre requisições HTTP, em segundos.
INTERVALO_REQUISICOES = 2.0


#: Número máximo de publicações extraídas por portal.
LIMITE_REGISTROS = 5


#: Tempo máximo de espera explícita do Selenium, em segundos.
SELENIUM_WAIT_SECONDS = 10


#: Diretório utilizado para armazenar os arquivos exportados.
DIRETORIO_DADOS = BASE_DIR / "dados"

#: Caminho padrão do arquivo JSON de publicações.
ARQUIVO_JSON = DIRETORIO_DADOS / "ies_piaui_dados.json"

#: Caminho padrão do arquivo CSV de publicações.
ARQUIVO_CSV = DIRETORIO_DADOS / "ies_piaui_dados.csv"
