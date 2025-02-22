#!/bin/sh



# Rodar as migrações do Alembic
echo "Rodando as migrações do Alembic..."
poetry run alembic upgrade head

# Iniciar o Uvicorn
echo "Iniciando o FastAPI com Uvicorn..."
poetry run uvicorn api.app:app --host 0.0.0.0 --port 8000