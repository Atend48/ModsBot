from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

def get_main_keyboard() -> ReplyKeyboardMarkup:
    kb = [
        [
            KeyboardButton(text="🎮 Моды 💻")
        ],
        [
            KeyboardButton(text="🪄 Фильтры 🔍")
        ],
        [
            KeyboardButton(text="📱 Поддержка 🧑‍💻")
        ]
    ]
    return ReplyKeyboardMarkup(
        keyboard=kb,
        resize_keyboard=True,
        input_field_placeholder="Выберите действие из меню..."
    )