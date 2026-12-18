from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.post import Post
from app.repositories.base import BaseRepository

class PostRepository(BaseRepository[Post]):
    def __init__(self, db: AsyncSession):
        super().__init__(Post, db)

    async def get_with_relations(self, post_id: int) -> Post | None:
        stmt = select(Post).options(
            selectinload(Post.author),
            selectinload(Post.category)
        ).where(Post.id == post_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def paginate(self, page: int, size: int, status: str | None = None, search: str | None = None) -> tuple[list[Post], int]:
        stmt = select(Post).options(selectinload(Post.author), selectinload(Post.category))
        count_stmt = select(func.count(Post.id))

        if status:
            stmt = stmt.where(Post.status == status)
            count_stmt = count_stmt.where(Post.status == status)
        if search:
            stmt = stmt.where(Post.title.ilike(f"%{search}%"))
            count_stmt = count_stmt.where(Post.title.ilike(f"%{search}%"))

        stmt = stmt.order_by(Post.created_at.desc()).offset((page - 1) * size).limit(size)

        items = (await self.db.execute(stmt)).scalars().all()
        total = (await self.db.execute(count_stmt)).scalar_one()
        return list(items), total