# handlers/keyboards/main_menu.py
from typing import Callable
from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def main_menu_kb(_: Callable, user_id: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    
    # Кнопки для всех
    builder.button(text=_("btn_profile"))
    builder.button(text=_("btn_trading"))
    
    # Кнопки выстраиваются по 2 в ряд
    builder.adjust(2)
        
    return builder.as_markup(resize_keyboard=True)