import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from conftest import get_session_db, TestingSessionLocal, engine, client, db_session
from models.cliente import Base, Cliente


def test_list_clientes(client, db_session):
    """Testa a listagem de clientes sem filtro."""

    db_session.add_all(
        [
            Cliente(nome="Maria", documento="91.368.469/0001-33"),
            Cliente(nome="João", documento="455.791.910-30"),
            Cliente(nome="José", documento="52.123.691/0001-14"),
        ]
    )
    db_session.commit()
    response = client.get("/cliente")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Extrai os nomes da resposta
    nomes = [cliente["nome"] for cliente in data]
    # Verifica se os nomes estão corretos
    assert set(nomes) == {"Maria", "João", "José"}


def test_list_clientes_filtrado(client, db_session):
    """Testa a listagem de clientes filtrada por nome."""
    db_session.add_all(
        [
            Cliente(nome="Maria", documento="91.368.469/0001-33"),
        ]
    )
    db_session.commit()
    response = client.get("/cliente", params={"nome": "Maria"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Maria"


def test_create_cliente_valid(
    client,
):
    payload = {
        "nome": "Jorge Celso",
        "documento": "19.883.800/0001-26",
        "blocklist": False,
    }
    response = client.post("/cliente", json=payload)
    assert response.status_code == 200
    assert response.json() == {"msg": "Cliente criado com sucesso!"}


# Teste com documento inválido
def test_create_cliente_invalid_document(client):
    payload = {
        "nome": "Maria Oliveira",
        "documento": "000.000.000-00",  # Documento inválido
        "blocklist": False,
    }
    response = client.post("/cliente", json=payload)
    assert response.status_code == 200
    assert "Documento invalido" in response.json()["msg"]


# Teste de duplicidade (chave primária)
def test_create_cliente_duplicate_document(client):
    payload = {
        "nome": "Carlos Mendes",
        "documento": "455.926.400-72",  # Documento válido
        "blocklist": False,
    }

    # Primeiro cadastro
    response1 = client.post("/cliente", json=payload)
    assert response1.status_code == 200
    assert response1.json() == {"msg": "Cliente criado com sucesso!"}

    # Segundo cadastro com o mesmo documento deve falhar
    response2 = client.post("/cliente", json=payload)
    assert response2.status_code == 200
    assert response2.json() == {"msg": "O documento já está cadastrado!"}


def test_search_cpf_cnpj_valid(client, db_session):
    # Adiciona cliente válido ao banco
    cliente = Cliente(nome="Maria", documento="631.270.320-72")
    db_session.add(cliente)
    db_session.commit()

    response = client.get(f"/cliente/{cliente.documento}")
    assert response.status_code == 200
    assert "encontrado e validado" in response.json()["msg"]

def test_search_cpf_cnpj_invalid_document(client, db_session):
    # Adiciona cliente com documento inválido
    cliente = Cliente(nome="João", documento="000.000.000-00")
    db_session.add(cliente)
    db_session.commit()

    response = client.get(f"/cliente/{cliente.documento}")
    assert response.status_code == 200
    assert "encontrado porem não é valido" in response.json()["msg"]

def test_search_cpf_cnpj_not_found(client):
    response = client.get("/cliente/999.999.999-99")
    assert response.status_code == 200
    assert "Cliente não encontrado" in response.json()["msg"]

