# database/repo/users.py
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func
from datetime import datetime
from database.models import User

class UserRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user(self, tg_id: int) -> User | None:
        stmt = select(User).where(User.tg_id == tg_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, tg_id: int, username: str = None, language: str = "ru", referrer_id: int = None) -> User:
        user = User(
            tg_id=tg_id, 
            username=username, 
            language=language,
            referrer_id=referrer_id,
            nickname_updated_at=datetime.now()
        )
        self.session.add(user)
        if referrer_id:
            stmt = update(User).where(User.tg_id == referrer_id).values(
                referrals_count=User.referrals_count + 1
            )
            await self.session.execute(stmt)
        await self.session.commit()
        return user

    async def update_language(self, tg_id: int, language: str):
        stmt = update(User).where(User.tg_id == tg_id).values(language=language)
        await self.session.execute(stmt)
        await self.session.commit()

    async def update_nickname(self, tg_id: int, new_nickname: str):
        stmt = update(User).where(User.tg_id == tg_id).values(
            nickname=new_nickname,
            nickname_updated_at=func.now()
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def toggle_notifications(self, tg_id: int, enabled: bool):
        stmt = update(User).where(User.tg_id == tg_id).values(notifications_enabled=enabled)
        await self.session.execute(stmt)
        await self.session.commit()

    async def set_support_topic(self, tg_id: int, topic_id: int):
        stmt = update(User).where(User.tg_id == tg_id).values(support_topic_id=topic_id)
        await self.session.execute(stmt)
        await self.session.commit()
    
    async def get_user_by_topic(self, topic_id: int) -> User | None:
        stmt = select(User).where(User.support_topic_id == topic_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    # НОВЫЙ МЕТОД: Получить всех, у кого есть топик (кто писал в поддержку)
    async def get_support_users(self):
        stmt = select(User).where(User.support_topic_id.is_not(None)).order_by(User.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()