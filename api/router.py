from fastapi import FastAPI, Request, HTTPException, Depends, Body
from api import schema
import time
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from create_connection import get_session_db
from datetime import timedelta
from typing import List, Optional
from api.schema import ClienteInputOutput, ClienteFilter
from dal import crud
from api.app import app


# Contador de requisições


@app.post("/cliente")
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
        raise HTTPException(
            status_code=503, detail=f"Cliente creation failed: {str(e)}"
        )


@app.get("/cliente", response_model=List[ClienteInputOutput])
async def list_clientes(
    db_session: Session = Depends(get_session_db), 
    filter: ClienteFilter = Body(None)
) -> dict:
    try:
        filter_nome = filter.nome if filter else None
        return crud.list_clientes(db_session, filter_nome)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente search failed: {str(e)}")


@app.delete("/cliente/{documento}")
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


@app.patch("/cliente/{documento}")
async def update_cliente(
    cliente: schema.ClienteUpdate,
    documento:str,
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


@app.get("/cliente/{documento}")
async def search_cpf_cnpj(
    documento: str,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
        return crud.search_cpf_cnpj(db_session, documento)
    except Exception as e:
        raise HTTPException(
            status_code=503, detail=f"Cliente search failed: {str(e)}"
        )
