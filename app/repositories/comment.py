from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.comment import Comment
from app.repositories.base import BaseRepository

class CommentRepository(BaseRepository[Comment]):
    def __init__(self, db: AsyncSession):
        super().__init__(Comment, db)

    async def get_with_user(self, comment_id: int) -> Comment | None:
        stmt = select(Comment).options(selectinload(Comment.user)).where(Comment.id == comment_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()