# handlers/common/start/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from database.repo.users import UserRepo
from database.models import User

async def get_or_create_user(
    session: AsyncSession, 
    tg_id: int, 
    username: str, 
    full_name: str, 
    start_args: str | None
) -> tuple[User, bool]:
    """
    Получает пользователя или создает нового.
    """
    repo = UserRepo(session)
    
    # 1. Пробуем найти пользователя
    user = await repo.get_user(tg_id)
    if user:
        return user, False

    # 2. Обработка рефералки
    referrer_id = None
    if start_args and start_args.isdigit():
        possible_referrer_id = int(start_args)
        if possible_referrer_id != tg_id:
            referrer = await repo.get_user(possible_referrer_id)
            if referrer:
                referrer_id = possible_referrer_id

    # 3. Создаем нового пользователя
    # === ИСПРАВЛЕНИЕ: Убрали full_name, так как его нет в UserRepo ===
    new_user = await repo.create_user(
        tg_id=tg_id,
        username=username,
        # full_name=full_name,  <-- УДАЛИЛИ ЭТУ СТРОКУ
        referrer_id=referrer_id
    )
    
    return new_user, True