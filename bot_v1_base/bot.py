"""
=============================================================
BOT.py — Главный файл Grid Bot v1
=============================================================

Это сердце бота. Здесь:
1. Создаём сетку
2. Запускаем цикл проверки цен
3. Исполняем ордера
4. Логируем всё

Запуск:  python bot.py

Как работает главный цикл:

    ┌──────────────────────────────────────┐
    │         ГЛАВНЫЙ ЦИКЛ БОТА            │
    │                                      │
    │  1. Получить текущую цену            │
    │           ↓                          │
    │  2. Проверить: есть ли исполненные   │
    │     ордера на текущей цене?          │
    │           ↓                          │
    │  3. Если да → исполнить ордера       │
    │     (купить/продать на бирже)        │
    │           ↓                          │
    │  4. Вывести лог и статистику         │
    │           ↓                          │
    │  5. Подождать N секунд               │
    │           ↓                          │
    │     └──── Повторить ────┘            │
    │                                      │
    └──────────────────────────────────────┘
"""

import time
import sys
from datetime import datetime

# Импортируем наши модули
from config import (
    TRADING_PAIR, GRID_LEVELS, GRID_SPACING_PERCENT,
    ORDER_SIZE_USDT, INITIAL_BALANCE_USDT, INITIAL_BALANCE_BTC,
    START_PRICE, CHECK_INTERVAL_SECONDS, print_config
)
from grid import Grid, OrderSide
from exchange import MockExchange


class GridBot:
    """
    Главный класс бота.
    
    Объединяет все компоненты:
    - Биржу (exchange) — для получения цен и исполнения ордеров
    - Сетку (grid) — для управления уровнями
    - Логику — что делать при каждом тике
    """
    
    def __init__(self):
        """Инициализация бота."""
        
        # Создаём мок-биржу
        self.exchange = MockExchange(
            start_price=START_PRICE,
            initial_usdt=INITIAL_BALANCE_USDT,
            initial_btc=INITIAL_BALANCE_BTC
        )
        
        # Создаём сетку вокруг текущей цены
        self.grid = Grid(
            center_price=START_PRICE,
            num_levels=GRID_LEVELS,
            spacing_percent=GRID_SPACING_PERCENT,
            order_size_usdt=ORDER_SIZE_USDT
        )
        
        # Статистика
        self.start_time = None
        self.total_profit_usdt = 0.0
        self.initial_portfolio_value = INITIAL_BALANCE_USDT + (INITIAL_BALANCE_BTC * START_PRICE)
    
    def start(self):
        """Запуск бота."""
        
        # Приветствие
        self._print_header()
        print_config()
        
        # Показываем начальную сетку
        self.grid.display()
        
        # Записываем стартовое время
        self.start_time = time.time()
        
        print("🚀 Бот запущен! Ожидаю движение цены...\n")
        print("   Нажми Ctrl+C для остановки.\n")
        
        # ========================================
        # ГЛАВНЫЙ ЦИКЛ БОТА
        # ========================================
        try:
            self._main_loop()
        except KeyboardInterrupt:
            # Пользователь нажал Ctrl+C
            print("\n\n⛔ Бот остановлен пользователем.")
            self._print_final_report()
    
    def _main_loop(self):
        """
        Главный бесконечный цикл бота.
        
        Каждую итерацию:
        1. Получаем новую цену
        2. Проверяем ордера
        3. Исполняем сработавшие
        4. Логируем
        5. Ждём
        """
        tick_count = 0
        
        while True:
            # 1. Получаем текущую цену с "биржи"
            current_price = self.exchange.get_price()
            tick_count += 1
            
            # 2. Проверяем, какие ордера сработали
            filled_orders = self.grid.check_price(current_price)
            
            # 3. Исполняем сработавшие ордера
            for order in filled_orders:
                self._execute_order(order, current_price)
            
            # 4. Логируем (каждые 5 тиков или при исполнении ордера)
            if tick_count % 5 == 0 or len(filled_orders) > 0:
                self._print_tick(current_price, tick_count, filled_orders)
            
            # 5. Ждём перед следующей проверкой
            time.sleep(CHECK_INTERVAL_SECONDS)
    
    def _execute_order(self, order, current_price: float):
        """
        Исполняет ордер на бирже.
        
        Args:
            order: объект GridOrder который нужно исполнить
            current_price: текущая цена для исполнения
        """
        if order.side == OrderSide.BUY:
            # Покупаем
            result = self.exchange.execute_buy(
                price=order.price,
                amount_usdt=order.amount_usdt
            )
            if result["success"]:
                trade = result["trade"]
                print(f"\n  🟢 BUY исполнен!")
                print(f"     Цена: ${order.price:,.2f} | "
                      f"Куплено: {trade['amount_btc']:.6f} BTC | "
                      f"Потрачено: ${order.amount_usdt:.0f}")
            else:
                print(f"\n  ⚠️  BUY не исполнен: {result['error']}")
                
        elif order.side == OrderSide.SELL:
            # Продаём
            result = self.exchange.execute_sell(
                price=order.price,
                amount_usdt=order.amount_usdt
            )
            if result["success"]:
                trade = result["trade"]
                print(f"\n  🔴 SELL исполнен!")
                print(f"     Цена: ${order.price:,.2f} | "
                      f"Продано: {trade['amount_btc']:.6f} BTC | "
                      f"Получено: ${order.amount_usdt:.0f}")
            else:
                print(f"\n  ⚠️  SELL не исполнен: {result['error']}")
    
    def _print_tick(self, price: float, tick: int, filled: list):
        """Выводит информацию о текущем тике."""
        time_str = datetime.now().strftime("%H:%M:%S")
        portfolio = self.exchange.get_portfolio_value()
        profit = portfolio - self.initial_portfolio_value
        profit_pct = (profit / self.initial_portfolio_value) * 100
        
        stats = self.grid.get_stats()
        
        # Строка статуса
        profit_icon = "📈" if profit >= 0 else "📉"
        filled_icon = f" ✨ +{len(filled)}" if filled else ""
        
        print(
            f"  [{time_str}] #{tick:4d} | "
            f"BTC: ${price:>10,.2f} | "
            f"Portfolio: ${portfolio:>10,.2f} | "
            f"{profit_icon} P&L: ${profit:>+8,.2f} ({profit_pct:>+.2f}%) | "
            f"Filled: {stats['filled']}/{stats['total_orders']}"
            f"{filled_icon}"
        )
    
    def _print_header(self):
        """Выводит заголовок бота."""
        print()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║          🤖  GRID BOT v1.0 — BASE EDITION  🤖          ║")
        print("║                                                          ║")
        print("║     Простой grid-бот с симуляцией рынка                  ║")
        print("║     Версия: 1.0 (Base)                                   ║")
        print("╚══════════════════════════════════════════════════════════╝")
        print()
    
    def _print_final_report(self):
        """Выводит финальный отчёт при остановке."""
        elapsed = time.time() - self.start_time
        minutes = int(elapsed // 60)
        seconds = int(elapsed % 60)
        
        portfolio = self.exchange.get_portfolio_value()
        profit = portfolio - self.initial_portfolio_value
        profit_pct = (profit / self.initial_portfolio_value) * 100
        
        stats = self.grid.get_stats()
        
        print()
        print("╔══════════════════════════════════════════════════════════╗")
        print("║                    📊 ФИНАЛЬНЫЙ ОТЧЁТ                    ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print(f"║  Время работы:      {minutes} мин {seconds} сек")
        print(f"║  Всего тиков:       {self.exchange.total_trades} сделок исполнено")
        print(f"║  BUY исполнено:     {stats['buy_filled']}")
        print(f"║  SELL исполнено:    {stats['sell_filled']}")
        print(f"║  Осталось pending:  {stats['pending']}")
        print("╠══════════════════════════════════════════════════════════╣")
        
        self.exchange.display_balance()
        
        profit_icon = "📈" if profit >= 0 else "📉"
        print(f"  {profit_icon} ИТОГОВЫЙ P&L: ${profit:>+,.2f} ({profit_pct:>+.2f}%)")
        print()
        print("╚══════════════════════════════════════════════════════════╝")


# ============================================================
# ТОЧКА ВХОДА — Запуск бота
# ============================================================

if __name__ == "__main__":
    bot = GridBot()
    bot.start()
