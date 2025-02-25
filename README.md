# Challenge Neoway

Projeto desenvolvido a partir de desafio feito pela empresa Neoway.

## Descrição

Este projeto tem como objetivo montar uma aplicação REST para cadastrar e listar clientes de uma empresa fictícia. A aplicação e o banco estarão rodando dentro de um docker que receberá as requisições, irá processá-las e entregar os resultados correspondetes.

## Iniciando

### Dependencias

* Docker

### Instalação

#### Clonar projeto do git.
* Abrir terminal
* Navegar até a pasta para onde desejar importar o projeto
* Executar o comando
```
git clone git@github.com:Pauloh7/challengeneoway.git
```
#### Executando Projeto
##### Buildar docker e subir aplicação com banco e api.
* Abrir terminal ou powershell
* Navegar até a pasta do projeto
* Executar o comando
```
docker-compose up --build
```
* O docker compose irá rodar o alembic na primeira execução, caso não seja criada a tabela Cliente no banco de dados ou tenha algum problema utilize o comando abaixo para criação da tabela
```
docker exec -it api_neoway poetry run alembic upgrade head
```
#### Executando Projeto

# Criando um Cliente no Banco

## Exemplo de Chamada

```
bash
curl -X POST \
    "http://0.0.0.0:8000/cliente" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "bruno",
         "documento": "135.255.327-92"
        }'
```

## Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string | Nome do cliente a ser criado no banco |
| documento  | string | Documento CPF ou CNPJ do cliente a ser criado |
| block_list | boolean (opcional) | Indica se o cliente está na lista bloqueada |

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

{
    "nome": "bruno",
    "documento": "135.255.327-92",
    "blocklist": false
}
```

# Listando Clientes do Banco

## Exemplo de Chamada

```
bash
curl -X POST \
    "http://0.0.0.0:8000/cliente_list" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "bruno"
        }'
```

## Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| nome       | string | Nome do cliente a ser buscado no banco |

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

[
    {
        "nome": "bruno",
        "documento": "135.255.327-92",
        "blocklist": false
    }
]
```
# Buscando Cliente por CPF ou CNPJ

## Exemplo de Chamada

```
bash
curl -X GET \
    "http://0.0.0.0:8000/cliente/135.255.327-92" \
    -H "Accept: application/json"
```

## Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| documento  | string | CPF ou CNPJ do cliente a ser buscado |

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

{
    "nome": "bruno",
    "documento": "135.255.327-92",
    "blocklist": false
}
```
# Verificando o Status do Serviço

## Exemplo de Chamada

```
bash
curl -X GET "http://0.0.0.0:8000/status" -H "Accept: application/json"
```

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

{
    "uptime": "00:05:23",
    "status": "healthy",
    "database": "connected",
    "request_count": 42
}
```

# Deletando um Cliente no Banco

## Exemplo de Chamada

```
bash
curl -X DELETE \
    "http://0.0.0.0:8000/cliente/135.255.327-92" \
    -H "Accept: application/json"
```

## Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| documento  | string | CPF ou CNPJ do cliente a ser deletado |

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

{
    "message": "Cliente deletado com sucesso",
    "documento": "135.255.327-92"
}
```
# Atualizando um Cliente no Banco

## Exemplo de Chamada

```
bash
curl -X PATCH \
    "http://0.0.0.0:8000/cliente/135.255.327-92" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d '{
         "nome": "Bruno Silva",
         "blocklist": true
        }'
```

## Parâmetros da Requisição

| Parâmetro  | Tipo   | Descrição |
|------------|--------|-------------|
| documento  | string | CPF ou CNPJ do cliente a ser atualizado |
| nome       | string (opcional) | Novo nome do cliente |
| blocklist  | boolean (opcional) | Indica se o cliente está na lista bloqueada |

## Exemplo de Resposta

```
http
HTTP/1.1 200 OK
Content-Type: application/json

{
    "nome": "Bruno Silva",
    "documento": "135.255.327-92",
    "blocklist": true
}
```

### Executando os Testes
#### No Windows
* Baixar o git/bash em https://git-scm.com/downloads/win
* Abrir um terminal git/bash
* Executar o comando
```
make test
```
* Os testes devem executar automaticamente e o resultado será exibido na tela
#### No linux
* Abra o terminal
* Navegue até o diretorio do projeto
* Rode o comando
```
make test
```
* Os testes devem executar automaticamente e o resultado será exibido na tela
## Autor

[Paulo Henrique De Souza Gomes](https://www.linkedin.com/in/paulo-henrique-4a849139/)
