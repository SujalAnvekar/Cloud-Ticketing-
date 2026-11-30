from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID

class Create_users(BaseModel):
    username: str
    password: str
    name: str
    phone: int | None = Field(default=None, ge=1000000000, le=9999999999,description="10-digit phone number")

    role_id:int=Field(gt=0)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    name: str
    phone: int
    type: str

    role_id: int | None = None

class UpdateUser(BaseModel):
    name:str|None=None
    phone:int|None=Field(default=None,ge=1000000000,le=9999999999,description="10-digit phone number")


    role_id:int| None=Field(default=None,ge=1)