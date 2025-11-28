from API.api_client import ApiClient
from handlers.filter_comm import transfer_data
from keyboards.generate_films_keyboard import generate_films_keyboard
import telebot
from states import get_user_data, set_previous_screen
from database.history_db import save_command_to_history


def set_user_page(user_id, page, search_type="filter"):
    user_data = get_user_data(user_id)
    user_data.current_page = page
    user_data.search_type = search_type


def get_user_page(user_id):
    user_data = get_user_data(user_id)
    return user_data.current_page


def get_user_search_type(user_id):
    user_data = get_user_data(user_id)
    return user_data.search_type


def search_by_filter_comm(bot):
    @bot.callback_query_handler(func=lambda call: call.data == 'search_through_filter' or call.data.startswith('page_'))
    def funcData(call):
        user_data_filters = transfer_data()

        # ПРОВЕРЯЕМ ЧТО user_data_filters НЕ None
        if not user_data_filters:
            bot.answer_callback_query(call.id, "❌ Ошибка: данные фильтров не найдены")
            return

        if call.data == 'search_through_filter':
            current_page = 1
            search_type = "filter"

            # СОХРАНЯЕМ ФИЛЬТРЫ В ИСТОРИЮ
            filter_text = f"🔍 Поиск по фильтру: рейтинг {user_data_filters['rating_min']}-{user_data_filters['rating_max']}, год {user_data_filters['year_min']}-{user_data_filters['year_max']}, жанр: {user_data_filters['genre']}"
            save_command_to_history(call.from_user.id, filter_text)
        else:
            current_page = int(call.data.split('_')[1])
            search_type = get_user_search_type(call.from_user.id)

        set_user_page(call.from_user.id, current_page, search_type)

        # Если это поиск по названию, используем другой обработчик
        if search_type == "title":
            from handlers.search_by_title_comm import handle_search_pagination
            handle_search_pagination(bot, call, current_page)
            return

        # Оригинальный код для поиска по фильтру
        filter_params = {
            'rating_min': user_data_filters['rating_min'],
            'rating_max': user_data_filters['rating_max'],
            'year_min': user_data_filters['year_min'],
            'year_max': user_data_filters['year_max'],
            'genre': user_data_filters['genre'],
            'country': user_data_filters['country'],
        }

        api = ApiClient()
        films = api.universal_movie_search_with_filters(filter_params, current_page)

        # ПРОВЕРЯЕМ РЕЗУЛЬТАТЫ ПОИСКА
        if not films or 'docs' not in films:
            bot.answer_callback_query(call.id, "❌ По вашему запросу ничего не найдено")
            return

        total_pages = films.get('pages', 0)

        # Устанавливаем предыдущий экран как результаты поиска
        set_previous_screen(call.from_user.id, "search_results")

        keyboard = generate_films_keyboard(films, current_page, total_pages, search_type)

        text = "🎬 Найдены фильмы по вашему фильтру:"

        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        except telebot.apihelper.ApiTelegramException as e:
            if 'there is no text in the message to edit' in str(e):
                try:
                    bot.delete_message(call.message.chat.id, call.message.message_id)
                except:
                    pass
                bot.send_message(
                    chat_id=call.message.chat.id,
                    text=text,
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
            else:
                raise