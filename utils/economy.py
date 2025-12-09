"""Утилиты для экономической системы"""
import random
from datetime import datetime, timedelta
from typing import Tuple

def format_money(amount: int) -> str:
    """Форматировать сумму денег"""
    return f"{amount:,}$".replace(",", ".")

def calculate_daily_bonus(min_amount: int = 1000, max_amount: int = 10000) -> int:
    """Вычислить ежедневный бонус"""
    return random.randint(min_amount, max_amount)

def calculate_deposit_interest(amount: int, days: int) -> int:
    """Вычислить проценты по депозиту"""
    # 1% в день
    interest_rate = 0.01
    return int(amount * interest_rate * days)

def casino_win(bet: int) -> Tuple[bool, int]:
    """Игра в казино (50% шанс выиграть x2)"""
    if random.random() < 0.5:
        return True, bet * 2
    return False, 0

def duel_result() -> bool:
    """Результат дуэли (50% шанс выиграть)"""
    return random.random() < 0.5

