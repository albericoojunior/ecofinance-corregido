from fastapi.testclient import TestClient
from main import app

# O TestClient cria um "navegador invisível" que acessa a sua API localmente
client = TestClient(app)

def test_glossario_deve_retornar_sucesso():
    """Testa se a rota do glossário está online e retornando status 200 (OK)"""
    resposta = client.get("/glossario/")
    assert resposta.status_code == 200

def test_glossario_deve_conter_termos():
    """Testa se o JSON retornado contém a chave 'termos' com os dados"""
    resposta = client.get("/glossario/")
    dados = resposta.json()
    

    assert "termos" in dados
    
    
    assert len(dados["termos"]) > 0
    

    assert dados["termos"][0]["termo"] == "SELIC"