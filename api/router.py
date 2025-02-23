from fastapi import FastAPI, Request, HTTPException, Depends, Query
from api import schema
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from sqlalchemy.exc import SQLAlchemyError
from create_connection import get_session_db
from typing import List
from api.schema import ClienteInputOutput
from dal import crud
from fastapi import APIRouter
from api.exceptions import ClienteIntegrityError,DocumentoInvalidError,ClienteNotFoundError
from sqlalchemy.exc import IntegrityError
router = APIRouter()


@router.post("/cliente")
async def create_cliente(
    cliente: schema.ClienteInputOutput,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.create_cliente(
            db_session,
            cliente.nome,
            cliente.documento,
            cliente.blocklist,
        )
   
    except IntegrityError as e:
        db_session.rollback()
        raise ClienteIntegrityError(f"Erro ao salvar dados do cliente no banco de dados: {str(e)}")
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=503, detail=f"Criação do cliente falhou: {str(e)}"
        )


@router.get("/cliente", response_model=List[ClienteInputOutput])
async def list_clientes(
    db_session: Session = Depends(get_session_db), nome: str = Query(None)
) -> dict:
    try:
        return crud.list_clientes(db_session, nome)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=503, detail=f"Erro no banco de dados: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Busca do cliente falhou: {str(e)}")


@router.delete("/cliente/{documento}")
async def delete_cliente(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.delete_cliente(db_session, documento)
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Deleção do cliente falhou: {str(e)}"
        )


@router.patch("/cliente/{documento}")
async def update_cliente(
    documento: str,
    cliente: schema.ClienteUpdate,
    db_session: Session = Depends(get_session_db),
) -> schema.ClienteInputOutput:

    return crud.update_cliente(
        db_session,
        documento,
        cliente
    )


@router.get("/cliente/{documento}")
async def search_cpf_cnpj(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.search_cpf_cnpj(db_session, documento)
    except ClienteNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except DocumentoInvalidError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Busca do cliente falhou: {str(e)}")
