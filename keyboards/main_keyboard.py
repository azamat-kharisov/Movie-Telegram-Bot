from telebot import types

def get_main_keyboard():
    """Создает основную клавиатуру, которая всегда видна пользователю"""
    keyboard = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=3,
        one_time_keyboard=False  # Важно: клавиатура не будет скрываться после использования
    )
    keyboard.add(
        types.KeyboardButton('🎥 Искать по названию'),
        types.KeyboardButton('🔎 Искать через фильтр'),
        types.KeyboardButton('⭐ Избранные фильмы')
    )
    return keyboard