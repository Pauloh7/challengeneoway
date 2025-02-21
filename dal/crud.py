from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from models.cliente import Cliente
from sqlalchemy.exc import IntegrityError
from pycpfcnpj import cpfcnpj
import re


def create_cliente(
    db: Session, nome: str, documento: str, blocklist: bool, pessoa_juridica: bool
):
    valid_cnpj = False
    valid_cpf = False
    if len(documento) >= 14:
        valid_cpf = cpfcnpj.validate(documento)
    else:
        return {
            "msg": "Documento invalido: Por favor tente inserir o documento com os caracteres de formatação ou tente outro documento valido."
        }

    if len(documento) == 18:
        valid_cnpj = cpfcnpj.validate(documento)

    elif len(documento) < 18 and not valid_cpf:
        return {
            "msg": "Documento invalido: Por favor tente inserir o documento com os caracteres de formatação ou tente outro documento valido."
        }

    if not valid_cpf and valid_cnpj and pessoa_juridica == False:
        return {
            "msg": "Cadastro Invalido:Não é possivel cadastrar um CNPJ para pessoa física."
        }
    if valid_cpf and not valid_cnpj and pessoa_juridica == True:
        return {
            "msg": "Cadastro Invalido:Não é possivel cadastrar um CPF para pessoa jurídica."
        }

    if valid_cpf or valid_cnpj:
        new_cliente = Cliente(
            nome=nome,
            documento=documento,
            blocklist=blocklist,
            pessoa_juridica=pessoa_juridica,
        )
        try:
            db.add(new_cliente)
            db.commit()
            db.refresh(new_cliente)
        except IntegrityError as e:
            return {"msg": "O documento já está cadastrado!"}
        return {"msg": "Cliente criado com sucesso!"}
    else:
        return {
            "msg": "Documento invalido: Por favor tente inserir o documento com os caracteres de formatação ou tente outro documento valido."
        }


def list_clientes(db: Session, nome=None):
    if nome is not None:
        return (
            db.query(Cliente)
            .filter(Cliente.nome == nome)
            .order_by(Cliente.nome.asc())
            .all()
        )
    else:
        return db.query(Cliente).order_by(Cliente.nome.asc()).all()


def search_cpf_cnpj(db: Session, documento: str = None):

    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()
    if cliente and cpfcnpj.validate(documento):
        return {
            "msg": f"Cliente com documento {cliente.documento} encontrado e validado!"
        }
    elif cliente and not cpfcnpj.validate(documento):
        return {
            "msg": f"Cliente com documento {cliente.documento} encontrado porem não é valido!"
        }
    elif not cliente:
        return {"msg": f"Cliente não encontrado!"}


def update_cliente(
    db: Session, nome: str = None, documento: str = None, blocklist: bool = None
):
    cliente = db.query(Cliente).filter(Cliente.documento == documento).first()

    if cliente:
        if nome:
            cliente.nome = nome
        if blocklist is not None:
            cliente.blocklist = blocklist
        db.commit()
        db.refresh(cliente)
    return {"msg": "Cliente atualizado com sucesso!"}


def delete_cliente(db: Session, cliente_documento: str):
    cliente = db.query(Cliente).filter(Cliente.documento == cliente_documento).first()
    if cliente:
        db.delete(cliente)
        db.commit()
    return {"msg": "Cliente excluido com sucesso!"}
