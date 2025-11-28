from telebot import types
from API.api_client import ApiClient
import telebot
from database.favorites_db import add_to_favorites, is_movie_in_favorites
from states import get_previous_screen
from handlers.search_by_filter_comm import get_user_page  # ДОБАВЛЯЕМ ИМПОРТ


def search_by_ID_film(bot):
    @bot.callback_query_handler(func=lambda call: call.data.startswith('movie_'))
    def show_movie_handler(call):
        movie_id = call.data.split('_')[1]
        current_page = get_user_page(call.from_user.id)

        api = ApiClient()
        movie = api.get_movie_by_id(movie_id)
        if not movie:
            bot.answer_callback_query(call.id, "Ошибка загрузки данных фильма")
            return
        info_film_with_poster(bot, call, movie, current_page, movie_id)


def truncate_text(text, max_length=900):
    """Обрезает текст до максимальной длины, добавляя многоточие"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def info_film_with_poster(bot, call, movie, current_page, movie_id):
    # Определяем название для отображения: сначала name, потом alternativeName
    display_name = movie.get('name') or movie.get('alternativeName', 'Неизвестно')

    # Получаем описание и обрезаем его если нужно
    description = movie.get('description', 'Описание отсутствует')
    if description and description != 'Описание отсутствует':
        description = truncate_text(description)

    info_text = (
        f"*{display_name} ({movie.get('year', 'неизвестно')})*\n"
        f"Рейтинг: ⭐{round(movie['rating']['kp'], 2)}\n"
        f"Описание: {description}\n"
    )

    keyboard = types.InlineKeyboardMarkup(row_width=1)

    # Определяем, куда ведет кнопка "Назад"
    previous_screen = get_previous_screen(call.from_user.id)

    if previous_screen == "favorites":
        # Если пришли из избранного, возвращаем в избранное
        back_button = types.InlineKeyboardButton(
            text="⬅️ Назад к избранным",
            callback_data="show_favorites"
        )
    else:
        # Если пришли из поиска, возвращаем к результатам поиска
        back_button = types.InlineKeyboardButton(
            text="⬅️ Назад к списку",
            callback_data=f"page_{current_page}"
        )

    keyboard.add(back_button)

    # Проверяем, есть ли фильм уже в избранном
    is_favorite = is_movie_in_favorites(call.from_user.id, movie_id)

    favorite_button_text = "❌ удалить из избранного" if is_favorite else "⭐ добавить в избранное"
    favorite_callback_data = f"remove_favorite_{movie_id}" if is_favorite else f"add_favorite_{movie_id}"

    keyboard.add(types.InlineKeyboardButton(
        text=favorite_button_text,
        callback_data=favorite_callback_data
    ))

    # Добавляем кнопку просмотра всех избранных
    keyboard.add(types.InlineKeyboardButton(
        text="📋 Показать все избранные",
        callback_data="show_favorites"
    ))

    # Получаем URL постера
    poster_url = movie.get('poster', {}).get('previewUrl')

    # Удаляем предыдущее сообщение
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass

    if poster_url:
        try:
            sent_message = bot.send_photo(
                chat_id=call.message.chat.id,
                photo=poster_url,
                caption=info_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
            if 'message caption is too long' in str(e):
                # Если подпись все еще слишком длинная, обрезаем еще больше
                info_text = (
                    f"*{display_name} ({movie.get('year', 'неизвестно')})*\n"
                    f"Рейтинг: ⭐{round(movie['rating']['kp'], 2)}\n"
                    f"Описание: {truncate_text(description, 500)}\n"
                )
                sent_message = bot.send_photo(
                    chat_id=call.message.chat.id,
                    photo=poster_url,
                    caption=info_text,
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
            else:
                raise
    else:
        # Если нет постера, отправляем как текстовое сообщение (там ограничение 4096 символов)
        sent_message = bot.send_message(
            chat_id=call.message.chat.id,
            text=info_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    return sent_message.message_id