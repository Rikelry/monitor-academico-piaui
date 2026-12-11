import csv
import json

from monitor_academico_piaui.exporters import (
    exportar_csv,
    exportar_json,
)
from monitor_academico_piaui.models import PublicacaoIES


def criar_publicacao():
    return PublicacaoIES(
        instituicao="UFPI",
        titulo="Novo edital de seleção",
        url="https://ufpi.br/edital",
        resumo="Confira as informações.",
        data="09/12/2026",
    )


def test_exportar_json(tmp_path):
    publicacoes = [criar_publicacao()]
    caminho = tmp_path / "dados" / "publicacoes.json"

    exportar_json(publicacoes, caminho)

    assert caminho.exists()

    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    assert len(dados) == 1
    assert dados[0]["instituicao"] == "UFPI"
    assert dados[0]["titulo"] == "Novo edital de seleção"
    assert dados[0]["url"] == "https://ufpi.br/edital"


def test_exportar_csv(tmp_path):
    publicacoes = [criar_publicacao()]
    caminho = tmp_path / "dados" / "publicacoes.csv"

    exportar_csv(publicacoes, caminho)

    assert caminho.exists()

    with caminho.open(
        encoding="utf-8",
        newline="",
    ) as arquivo:
        dados = list(csv.DictReader(arquivo))

    assert len(dados) == 1
    assert dados[0]["instituicao"] == "UFPI"
    assert dados[0]["titulo"] == "Novo edital de seleção"
    assert dados[0]["url"] == "https://ufpi.br/edital"
    assert dados[0]["resumo"] == "Confira as informações."


def test_exportar_lista_vazia(tmp_path):
    caminho = tmp_path / "vazio.json"

    exportar_json([], caminho)

    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    assert dados == []


def test_json_preservar_caracteres_especiais(tmp_path):
    publicacao = PublicacaoIES(
        instituicao="UFPI",
        titulo="Educação, tecnologia e inclusão",
        url="https://ufpi.br/noticia",
        resumo="Informações sobre a instituição.",
    )

    caminho = tmp_path / "publicacoes.json"

    exportar_json([publicacao], caminho)

    conteudo = caminho.read_text(encoding="utf-8")

    assert "Educação" in conteudo
    assert "tecnologia" in conteudo
    assert "\\u00e7" not in conteudo


def test_json_utilizar_indentacao_dois(tmp_path):
    caminho = tmp_path / "publicacoes.json"

    exportar_json([criar_publicacao()], caminho)

    conteudo = caminho.read_text(encoding="utf-8")

    assert '  "instituicao"' in conteudo


def test_csv_conter_cabecalho_e_delimitador_padrao(tmp_path):
    caminho = tmp_path / "publicacoes.csv"

    exportar_csv([criar_publicacao()], caminho)

    with caminho.open(encoding="utf-8", newline="") as arquivo:
        cabecalho = arquivo.readline().strip()

    assert cabecalho == "instituicao,titulo,url,resumo,data"


def test_exportar_lista_vazia_csv(tmp_path):
    caminho = tmp_path / "vazio.csv"

    exportar_csv([], caminho)

    with caminho.open(encoding="utf-8", newline="") as arquivo:
        dados = list(csv.DictReader(arquivo))

    assert dados == []
