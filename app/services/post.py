import logging
from sqlalchemy import select
from fastapi import BackgroundTasks
from app.models.post import Post
from app.models.tag import Tag
from app.models.user import User
from app.repositories.post import PostRepository
from app.schemas.post import PostCreate
from app.tasks import notify_subscribers

logger = logging.getLogger(__name__)


class PostService:
    def __init__(self, repo: PostRepository):
        self.repo = repo

    async def get(self, post_id: int) -> Post:
        post = await self.repo.get_with_relations(post_id)
        if not post:
            raise ValueError("Post not found")
        return post

    async def list(self, page: int, size: int, status: str | None = None, search: str | None = None):
        return await self.repo.paginate(page, size, status, search)

    async def create(self, data: PostCreate, author: User, background_tasks: BackgroundTasks) -> Post:
        post = Post(
            title=data.title,
            content=data.content,
            status=data.status,
            author_id=author.id,
            category_id=data.category_id
        )

        if data.tags:
            for tag_name in data.tags:
                tag = await self.repo.db.scalar(select(Tag).where(Tag.name == tag_name))
                if not tag:
                    tag = Tag(name=tag_name)
                    self.repo.db.add(tag)
                post.tags.append(tag)

        self.repo.db.add(post)
        await self.repo.db.commit()
        await self.repo.db.refresh(post, ["author", "category"])

        logger.info(f"Создан новый пост: {post.title}")

        if post.status == "published":
            background_tasks.add_task(notify_subscribers, author.id, post.title)

        return post