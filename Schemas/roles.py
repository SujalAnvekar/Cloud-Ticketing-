from pydantic import BaseModel,ConfigDict,Field
from uuid import UUID

class CreateRole(BaseModel):
    role :str=Field(min_length=1, max_length=50)

class UpdateRole(BaseModel):
    role:str=Field(min_length=1,max_length=50)

class RoleResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:UUID
    role_name:str=Field(validation_alias="role")