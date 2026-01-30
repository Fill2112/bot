# database/repo/accounts.py
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import BrokerAccount
from services.cryptography import crypto

class AccountRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_account(self, user_id: int, api_key: str, password: str, account_name: str, broker="capital"):
        """
        Добавляет новый аккаунт. 
        Автоматически шифрует данные перед записью.
        """
        # Сначала удаляем старые ключи этого брокера (если у юзера может быть только 1 демо акк)
        await self.delete_account(user_id, broker)

        # Шифруем
        enc_key = crypto.encrypt(api_key)
        enc_pass = crypto.encrypt(password)

        account = BrokerAccount(
            user_id=user_id,
            broker_name=broker,
            account_name=account_name, # <--- ТЕПЕРЬ СОХРАНЯЕМ ЛОГИН
            api_key_enc=enc_key,
            password_enc=enc_pass,
            is_demo=True,
            is_active=True
        )
        self.session.add(account)
        await self.session.commit()
        return account

    async def get_account(self, user_id: int, broker="capital") -> dict | None:
        """
        Получает аккаунт и РАСШИФРОВЫВАЕТ данные.
        Возвращает чистый dict: {'api_key': '...', 'password': '...'}
        """
        stmt = select(BrokerAccount).where(
            (BrokerAccount.user_id == user_id) & 
            (BrokerAccount.broker_name == broker) &
            (BrokerAccount.is_active == True)
        )
        result = await self.session.execute(stmt)
        account = result.scalar_one_or_none()

        if not account:
            return None

        # Расшифровываем
        try:
            return {
                "id": account.id,
                "account_name": account.account_name,
                "api_key": crypto.decrypt(account.api_key_enc),
                "password": crypto.decrypt(account.password_enc),
                "is_demo": account.is_demo
            }
        except Exception:
            # Если ключ шифрования сменился и мы не можем расшифровать
            return None

    async def delete_account(self, user_id: int, broker="capital"):
        """Удаляет аккаунт."""
        stmt = delete(BrokerAccount).where(
            (BrokerAccount.user_id == user_id) & 
            (BrokerAccount.broker_name == broker)
        )
        await self.session.execute(stmt)
        await self.session.commit()