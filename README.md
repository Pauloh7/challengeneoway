# Challenge Neoway

Projeto desenvolvido a partir de desafio feito pela empresa Neoway.

## Descrição

Este projeto tem como objetivo montar uma aplicação REST para cadastrar e listar clientes de uma empresa fictícia. A aplicação e o banco estarão rodando dentro de um docker que receberá as requisições, irá processá-las e entregar os resultados correspondetes.

## Iniciando

### Dependencias

* Docker
* Postman: Para requisições de HTTP de teste (Qualquer ferramenta que execute requisições HTTP pode ser usado). (https://www.postman.com/downloads/)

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
##### Criar Cliente
* Abrir o Postman.
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente
* Alterar a opção de envio setada em get para post. (A requisição POST deverá ser feita estritamente pelo método HTTP.)
* Selecionar a opção Body.
* Selecionar raw e alterar de text para json, mudando assim o Content-Type.
* Preencher a caixa de texto com o seguinte json:
```
{
    "nome":"José",
    "documento": "902.373.150-68",
    "blocklist": "False"
}
```
* Clicar em send
* Na caixa body inferior deve ser exibido o cliente criado.
#### Criar segundo Cliente
* Preencher a caixa de texto com o seguinte json:
```
{
    "nome":"Carlos",
    "documento": "06.891.982/0001-35"
}
```
* Clicar em send
* Na caixa body inferior deve ser exibido o segundo cliente criado.

##### Listar Cliente
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente_list
* Clicar em send
* Na caixa body inferior deve ser exibido todos os clientes em ordem alfabética.
##### Listar Cliente José
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente_list
* Preencher a caixa de texto com o seguinte json:
```
{
    "nome":"José"
}
```
* Clicar em send
* Na caixa body inferior deve ser exibido os dados do cliente José.
##### Deletar Cliente
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente/902.373.150-68
* Alterar a opção de envio setada em post para delete.
* Clicar em send
* Na caixa body inferior deve ser exibido a mensagem "Cliente Deletado!".
##### Atualizar Cliente
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente/06.891.982/0001-35
* Alterar a opção de envio setada em delete para patch.
* Selecionar a opção Body.
* Preencher a caixa de texto com o seguinte json:
```
{
    "blocklist":"true"
}
```
* Clicar em send
* Na caixa body inferior deve ser exibido os dados do cliente Carlos com blocklist alterado para True.
##### Buscar por CPF ou CNPJ
* Preencher a barra da URL de requisição com o endereço: 127.0.0.1:8000/cliente/902.373.150-68
* Alterar a opção de envio setada em patch para get.
* Clicar em send
* Na caixa body inferior deve ser exibido a mensagem os dados de José.
### Executando os Testes
#### No windows 
* Baixe o git/bash em https://www.webdevdrops.com/git-bash-como-instalar-usar
* Abra o gitbash
* Navegue até o diretorio do projeto
* Rode o comando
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
