import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from conftest import get_session_db,TestingSessionLocal,engine,client
from models.cliente import Base, Cliente 




  
@pytest.fixture
def setup_db():
    """Insere dados antes de cada teste e garante que o banco está limpo."""
    db = TestingSessionLocal()
    Base.metadata.drop_all(bind=engine)  # Apaga todas as tabelas
    Base.metadata.create_all(bind=engine)  # Recria as tabelas
    db.add_all([
        Cliente(nome="Maria", documento="91.368.469/0001-33"),
        Cliente(nome="João", documento="455.791.910-30"),
        Cliente(nome="José", documento="52.123.691/0001-14")
    ])
    db.commit()
    db.close()

def test_list_clientes(setup_db,client):
    """Testa a listagem de clientes sem filtro."""
    response = client.get("/cliente")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Extrai os nomes da resposta
    nomes = [cliente["nome"] for cliente in data]
    # Verifica se os nomes estão corretos
    assert set(nomes) == {"Maria", "João", "José"}

def test_list_clientes_filtrado(setup_db,client):
    """Testa a listagem de clientes filtrada por nome."""
    response = client.get("/cliente", params={"nome": "Maria"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Maria"
    

#Função de teste para verificar se a rota /status está retornando o status correto
def test_status(client):
    #Simula uma requisição GET para a rota "/status"
    response = client.get("/status")
    
    #Verifica se a resposta tem status code 200
    assert response.status_code == 200
    
    
    data = response.json()
    #Verifica se o retorno tem o campo 'status' com valor 'healthy'
    assert data["status"] == "healthy"
    #Verifica se o retorno tem o campo 'database' com valor 'connected'
    assert data["database"] == "connected"
    assert "uptime" in data  #Verifica se o campo uptime existe
    assert "request_count" in data  #Verifica se o campo request_count existe