from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from Schemas.roles import RoleResponse

# class MenuAccess(BaseModel):
#     menu:UUID
#     permissions:list[UUID]=Field(default_factory=list)

class Create_users(BaseModel):
    username: str
    password: str
    name: str
    phone: int = Field(ge=1000000000, le=9999999999,description="10-digit phone number")
    role_id:UUID | None = None
    # role: str = "user"
    # menu_access: list[MenuAccess] = Field(default_factory=list)



class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    name: str
    phone: int
    type: str | None = None

    role: RoleResponse | None = None

class UpdateUser(BaseModel):
    name:str|None=None
    phone:int|None=Field(default=None,ge=1000000000,le=9999999999,description="10-digit phone number")

    role_id:UUID | None=None

    # menu_access: list[MenuAccess] | None = None