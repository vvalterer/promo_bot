"""
Promo Codes Bot — Вячеслав Ветошкин
Точка входа приложения.
"""
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import CommandStart
from dotenv import load_dotenv

from app.database import init_db
from app.handlers import feature

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

bot = Bot(TOKEN)
dp = Dispatcher()

# Подключаем роутер с функциями промокодов
dp.include_router(feature.router)


@dp.message(CommandStart())
async def on_start(message: Message):
    """Обработчик команды /start."""
    await message.answer(
        "👋 Привет! Я бот Promo Codes.\n\n"
        "Отправь мне промокод — проверю доступность.\n"
        "Команды: /help"
    )


async def main():
    """Запуск бота."""
    logger.info("Инициализация базы данных...")
    await init_db()
    
    logger.info("Запуск бота...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
