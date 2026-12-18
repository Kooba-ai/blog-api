from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.schemas.user import UserRead

class CommentCreate(BaseModel):
    text: str

class CommentRead(BaseModel):
    id: int
    text: str
    user: UserRead
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)