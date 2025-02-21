from fastapi import FastAPI, Request,HTTPException,Depends,Body
from api import schema
import time
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from create_connection import get_session_db
from datetime import timedelta
from typing import List,Optional
from api.schema import ClienteInputOutput,ClienteFilter
from dal import crud

app = FastAPI()

# Variáveis globais
start_time = time.time()  #Guarda o momento de inicialização do servidor
request_count = 0         #Contador de requisições

@app.middleware("http")
async def count_requests(request: Request, call_next):
    """Middleware para contar requisições"""
    global request_count
    request_count += 1 
    response = await call_next(request)
    return response


@app.get("/status")
async def status(
    db_session: Session = Depends(get_session_db),
):
    try:
        # Check DB connection
        db_session.execute(text("SELECT 1"))

        uptime = time.time() - start_time  # Tempo em segundos desde o início
        return {
            "uptime": str(timedelta(seconds=uptime))[:7],
            "status": "healthy",
            "database": "connected",
            "request_count": request_count

        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


@app.post("/create_cliente")
async def create_cliente(
    cliente: schema.ClienteInputOutput,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
       return crud.create_cliente(db_session,cliente.nome,cliente.documento,cliente.blocklist,cliente.pessoa_juridica)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente creation failed: {str(e)}")
    

@app.post("/list_cliente",response_model=List[ClienteInputOutput])
async def list_clientes(
    db_session: Session = Depends(get_session_db),
    filter: ClienteFilter = None
) -> dict:
    try:
        if filter.nome is not None:
            return crud.list_clientes(db_session,filter.nome)
        else:
           return crud.list_clientes(db_session)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente search failed: {str(e)}")
    

@app.post("/delete_cliente")
async def delete_cliente(
    cliente: schema.ClienteSearchDelete,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
       return crud.delete_cliente(db_session,cliente.documento)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente deletion failed: {str(e)}")
    
@app.post("/update_cliente")
async def update_cliente(
    cliente: schema.ClienteUpdate,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
       return crud.update_cliente(db_session,cliente.nome,cliente.documento,cliente.blocklist,)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente uodate failed: {str(e)}")
    
@app.post("/search_cpf_cnpj")
async def search_cpf_cnpj(
    cliente: schema.ClienteSearchDelete,
    db_session: Session = Depends(get_session_db),
) -> dict:
    try:
       return crud.search_cpf_cnpj(db_session,cliente.documento)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Cliente deletion failed: {str(e)}")
    

    
