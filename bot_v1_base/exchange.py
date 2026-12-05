"""
=============================================================
EXCHANGE.py — Мок-биржа (Симуляция)
=============================================================

Этот модуль имитирует биржу. Пока мы НЕ подключаемся к реальной бирже.
Вместо этого:
- Генерируем случайные цены (симуляция рынка)
- Ведём виртуальный баланс
- Имитируем исполнение ордеров

Зачем мок-биржа?
- Безопасно: не тратим реальные деньги
- Быстро: можно тестировать логику
- Просто: не нужны API ключи

В версии v2 заменим на реальное подключение через CCXT.
"""

import random
import time
from datetime import datetime


class MockExchange:
    """
    Симуляция биржи.
    
    Имитирует:
    - Получение текущей цены
    - Проверку баланса
    - Исполнение ордеров
    """
    
    def __init__(self, start_price: float, initial_usdt: float, initial_btc: float):
        """
        Инициализация мок-биржи.
        
        Args:
            start_price: начальная цена BTC
            initial_usdt: начальный баланс USDT
            initial_btc: начальный баланс BTC
        """
        self.current_price = start_price
        self.balance_usdt = initial_usdt
        self.balance_btc = initial_btc
        
        # Для статистики
        self.total_trades = 0
        self.trade_history = []
        
        # Параметры симуляции движения цены
        self.volatility = 0.001    # Волатильность (0.1% за тик)
        self.trend = 0.0           # Тренд (0 = нет тренда)
    
    def get_price(self) -> float:
        """
        Получает текущую цену (симулирует рыночные данные).
        
        Цена меняется случайно с каждым вызовом — 
        имитируем реальное движение рынка.
        
        Returns:
            Текущая цена BTC/USDT
        """
        # Случайное изменение цены (случайное блуждание)
        change_percent = random.gauss(self.trend, self.volatility)
        self.current_price *= (1 + change_percent)
        
        # Округляем до 2 знаков
        self.current_price = round(self.current_price, 2)
        
        return self.current_price
    
    def execute_buy(self, price: float, amount_usdt: float) -> dict:
        """
        Имитирует покупку (BUY ордер).
        
        Args:
            price: цена покупки
            amount_usdt: сколько USDT потратить
            
        Returns:
            Словарь с информацией о сделке
        """
        # Рассчитываем сколько BTC покупаем
        amount_btc = amount_usdt / price
        
        # Проверяем баланс
        if self.balance_usdt < amount_usdt:
            return {"success": False, "error": "Недостаточно USDT"}
        
        # Исполняем
        self.balance_usdt -= amount_usdt
        self.balance_btc += amount_btc
        self.total_trades += 1
        
        trade = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "side": "BUY",
            "price": price,
            "amount_btc": amount_btc,
            "amount_usdt": amount_usdt,
            "btc_balance": self.balance_btc,
            "usdt_balance": self.balance_usdt,
        }
        self.trade_history.append(trade)
        
        return {"success": True, "trade": trade}
    
    def execute_sell(self, price: float, amount_usdt: float) -> dict:
        """
        Имитирует продажу (SELL ордер).
        
        Args:
            price: цена продажи
            amount_usdt: сколько USDT хотим получить (рассчитаем BTC автоматически)
            
        Returns:
            Словарь с информацией о сделке
        """
        # Рассчитываем сколько BTC нужно продать
        amount_btc = amount_usdt / price
        
        # Проверяем баланс
        if self.balance_btc < amount_btc:
            return {"success": False, "error": "Недостаточно BTC"}
        
        # Исполняем
        self.balance_btc -= amount_btc
        self.balance_usdt += amount_usdt
        self.total_trades += 1
        
        trade = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "side": "SELL",
            "price": price,
            "amount_btc": amount_btc,
            "amount_usdt": amount_usdt,
            "btc_balance": self.balance_btc,
            "usdt_balance": self.balance_usdt,
        }
        self.trade_history.append(trade)
        
        return {"success": True, "trade": trade}
    
    def get_portfolio_value(self) -> float:
        """
        Рассчитывает общую стоимость портфеля в USDT.
        
        = Баланс USDT + (Баланс BTC × Текущая цена)
        """
        return self.balance_usdt + (self.balance_btc * self.current_price)
    
    def get_balance_info(self) -> dict:
        """Возвращает информацию о балансе."""
        return {
            "usdt": round(self.balance_usdt, 2),
            "btc": round(self.balance_btc, 8),
            "btc_value_usdt": round(self.balance_btc * self.current_price, 2),
            "total_value_usdt": round(self.get_portfolio_value(), 2),
        }
    
    def display_balance(self):
        """Красиво выводит баланс."""
        info = self.get_balance_info()
        print()
        print("  💰 БАЛАНС ПОРТФЕЛЯ")
        print(f"     USDT:      ${info['usdt']:>12,.2f}")
        print(f"     BTC:        {info['btc']:>12.8f}")
        print(f"     BTC value: ${info['btc_value_usdt']:>12,.2f}")
        print(f"     ─────────────────────────")
        print(f"     TOTAL:     ${info['total_value_usdt']:>12,.2f}")
        print()
