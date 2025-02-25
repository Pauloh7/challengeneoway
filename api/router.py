from fastapi import FastAPI, Request, HTTPException, Depends, Query
from models import cliente
from api import schema
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from sqlalchemy.exc import SQLAlchemyError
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
from sqlalchemy.exc import IntegrityError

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
    Raises:
        IntegrityError: Se houver algum problema de integridade.
        Exception: Se houver algum outro tipo de erro durante a criação.
    """
    try:
        return crud.create_cliente(
            db_session,
            cliente.nome,
            cliente.documento,
            cliente.blocklist,
        )

    except IntegrityError as e:
        db_session.rollback()
        raise ClienteIntegrityError(
            f"Erro ao salvar dados do cliente no banco de dados: {str(e)}"
        )
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=503, detail=f"Criação do cliente falhou: {str(e)}"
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
    Raises:
        SQLAlchemyError: Se ocorrer erro no banco de dados.
        ClienteNotFoundError: Se nenhum cliente for encontrado.
        Exception: Se ocorrer algum outro tipo de erro.
    """
    try:
        return crud.list_clientes(db_session, cliente.nome)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=503, detail=f"Erro no banco de dados: {str(e)}")
    except ClienteNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Busca do cliente falhou: {str(e)}"
        )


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
    Raises:
        Exception: Se ocorrer algum outro tipo de erro durante a deleção.
    """
    try:
        return crud.delete_cliente(db_session, documento)
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Deleção do cliente falhou: {str(e)}"
        )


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
        Exception. Se algum outro tipo de erro ocorrer.
    """
    try:
        return crud.search_cpf_cnpj(db_session, documento)
    except ClienteNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except DocumentoInvalidError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Busca do cliente falhou: {str(e)}"
        )
