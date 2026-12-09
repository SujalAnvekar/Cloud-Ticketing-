from pydantic import BaseModel,ConfigDict,Field
from uuid import UUID

class MenuAccess(BaseModel):
    menu:UUID
    permissions:list[UUID]=Field(default_factory=list)

class CreateRole(BaseModel):
    role :str=Field(min_length=1, max_length=50)
    menu_access:list[MenuAccess]=Field(default_factory=list)

class UpdateRole(BaseModel):
    role:str|None=Field(default=None,min_length=1,max_length=50)
    menu_access: list[MenuAccess] | None = None

class RoleResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:UUID
    name:str=Field(validation_alias="role")