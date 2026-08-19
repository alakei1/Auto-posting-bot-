from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime

import logging

logger = logging.getLogger(__name__)


@dataclass
class PendingPost:
    id: str
    content: str
    topic: str
    type: str  # fact, story, news, quote, custom
    created_at: str
    admin_id: Optional[int] = None
    analytics: Optional[Dict] = None
    status: str = "pending"  # pending, approved, rejected


class ModerationService:
    def __init__(self):
        self.pending_posts: List[PendingPost] = []
        self.approved_posts: List[PendingPost] = []
        self.rejected_posts: List[PendingPost] = []
        self._next_id = 1

    async def add_post(
            self,
            content: str,
            topic: str,
            post_type: str,
            analytics_data: Optional[Dict] = None
    ) -> PendingPost:
        """Добавить пост в очередь на согласование"""
        post = PendingPost(
            id=str(self._next_id),
            content=content,
            topic=topic,
            type=post_type,
            created_at=datetime.now().isoformat(),
            analytics=analytics_data,
            status="pending"
        )
        self._next_id += 1
        self.pending_posts.append(post)

        logger.info(f" New post added to moderation queue: {post.id}")
        return post

    async def approve_post(self, post_id: str, admin_id: int) -> bool:
        """Одобрить пост"""
        for post in self.pending_posts:
            if post.id == post_id:
                post.status = "approved"
                post.admin_id = admin_id
                self.pending_posts.remove(post)
                self.approved_posts.append(post)
                logger.info(f" Post {post_id} approved by admin {admin_id}")
                return True
        return False

    async def reject_post(self, post_id: str, admin_id: int) -> bool:
        """Отклонить пост"""
        for post in self.pending_posts:
            if post.id == post_id:
                post.status = "rejected"
                post.admin_id = admin_id
                self.pending_posts.remove(post)
                self.rejected_posts.append(post)
                logger.info(f" Post {post_id} rejected by admin {admin_id}")
                return True
        return False

    def get_pending_posts(self) -> List[PendingPost]:
        """Получить все посты на согласовании"""
        return self.pending_posts

    def get_approved_posts(self, limit: int = 10) -> List[PendingPost]:
        """Получить последние одобренные посты"""
        return self.approved_posts[-limit:]

    async def clear_queue(self):
        """Очистить очередь (если переполнена)"""
        if len(self.pending_posts) > 20:
            # Удаляем старые посты
            self.pending_posts = self.pending_posts[-10:]
            logger.warning(" Moderation queue cleared old posts")


moderation = ModerationService()