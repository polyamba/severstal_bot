import asyncio

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums.parse_mode import ParseMode

from . import handlers
from .config import TOKEN
from .dispatcher import dp


async def main():
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)


def run():
    if not TOKEN:
        raise ValueError("Переменная BOT_TOKEN не найдена.")
    asyncio.run(main())

