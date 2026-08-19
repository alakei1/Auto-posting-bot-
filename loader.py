# loader.py

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from config import config

# ============================================
# НАСТРОЙКА СЕССИИ (ПРАВИЛЬНАЯ)
# ============================================

session = AiohttpSession(
    timeout=120  # В секундах
)

# ============================================
# СОЗДАЕМ БОТА
# ============================================

bot = Bot(
    token=config.BOT_TOKEN,
    session=session,
    default=DefaultBotProperties(
        parse_mode="HTML",

    )
)

# ============================================
# ДИСПЕТЧЕР
# ============================================

storage = MemoryStorage()
dp = Dispatcher(storage=storage)