from app.repositories.comment import CommentRepository
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate

class CommentService:
    def __init__(self, repo: CommentRepository):
        self.repo = repo

    async def create(self, post_id: int, data: CommentCreate, user: User) -> Comment:
        comment = Comment(text=data.text, post_id=post_id, user_id=user.id)
        self.repo.db.add(comment)
        await self.repo.db.commit()
        return await self.repo.get_with_user(comment.id)