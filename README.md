## Структура

```text
fastapi_alembic_tests_solution/
├── alembic.ini
├── migrations/
│   ├── env.py
│   └── versions/
│       ├── 001_create_products.py
│       └── 002_add_product_description.py
├── my_project/
│   ├── database.py                  # SQLAlchemy engine/Base/SessionLocal
│   ├── models.py                    # Product после второй миграции
│   ├── main.py                      # API пользователей для заданий 11.1/11.2
│   ├── task_10_1_errors.py          # пользовательские исключения FastAPI
│   └── task_10_2_validation.py      # валидация Pydantic + custom 422 handler
├── scripts/
│   ├── run_task_9_demo.py           # полный demo-сценарий миграций Alembic
│   ├── seed_products_initial.py     # вставка двух Product после первой миграции
│   └── verify_products_schema.py    # проверка поля description
├── tests/
│   ├── test_task_10_1_errors.py
│   ├── test_task_10_2_validation.py
│   ├── test_task_11_1_sync_users.py
│   └── test_task_11_2_async_users.py
├── reports/
│   ├── pytest_output.txt
│   └── task_9_demo_output.txt
├── pytest.ini
└── requirements.txt
```

## Подготовка окружения

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Задание 9.1 — Alembic миграции

В проекте уже настроен Alembic:

- `alembic.ini` содержит SQLite URL;
- `migrations/env.py` подключает `Base.metadata` из SQLAlchemy;
- `migrations/versions/001_create_products.py` создает таблицу `products` с полями `id`, `title`, `price`, `count`;
- `migrations/versions/002_add_product_description.py` добавляет поле `description NOT NULL`.


### Полный автоматический запуск задания 9.1

```bash
python scripts/run_task_9_demo.py
```

## Задание 10.1 — пользовательская обработка исключений

Файл: `my_project/task_10_1_errors.py`.

Реализовано:

- `CustomExceptionA` со статусом `400` и кодом ошибки `CONDITION_FAILED`;
- `CustomExceptionB` со статусом `404` и кодом ошибки `RESOURCE_NOT_FOUND`;
- Pydantic-модель `ErrorResponse` для единого формата ошибки;
- обработчики через `@app.exception_handler(...)`;
- эндпоинты:
  - `GET /condition/{value}` — выбрасывает `CustomExceptionA`, если `value < 10`;
  - `GET /resources/{resource_id}` — выбрасывает `CustomExceptionB`, если ресурс не найден.

Запуск:

```bash
uvicorn my_project.task_10_1_errors:app --reload
```

Проверка:

```bash
curl http://127.0.0.1:8000/condition/5
curl http://127.0.0.1:8000/resources/999
```

## Задание 10.2 — валидация запроса и custom validation errors

Файл: `my_project/task_10_2_validation.py`.

Модель пользователя:

```python
class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"
```

Реализовано:

- endpoint `POST /users`;
- обработчик `RequestValidationError` через `@app.exception_handler`;
- единый формат ответа `ValidationErrorResponse`;
- информативный список ошибок по полям.

Запуск:

```bash
uvicorn my_project.task_10_2_validation:app --reload
```


## Задание 11.1 — синхронные unit-тесты через TestClient

Файл приложения: `my_project/main.py`.

Реализованы три эндпоинта:

- `POST /users` — создать пользователя, статус `201`;
- `GET /users/{user_id}` — получить пользователя, статус `200` или `404`;
- `DELETE /users/{user_id}` — удалить пользователя, статус `204` или `404`.

Файл тестов: `tests/test_task_11_1_sync_users.py`.


## Задание 11.2 — асинхронные тесты через pytest-asyncio + httpx + Faker

Файл тестов: `tests/test_task_11_2_async_users.py`.

Реализовано:

- `pytest-asyncio` и `pytestmark = pytest.mark.asyncio`;
- `httpx.AsyncClient` + `ASGITransport(app=app)`, без запуска Uvicorn;
- `Faker("ru_RU")` для генерации `username` и `age`;
- autouse-fixture `clean_state`, которая очищает in-memory `db` до и после каждого теста;
- проверка сценариев:
  - создание пользователя `201`;
  - получение существующего пользователя `200`;
  - получение несуществующего пользователя `404`;
  - удаление существующего пользователя `204`;
  - повторное удаление `404`;
  - граничные значения возраста `0`, `1`, `18`, `130`;
  - невалидные границы `-1`, `131`.

## Запуск всех тестов

```bash
pytest -q
```