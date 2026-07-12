from aiogram import Router
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from bot.keyboards.main_keyboard import get_main_keyboard

base_commands_router = Router()

@base_commands_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.full_name}! 👋\n\n"
        f"Я бот **Modificator**. Помогу тебе найти лучшие моды на Майнкрафт! "
        f"Воспользуйся меню ниже, чтобы начать поиск.",
        reply_markup=get_main_keyboard(),
        parse_mode=ParseMode.MARKDOWN
    )


@base_commands_router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📚 **Справка по командам бота:**\n\n"
        "/start — Перезапустить бота и открыть главное меню\n"
        "/about — Узнать подробнее о проекте\n"
        "/help — Показать это справочное сообщение\n\n"
        "Вы также можете использовать кнопки меню для быстрой навигации!",
        parse_mode=ParseMode.MARKDOWN
    )


@base_commands_router.message(Command("about"))
async def cmd_about(message: Message):
    await message.answer(
        "🤖 **О проекте:**\n\n"
        "Modificator — ТГ бот, который ищет моды на майнкрафт по вашим фильтрам.\n\n"
        "База данных регулярно обновляется напрямую через Modrinth API, "
        "чтобы ты получал самую свежую информацию о версиях, загрузках и обновлениях!",
        parse_mode=ParseMode.MARKDOWN
    )