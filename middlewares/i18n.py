# middlewares/i18n.py
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.fsm.storage.base import BaseStorage

from components.i18n import i18n
from database.repo.users import UserRepo

class I18nMiddleware(BaseMiddleware):
    def __init__(self, storage: BaseStorage):
        super().__init__()
        self.storage = storage

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        session: AsyncSession = data.get("session")
        
        # 1. Пытаемся достать юзера безопасно
        telegram_user: User = data.get("event_from_user")
        if not telegram_user:
            # Если мидлварь aiogram не положила юзера, пробуем достать сами
            telegram_user = getattr(event, "from_user", None)
        
        user_lang = None
        
        # 2. Пытаемся достать язык из Redis (КЕШ)
        redis = getattr(self.storage, "redis", None)
        cache_key = f"lang:{telegram_user.id}" if telegram_user else None

        if redis and cache_key:
            try:
                cached_lang = await redis.get(cache_key)
                if cached_lang:
                    user_lang = cached_lang.decode()
            except Exception:
                pass

        # 3. Если в кеше пусто — идем в Базу Данных
        if not user_lang and session and telegram_user:
            repo = UserRepo(session)
            user = await repo.get_user(telegram_user.id)
            if user:
                user_lang = user.language
                
                # Сохраняем найденное в Redis на 24 часа
                if redis:
                    try:
                        await redis.set(cache_key, user_lang, ex=86400)
                    except Exception:
                        pass
            else:
                user_lang = "ru" # Дефолтный язык

        # Если совсем ничего не нашли, ставим русский
        if not user_lang:
            user_lang = "ru"

        # Функция перевода
        def get_text(key: str, **kwargs):
            return i18n.get(key, lang=user_lang, **kwargs)

        data["_"] = get_text
        
        return await handler(event, data)