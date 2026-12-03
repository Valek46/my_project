# API каталога книг

[![CI](https://github.com/Valek46/my_project/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/Valek46/my_project/actions/workflows/ci.yml)

Учебный проект на FastAPI. Метод `POST /books/` валидирует данные книги, сохраняет её в PostgreSQL и возвращает запись с присвоенным ID. Для работы с базой используются асинхронный SQLAlchemy и asyncpg, для схемы базы — Alembic.

## Запуск через Docker Compose

```bash
docker compose up --build --wait
```

Compose запускает PostgreSQL 17, дожидается готовности базы и применяет миграции перед запуском API. Откройте [Swagger UI](http://127.0.0.1:8000/docs) и вызовите `POST /books/` или отправьте запрос из терминала.

```bash
curl -X POST http://127.0.0.1:8000/books/ \
  -H 'Content-Type: application/json' \
  -d '{"title":"Пикник на обочине","author":"Аркадий и Борис Стругацкие","year":1972}'
```

Успешный ответ содержит ID, название, автора, год и описание. При ошибке валидации API отвечает кодом `422`. PostgreSQL хранит данные в томе `pgdata`. Команда `docker compose down` останавливает сервисы и сохраняет том.

## Тесты

Установите зависимости в виртуальном окружении Python 3.12 и укажите в `TEST_DATABASE_URL` строку подключения к отдельной PostgreSQL для тестов. Пользователю этой базы нужны права на создание таблиц.

```bash
python -m pip install -r requirements-dev.txt
export TEST_DATABASE_URL='postgresql+asyncpg://books_test:password@127.0.0.1:5432/books_test'
python -m pytest -q
```

В PowerShell переменная задаётся командой `$env:TEST_DATABASE_URL = 'postgresql+asyncpg://books_test:password@127.0.0.1:5432/books_test'`.

Тесты применяют миграции и проверяют запись в PostgreSQL отдельным SQL-запросом. Покрыты заполненные, пропущенные и явно переданные как `null` необязательные поля, а также три ошибки валидации. [GitHub Actions](https://github.com/Valek46/my_project/actions/workflows/ci.yml) запускает эти тесты на отдельной PostgreSQL, сверяет миграции с моделями и отправляет запрос к API, поднятому через Compose.

## Запуск без Docker

```bash
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn main:app
```

Чтобы подключить PostgreSQL, задайте `DATABASE_URL` с адресом `postgresql+asyncpg://...` перед миграцией и запуском API. Если переменная не задана, приложение использует локальный SQLite-файл `test.db`.
