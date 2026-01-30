# database/models/trades.py

from sqlalchemy import ForeignKey, String, Float, Integer, BigInteger # <--- Добавил BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # ИСПРАВЛЕНИЕ: Ссылаемся на tg_id (BigInt), а не на внутренний id
    user_id: Mapped[int] = mapped_column(
        BigInteger, 
        ForeignKey("users.tg_id", ondelete="CASCADE")
    )
    
    # Биржа (Bybit, Binance)
    exchange: Mapped[str] = mapped_column(String(20), default="Bybit")
    
    # Пара (BTCUSDT)
    symbol: Mapped[str] = mapped_column(String(20))
    
    # Направление (LONG / SHORT)
    side: Mapped[str] = mapped_column(String(10))
    
    # Цены
    entry_price: Mapped[float] = mapped_column(Float)
    exit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Объем позиции (в USDT или монетах)
    amount: Mapped[float] = mapped_column(Float)
    
    # PnL (Прибыль/Убыток)
    pnl: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Статус (OPEN, CLOSED)
    status: Mapped[str] = mapped_column(String(20), default="OPEN")

    # Связь с юзером (можно раскомментировать, если добавишь relationship в Users)
    # user = relationship("User", back_populates="trades")