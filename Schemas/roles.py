from pydantic import BaseModel,ConfigDict,Field

class CreateRole(BaseModel):
    role :str=Field(min_length=1, max_length=50)

class UpdateRole(BaseModel):
    role:str=Field(min_length=1,max_length=50)

class RoleResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:int
    role:str