
"""Configuração da documentação do Monitor Acadêmico Piauí."""

import sys
from pathlib import Path

# Adiciona o diretório src ao caminho de importação.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

# Informações do projeto.
project = "Monitor Acadêmico Piauí"
author = "Rikelry"
release = "0.1.0"
language = "pt_BR"

# Extensões utilizadas.
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

# Configuração do Napoleon para docstrings.
napoleon_google_docstring = True
napoleon_numpy_docstring = False

# Configuração do autodoc.
autodoc_member_order = "bysource"
autodoc_typehints = "description"
autoclass_content = "both"

# Configuração da documentação.
templates_path = ["_templates"]
exclude_patterns = ["_build"]

html_theme = "alabaster"
html_static_path = ["_static"]
