# handlers/trading/demo/panel/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable

from handlers.keyboards.trading import trading_demo_panel_kb
from states.user_states import TradingState
from filters.localized_text import LocalizedText

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.trading.demo.main import show_demo_mode
# -----------------

router = Router()

@router.message(LocalizedText("btn_demo_panel"))
async def show_demo_panel(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(TradingState.demo_panel)
    
    await message.answer(
        text=_("demo_panel_title"),
        reply_markup=trading_demo_panel_kb(_)
    )

# === РЕГИСТРАЦИЯ ===
back_registry.register(TradingState.demo_panel, show_demo_mode)