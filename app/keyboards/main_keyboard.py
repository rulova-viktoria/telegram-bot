from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='📊 Звіт'), KeyboardButton(text='🔑 Ключові слова')],
            [KeyboardButton(text='🧩 Теми'), KeyboardButton(text='🕘 Історія')],
            [KeyboardButton(text='📤 Експорт CSV'), KeyboardButton(text='🧹 Очистити дані')],
            [KeyboardButton(text='ℹ️ Допомога')],
        ],
        resize_keyboard=True,
        input_field_placeholder='Надішліть текст для аналізу...',
    )
