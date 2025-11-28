class State:
    def __init__(self, name=""):
        self.name = name

    def __str__(self):
        return self.name


class SearchStates:
    def __init__(self):
        self.waiting_for_title = State("waiting_for_title")
        self.waiting_for_filters = State("waiting_for_filters")


class UserData:
    def __init__(self):
        self.current_page = 1
        self.search_type = "filter"  # "filter" или "title" или "favorites"
        self.search_query = ""
        self.search_results = {}
        self.previous_screen = "menu"  # "menu", "search_results", "favorites"


# Глобальный словарь для хранения состояний пользователей
user_states = {}  # user_id -> SearchStates
user_data = {}  # user_id -> UserData

# Создаем экземпляр SearchStates для использования
search_states = SearchStates()


def get_user_state(user_id):
    return user_states.get(user_id)


def set_user_state(user_id, state):
    user_states[user_id] = state


def get_user_data(user_id):
    if user_id not in user_data:
        user_data[user_id] = UserData()
    return user_data[user_id]


def clear_user_state(user_id):
    if user_id in user_states:
        del user_states[user_id]


def set_previous_screen(user_id, screen):
    user_data = get_user_data(user_id)
    user_data.previous_screen = screen


def get_previous_screen(user_id):
    user_data = get_user_data(user_id)
    return user_data.previous_screen