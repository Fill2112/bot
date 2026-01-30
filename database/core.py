# database/core.py

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from config import config

# Создаем движок (engine).
# echo=True выводил бы SQL запросы в консоль (полезно для отладки, но мусорно в проде)
engine = create_async_engine(
    url=config.DB_URL,
    echo=False,
    pool_size=20,  # Размер пула соединений
    max_overflow=10
)

# Фабрика сессий. Именно её мы будем передавать в мидлвари и хендлеры.
# expire_on_commit=False обязателен для асинхронности.
session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    expire_on_commit=False
)

async def get_db_session() -> AsyncSession:
    """Генератор сессии для Dependency Injection (если понадобится вне мидлварей)."""
    async with session_maker() as session:
        yield session