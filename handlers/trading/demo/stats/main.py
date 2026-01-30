# handlers/trading/demo/stats/main.py
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from typing import Callable

from handlers.keyboards.trading import trading_demo_stats_kb
from states.user_states import TradingState
from filters.localized_text import LocalizedText

# --- ДОБАВЛЯЕМ ---
from handlers.common.back import back_registry
from handlers.trading.demo.main import show_demo_mode
# -----------------

router = Router()

@router.message(LocalizedText("btn_demo_stats"))
async def show_demo_stats(message: types.Message, _: Callable, state: FSMContext):
    await state.set_state(TradingState.demo_stats)
    
    await message.answer(
        text=_("demo_stats_title"),
        reply_markup=trading_demo_stats_kb(_)
    )

# === РЕГИСТРАЦИЯ ===
back_registry.register(TradingState.demo_stats, show_demo_mode)