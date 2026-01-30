# database/models/accounts.py

from sqlalchemy import BigInteger, String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base

class BrokerAccount(Base):
    __tablename__ = "broker_accounts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # Связь с юзером
    user_id: Mapped[int] = mapped_column(
        BigInteger, 
        ForeignKey("users.tg_id", ondelete="CASCADE"), 
        index=True
    )

    # Тип брокера (пока только Capital, но задел на будущее для Bybit)
    broker_name: Mapped[str] = mapped_column(String(20), default="capital")
    
    # Название аккаунта (для удобства, если будет мультиаккаунт)
    account_name: Mapped[str] = mapped_column(String(50), default="Demo Account")

    # 🔥 ЗАШИФРОВАННЫЕ ДАННЫЕ
    # Мы храним их как строки, но внутри там "каша" из символов
    api_key_enc: Mapped[str] = mapped_column(String(500))
    password_enc: Mapped[str] = mapped_column(String(500)) # Пароль от аккаунта Capital
    
    # Флаг демо (на будущее, если решишь добавить Реал)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Флаг валидности (если ключи протухли, ставим False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)