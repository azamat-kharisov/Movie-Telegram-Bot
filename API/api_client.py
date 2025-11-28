import json
import requests
from config import Config

class ApiClient:
    def __init__(self):
        self.headers = {
            'accept': 'application/json',
            'X-API-KEY': Config.API_TOKEN
        }
        self.base_url = Config.API_BASE_URL

    def universal_movie_search_with_filters(self, filters=None, page=Config.DEFAULT_PAGE, limit=Config.SEARCH_LIMIT):
        """Универсальный поиск с фильтрами"""
        url = f"{self.base_url}/movie"

        params = {
            "page": page,
            "limit": limit,
        }

        if filters:
            if filters.get('rating_min') and filters.get('rating_max'):
                params["rating.kp"] = f"{filters['rating_min']}-{filters['rating_max']}"
            elif filters.get('rating_min'):
                params["rating.kp"] = f"{filters['rating_min']}-10"
            elif filters.get('rating_max'):
                params["rating.kp"] = f"0-{filters['rating_max']}"

            if filters.get('year_min') and filters.get('year_max'):
                params["year"] = f"{filters['year_min']}-{filters['year_max']}"

            if filters.get('genre'):
                params["genres.name"] = filters['genre']

            if filters.get('country'):
                params["countries.name"] = filters['country']

        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            print(data['docs'])
            return data
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к API: {e}")
            return {}

    def search_for_a_movie_by_name(self, query, page=Config.DEFAULT_PAGE, limit=Config.SEARCH_LIMIT):
        url = f"{self.base_url}/movie/search"
        params = {
            "page": page,
            "limit": limit,
            "query": query,
        }
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            if response.text.strip():
                data = response.json()
                return data.get('docs', [])
            else:
                print("Пустой ответ от сервера")
                return []
        except requests.exceptions.RequestException as e:
            print(f"Ошибка запроса: {e}")
            return []
        except json.JSONDecodeError as e:
            print(f"Ошибка декодирования JSON: {e}")
            return []

    def get_possible_values(self, field):
        url = f"{self.base_url}/movie/possible-values-by-field"
        params = {'field': field}
        response = requests.get(url, headers=self.headers, params=params)
        data = json.loads(response.text)
        return data

    def get_movie_by_id(self, movie_id):
        """Получение информации о фильме по его id"""
        url = f"{self.base_url}/movie/{movie_id}"
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            print(data)
            return data
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе фильма по id: {e}")
            return {}

    def search_movies_by_title(self, query, page=Config.DEFAULT_PAGE, limit=Config.SEARCH_LIMIT):
        """
        Поиск фильмов по названию
        """
        try:
            url = f"{self.base_url}/movie/search"

            params = {
                "query": query,
                "page": page,
                "limit": limit
            }

            response = requests.get(url, headers=self.headers, params=params)
            data = json.loads(response.text)

            return data

        except Exception as e:
            print(f"Ошибка при поиске фильмов: {e}")
            return {'docs': [], 'total': 0, 'page': page, 'pages': 0}