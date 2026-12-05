import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import router

async def main():
    if not BOT_TOKEN or BOT_TOKEN == "9251540278:AAFtlyLEcIWhC0EDEO51nLB3pkI-7BwCh8U_BOTFATHER":
        raise ValueError ("9251540278:AAFtlyLEcIWhC0EDEO51nLB3pkI-7BwCh8U config.py")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    print("MovieBot запущений!")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
