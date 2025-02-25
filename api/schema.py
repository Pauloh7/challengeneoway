from pydantic import BaseModel
from typing import Optional
from pydantic import ConfigDict


class ClienteInputOutput(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: str
    documento: str
    blocklist: Optional[bool] = False
    pessoa_juridica: Optional[bool] = False

    model_config = ConfigDict(from_attributes=True)


class ClienteSearch(BaseModel):
    """Schema do Json de input e output de cliente"""

    nome: Optional[str] = None


class ClienteUpdate(BaseModel):
    nome: Optional[str] = None
    blocklist: Optional[bool] = None
