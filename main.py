from os import getenv
import asyncio
import logging
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncioScheduler #планировщик
from handlers.information_bot import router, send_daily_word
from handlers.users_db import init_users_table
from handlers.words_db import init_words_table


load_dotenv()
TOKEN = getenv("BOT_TOKEN")

dp = Dispatcher()
dp.include_router(router)

async def main():
    bot = Bot(token=TOKEN)
    await init_users_table()
    await init_words_table()

    scheduler = AsyncioScheduler(timezone="Europe/Moscow")

    scheduler.add_job(
        send_daily_word, 
        trigger='cron', 
        hour=13, 
        minute=0, 
        args=(bot,)
    )

    scheduler.start()

    print("Бот запущен и планировщик настроен...")
    
    # 4. Запускаем опрос серверов Telegram
    try:
        await dp.start_polling(bot)
    finally:
        # Важно закрыть сессию бота при выключении
        await bot.session.close()

if __name__ == "__main__":

    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")
