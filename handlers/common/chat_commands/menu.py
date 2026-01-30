# standard/chat_commands/menu.py
from aiogram import Router, types, F
from aiogram.filters import Command
from config import config  # <-- Импортируем конфиг для проверки ID

router = Router()

# Фильтр:
# 1. Это команда /command
# 2. ID чата совпадает с тем, что в .env (CHANNEL_ID)
@router.message(Command("command"), F.chat.id == config.CHANNEL_ID)
async def show_chat_commands(message: types.Message):
    text = (
        "🤖 <b>Доступные команды в чате:</b>\n\n"
        "/top - топ 10 за все время\n"
        "/topm - топ 10 за месяц\n"
        "/topw - топ 10 за неделю\n"
        "/topd - топ 10 за день\n"
        "/bio id - статистика профиля\n"
        "/smena - кто на смене\n"
        "/referal - топ 10 рефералов"
    )
    
    await message.answer(text)