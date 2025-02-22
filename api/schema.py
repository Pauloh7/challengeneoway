from pydantic import BaseModel
from typing import Optional


class ClienteInputOutput(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: str
    documento: str
    blocklist: Optional[bool] = False


class ClienteFilter(BaseModel):
    """Filtro opcional para busca de clientes"""

    nome: Optional[str] = None



class ClienteUpdate(BaseModel):
    nome: str
    blocklist: bool
