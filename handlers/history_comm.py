from telebot import types
from database.history_db import get_user_command_history, save_command_to_history


def get_user_command_history_without_history(user_id, limit=10):
    """Получение истории команд пользователя без команды history"""
    from database.history_db import get_user_command_history as get_full_history

    full_history = get_full_history(user_id, limit + 5)  # Берем больше на случай если есть команды history
    filtered_history = []

    for command, timestamp in full_history:
        # Пропускаем команды с историей
        if not any(history_cmd in command.lower() for history_cmd in ['/history', '📜 история', 'просмотр истории']):
            filtered_history.append((command, timestamp))

        # Останавливаемся когда набрали нужное количество
        if len(filtered_history) >= limit:
            break

    return filtered_history


def history_commands(bot):
    @bot.message_handler(commands=['history'])
    def show_command_history(message):
        user_id = message.from_user.id

        # Получаем историю команд БЕЗ команды history
        history = get_user_command_history_without_history(user_id, limit=10)

        if not history:
            bot.send_message(
                message.chat.id,
                "📝 История команд пуста.\n"
                "Здесь будут отображаться ваши последние команды."
            )
            return

        # Формируем сообщение с историей
        history_text = "📜 *История ваших команд:*\n\n"

        for i, (command, timestamp) in enumerate(history, 1):
            # Форматируем время
            time_str = timestamp.split('.')[0]  # Убираем миллисекунды
            history_text += f"{i}. `{time_str}` - {command}\n"

        bot.send_message(
            message.chat.id,
            history_text,
            parse_mode='Markdown'
        )

    @bot.message_handler(func=lambda message: message.text == '📜 История команд')
    def show_history_message(message):
        show_command_history(message)

    @bot.callback_query_handler(func=lambda call: call.data == 'show_history')
    def show_history_callback(call):
        user_id = call.from_user.id

        # Получаем историю команд БЕЗ команды history
        history = get_user_command_history_without_history(user_id, limit=10)

        if not history:
            bot.send_message(
                call.message.chat.id,
                "📝 История команд пуста.\n"
                "Здесь будут отображаться ваши последние команды."
            )
            return

        # Формируем сообщение с историей
        history_text = "📜 *История ваших команд:*\n\n"

        for i, (command, timestamp) in enumerate(history, 1):
            # Форматируем время
            time_str = timestamp.split('.')[0]  # Убираем миллисекунды
            history_text += f"{i}. `{time_str}` - {command}\n"

        # Удаляем предыдущее сообщение с меню
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except:
            pass

        bot.send_message(
            call.message.chat.id,
            history_text,
            parse_mode='Markdown'
        )