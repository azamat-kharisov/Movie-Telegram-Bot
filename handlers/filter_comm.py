from keyboards.create_search_keyboards import create_filters_keyboard
from telebot import types
from handlers.start_comm import send_search_menu
from database.genres_and_countries_tables import get_genres_list
from config import Config
from database.history_db import save_command_to_history


# Используем дефолтные настройки из config
user_data = Config.DEFAULT_FILTERS.copy()

def transfer_data():
    return user_data

def get_filters_keyboards(bot):
    # Получаем список жанров из базы данных
    genres_list = get_genres_list()

    def format_filters_message(user_data):
        return (f"🎬 *Фильтр поиска*\n\n"
                f"Выбрано:\n"
                f"• Рейтинг: {user_data['rating_min']} - {user_data['rating_max']}\n"
                f"• Год: от {user_data['year_min']} до {user_data['year_max']}\n"
                f"• Жанр: {user_data['genre']}\n"
                f"• Страна: {user_data['country']}\n")

    def send_filters_message(bot, chat_id):
        keyboard = create_filters_keyboard(user_data)
        message = format_filters_message(user_data)
        bot.send_message(
            chat_id=chat_id,
            text=message,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

    @bot.message_handler(func=lambda message: message.text == '🔎 Искать через фильтр')
    def get_filters_message_and_keyboard_message(message):
        # СОХРАНЯЕМ КОМАНДУ В ИСТОРИЮ
        save_command_to_history(message.from_user.id, message.text)
        send_filters_message(bot, message.chat.id)

    @bot.callback_query_handler(func=lambda call: call.data == 'search_by_filter')
    def get_filters_message_and_keyboard(call):
        # СОХРАНЯЕМ КОМАНДУ В ИСТОРИЮ
        save_command_to_history(call.from_user.id, '🔎 Поиск через фильтр')
        send_filters_message(bot, call.message.chat.id)

    @bot.callback_query_handler(func=lambda call: call.data == 'filter_year_min')
    def choose_year_min(call):
        years_keyboard = types.InlineKeyboardMarkup(row_width=4)
        for y in range(1950, user_data['year_max'] + 1, 1):
            years_keyboard.add(types.InlineKeyboardButton(str(y), callback_data=f'set_year_min_{y}'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Выберите минимальный год:",
            reply_markup=years_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_year_min_'))
    def set_year_min(call):
        selected_year = int(call.data.split('_')[-1])
        user_data['year_min'] = selected_year
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'filter_year_max')
    def choose_year_max(call):
        years_keyboard = types.InlineKeyboardMarkup(row_width=4)
        for y in range(user_data['year_min'], 2026 + 1, 1):
            years_keyboard.add(types.InlineKeyboardButton(str(y), callback_data=f'set_year_max_{y}'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Выберите максимальный год:",
            reply_markup=years_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_year_max_'))
    def set_year_max(call):
        selected_year = int(call.data.split('_')[-1])
        user_data['year_max'] = selected_year
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'filter_rating_min')
    def choose_rating_min(call):
        ratings_keyboard = types.InlineKeyboardMarkup(row_width=4)
        for r in range(0, user_data['rating_max']):
            ratings_keyboard.add(types.InlineKeyboardButton(str(r), callback_data=f'set_rating_min_{r}'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Выберите минимальный рейтинг:",
            reply_markup=ratings_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_rating_min_'))
    def set_rating_min(call):
        selected_rating = int(call.data.split('_')[-1])
        user_data['rating_min'] = selected_rating
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'filter_rating_max')
    def choose_rating_max(call):
        ratings_keyboard = types.InlineKeyboardMarkup(row_width=4)
        for r in range(user_data['rating_min'], 11):
            ratings_keyboard.add(types.InlineKeyboardButton(str(r), callback_data=f'set_rating_max_{r}'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Выберите максимальный рейтинг:",
            reply_markup=ratings_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_rating_max_'))
    def set_rating_max(call):
        selected_rating = int(call.data.split('_')[-1])
        user_data['rating_max'] = selected_rating
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'filter_genre')
    def choose_genre(call):
        genres_keyboard = types.InlineKeyboardMarkup(row_width=2)
        for g in genres_list:
            genres_keyboard.add(types.InlineKeyboardButton(g, callback_data=f'set_genre_{g}'))
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="Выберите жанр:",
            reply_markup=genres_keyboard
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_genre_'))
    def set_genre(call):
        selected_genre = call.data[len('set_genre_'):]
        user_data['genre'] = selected_genre
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    # Остальные обработчики для страны и других функций остаются без изменений
    @bot.callback_query_handler(func=lambda call: call.data == 'filter_country')
    def choose_country(call):
        try:
            # Здесь добавьте ваш список стран
            countries_list = [
                'США', 'Россия', 'СССР', 'Великобритания', 'Франция',
                'Германия', 'Италия', 'Испания', 'Япония', 'Китай',
                'Южная Корея', 'Индия', 'Канада', 'Австралия', 'Бразилия',
                'Мексика', 'Швеция', 'Норвегия', 'Дания', 'Финляндия',
                'Польша', 'Чехия', 'Венгрия', 'Украина', 'Беларусь'
            ]

            # Создаем новую клавиатуру
            countries_keyboard = types.InlineKeyboardMarkup(row_width=2)

            # Добавляем кнопки стран
            for country in countries_list:
                countries_keyboard.add(
                    types.InlineKeyboardButton(
                        text=country,
                        callback_data=f'set_country_{country}'
                    )
                )

            # Отправляем сообщение с клавиатурой
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="Выберите страну:",
                reply_markup=countries_keyboard
            )

        except Exception as e:
            print(f"Ошибка в choose_country: {e}")
            # Альтернативный вариант - отправить новое сообщение
            bot.send_message(
                chat_id=call.message.chat.id,
                text="Произошла ошибка при выборе страны"
            )

    @bot.callback_query_handler(func=lambda call: call.data.startswith('set_country_'))
    def set_country(call):
        selected_country = call.data[len('set_country_'):]
        user_data['country'] = selected_country
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'reset_filters')
    def reset_filters(call):
        # Используем значения из config
        user_data.update(Config.DEFAULT_FILTERS)

        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=format_filters_message(user_data),
            reply_markup=create_filters_keyboard(user_data),
            parse_mode='Markdown'
        )

    @bot.callback_query_handler(func=lambda call: call.data == 'back_to_search')
    def handle_back_to_search(call):
        send_search_menu(bot, call.message.chat.id, call.message.message_id)

    @bot.message_handler(func=lambda message: message.text == '🔎 Искать через фильтр')
    def get_filters_message_and_keyboard_message(message):
        send_filters_message(bot, message.chat.id)