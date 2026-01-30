# bot.py
import asyncio
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ErrorEvent
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.memory import MemoryStorage

from config import config
from utils.logger import setup_logger
from database.core import session_maker
from middlewares.db import DbSessionMiddleware
from middlewares.i18n import I18nMiddleware
from handlers import root_router

# Настройка логгера
logger = setup_logger()

async def main():
    logger.info("🚀 Запуск бота...")

    try:
        storage = RedisStorage.from_url(config.REDIS_URL)
        await storage.redis.ping()
        logger.info("✅ Redis подключен")
    except Exception:
        logger.warning("⚠️ Redis недоступен! Используем память (MemoryStorage).")
        storage = MemoryStorage()

    bot = Bot(
        token=config.BOT_TOKEN.get_secret_value(),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=storage)

    dp.update.middleware(DbSessionMiddleware(session_pool=session_maker))
    # ИЗМЕНЕНИЕ: Передаем storage в мидлварь
    dp.update.middleware(I18nMiddleware(storage=storage))

    dp.include_router(root_router)

    @dp.error()
    async def global_error_handler(event: ErrorEvent):
        logger.error(f"❌ Критическая ошибка при обработке апдейта: {event.exception}")
        try:
            if event.update.message:
                await event.update.message.answer("⚠️ Произошла техническая ошибка.")
            elif event.update.callback_query:
                await event.update.callback_query.answer("⚠️ Ошибка системы", show_alert=True)
        except Exception:
            pass

    # Удаляем вебхуки и запускаем
    await bot.delete_webhook(drop_pending_updates=True)
    
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот выключен.")