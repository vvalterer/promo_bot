"""
Тесты для обработчиков бота.
"""
import pytest
import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch

# Добавляем корневую папку проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["DB_PATH"] = "data/test_database.sqlite3"
os.environ["ADMIN_IDS"] = "123456789"

from app.handlers.feature import (
    help_cmd, add_code_cmd, list_codes_cmd, apply_code, is_admin
)


class MockMessage:
    """Mock для aiogram Message."""
    
    def __init__(self, text: str = "", user_id: int = 111):
        self.text = text
        self.from_user = MagicMock()
        self.from_user.id = user_id
        self.answer = AsyncMock()


def test_is_admin_true():
    """Тест: пользователь из ADMIN_IDS является админом."""
    assert is_admin(123456789) is True


def test_is_admin_false():
    """Тест: обычный пользователь не админ."""
    assert is_admin(999999999) is False


@pytest.mark.asyncio
async def test_help_cmd_user():
    """Тест /help для обычного пользователя."""
    message = MockMessage(user_id=999)
    
    await help_cmd(message)
    
    message.answer.assert_called_once()
    call_args = message.answer.call_args
    text = call_args[0][0]
    
    assert "Promo Codes Bot" in text
    assert "/start" in text
    assert "/addcode" not in text  # Админ-команда не показывается


@pytest.mark.asyncio
async def test_help_cmd_admin():
    """Тест /help для администратора."""
    message = MockMessage(user_id=123456789)
    
    await help_cmd(message)
    
    call_args = message.answer.call_args
    text = call_args[0][0]
    
    assert "/addcode" in text
    assert "/listcodes" in text


@pytest.mark.asyncio
async def test_add_code_cmd_no_access():
    """Тест: обычный пользователь не может добавлять коды."""
    message = MockMessage(text="/addcode TEST 100", user_id=999)
    
    await add_code_cmd(message)
    
    message.answer.assert_called_once()
    text = message.answer.call_args[0][0]
    assert "Нет доступа" in text


@pytest.mark.asyncio
async def test_add_code_cmd_missing_args():
    """Тест: добавление кода без аргументов."""
    message = MockMessage(text="/addcode", user_id=123456789)
    
    await add_code_cmd(message)
    
    text = message.answer.call_args[0][0]
    assert "Формат" in text


@pytest.mark.asyncio
async def test_list_codes_cmd_no_access():
    """Тест: обычный пользователь не может смотреть коды."""
    message = MockMessage(user_id=999)
    
    await list_codes_cmd(message)
    
    text = message.answer.call_args[0][0]
    assert "Нет доступа" in text


@pytest.mark.asyncio
@patch("app.handlers.feature.get_promo")
async def test_apply_code_not_found(mock_get_promo):
    """Тест применения несуществующего кода."""
    mock_get_promo.return_value = None
    message = MockMessage(text="NOTEXIST")
    
    await apply_code(message)
    
    text = message.answer.call_args[0][0]
    assert "не найден" in text


@pytest.mark.asyncio
@patch("app.handlers.feature.get_promo")
async def test_apply_code_limit_exhausted(mock_get_promo):
    """Тест применения кода с исчерпанным лимитом."""
    mock_get_promo.return_value = {
        "code": "EXHAUSTED",
        "limit_count": 10,
        "used_count": 10
    }
    message = MockMessage(text="EXHAUSTED")
    
    await apply_code(message)
    
    text = message.answer.call_args[0][0]
    assert "исчерпан" in text


@pytest.mark.asyncio
@patch("app.handlers.feature.use_promo")
@patch("app.handlers.feature.get_promo")
async def test_apply_code_success(mock_get_promo, mock_use_promo):
    """Тест успешного применения кода."""
    mock_get_promo.return_value = {
        "code": "SUCCESS",
        "limit_count": 100,
        "used_count": 50
    }
    mock_use_promo.return_value = True
    message = MockMessage(text="SUCCESS")
    
    await apply_code(message)
    
    text = message.answer.call_args[0][0]
    assert "применён" in text
    assert "49" in text  # Осталось активаций
