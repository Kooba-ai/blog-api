from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Literal
from app.api.deps import get_db, get_current_user
from app.models.post import Post
from app.models.tag import Tag
from app.models.user import User
from app.schemas.post import PostCreate, PostRead
from app.schemas.common import Page
import logging

router = APIRouter(prefix="/posts", tags=["posts"])
logger = logging.getLogger("blog.tasks")


# Фоновая задача для ЛР6
def notify_subscribers(author_id: int, post_title: str):
    logger.info(f"Уведомление: Автор {author_id} опубликовал пост '{post_title}'")


@router.get("", response_model=Page[PostRead])
async def list_posts(
        page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100),
        status: str | None = None, search: str | None = None,
        db: AsyncSession = Depends(get_db)
):
    stmt = select(Post).options(selectinload(Post.author), selectinload(Post.category))
    count_stmt = select(func.count(Post.id))

    if status:
        stmt = stmt.where(Post.status == status)
        count_stmt = count_stmt.where(Post.status == status)
    if search:
        stmt = stmt.where(Post.title.ilike(f"%{search}%"))
        count_stmt = count_stmt.where(Post.title.ilike(f"%{search}%"))

    stmt = stmt.order_by(Post.created_at.desc()).offset((page - 1) * size).limit(size)
    items = (await db.execute(stmt)).scalars().all()
    total = (await db.execute(count_stmt)).scalar_one()
    return Page.create(items=list(items), total=total, page=page, size=size)


@router.post("", response_model=PostRead, status_code=201)
async def create_post(
        data: PostCreate,
        background_tasks: BackgroundTasks,
        db: AsyncSession = Depends(get_db),
        user: User = Depends(get_current_user)
):
    post = Post(title=data.title, content=data.content, status=data.status, author_id=user.id,
                category_id=data.category_id)

    if data.tags:
        for tag_name in data.tags:
            tag = await db.scalar(select(Tag).where(Tag.name == tag_name))
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
            post.tags.append(tag)

    db.add(post)
    await db.commit()
    await db.refresh(post, ["author", "category"])

    if post.status == "published":
        background_tasks.add_task(notify_subscribers, user.id, post.title)

    return post


@router.post("/{post_id}/like", response_model=PostRead)
async def like_post(post_id: int, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.likes += 1
    await db.commit()
    await db.refresh(post, ["author", "category"])
    return post