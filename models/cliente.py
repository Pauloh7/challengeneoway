from sqlalchemy import Column, Integer, String,Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Cliente(Base):
    __tablename__ = 'cliente'
    
    nome = Column(String (50), nullable=False )
    documento = Column (String (20),nullable=False, primary_key=True)
    blocklist = Column(Boolean, default=False)
    pessoa_juridica = Column(Boolean, default=False)




