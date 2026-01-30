# handlers/trading/demo/__init__.py
from aiogram import Router

# Импортируем роутеры из файлов внутри папки
from .main import router as main_router
from .connect import router as connect_router
from .panel.main import router as panel_router
from .stats.main import router as stats_router

router = Router()

# Подключаем их
router.include_router(main_router)
router.include_router(connect_router)
router.include_router(panel_router)
router.include_router(stats_router)