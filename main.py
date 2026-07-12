import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from bot.data.database import DatabaseManager
from bot.handlers.base_commands import base_commands_router
from config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN)
dispatcher = Dispatcher()


async def main() -> None:
    main_menu_commands = [
        BotCommand(command="/start", description="Запустить бота и открыть меню"),
        BotCommand(command="/help", description="Показать справку по командам"),
        BotCommand(command="/about", description="Узнать подробнее о боте Modificator")
    ]
    await bot.set_my_commands(main_menu_commands)

    db = DatabaseManager()
    await db.init_models()

    dispatcher.include_router(base_commands_router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dispatcher.start_polling(bot)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - [%(levelname)s] - %(name)s - (%(filename)s).%(funcName)s(%(lineno)d) - %(message)s",
        handlers=[
            logging.FileHandler("bot.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bots job is finished")