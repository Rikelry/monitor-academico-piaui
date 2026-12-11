
Módulos do projeto
==================

Esta seção apresenta a documentação técnica dos módulos que compõem
o Monitor Acadêmico Piauí.

Os módulos estão organizados de acordo com suas responsabilidades,
abrangendo coleta de dados, validação, gerenciamento de acesso,
configuração, exportação e execução do sistema.

Pacote principal
----------------

.. automodule:: monitor_academico_piaui
   :members:
   :show-inheritance:

Coleta e extração
-----------------

.. automodule:: monitor_academico_piaui.collector
   :members:
   :show-inheritance:
   :exclude-members: PORTAIS

.. automodule:: monitor_academico_piaui.scraper
   :members:
   :show-inheritance:

.. automodule:: monitor_academico_piaui.selenium_fallback
   :members:
   :show-inheritance:

Governança e comunicação HTTP
-----------------------------

.. automodule:: monitor_academico_piaui.governance
   :members:
   :show-inheritance:

.. automodule:: monitor_academico_piaui.http_client
   :members:
   :show-inheritance:

Modelos e exportação
--------------------

.. automodule:: monitor_academico_piaui.models
   :members:
   :show-inheritance:

.. automodule:: monitor_academico_piaui.exporters
   :members:
   :show-inheritance:

Configuração e execução
-----------------------

.. automodule:: monitor_academico_piaui.config
   :members:

.. automodule:: monitor_academico_piaui.logging_config
   :members:

.. automodule:: monitor_academico_piaui.__main__
   :members:
