from telebot import types
from API.api_client import ApiClient
import telebot
from keyboards.main_keyboard import get_main_keyboard
from config import Config
from states import search_states, get_user_data, set_user_state, get_user_state, clear_user_state, set_previous_screen
from database.history_db import save_command_to_history

def set_search_state(user_id, state):
    set_user_state(user_id, state)

def get_search_state(user_id):
    return get_user_state(user_id)

def set_search_results(user_id, query, results, page=Config.DEFAULT_PAGE):
    user_data = get_user_data(user_id)
    user_data.search_results = {
        'query': query,
        'results': results,
        'page': page
    }

def get_search_results(user_id):
    user_data = get_user_data(user_id)
    return user_data.search_results

def is_waiting_for_title(message):
    state = get_search_state(message.from_user.id)
    return state and state.name == 'waiting_for_title'

def handle_search_pagination(bot, call, page):
    user_id = call.from_user.id
    search_data = get_search_results(user_id)
    if not search_data:
        return

    query = search_data['query']

    # Выполняем поиск с новой страницей
    api = ApiClient()
    search_results = api.search_movies_by_title(query, page=page, limit=Config.SEARCH_LIMIT)

    if not search_results or 'docs' not in search_results:
        return

    films = search_results['docs']
    total_results = search_results.get('total', len(films))

    # Обновляем сохраненные результаты
    set_search_results(user_id, query, search_results, page)

    # Обновляем тип поиска и страницу
    from handlers.search_by_filter_comm import set_user_page
    set_user_page(user_id, page, "title")

    # Устанавливаем предыдущий экран как результаты поиска
    set_previous_screen(user_id, "search_results")

    # Создаем клавиатуру с результатами
    keyboard = types.InlineKeyboardMarkup(row_width=1)

    for film in films:
        title = film.get('name') or film.get('alternativeName', 'Неизвестно')
        year = film.get('year', '')
        rating = film.get('rating', {}).get('kp', 0)

        button_text = f"{title}"
        if year:
            button_text += f" ({year})"
        if rating:
            button_text += f" ⭐{round(rating, 1)}"

        if len(button_text) > 50:
            button_text = button_text[:47] + "..."

        keyboard.add(types.InlineKeyboardButton(
            text=button_text,
            callback_data=f"movie_{film['id']}"
        ))

    # Добавляем кнопки пагинации
    pagination_row = []
    if page > 1:
        pagination_row.append(types.InlineKeyboardButton("⬅️ Назад", callback_data=f"page_{page - 1}"))

    pagination_row.append(types.InlineKeyboardButton(f"{page}", callback_data="no_action"))

    if len(films) == Config.SEARCH_LIMIT:  # Если есть еще результаты
        pagination_row.append(types.InlineKeyboardButton("Вперед ➡️", callback_data=f"page_{page + 1}"))

    if pagination_row:
        keyboard.row(*pagination_row)

    # Обновляем сообщение
    try:
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"🔍 *Результаты поиска:* '{query}'\n*Найдено фильмов:* {total_results}\n*Страница:* {page}\n\n*Выберите фильм:*",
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
                text=f"🔍 *Результаты поиска:* '{query}'\n*Найдено фильмов:* {total_results}\n*Страница:* {page}\n\n*Выберите фильм:*",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        else:
            raise

def search_by_title_comm(bot):
    @bot.message_handler(func=lambda message: message.text == '🎥 Искать по названию')
    def search_by_name_message(message):
        user_id = message.from_user.id

        # СОХРАНЯЕМ КОМАНДУ В ИСТОРИЮ
        save_command_to_history(user_id, message.text)

        # Устанавливаем состояние ожидания ввода названия
        set_search_state(user_id, search_states.waiting_for_title)

        # Отправляем сообщение с просьбой ввести название
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ Назад к меню", callback_data="back_to_menu"))

        bot.send_message(
            chat_id=message.chat.id,
            text="🎬 *Поиск фильма по названию*\n\nВведите название фильма:",
            reply_markup=markup,
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'search_by_name')
    def search_by_name_callback(call):
        user_id = call.from_user.id

        # Устанавливаем состояние ожидания ввода названия
        set_search_state(user_id, search_states.waiting_for_title)

        # Удаляем предыдущее сообщение с меню
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except:
            pass

        # Отправляем сообщение с просьбой ввести название
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ Назад к меню", callback_data="back_to_menu"))

        bot.send_message(
            chat_id=call.message.chat.id,
            text="🎬 *Поиск фильма по названию*\n\nВведите название фильма:",
            reply_markup=markup,
            parse_mode='Markdown'
        )

    @bot.message_handler(func=is_waiting_for_title)
    def handle_search_query(message):
        user_id = message.from_user.id
        query = message.text.strip()

        if not query:
            bot.send_message(message.chat.id, "❌ Пожалуйста, введите название фильма для поиска")
            return

        # Сбрасываем состояние
        clear_user_state(user_id)

        # Показываем что идет поиск
        search_message = bot.send_message(message.chat.id, f"🔍 Ищу фильмы по запросу: '{query}'...")

        # Выполняем поиск с помощью вашего метода
        api = ApiClient()
        search_results = api.search_movies_by_title(query, page=1, limit=Config.SEARCH_LIMIT)

        # Удаляем сообщение о поиске
        try:
            bot.delete_message(message.chat.id, search_message.message_id)
        except:
            pass

        # Проверяем результаты
        if not search_results or 'docs' not in search_results or not search_results['docs']:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("🔍 Новый поиск", callback_data="search_by_name"))
            markup.add(types.InlineKeyboardButton("⬅️ Назад к меню", callback_data="back_to_menu"))

            bot.send_message(
                chat_id=message.chat.id,
                text=f"❌ По запросу '*{query}*' ничего не найдено\n\nПопробуйте:\n• Изменить запрос\n• Использовать английское название\n• Использовать фильтры",
                reply_markup=markup,
                parse_mode='Markdown'
            )
            return

        films = search_results['docs']
        total_results = search_results.get('total', len(films))

        # Сохраняем результаты для возможной пагинации
        set_search_results(user_id, query, search_results, 1)

        # Устанавливаем тип поиска и страницу
        from handlers.search_by_filter_comm import set_user_page
        set_user_page(user_id, 1, "title")

        # Устанавливаем предыдущий экран как результаты поиска
        set_previous_screen(user_id, "search_results")

        # Создаем клавиатуру с результатами
        keyboard = types.InlineKeyboardMarkup(row_width=1)

        for film in films:
            # Используем ваш формат вывода
            title = film.get('name') or film.get('alternativeName', 'Неизвестно')
            year = film.get('year', '')
            rating = film.get('rating', {}).get('kp', 0)

            # Формируем текст кнопки
            button_text = f"{title}"
            if year:
                button_text += f" ({year})"
            if rating:
                button_text += f" ⭐{round(rating, 1)}"

            # Обрезаем если слишком длинный
            if len(button_text) > 50:
                button_text = button_text[:47] + "..."

            keyboard.add(types.InlineKeyboardButton(
                text=button_text,
                callback_data=f"movie_{film['id']}"
            ))

        # Добавляем кнопки пагинации
        pagination_row = []
        if len(films) == Config.SEARCH_LIMIT:  # Если есть еще результаты
            pagination_row.append(types.InlineKeyboardButton("Вперед ➡️", callback_data=f"page_2"))

        if pagination_row:
            keyboard.row(*pagination_row)

        keyboard.add(types.InlineKeyboardButton("🔍 Новый поиск", callback_data="search_by_name"))
        keyboard.add(types.InlineKeyboardButton("⬅️ Назад к меню", callback_data="back_to_menu"))

        bot.send_message(
            chat_id=message.chat.id,
            text=f"🔍 *Результаты поиска:* '{query}'\n*Найдено фильмов:* {total_results}\n\n*Выберите фильм:*",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'back_to_menu')
    def back_to_menu_callback(call):
        from handlers.start_comm import send_search_menu

        # Сбрасываем состояние поиска
        clear_user_state(call.from_user.id)

        # Возвращаемся к главному меню
        send_search_menu(bot, call.message.chat.id, call.message.message_id)

    # Обработчик для пагинации (теперь используется общий обработчик из search_by_filter_comm)
    @bot.callback_query_handler(func=lambda call: call.data.startswith('search_page_'))
    def handle_old_search_pagination(call):
        # Обработка старых callback'ов для обратной совместимости
        page = int(call.data.split('_')[2])
        handle_search_pagination(bot, call, page)