from API.api_client import ApiClient
from commands.filter_comm import transfer_data
from keyboards.generate_films_keyboard import generate_films_keyboard
import telebot

user_pages = {}
user_search_type = {}  # Добавляем хранение типа поиска

def set_user_page(user_id, page, search_type="filter"):
    user_pages[user_id] = page
    user_search_type[user_id] = search_type

def get_user_page(user_id):
    return user_pages.get(user_id, 1)

def get_user_search_type(user_id):
    return user_search_type.get(user_id, "filter")

def search_by_filter_comm(bot):
    @bot.callback_query_handler(func=lambda call: call.data == 'search_through_filter' or call.data.startswith('page_'))
    def funcData(call):
        user_data = transfer_data()

        if call.data == 'search_through_filter':
            current_page = 1
            search_type = "filter"
        else:
            current_page = int(call.data.split('_')[1])
            search_type = get_user_search_type(call.from_user.id)

        set_user_page(call.from_user.id, current_page, search_type)

        # Если это поиск по названию, используем другой обработчик
        if search_type == "title":
            from commands.search_by_title_comm import handle_search_pagination
            handle_search_pagination(bot, call, current_page)
            return

        # Оригинальный код для поиска по фильтру
        filter_params = {
            'rating_min': user_data['rating_min'],
            'rating_max': user_data['rating_max'],
            'year_min': user_data['year_min'],
            'year_max': user_data['year_max'],
            'genre': user_data['genre'],
            'country': user_data['country'],
        }

        api = ApiClient()
        films = api.universal_movie_search_with_filters(filter_params, current_page)
        total_pages = films.get('pages', 0)

        keyboard = generate_films_keyboard(films, current_page, total_pages, search_type)

        text = "Найдены фильмы по вашему фильтру:"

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