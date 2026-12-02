from pydantic import BaseModel,Field
from typing import Literal
from uuid import UUID
from Schemas.roles import RoleResponse

class LoginSchema(BaseModel):
    username:str
    password:str

class LoginResponse(BaseModel):
    id: UUID
    username: str
    name: str
    phone: int | None = None
    type: Literal["admin", "user", "operator"]
    role:RoleResponse

    model_config = {"from_attributes": True}



