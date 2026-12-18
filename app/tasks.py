import logging

# Настраиваем логгер
logger = logging.getLogger("blog.tasks")

def notify_subscribers(author_id: int, post_title: str):
    """
    Фоновая задача для имитации рассылки уведомлений подписчикам.
    """
    logger.info(f"Уведомление: Автор {author_id} опубликовал пост '{post_title}'")