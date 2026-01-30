# handlers/common/onboarding/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import User
from database.repo.users import UserRepo

async def update_language(session: AsyncSession, user_id: int, lang_code: str):
    """Обновляет язык пользователя."""
    repo = UserRepo(session)
    await repo.update_language(user_id, lang_code)

async def check_nickname_taken(session: AsyncSession, nickname: str) -> bool:
    """Проверяет, занят ли никнейм (True если занят)."""
    stmt = select(User).where(User.nickname == nickname)
    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None

async def set_nickname(session: AsyncSession, user_id: int, nickname: str):
    """Сохраняет никнейм пользователю."""
    repo = UserRepo(session)
    await repo.update_nickname(user_id, nickname)