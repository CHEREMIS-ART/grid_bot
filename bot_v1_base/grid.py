"""
=============================================================
GRID.py — Логика сетки (Grid Engine)
=============================================================

Этот модуль отвечает за:
1. Создание уровней сетки (ценовых линий)
2. Определение, какой ордер ставить на каждом уровне
3. Отслеживание статуса каждого ордера

Визуализация сетки:

    Цена ↑
    |
    |   ──── SELL 3  (продажа)
    |   ──── SELL 2  (продажа)
    |   ──── SELL 1  (продажа)
    |   ════ ТЕКУЩАЯ ЦЕНА ════
    |   ──── BUY 1   (покупка)
    |   ──── BUY 2   (покупка)
    |   ──── BUY 3   (покупка)
    |
"""

from enum import Enum


class OrderSide(Enum):
    """Сторона ордера: покупка или продажа."""
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    """Статус ордера."""
    PENDING = "PENDING"       # Ожидает исполнения
    FILLED = "FILLED"         # Исполнен
    CANCELLED = "CANCELLED"   # Отменён


class GridOrder:
    """
    Один ордер в сетке.
    
    Атрибуты:
        level_id: номер уровня (0, 1, 2, ...)
        price: цена уровня
        side: BUY или SELL
        amount_usdt: сумма в USDT
        amount_crypto: количество крипты (рассчитывается)
        status: статус ордера
    """
    
    def __init__(self, level_id: int, price: float, side: OrderSide, amount_usdt: float):
        self.level_id = level_id
        self.price = price
        self.side = side
        self.amount_usdt = amount_usdt
        # Рассчитываем количество крипты: сколько BTC купим/продадим
        self.amount_crypto = amount_usdt / price
        self.status = OrderStatus.PENDING
    
    def __repr__(self):
        """Красивое отображение ордера."""
        side_icon = "🟢 BUY " if self.side == OrderSide.BUY else "🔴 SELL"
        status_icon = {
            OrderStatus.PENDING: "⏳",
            OrderStatus.FILLED: "✅",
            OrderStatus.CANCELLED: "❌"
        }[self.status]
        
        return (
            f"  {status_icon} Level {self.level_id:2d} | "
            f"{side_icon} | "
            f"Price: ${self.price:>10,.2f} | "
            f"Amount: {self.amount_crypto:.6f} BTC "
            f"(${self.amount_usdt:.0f})"
        )
    
    def fill(self):
        """Отметить ордер как исполненный."""
        self.status = OrderStatus.FILLED


class Grid:
    """
    Сетка ордеров — главный класс модуля.
    
    Создаёт сетку из N уровней вокруг центральной цены.
    Уровни ниже цены → BUY ордера
    Уровни выше цены → SELL ордера
    """
    
    def __init__(self, center_price: float, num_levels: int, 
                 spacing_percent: float, order_size_usdt: float):
        """
        Создаёт сетку.
        
        Args:
            center_price: центральная цена (текущая цена рынка)
            num_levels: общее количество уровней
            spacing_percent: расстояние между уровнями в процентах
            order_size_usdt: размер каждого ордера в USDT
        """
        self.center_price = center_price
        self.num_levels = num_levels
        self.spacing_percent = spacing_percent
        self.order_size_usdt = order_size_usdt
        self.orders: list[GridOrder] = []
        
        # Создаём сетку
        self._build_grid()
    
    def _build_grid(self):
        """
        Строит сетку уровней.
        
        Пример для 6 уровней с шагом 1% и ценой $100:
            Уровень 0: $95.00  (BUY)   — 5 шагов вниз
            Уровень 1: $96.00  (BUY)   — 4 шага вниз  
            Уровень 2: $97.00  (BUY)   — 3 шага вниз
            Уровень 3: $98.00  (BUY)   — 2 шага вниз
            Уровень 4: $99.00  (BUY)   — 1 шаг вниз
            Уровень 5: $101.00 (SELL)  — 1 шаг вверх
            Уровень 6: $102.00 (SELL)  — 2 шага вверх
            ...
        """
        self.orders = []
        
        # Половина уровней ниже цены (BUY), половина выше (SELL)
        levels_below = self.num_levels // 2
        levels_above = self.num_levels - levels_below
        
        # Создаём BUY ордера (ниже текущей цены)
        for i in range(levels_below, 0, -1):
            # Цена = центр * (1 - шаг * количество_шагов / 100)
            price = self.center_price * (1 - self.spacing_percent * i / 100)
            order = GridOrder(
                level_id=levels_below - i,  # ID: 0, 1, 2, ...
                price=round(price, 2),
                side=OrderSide.BUY,
                amount_usdt=self.order_size_usdt
            )
            self.orders.append(order)
        
        # Создаём SELL ордера (выше текущей цены)
        for i in range(1, levels_above + 1):
            # Цена = центр * (1 + шаг * количество_шагов / 100)
            price = self.center_price * (1 + self.spacing_percent * i / 100)
            order = GridOrder(
                level_id=levels_below + i - 1,
                price=round(price, 2),
                side=OrderSide.SELL,
                amount_usdt=self.order_size_usdt
            )
            self.orders.append(order)
    
    def get_pending_orders(self) -> list[GridOrder]:
        """Возвращает список ордеров, которые ещё не исполнены."""
        return [o for o in self.orders if o.status == OrderStatus.PENDING]
    
    def check_price(self, current_price: float) -> list[GridOrder]:
        """
        Проверяет, какие ордера должны исполниться при текущей цене.
        
        Логика:
        - BUY ордер исполняется, когда цена ПАДАЕТ до уровня ордера
        - SELL ордер исполняется, когда цена РАСТЁТ до уровня ордера
        
        Args:
            current_price: текущая цена рынка
            
        Returns:
            Список ордеров, которые были исполнены
        """
        filled_orders = []
        
        for order in self.get_pending_orders():
            if order.side == OrderSide.BUY and current_price <= order.price:
                # Цена упала до уровня BUY → покупаем!
                order.fill()
                filled_orders.append(order)
                
            elif order.side == OrderSide.SELL and current_price >= order.price:
                # Цена выросла до уровня SELL → продаём!
                order.fill()
                filled_orders.append(order)
        
        return filled_orders
    
    def display(self):
        """Красиво выводит всю сетку в консоль."""
        print()
        print("─" * 70)
        print(f"  📊 GRID СЕТКА | Центр: ${self.center_price:,.2f} | "
              f"Уровней: {len(self.orders)} | Шаг: {self.spacing_percent}%")
        print("─" * 70)
        
        # Показываем ордера сверху вниз (от самых высоких к низким)
        for order in reversed(self.orders):
            print(order)
        
        print("─" * 70)
        print()
    
    def get_stats(self) -> dict:
        """Возвращает статистику по сетке."""
        total = len(self.orders)
        filled = len([o for o in self.orders if o.status == OrderStatus.FILLED])
        pending = len([o for o in self.orders if o.status == OrderStatus.PENDING])
        
        buy_filled = len([o for o in self.orders 
                         if o.status == OrderStatus.FILLED and o.side == OrderSide.BUY])
        sell_filled = len([o for o in self.orders 
                          if o.status == OrderStatus.FILLED and o.side == OrderSide.SELL])
        
        return {
            "total_orders": total,
            "filled": filled,
            "pending": pending,
            "buy_filled": buy_filled,
            "sell_filled": sell_filled,
        }
