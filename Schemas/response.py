from pydantic import BaseModel
from typing import Any

class ApiResponse(BaseModel):
    status:bool
    message:str
    data:Any=None

    class Config:
        from_attributes=True