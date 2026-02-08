"""
Обработчики для работы с промокодами.
"""
import os
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from app.database import get_promo, use_promo, add_promo, list_promos

router = Router(name=__name__)

# Список ID администраторов
ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]


def is_admin(user_id: int) -> bool:
    """Проверка, является ли пользователь администратором."""
    return user_id in ADMIN_IDS


@router.message(Command("help"))
async def help_cmd(message: Message):
    """Команда /help — справка."""
    text = (
        "🤖 <b>Promo Codes Bot</b>\n\n"
        "📋 <b>Команды:</b>\n"
        "/start — запуск бота\n"
        "/help — эта справка\n\n"
        "💡 Просто отправь промокод — я проверю и применю его."
    )
    
    if is_admin(message.from_user.id):
        text += (
            "\n\n🔐 <b>Админ-команды:</b>\n"
            "/addcode CODE LIMIT — добавить код\n"
            "/listcodes — список кодов"
        )
    
    await message.answer(text, parse_mode="HTML")


@router.message(Command("addcode"))
async def add_code_cmd(message: Message):
    """Админ-команда для добавления промокода."""
    if not is_admin(message.from_user.id):
        return await message.answer("⛔ Нет доступа.")
    
    args = message.text.split()[1:]
    if len(args) < 1:
        return await message.answer("❌ Формат: /addcode CODE [LIMIT]\nПример: /addcode WINTER50 200")
    
    code = args[0].upper()
    limit = int(args[1]) if len(args) > 1 else 100
    
    success = await add_promo(code, limit)
    if success:
        await message.answer(f"✅ Код <b>{code}</b> добавлен (лимит: {limit})", parse_mode="HTML")
    else:
        await message.answer(f"❌ Код <b>{code}</b> уже существует.", parse_mode="HTML")


@router.message(Command("listcodes"))
async def list_codes_cmd(message: Message):
    """Админ-команда для просмотра всех кодов."""
    if not is_admin(message.from_user.id):
        return await message.answer("⛔ Нет доступа.")
    
    promos = await list_promos()
    if not promos:
        return await message.answer("📭 Нет добавленных кодов.")
    
    lines = ["📋 <b>Список промокодов:</b>\n"]
    for p in promos:
        remaining = p["limit_count"] - p["used_count"]
        lines.append(f"• <code>{p['code']}</code> — {p['used_count']}/{p['limit_count']} (осталось: {remaining})")
    
    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(F.text)
async def apply_code(message: Message):
    """Обработка текстовых сообщений как промокодов."""
    code = message.text.strip().upper()
    
    # Проверяем, существует ли код
    promo = await get_promo(code)
    if not promo:
        return await message.answer("❌ Код не найден.")
    
    remaining = promo["limit_count"] - promo["used_count"]
    
    if remaining <= 0:
        return await message.answer("⏳ Лимит исчерпан. Код больше недоступен.")
    
    # Пробуем использовать код
    success = await use_promo(code)
    if success:
        remaining -= 1
        await message.answer(
            f"✅ Код <b>{code}</b> применён!\n"
            f"📊 Осталось активаций: {remaining}",
            parse_mode="HTML"
        )
    else:
        await message.answer("❌ Не удалось применить код. Попробуйте позже.")
