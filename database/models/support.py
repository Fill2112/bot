# database/models/support.py
from sqlalchemy import BigInteger, String, Boolean, DateTime, Float, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from .base import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # ИСПРАВЛЕНИЕ: Делаем явную связь с users.tg_id
    user_id: Mapped[int] = mapped_column(
        BigInteger, 
        ForeignKey("users.tg_id", ondelete="CASCADE"), 
        index=True
    ) 
    
    user_nick: Mapped[str | None] = mapped_column(String(32))    
    status: Mapped[str] = mapped_column(String(10), default="new")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

class TicketMessage(Base):
    __tablename__ = "ticket_messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"))
    sender: Mapped[str] = mapped_column(String(10)) 
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)