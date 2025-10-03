from pydantic import BaseModel

class EmailResponse(BaseModel):
    id_user: int
    email: str