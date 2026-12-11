from pydantic import BaseModel, Field
from typing import Optional

class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=2, description="Имя")
    last_name: str = Field(..., min_length=2, description="Фамилия")
    middle_name: Optional[str] = Field(None, description="Отчество")
    password: str = Field(..., min_length=6, description="Пароль")

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    created_at: str