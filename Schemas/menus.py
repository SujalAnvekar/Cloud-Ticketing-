from pydantic import Field,BaseModel,ConfigDict
from uuid import UUID

class CreateMenu(BaseModel):
    name:str=Field(min_length=1,max_length=100)

class UpdateMenu(BaseModel):
    name:str=Field(min_length=1, max_length=100)

class MenuResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:UUID
    name:str

