# services/capital.py
import aiohttp
import logging
from typing import Tuple, Optional, Dict, Any

logger = logging.getLogger(__name__)

class CapitalClient:
    """
    Клиент для работы с Capital.com API (Demo).
    Документация: https://open-api.capital.com/
    """
    BASE_URL = "https://demo-api-capital.backend-capital.com/api/v1"

    async def check_connection(self, login: str, password: str, api_key: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """
        Авторизуется, получает баланс И список позиций.
        Возвращает (data, error_message). Если data есть, error_message = None.
        """
        async with aiohttp.ClientSession() as session:
            # --- ШАГ 1: Авторизация (Сессия) ---
            auth_headers = {
                "X-CAP-API-KEY": api_key,
                "Content-Type": "application/json"
            }
            auth_body = {
                "identifier": login,
                "password": password,
                "encryptedPassword": False
            }

            cst = None
            x_sec = None

            try:
                async with session.post(f"{self.BASE_URL}/session", json=auth_body, headers=auth_headers) as resp:
                    if resp.status == 401:
                        return None, "Неверный логин, пароль или API Key."
                    if resp.status != 200:
                        logger.error(f"Capital Auth Failed: {resp.status}")
                        return None, f"Ошибка API Capital.com (Status: {resp.status})"
                    
                    # Сохраняем токены безопасности
                    cst = resp.headers.get("CST")
                    x_sec = resp.headers.get("X-SECURITY-TOKEN")
            except Exception as e:
                logger.error(f"Capital Connection Error: {e}")
                return None, "Ошибка соединения с сервером."

            # Хедеры для следующих запросов
            base_headers = {
                "X-CAP-API-KEY": api_key,
                "CST": cst,
                "X-SECURITY-TOKEN": x_sec
            }

            # --- ШАГ 2: Запрос Баланса ---
            account_data = {}
            try:
                async with session.get(f"{self.BASE_URL}/accounts", headers=base_headers) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if "accounts" in data and len(data["accounts"]) > 0:
                            main_acc = data["accounts"][0]
                            balance_obj = main_acc.get("balance", {})
                            account_data = {
                                "balance": balance_obj.get("balance", 0.0),
                                "currency": balance_obj.get("currency", "USD"),
                                "available": balance_obj.get("available", 0.0),
                                "account_pnl": balance_obj.get("profitLoss", 0.0), 
                            }
            except Exception:
                pass

            if not account_data:
                return None, "Не удалось получить данные аккаунта."

            # --- ШАГ 3: Запрос Открытых Позиций ---
            positions_summary = {
                "count": 0,
                "total_pnl": 0.0
            }
            
            try:
                async with session.get(f"{self.BASE_URL}/positions", headers=base_headers) as resp:
                    if resp.status == 200:
                        pos_data = await resp.json()
                        positions = pos_data.get("positions", [])
                        
                        positions_summary["count"] = len(positions)
                        positions_summary["total_pnl"] = sum(p.get("profit", 0.0) for p in positions)
            except Exception:
                pass

            # --- ШАГ 4: Сборка результата ---
            result = {
                "balance": account_data["balance"],
                "currency": account_data["currency"],
                "available": account_data["available"],
                "pnl": positions_summary["total_pnl"] if positions_summary["count"] > 0 else account_data["account_pnl"],
                "positions_count": positions_summary["count"],
                "equity": account_data["balance"] + positions_summary["total_pnl"]
            }
            
            return result, None

# Глобальный инстанс
capital_client = CapitalClient()