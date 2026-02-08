# 🎟️ Promo Codes Bot

**Telegram-бот для раздачи промокодов с лимитами**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.4-green.svg)](https://docs.aiogram.dev)
[![Tests](https://img.shields.io/badge/tests-19%20passed-brightgreen.svg)]()

---

## 🚀 Возможности

- ✅ Раздача промокодов с лимитом использований
- ✅ Автоматический подсчёт оставшихся активаций
- ✅ Админ-панель для управления кодами
- ✅ Сохранение данных в SQLite
- ✅ Docker-ready

---

## 📦 Установка

### Локально

```bash
# 1. Клонируйте репозиторий
git clone <repo-url>
cd promo_bot

# 2. Создайте виртуальное окружение
python -m venv .venv

# Windows
.\.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Настройте переменные окружения
cp .env.example .env
# Отредактируйте .env — укажите BOT_TOKEN и ADMIN_IDS

# 5. Запустите бота
python app/main.py
```

### Docker

```bash
# 1. Настройте .env
cp .env.example .env

# 2. Запустите
docker-compose up -d --build
```

---

## ⚙️ Настройки (.env)

| Переменная | Описание | Пример |
|------------|----------|--------|
| `BOT_TOKEN` | Токен от @BotFather | `123456:ABC-DEF...` |
| `ADMIN_IDS` | ID админов (через запятую) | `123456789,987654321` |
| `DB_PATH` | Путь к базе данных | `data/database.sqlite3` |
| `LOG_LEVEL` | Уровень логирования | `INFO` |

---

## 🎮 Команды бота

### Для всех пользователей
| Команда | Описание |
|---------|----------|
| `/start` | Запуск бота |
| `/help` | Справка |
| `<промокод>` | Применить промокод |

### Для администраторов
| Команда | Описание |
|---------|----------|
| `/addcode CODE LIMIT` | Добавить промокод |
| `/listcodes` | Список всех кодов |

---

## 📁 Структура проекта

```
promo_bot/
├── app/
│   ├── __init__.py
│   ├── main.py           # Точка входа
│   ├── database.py       # Работа с БД (aiosqlite)
│   └── handlers/
│       ├── __init__.py
│       └── feature.py    # Обработчики команд
├── tests/
│   ├── test_database.py  # Тесты БД
│   └── test_handlers.py  # Тесты обработчиков
├── data/                 # База данных (создаётся автоматически)
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest tests/ -v

# С покрытием
pytest tests/ -v --cov=app
```

**Результат:** 19 тестов ✅

---

## 🐳 Docker

```yaml
# docker-compose.yml
version: "3.9"
services:
  bot:
    build: .
    env_file: .env
    restart: unless-stopped
    volumes:
      - ./data:/app/data  # Персистентность БД
```

---

## 📄 Лицензия

© 2025 Вячеслав Ветошкин  
Single Use License — использование на один проект.

**Контакты:** [Telegram](https://t.me/TkAs007bot) | [Сайт](https://1vetoshkin.ru)
