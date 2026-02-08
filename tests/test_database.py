"""
Тесты для модуля database.py
"""
import pytest
import os
import sys

# Добавляем корневую папку проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Устанавливаем тестовый путь к БД до импорта модуля
os.environ["DB_PATH"] = "data/test_database.sqlite3"

from app.database import init_db, get_promo, use_promo, add_promo, list_promos


@pytest.fixture
async def setup_db():
    """Создание и очистка тестовой БД."""
    await init_db()
    yield
    db_path = os.environ.get("DB_PATH", "data/test_database.sqlite3")
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.mark.asyncio
async def test_init_db_creates_default_promo(setup_db):
    """Проверяем, что init_db создаёт тестовый промокод KEDR10."""
    promo = await get_promo("KEDR10")
    assert promo is not None
    assert promo["code"] == "KEDR10"
    assert promo["limit_count"] == 100
    assert promo["used_count"] == 0


@pytest.mark.asyncio
async def test_add_promo_success(setup_db):
    """Тест успешного добавления промокода."""
    result = await add_promo("NEWCODE", 50)
    assert result is True
    
    promo = await get_promo("NEWCODE")
    assert promo is not None
    assert promo["code"] == "NEWCODE"
    assert promo["limit_count"] == 50


@pytest.mark.asyncio
async def test_add_promo_duplicate_fails(setup_db):
    """Тест: дубликат промокода не добавляется."""
    await add_promo("DUPLICATE", 100)
    result = await add_promo("DUPLICATE", 200)
    assert result is False


@pytest.mark.asyncio
async def test_get_promo_not_found(setup_db):
    """Тест: несуществующий промокод возвращает None."""
    promo = await get_promo("NOTEXIST")
    assert promo is None


@pytest.mark.asyncio
async def test_get_promo_case_insensitive(setup_db):
    """Тест: поиск промокода нечувствителен к регистру."""
    await add_promo("TESTCODE", 100)
    
    promo = await get_promo("testcode")
    assert promo is not None
    assert promo["code"] == "TESTCODE"


@pytest.mark.asyncio
async def test_use_promo_success(setup_db):
    """Тест успешного использования промокода."""
    await add_promo("USETEST", 10)
    
    result = await use_promo("USETEST")
    assert result is True
    
    promo = await get_promo("USETEST")
    assert promo["used_count"] == 1


@pytest.mark.asyncio
async def test_use_promo_limit_reached(setup_db):
    """Тест: промокод с исчерпанным лимитом не применяется."""
    await add_promo("LIMITED", 1)
    
    # Первое использование - успех
    result1 = await use_promo("LIMITED")
    assert result1 is True
    
    # Второе использование - лимит
    result2 = await use_promo("LIMITED")
    assert result2 is False


@pytest.mark.asyncio
async def test_use_promo_not_found(setup_db):
    """Тест: несуществующий промокод не применяется."""
    result = await use_promo("GHOST")
    assert result is False


@pytest.mark.asyncio
async def test_list_promos(setup_db):
    """Тест получения списка промокодов."""
    await add_promo("LIST1", 50)
    await add_promo("LIST2", 100)
    
    promos = await list_promos()
    
    assert len(promos) >= 2
    codes = [p["code"] for p in promos]
    assert "LIST1" in codes
    assert "LIST2" in codes
