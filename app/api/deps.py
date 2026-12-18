from collections.abc import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.core.security import decode_token
from app.models.user import User

# Импортируем репозитории и сервисы для Постов
from app.repositories.post import PostRepository
from app.services.post import PostService

# Импортируем репозитории и сервисы для Комментариев
from app.repositories.comment import CommentRepository
from app.services.comment import CommentService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    try:
        payload = decode_token(token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = await db.get(User, int(payload["sub"]))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

# --- Зависимости для Постов ---
def get_post_repo(db: AsyncSession = Depends(get_db)) -> PostRepository:
    return PostRepository(db)

def get_post_service(repo: PostRepository = Depends(get_post_repo)) -> PostService:
    return PostService(repo)

# --- Зависимости для Комментариев ---
def get_comment_repo(db: AsyncSession = Depends(get_db)) -> CommentRepository:
    return CommentRepository(db)

def get_comment_service(repo: CommentRepository = Depends(get_comment_repo)) -> CommentService:
    return CommentService(repo)