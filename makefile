.PHONY: test start stop clean

# Definir a variável de ambiente para o arquivo .env
ENV_FILE ?= .env.test

	
# Subir os containers de teste
start:
	@echo "Subindo containers usando o arquivo de ambiente: $(ENV_FILE)"
	docker-compose --env-file $(ENV_FILE) up -d --build

# Rodar os testes dentro do container da API
test: start
	@echo "Rodando os testes..."
	docker exec -e PYTHONPATH=/app -it api_neoway  poetry run pytest -s
	$(MAKE) stop  # Para os containers após os testes
	
# Derrubar os containers depois dos testes
stop:
	@echo "Derrubando containers..."
	docker-compose down

# Remover volumes e redes (opcional)
clean:
	@echo "Limpando volumes e redes..."
	docker-compose down -v --remove-orphans