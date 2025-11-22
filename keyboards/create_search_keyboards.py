from telebot import types

def create_filters_keyboard(user_data):
    keyboard = types.InlineKeyboardMarkup(row_width=2)

    keyboard.add(
        types.InlineKeyboardButton(f"⭐ Рейтинг от {user_data['rating_min']}", callback_data='filter_rating_min'),
        types.InlineKeyboardButton(f"⭐ Рейтинг до {user_data['rating_max']}", callback_data='filter_rating_max')
    )
    keyboard.add(
        types.InlineKeyboardButton(f"📅 Год от {user_data['year_min']}", callback_data='filter_year_min'),
        types.InlineKeyboardButton(f"📅 Год до {user_data['year_max']}", callback_data='filter_year_max')
    )
    keyboard.add(types.InlineKeyboardButton(f"🎭 Выбрать жанр: {user_data['genre']}", callback_data='filter_genre'))
    keyboard.add(
        types.InlineKeyboardButton(f"🌍 Выбрать страну: {user_data['country']}", callback_data='filter_country'))

    keyboard.add(
        types.InlineKeyboardButton("🗑️ Сбросить", callback_data='reset_filters'),
        types.InlineKeyboardButton("🔍 Искать по фильтру", callback_data='search_through_filter')
    )

    keyboard.add(
        types.InlineKeyboardButton("🔙 вернуться назад", callback_data='back_to_search'),
    )

    return keyboard
