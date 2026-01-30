# services/cryptography.py
from cryptography.fernet import Fernet
from config import config

class CryptoService:
    def __init__(self):
        # Инициализируем движок шифрования ключом из конфига
        key = config.ENCRYPTION_KEY.get_secret_value()
        self.cipher = Fernet(key.encode())

    def encrypt(self, text: str) -> str:
        """Шифрует строку."""
        if not text:
            return ""
        return self.cipher.encrypt(text.encode()).decode()

    def decrypt(self, token: str) -> str:
        """Расшифровывает строку."""
        if not token:
            return ""
        return self.cipher.decrypt(token.encode()).decode()

# Создаем глобальный экземпляр
crypto = CryptoService()