import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from conftest import get_session_db, TestingSessionLocal, engine, client, db_session
from models.cliente import Base, Cliente
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.exc import IntegrityError
from unittest.mock import MagicMock

class Test_list_clientes:
    def test_list_clientes(self,client, db_session):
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


    def test_list_clientes_filtrado(self,client, db_session):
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


    def test_list_clientes_sqlalchemy_error(self,client):
        with patch("api.router.crud.list_clientes", side_effect=SQLAlchemyError("Erro no banco de dados")):
            response = client.get("/cliente")
            assert response.status_code == 503
            assert response.json() == {"detail": "Erro no banco de dados: Erro no banco de dados"}


    def test_list_clientes_generic_exception(self,client):
        with patch("api.router.crud.list_clientes", side_effect=Exception("Erro inesperado")):
            response = client.get("/cliente")
            assert response.status_code == 503
            assert response.json() == {"detail": "Busca do cliente falhou: Erro inesperado"}

class Test_create_cliente:
    # Teste para criação bem-sucedida de cliente
    def test_create_cliente_success(self,client):
        payload = {
            "nome": "Maria",
            "documento": "91.368.469/0001-33",
            "blocklist": False
        }
        response = client.post("/cliente", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["nome"] == "Maria"
        assert data["documento"] == "91.368.469/0001-33"
        assert data["blocklist"] is False

    # Teste para documento inválido
    def test_create_cliente_invalid_document(self,client):
        payload = {
            "nome": "João",
            "documento": "123456789",
            "blocklist": False
        }
        response = client.post("/cliente", json=payload)
        assert response.status_code == 503
        assert "O documento inserido não é um CPF ou CNPJ válido" in response.text

    # Teste para erro de integridade (duplicado)
    def test_create_cliente_integrity_error(self,mocker,client):
        mocker.patch("api.router.crud.create_cliente", side_effect=IntegrityError("duplicado", None, None))
        payload = {
            "nome": "José",
            "documento": "91.368.469/0001-33",
            "blocklist": False
        }
        response = client.post("/cliente", json=payload)
        assert response.status_code == 400
        assert "Erro ao salvar dados do cliente no banco de dados" in response.text

    # Teste para exceção geral
    def test_create_cliente_general_exception(self,mocker,client):
        mocker.patch("api.router.crud.create_cliente", side_effect=Exception("Erro inesperado"))
        payload = {
            "nome": "Ana",
            "documento": "91.368.469/0001-33",
            "blocklist": False
        }
        response = client.post("/cliente", json=payload)
        assert response.status_code == 503
        assert "Criação do cliente falhou" in response.text


class Test_create_cliente:
    def test_search_cpf_cnpj_valid(self, client, db_session):
        # Adiciona cliente válido ao banco
        cliente = Cliente(nome="Maria", documento="63127032072")
        db_session.add(cliente)
        db_session.commit()

        response = client.get(f"/cliente/{cliente.documento}")
        assert response.status_code == 200
        assert response.json()["documento"] == cliente.documento
        assert response.json()["nome"] == cliente.nome

    def test_search_cpf_cnpj_invalid_document(self, client):
        # Teste com documento inválido (formato incorreto)
        documento_invalido = "invalid_doc"
        response = client.get(f"/cliente/{documento_invalido}")
        assert response.status_code == 422  # Unprocessable Entity
        assert "O documento inserido não é um CPF ou CNPJ válido" in response.json()["detail"]

    def test_search_cpf_cnpj_not_found(self, client):
        # Teste com documento válido que não existe no banco
        documento_nao_existente = "538.736.540-59"
        response = client.get(f"/cliente/{documento_nao_existente}")
        assert response.status_code == 404
        assert "Cliente não encontrado" in response.json()["detail"]

    def test_search_cpf_cnpj_db_error(self, mocker, client):
        # Simula erro no banco de dados
        mocker.patch("api.router.crud.search_cpf_cnpj", side_effect=Exception("DB error"))
        documento = "63127032072"
        response = client.get(f"/cliente/{documento}")
        assert response.status_code == 503
        assert "Busca do cliente falhou" in response.json()["detail"]


class TestUpdateCliente:
    @pytest.fixture(autouse=True)
    def setup_cliente(self, db_session):
        # Dados base para os testes
        self.cliente_existente = {
            "nome": "João Silva",
            "documento": "123.456.789-00",
            "blocklist": False,
            "pessoa_juridica": False
        }

        # Insere um cliente para os testes
        db_session.add(Cliente(**self.cliente_existente))
        db_session.commit()
        yield
        db_session.query(Cliente).delete()
        db_session.commit()

    def test_update_cliente_success(self,client):
        payload = {
            "nome": "João Atualizado",
            "blocklist": True,
        }

        response = client.patch(f"/cliente/{self.cliente_existente['documento']}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["nome"] == payload["nome"]
        assert data["blocklist"] == payload["blocklist"]

    def test_update_cliente_not_found(self,client):
        payload = {
            "nome": "Cliente Inexistente",
        }
        documento_inexistente = "000.000.000-00"
        response = client.patch(f"/cliente/{documento_inexistente}", json=payload)
        assert response.status_code == 404
        assert response.json()["detail"] == "Cliente não encontrado"

    def test_partial_update_cliente(self,client):
        # Atualiza apenas o nome
        payload = {
            "nome": "Nome Parcial",
        }

        response = client.patch(f"/cliente/{self.cliente_existente['documento']}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["nome"] == payload["nome"]
        assert data["blocklist"] == self.cliente_existente["blocklist"]

  