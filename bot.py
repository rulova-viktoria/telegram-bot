import asyncio
import logging
from pathlib import Path
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from app.config import settings
from app.database.db import Database
from app.handlers.user_handlers import router

async def main() -> None:
    Path('logs').mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        handlers=[logging.FileHandler('logs/bot.log', encoding='utf-8'), logging.StreamHandler()],
    )
    if not settings.bot_token or settings.bot_token == 'PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE':
        raise RuntimeError('BOT_TOKEN не налаштовано. Створіть .env на основі .env.example і вставте токен від @BotFather.')
    database = Database(settings.database_path)
    await database.init()
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp['db'] = database
    dp.include_router(router)
    logging.info('Telegram-бот запущено.')
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Бот зупинено.')
