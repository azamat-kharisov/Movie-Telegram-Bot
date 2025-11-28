from telebot import types

def get_main_keyboard():
    """Создает основную клавиатуру, которая всегда видна пользователю"""
    keyboard = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        row_width=2,
        one_time_keyboard=False
    )
    keyboard.add(
        types.KeyboardButton('🎥 Искать по названию'),
        types.KeyboardButton('🔎 Искать через фильтр'),
        types.KeyboardButton('⭐ Избранные фильмы'),
        types.KeyboardButton('📜 История команд')  # ДОБАВЛЯЕМ
    )
    return keyboard