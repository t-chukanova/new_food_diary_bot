import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db

from handlers import start, diary, sos, notes, export


async def main():
    logging.basicConfig(level=logging.INFO)

    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Чтобы добавить новый раздел бота в будущем:
    # 1. Создай файл handlers/новый_раздел.py с Router() внутри
    # 2. Импортируй его сюда и добавь строкой ниже через dp.include_router(...)
    dp.include_router(start.router)
    dp.include_router(diary.router)
    dp.include_router(sos.router)
    dp.include_router(notes.router)
    dp.include_router(export.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
