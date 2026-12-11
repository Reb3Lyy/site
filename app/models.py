from pydantic import BaseModel, Field
from typing import Optional, List

class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=2)
    last_name: str = Field(..., min_length=2)
    middle_name: Optional[str] = None
    password: str = Field(..., min_length=6)

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    created_at: str

class Event(BaseModel):
    id: int
    title: str
    description: str
    date_start: str
    date_end: str
    location: str
    category: str

class EventResponse(BaseModel):
    events: List[Event]