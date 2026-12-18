from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_comment_service, get_current_user
from app.services.comment import CommentService
from app.schemas.comment import CommentCreate, CommentRead
from app.models.user import User

router = APIRouter(tags=["comments"])

@router.post("/posts/{post_id}/comments", response_model=CommentRead, status_code=201)
async def add_comment(
    post_id: int,
    data: CommentCreate,
    service: CommentService = Depends(get_comment_service),
    user: User = Depends(get_current_user)
):
    return await service.create(post_id, data, user)