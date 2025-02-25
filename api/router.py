from fastapi import FastAPI, Request, HTTPException, Depends, Query
from models import cliente
from api import schema
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from create_connection import get_session_db
from typing import List
from api.schema import ClienteInputOutput, ClienteSearch
from dal import crud
from fastapi import APIRouter
from api.exceptions import (
    ClienteIntegrityError,
    DocumentoInvalidError,
    ClienteNotFoundError,
)


router = APIRouter()


@router.post("/cliente")
async def create_cliente(
    cliente: schema.ClienteInputOutput,
    db_session: Session = Depends(get_session_db),
) -> schema.ClienteInputOutput:
    """
    Rota de criação de cliente
    Args:
        db (Session): A sessão do banco de dados a ser usada para a criação.
        Cliente: Schema do cliente a ser criado.
    Returns:
        ClienteInputOutput: O objeto do schema.cliente criado.
    """

    return crud.create_cliente(
        db_session,
        cliente.nome,
        cliente.documento,
        cliente.blocklist,
    )


    


@router.post("/cliente_list", response_model=List[ClienteInputOutput])
async def list_clientes(
    cliente: ClienteSearch, db_session: Session = Depends(get_session_db)
) -> List[schema.ClienteInputOutput]:
    """
    Rota que lista Clientes do banco de dados tendo como opção buscar pelo nome
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        nome (str): Nome do cliente a ser buscado.
    Returns:
        list[ClienteInputOutput]: Uma lista de clientes no formato schema.cliente procurados no banco.
    """

    return crud.list_clientes(db_session, cliente.nome)
    


@router.delete("/cliente/{documento:path}")
async def delete_cliente(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    """
    Rota que deleta um cliente existente no banco
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        documento (str): O documento do cliente a ser deletado.
    Returns:
        ClienteInputOutput: O objeto cliente deletado no formato schema.ClienteInputOutput.
    """
    
    return crud.delete_cliente(db_session, documento)
    


@router.patch("/cliente/{documento:path}")
async def update_cliente(
    documento: str,
    cliente: schema.ClienteUpdate,
    db_session: Session = Depends(get_session_db),
) -> schema.ClienteInputOutput:
    """
    Atualiza um cliente existente no banco de dados.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a atualização.
        documento (str): O documento do cliente a ser atualizado.
        cliente_update (schema.ClienteUpdate): Input com os dados solicitados para atualização.
    Returns:
        ClienteInputOutput: O objeto cliente atualizado.
    """

    return crud.update_cliente(db_session, documento, cliente)


@router.get("/cliente/{documento:path}")
async def search_cpf_cnpj(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> schema.ClienteInputOutput:
    """
    Busca clientes pelo CPF ou CNPJ.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        documento (str): documento usado para busca.
    Returns:
        ClienteInputOutput: O objeto cliente buscado no formato schema.ClienteInputOutput.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
        DocumentoInvalidError: Se o documento for invalido.
    """
    return crud.search_cpf_cnpj(db_session, documento)
    

