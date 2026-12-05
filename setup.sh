#!/bin/bash
# ============================================================
# setup.sh — Скрипт для настройки и коммита Grid Bot
# ============================================================
# Запуск: bash setup.sh
# ============================================================

REPO_URL="https://github.com/CHEREMIS-ART/bot_.git"

echo "🚀 Настройка Grid Bot в репозитории..."
echo ""

# Если это ещё не git репозиторий — инициализируем
if [ ! -d ".git" ]; then
    echo "📦 Инициализация git..."
    git init
    git branch -M main
fi

# Добавляем удалённый репозиторий (если ещё не добавлен)
if ! git remote get-url origin &>/dev/null; then
    echo "🔗 Подключаем remote: $REPO_URL"
    git remote add origin $REPO_URL
else
    echo "✅ Remote уже подключён"
fi

# Добавляем все файлы бота
echo "📁 Добавляем файлы..."
git add bot_v1_base/
git add .gitignore 2>/dev/null

# Коммит
echo "📝 Создаём коммит..."
git commit -m "feat: Grid Bot v1 — Base Edition

Архитектура:
- config.py: настройки сетки, пары, баланс
- grid.py: логика уровней, BUY/SELL ордера
- exchange.py: мок-биржа (симуляция рынка)
- bot.py: главный цикл бота
- test.py: быстрый тест сетки
- README.md: документация и архитектура"

echo ""
echo "✅ Коммит создан!"
echo ""
echo "📤 Для отправки на GitHub выполни:"
echo "   git push -u origin main"
echo ""
