"""
=============================================================
TEST.py — Быстрый тест сетки (без запуска бота)
=============================================================

Запусти этот файл чтобы увидеть как создаётся сетка
и как она реагирует на изменение цены.

Запуск: python test.py
"""

from grid import Grid, OrderSide
from exchange import MockExchange

print("=" * 60)
print("🧪 ТЕСТ GRID СЕТКИ")
print("=" * 60)

# ============================================================
# ТЕСТ 1: Создание сетки
# ============================================================
print("\n📌 ТЕСТ 1: Создаём сетку из 10 уровней")
print("   Центральная цена: $67,000")
print("   Шаг: 0.5%")
print("   Размер ордера: $100")
print()

grid = Grid(
    center_price=67000,
    num_levels=10,
    spacing_percent=0.5,
    order_size_usdt=100
)

grid.display()

# ============================================================
# ТЕСТ 2: Симуляция движения цены
# ============================================================
print("\n📌 ТЕСТ 2: Симуляция падения цены")
print("   Цена падает с $67,000 до $66,500")
print()

# Цена падает
test_prices = [67000, 66900, 66800, 66700, 66600, 66500]

for price in test_prices:
    filled = grid.check_price(price)
    if filled:
        for order in filled:
            print(f"   💥 Цена ${price:,.2f} → Сработал ордер Level {order.level_id} "
                  f"({order.side.value}) @ ${order.price:,.2f}")
    else:
        print(f"   ➡️  Цена ${price:,.2f} → Нет сработавших ордеров")

# ============================================================
# ТЕСТ 3: Статистика
# ============================================================
print("\n📌 ТЕСТ 3: Статистика после падения цены")
stats = grid.get_stats()
print(f"   Всего ордеров:   {stats['total_orders']}")
print(f"   Исполнено:       {stats['filled']}")
print(f"   Ожидает:         {stats['pending']}")
print(f"   BUY исполнено:   {stats['buy_filled']}")
print(f"   SELL исполнено:  {stats['sell_filled']}")

# ============================================================
# ТЕСТ 4: Мок-биржа
# ============================================================
print("\n\n📌 ТЕСТ 4: Работа с мок-биржей")
print()

exchange = MockExchange(
    start_price=67000,
    initial_usdt=10000,
    initial_btc=0.0
)

print("   Начальный баланс:")
exchange.display_balance()

# Покупаем BTC
print("   🟢 Покупаем BTC на $500 по цене $67,000...")
result = exchange.execute_buy(price=67000, amount_usdt=500)
if result["success"]:
    print(f"   ✅ Куплено: {result['trade']['amount_btc']:.6f} BTC")

print("\n   Баланс после покупки:")
exchange.display_balance()

print("=" * 60)
print("✅ ТЕСТЫ ЗАВЕРШЕНЫ!")
print("=" * 60)
print()
print("💡 Теперь запусти 'python bot.py' чтобы увидеть бота в действии!")
print()
