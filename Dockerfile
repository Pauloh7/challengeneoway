# Usar Python como base
FROM python:3.11

# Atualizar pacotes e instalar dependências básicas
RUN apt-get update && apt-get install -y curl

# Instalar o Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="${PATH}:/root/.local/bin"

# Criar e definir diretório de trabalho
WORKDIR /app

# Copiar todos os arquivos do projeto para dentro do container
COPY . /app/

# Garantir que o Poetry reconhece o pacote
RUN poetry install --no-interaction --no-root

# Expor a porta do FastAPI
EXPOSE 8000

# Definir o comando para rodar o aplicativo
CMD ["/bin/sh", "-c", "poetry run uvicorn api.router:app --host 0.0.0.0 --port 8000"]
