from typing import Optional
from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

# позволяет создавать объект на основе объекта из бд?

class UserCreate(BaseModel):
    name: str
    password: str
    email: str
class UserUpdate(BaseModel):
    new_name: Optional[str] = None
    old_password: Optional[str] = None
    new_password: Optional[str] = None
    new_email: Optional[str] = None
