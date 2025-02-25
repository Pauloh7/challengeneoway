from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from models.cliente import Cliente
from sqlalchemy.exc import IntegrityError
from pycpfcnpj import cnpj, cpf, cpfcnpj
from api.exceptions import (
    ClienteNotFoundError,
    ClienteIntegrityError,
    ClienteUnexpectedError,
    DocumentoInvalidError,
    DatabaseError,
)
from api import schema
from api.schema import ClienteInputOutput
import json
import re
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from fastapi import HTTPException


def cpf_cnpj_validate(documento: str) -> str:
    """
    Identifica se o documento é CPF ou CNJP e valida o mesmo
    Args:
        documento (str): O documento do cliente a ser atualizado.
    Returns:
        str: CPF ou CNPJ dependendo de qual for o documento e se validado
        None: Se documento invalido
    """
    documento = re.sub(r"\D", "", documento)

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
) -> Cliente:
    """
    Cria um cliente no banco de dados
    Args:
        db (Session): A sessão do banco de dados a ser usada para a criação.
        nome (str): Nome do cliente a ser criado.
        documento (str): O documento do cliente a ser criado.
        blocklist (bool): Determina se o cliente pertence ou nao a lista de bloqueados.
    Returns:
        Cliente: O objeto cliente criado.
    Raises:
        DocumentoInvalidError: Se documento enviado for invalido.
        ClienteIntegrityError: Se houver um erro de integridade durante a criação.
    """
    valid_documento = cpf_cnpj_validate(documento)
    if not valid_documento:
        raise DocumentoInvalidError("O documento inserido não é um CPF ou CNPJ válido")

    new_cliente = Cliente(
        nome=nome,
        documento=documento,
        blocklist=blocklist,
        pessoa_juridica=True if valid_documento == "CNPJ" else False,
    )
    
    try:
        db.add(new_cliente)
        db.commit()
        db.refresh(new_cliente)
        return new_cliente
    except IntegrityError as e:
        db.rollback()
        raise ClienteIntegrityError()


def list_clientes(db: Session, nome: str = None) -> list[Cliente]:
    """
    Lista Clientes do banco de dados tendo como opção buscar pelo nome
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        nome (str): Nome do cliente a ser buscado.
    Returns:
        list[Cliente]: Uma lista de clientes procurados no banco.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
    """
    query = db.query(Cliente).order_by(Cliente.nome.asc())
    if nome:
        query = query.filter(Cliente.nome.like(f"%{nome}%"))
    list_clientes = query.all()
    if not list_clientes:
        raise ClienteNotFoundError("Cliente não encontrado")
    return list_clientes
    
    

def search_cpf_cnpj(db: Session, documento: str) -> Cliente:
    """
    Busca clientes pelo CPF ou CNPJ.
    Args:
        db (Session): A sessão do banco de dados a ser usada para a busca.
        documento (str): documento usado para busca.
    Returns:
        cliente: O cliente buscado.
    Raises:
        ClienteNotFoundError: Se nenhum cliente for encontrado.
    """
    valid_documento = cpf_cnpj_validate(documento)
    if not valid_documento:
        raise DocumentoInvalidError("O documento inserido não é um CPF ou CNPJ válido")
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()
    if not cliente:
        raise ClienteNotFoundError("Cliente não encontrado")
    return cliente


def update_cliente(
    db: Session, documento: str, cliente_update: schema.ClienteUpdate
) -> Cliente:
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
        DatabaseError: Se houver um erro de banco de dados durante a atualização.
    """
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()

    if not cliente:
        raise ClienteNotFoundError()

    for key, value in cliente_update.model_dump(exclude_unset=True).items():
        setattr(cliente, key, value)

    try:
        db.commit()
        return cliente

    except Exception as e:
        db.rollback()
        raise DatabaseError(str(e))


def delete_cliente(db: Session, documento: str) -> dict:
    """
    Deleta um cliente existente no banco
    Args:
        db (Session): A sessão do banco de dados a ser usada para a deleção.
        documento (str): O documento do cliente a ser deletado.
    Returns:
        Cliente: O objeto cliente deletado.
    Raises:
        ClienteIntegrityError: Se ocorrer algum erro de integridade durante a deleção.
    """
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()
    if cliente:
        try:
            db.delete(cliente)
            db.commit()
        except IntegrityError as e:
            db.rollback()
            raise ClienteIntegrityError(str(e))
    return {"msg":
            "Cliente Deletado!"
            }
