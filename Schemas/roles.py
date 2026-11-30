from pydantic import BaseModel,ConfigDict,Field

class CreateRole(Base):
    role :str=Field(min_length=1, max_length=50)

class UpdateRole(BaseModel):
    pass