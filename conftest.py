import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.cliente import Base
from create_connection import get_session_db
from fastapi.testclient import TestClient
from api.app import app

# Banco de testes: o container db_test do docker-compose, ou outro por TEST_DATABASE_URL (o CI usa um PostgreSQL próprio)
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://test_user:test_password@db_test:5432/test_neoway",
)

# Cria a engine e a factory de sessões
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)

# Cria as tabelas antes dos testes iniciarem
Base.metadata.create_all(bind=engine)


# 🧪 Fixture para gerenciar a sessão e transações
@pytest.fixture(scope="function")
def db_session():
    """Cria uma sessão e inicia uma transação para rollback após o teste."""
    connection = engine.connect()
    transaction = connection.begin()  # Inicia uma transação na conexão

    # Usa a conexão ativa para criar uma sessão
    session = TestingSessionLocal(bind=connection)

    try:
        yield session  # Passa a sessão para o teste
    finally:
        session.close()  # Fecha a sessão
        transaction.rollback()  # Desfaz as alterações feitas no teste
        connection.close()  # Fecha a conexão


# ⚡ Fixture para o cliente FastAPI
@pytest.fixture
def client(db_session):
    """Configura o TestClient com o banco de dados de teste."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    # Sobrescreve a dependência do banco no app
    app.dependency_overrides[get_session_db] = override_get_db
    return TestClient(app)
