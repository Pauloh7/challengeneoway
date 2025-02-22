import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.cliente import Base
from create_connection import get_session_db
import os
from fastapi.testclient import TestClient
from api.app import app

# Usar o banco de testes
TEST_DATABASE_URL = "postgresql+psycopg2://test_user:test_password@db_test:5432/test_neoway"

# Criar engine do banco de testes
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Criar as tabelas no banco de testes
Base.metadata.create_all(bind=engine)

# Criar sessão de testes
@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    yield session
    session.rollback()  # Garante que os testes não poluam o banco
    session.close()

# Configurar o FastAPI para usar o banco de testes
@pytest.fixture
def client():
    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session_db] = override_get_db
    return TestClient(app)