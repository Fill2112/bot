# standard/chat_commands/__init__.py
from aiogram import Router
from . import menu

router = Router()

# Подключаем меню
router.include_router(menu.router)

# В будущем тут добавишь:
# from . import ranking
# router.include_router(ranking.router)