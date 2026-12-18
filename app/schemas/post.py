from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.user import UserRead

class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str
    status: str = "draft"

class PostCreate(PostBase):
    category_id: int | None = None
    tags: list[str] = [] # Передаем названия тегов строками

class PostUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    status: str | None = None
    category_id: int | None = None

class PostRead(PostBase):
    id: int
    likes: int
    author: UserRead
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)