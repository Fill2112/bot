# handlers/keyboards/trading.py
from typing import Callable
from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def trading_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Главное меню трейдинга"""
    builder = ReplyKeyboardBuilder()
    builder.button(text=_("btn_demo"))
    builder.button(text=_("btn_back"))
    builder.adjust(1, 1)
    return builder.as_markup(resize_keyboard=True)

def trading_demo_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Меню демо режима (Старое, можно оставить для совместимости или убрать)"""
    builder = ReplyKeyboardBuilder()
    builder.button(text=_("btn_demo_panel"))
    builder.button(text=_("btn_demo_stats"))
    builder.button(text=_("btn_back"))
    builder.adjust(1, 2)
    return builder.as_markup(resize_keyboard=True)

def trading_demo_connect_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Меню, когда ключей НЕТ (предлагаем подключить)"""
    builder = ReplyKeyboardBuilder()
    builder.button(text=_("btn_demo_connect")) # <-- Подключить
    builder.button(text=_("btn_back"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

def trading_demo_dashboard_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Меню, когда ключи ЕСТЬ (Дашборд)"""
    builder = ReplyKeyboardBuilder()
    
    # 1. Основные действия
    builder.button(text=_("btn_demo_new_order"))
    builder.button(text=_("btn_demo_positions"))
    
    # 2. Управление
    builder.button(text=_("btn_demo_settings")) 
    builder.button(text=_("btn_back"))
    
    builder.adjust(2, 2) 
    return builder.as_markup(resize_keyboard=True)

def trading_demo_panel_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Меню внутри торговой панели"""
    builder = ReplyKeyboardBuilder()
    builder.button(text=_("btn_back"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

def trading_demo_stats_kb(_: Callable) -> ReplyKeyboardMarkup:
    """Меню внутри статистики"""
    builder = ReplyKeyboardBuilder()
    builder.button(text=_("btn_back"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)