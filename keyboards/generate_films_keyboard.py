from telebot import types


def generate_films_keyboard(films, current_page, total_pages, search_type="filter"):
    keyboard = types.InlineKeyboardMarkup(row_width=3)

    for ind, movie in enumerate(films.get('docs', [])):
        name = movie.get('name') or movie.get('alternativeName')
        keyboard.add(
            types.InlineKeyboardButton(
                text=f"{ind + 1}. {name} ⭐{round(movie['rating']['kp'], 2)}",
                callback_data=f"movie_{movie['id']}"
            )
        )

    # Кнопки пагинации с условием показа
    buttons = []
    if current_page > 1:
        callback_data = f"page_{current_page - 1}"
        buttons.append(types.InlineKeyboardButton(text="⬅️ Назад", callback_data=callback_data))

    buttons.append(
        types.InlineKeyboardButton(text=f"{current_page} из {total_pages} страниц", callback_data="no_action"))

    if current_page < total_pages:
        callback_data = f"page_{current_page + 1}"
        buttons.append(types.InlineKeyboardButton(text="➡️ Вперед", callback_data=callback_data))

    keyboard.row(*buttons)

    # Разные кнопки возврата в зависимости от типа поиска
    if search_type == "filter":
        keyboard.add(types.InlineKeyboardButton(text="🔙 Вернуться к фильтрам", callback_data="search_by_filter"))
    else:
        keyboard.add(types.InlineKeyboardButton(text="🔙 Вернуться к поиску", callback_data="search_by_name"))

    return keyboard