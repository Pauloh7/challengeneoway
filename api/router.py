import time
from fastapi import FastAPI, Request, HTTPException, Depends, Query
from api import schema
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from sqlalchemy.exc import SQLAlchemyError
from create_connection import get_session_db
from datetime import timedelta
from typing import List, Optional
from api.schema import ClienteInputOutput
from dal import crud
from fastapi import APIRouter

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
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=503, detail=f"Cliente creation failed: {str(e)}"
        )


@router.get("/cliente", response_model=List[ClienteInputOutput])
async def list_clientes(
    db_session: Session = Depends(get_session_db), nome: str = Query(None)
) -> dict:
    try:
        return crud.list_clientes(db_session, nome)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=503, detail=f"Database error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente search failed: {str(e)}")


@router.delete("/cliente/{documento}")
async def delete_cliente(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.delete_cliente(db_session, documento)
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Cliente deletion failed: {str(e)}"
        )


@router.patch("/cliente/{documento}")
async def update_cliente(
    cliente: schema.ClienteUpdate,
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.update_cliente(
            db_session,
            cliente.nome,
            documento,
            cliente.blocklist,
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente update failed: {str(e)}")


@router.get("/cliente/{documento}")
async def search_cpf_cnpj(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.search_cpf_cnpj(db_session, documento)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente search failed: {str(e)}")
