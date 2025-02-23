from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from models.cliente import Cliente
from sqlalchemy.exc import IntegrityError
from pycpfcnpj import cnpj, cpf,cpfcnpj
from api.exceptions import ClienteNotFoundError,ClienteIntegrityError,ClienteUnexpectedError,DocumentoInvalidError,DatabaseError
from api import schema
from api.schema import ClienteInputOutput
import json
import re

def cpf_cnpj_validate(documento):
    documento = re.sub(r'\D', '', documento)

    if cpf.validate(documento):
        return "CPF"
    elif cnpj.validate(documento):
        return "CNPJ"
    None  

    

def create_cliente(
    db: Session,
    nome: str,
    documento: str,
    blocklist: bool,
):
    valid_documento = cpf_cnpj_validate(documento)
    if not valid_documento:
        raise DocumentoInvalidError("O documento inserido não é um CPF ou CNPJ válido")
    
    new_cliente = Cliente(
        nome=nome,
        documento=documento,
        blocklist=blocklist,
        pessoa_juridica = True if valid_documento == 'CNPJ' else False
    )
    try:
        db.add(new_cliente)
        db.commit()
        db.refresh(new_cliente)
        cliente_schema = ClienteInputOutput.from_orm(new_cliente)
        cliente_dict = cliente_schema.dict()
        return cliente_dict
    except IntegrityError as e:
        db.rollback()
        raise ClienteIntegrityError(str(e))
         


def list_clientes(db: Session, nome=None):
    query = db.query(Cliente).order_by(Cliente.nome.asc())
    if nome:
        query = query.filter(Cliente.nome.like(f"%{nome}%"))
    return query.all()


def search_cpf_cnpj(db: Session, documento: str):
    valid_documento = cpf_cnpj_validate(documento)
    if not valid_documento:
        raise DocumentoInvalidError("O documento inserido não é um CPF ou CNPJ válido")
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()
    if not cliente:
        raise ClienteNotFoundError("Cliente não encontrado")
    cliente_schema = ClienteInputOutput.from_orm(cliente)
    cliente_dict = cliente_schema.dict()
    return cliente_dict 



def update_cliente(
    db: Session, documento: str, cliente_update: schema.ClienteUpdate
):
    """
    Atualiza um cliente existente no banco de dados.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a atualização.
        documento (str): O documento do cliente a ser atualizado.
        cliente_update (schema.ClienteUpdate): Input com os dados solicitados para atualização.
    Returns:
        Cliente: O objeto cliente atualizado.
    Raises:
        ClienteNotFoundError: Se nenhum cliente com o documento fornecido for encontrado.
        ClienteIntegrityError: Se houver um erro de integridade durante a atualização.
    """
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()

    if not cliente:
        raise ClienteNotFoundError()
    
    for key, value in cliente_update.dict(exclude_unset=True).items():
        setattr(cliente, key, value)
    
    try:
        db.commit()
        cliente = db.query(Cliente).filter(Cliente.documento == documento).first()
        return cliente
    
    except Exception as e:
        db.rollback()
        raise DatabaseError(str(e))



def delete_cliente(db: Session, cliente_documento: str):
    cliente = db.query(Cliente).filter(Cliente.documento == cliente_documento).first()
    if cliente:
        try:
            db.delete(cliente)
            db.commit()
        except IntegrityError as e:
            db.rollback()
        raise ClienteIntegrityError(str(e))    
    return cliente

    



