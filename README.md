# Meeting Room Booking Service

**Вариант 2 — «Переговорная на двоих»**

## Описание проекта

Сервис бронирования двух переговорных комнат коворкинга «Маяк».

Приложение позволяет:
- Создавать бронирования комнат.
- Проверять пересечения временных интервалов.
- Отменять активные бронирования.
- Получать список активных бронирований.

Сервис разработан на Python 3.12 с использованием FastAPI.

## Структура проекта

```text
meeting-room-service/
├── app.py
├── requirements-dev.txt
├── README.md
├── examples/
│   └── config.json
├── tests/
│   └── test_app.py
└── .github/
    └── workflows/
        └── tests.yml
```

## Установка

Клонировать репозиторий:

```bash
git clone <REPOSITORY_URL>
cd meeting-room-service
```

Создать виртуальное окружение:

```bash
python -m venv .venv
```

Активировать его в Windows:

```bash
.venv\Scripts\activate
```

Установить зависимости:

```bash
python -m pip install -r requirements-dev.txt
```

## Запуск

```bash
python -m uvicorn app:app
```

Документация API доступна по адресу:

http://127.0.0.1:8000/docs

По умолчанию используется файл `examples/config.json`.

Для указания другого файла начальных данных можно использовать переменную окружения `APP_CONFIG`.

## HTTP API

### 1. Создание бронирования

`POST /bookings`

Пример запроса:

```json
{
  "id": "b1",
  "room": "A",
  "start": 10,
  "end": 12
}
```

Ожидаемый ответ: `201 Created`

```json
{
  "id": "b1"
}
```

### 2. Отмена бронирования

`DELETE /bookings/b1`

Ожидаемый ответ: `204 No Content`.

### 3. Получение состояния

`GET /state`

Ожидаемый ответ:

```json
{
  "active_ids": ["b1"]
}
```

## Правила бронирования

- Доступны комнаты A и B.
- Время задаётся целыми часами от 0 до 24.
- Интервалы имеют формат `[start, end)`.
- Пересекающиеся бронирования одной комнаты запрещены.
- Повторное использование ID запрещено до завершения работы сервера.
- Отмена бронирования освобождает временной интервал.

## Тестирование

Запуск автоматических тестов:

```bash
python -m pytest -q
```

Проверка кода:

```bash
ruff check .
```

## GitHub Actions

При каждом `push` и `pull_request` автоматически выполняются:
- Автоматические тесты pytest.
- Проверка качества кода Ruff.

Ссылка на неудачный запуск Actions в PR: https://github.com/plutosProjects/meeting-room-service/actions/runs/51958667095

Ссылка на успешный запуск Actions в том же PR: https://github.com/plutosProjects/meeting-room-service/actions/runs/51958774467

## Используемые технологии

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- Pytest
- Ruff
- GitHub Actions
