import asyncio
from dotenv import load_dotenv

load_dotenv()


from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from database import init_db
import os

from handlers import admin, user



TOKEN = os.getenv("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(admin.router) #Подключаем роутер админа
dp.include_router(user.router)





ADMIN_ID = int(os.getenv("ADMIN_ID"))





async def main():
    print("Bot is running...")
    await bot.get_me()
    print("Token is working!")
    await init_db()
    print("Database is ready!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑The bot is stopped")