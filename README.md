# 🎬 Movie Telegram Bot

Telegram-бот для поиска фильмов по названию и по фильтрам, с возможностью добавления фильмов в избранное ⭐

---

## 📋 Описание

Бот интегрируется с **ПоискКино API (poiskkino.dev)** и помогает быстро находить фильмы, используя:

- поиск по названию  
- расширенный поиск по фильтрам (рейтинг, жанр, год, страна)  
- подробные карточки фильмов  
- избранное  
- историю команд  

Удобная навигация, постеры, пагинация и постоянная клавиатура делают взаимодействие максимально комфортным.

---

## ✨ Функциональность

### 🔍 Поиск фильмов
- **По названию** — быстрый поиск по ключевым словам  
- **По фильтрам** — гибкая настройка:
  - 🎯 Рейтинг Кинопоиска (`0–10`)
  - 📅 Год выпуска (`1950–2026`)
  - 🎭 Жанры (`20+ категорий`)
  - 🌍 Страны производства  

### ⭐ Избранное
- ➕ Добавление/удаление фильмов  
- 📂 Просмотр избранного  
- 🧹 Очистка всего списка  

### 📜 История команд
- Автоматическое сохранение всех действий  
- Просмотр последних 10 команд  
- Удобный хронологический вывод  

### 🎯 Дополнительные возможности
- 📄 Пагинация результатов  
- 🖼 Подробная информация о фильме (постер + данные)  
- 🔙 “Умная” навигация  
- 📌 Постоянная клавиатура  

---

## 🛠 Технологии

- **Python 3.8+**  
- **pyTelegramBotAPI** — взаимодействие с Telegram Bot API  
- **SQLite** — локальные базы данных  
- **Requests** — HTTP-запросы к API  
- **python-dotenv** — переменные окружения  

---

# 🌐 Использованные онлайн-сервисы

## 🎞 ПоискКино API (poiskkino.dev)

**Базовый URL:** `https://api.poiskkino.dev/v1.4`  
**Документация:** https://poiskkino.dev  

---

## 📌 Основные эндпоинты

---

### **1. Поиск фильмов по названию**
`GET /movie/search?query={название}&page={страница}&limit={лимит}`

**Пример запроса:**
```bash
GET https://api.poiskkino.dev/v1.4/movie/search?query=матрица&page=1&limit=15
```

**Пример ответа:**
```json
{
  "docs": [
    {
      "id": 301,
      "name": "Матрица",
      "alternativeName": "The Matrix",
      "year": 1999,
      "rating": {
        "kp": 8.5,
        "imdb": 8.7
      },
      "description": "Жизнь Томаса Андерсона разделена на две части...",
      "poster": {
        "url": "https://.../poster.jpg",
        "previewUrl": "https://.../preview.jpg"
      },
      "genres": [{"name": "фантастика"}, {"name": "боевик"}],
      "countries": [{"name": "США"}]
    }
  ],
  "total": 45,
  "page": 1,
  "pages": 3
}
```

---

### **2. Поиск фильмов по фильтрам**
`GET /movie?rating.kp={min}-{max}&year={start}-{end}&genres.name={жанр}&countries.name={страна}`

**Пример запроса:**
```bash
GET https://api.poiskkino.dev/v1.4/movie?rating.kp=7-10&year=2020-2023&genres.name=фантастика&countries.name=США&page=1&limit=15
```

**Пример ответа:**
```json
{
  "docs": [
    {
      "id": 1234567,
      "name": "Дюна",
      "alternativeName": "Dune",
      "year": 2021,
      "rating": { "kp": 8.0, "imdb": 8.0 },
      "description": "Наследник знатного дома...",
      "poster": { "url": "https://...", "previewUrl": "https://..." },
      "genres": [{"name": "фантастика"}, {"name": "приключения"}],
      "countries": [{"name": "США"}]
    }
  ],
  "total": 120,
  "page": 1,
  "pages": 8
}
```

---

### **3. Получение информации о фильме**
`GET /movie/{movie_id}`

**Пример:**
```bash
GET https://api.poiskkino.dev/v1.4/movie/301
```

---

### **4. Получение возможных значений полей**
`GET /movie/possible-values-by-field?field={поле}`

**Пример:**
```bash
GET https://api.poiskkino.dev/v1.4/movie/possible-values-by-field?field=genres.name
```

**Ответ:**
```json
[
  {"name": "драма"},
  {"name": "комедия"},
  {"name": "фантастика"},
  {"name": "боевик"}
]
```

---

## 📑 Параметры фильтрации

| Параметр         | Тип      | Описание              | Пример          |
|------------------|----------|------------------------|-----------------|
| rating.kp        | string   | Рейтинг Кинопоиска    | `"7-10"`        |
| year             | string   | Год выпуска           | `"2020-2023"`   |
| genres.name      | string   | Жанр                  | `"фантастика"`  |
| countries.name   | string   | Страна                | `"США"`         |
| page             | integer  | Страница              | `1`             |
| limit            | integer  | Количество результатов| `15`            |

---

# 🤖 Telegram Bot API

**Документация:** https://core.telegram.org/bots/api  

Используемые методы:

- `sendMessage`  
- `sendPhoto`  
- `editMessageText`  
- `deleteMessage`  
- `answerCallbackQuery`  

---

# 📦 Установка и запуск

## 1. Клонирование репозитория
```bash
git clone <repository-url>
```

## 2. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows
```

## 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

## 4. Настройка окружения
```bash
cp .env.template .env
```

В `.env` заполните:

```
BOT_TOKEN=your_telegram_bot_token_here
API_TOKEN=your_api_token_here
```

## 5. Запуск бота
```bash
python main.py
```

---

# 🔧 Конфигурация

### Как получить токены

🔹 **Telegram Bot Token**  
1. Написать @BotFather  
2. Команда `/newbot`  
3. Получить токен  

🔹 **API Token (poiskkino.dev)**  
1. Зарегистрироваться  
2. Взять ключ в личном кабинете  

---

# 🗂 Структура проекта

```
movie-finder-bot/
├── handlers/
│   ├── start_comm.py
│   ├── search_by_title_comm.py
│   ├── search_by_filter_comm.py
│   ├── info_film_comm.py
│   ├── favorites_comm.py
│   └── history_comm.py
├── database/
│   ├── favorites_db.py
│   ├── history_db.py
│   └── genres_and_countries_tables.py
├── API/
│   └── api_client.py
├── keyboards/
│   ├── main_keyboard.py
│   ├── create_search_keyboards.py
│   └── generate_films_keyboard.py
├── config.py
├── states.py
├── main.py
└── requirements.txt
```

---

# 🎮 Использование

- Команда **/start**
- Выберите:
  - 🎥 Поиск по названию  
  - 🔎 Поиск по фильтрам  
- Выберите фильм  
- Добавьте в ⭐ избранное  
- Просматривайте 📜 историю  

---

# 🔄 Команды

- `/start`, `/help` — старт  
- `/history` — история команд  

---

# 📄 Лицензия
Проект создан в **учебных целях**.

---
