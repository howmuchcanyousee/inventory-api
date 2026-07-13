# Mini CRM / Inventory API

Backend-сервис для управления клиентами, товарами, заказами и внутренними
задачами. Проект создаётся как портфолио Junior Python Backend Developer и
показывает практическую структуру Django REST Framework-приложения.

Реализованы модели и REST API для клиентов, товаров, заказов и внутренних
задач, JWT-аутентификация, OpenAPI-документация и health endpoint.

## Стек

- Python 3.12
- Django и Django REST Framework
- PostgreSQL и psycopg
- Simple JWT
- django-filter
- drf-spectacular
- Docker Compose
- pytest и pytest-django
- ruff и pre-commit

`dj-database-url` используется для безопасного чтения строки подключения к
PostgreSQL из переменной окружения `DATABASE_URL`.

## Запуск через Docker Compose

1. Создайте локальный файл окружения:

   ```bash
   cp .env.example .env
   ```

   В PowerShell используйте `Copy-Item .env.example .env`.

2. Замените примеры `DJANGO_SECRET_KEY` и `POSTGRES_PASSWORD` в `.env`.
   Секретный ключ можно сгенерировать командой:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```

3. Соберите и запустите сервисы:

   ```bash
   docker compose up --build
   ```

При старте контейнер `web` применит миграции и запустит Django development
server по адресу <http://localhost:8000/>. PostgreSQL доступен приложению во
внутренней сети Docker Compose.

Остановить сервисы:

```bash
docker compose down
```

## Demo data и Django Admin

Создать локальный демонстрационный набор данных:

```bash
python manage.py seed_demo_data
```

Через Docker:

```bash
docker compose exec web python manage.py seed_demo_data
```

Команда безопасна для повторного запуска и создаёт группы, demo-пользователей,
клиентов, товары, заказы с позициями и задачи. Для всех demo-пользователей по
умолчанию используется пароль `demo-password-123`:

- `manager@example.com` — группа manager;
- `sales@example.com` — группа sales;
- `admin@example.com` — группа admin и локальный Django superuser.

Это намеренно простой пароль только для локальной демонстрации. Не используйте
его в production. Пароль можно переопределить переменной окружения
`DEMO_USER_PASSWORD` перед запуском команды.

Admin panel доступна по адресу <http://localhost:8000/admin/>. Для полного
доступа можно войти как `admin@example.com` с выбранным demo-паролем.

## API и Swagger

- Health check: <http://localhost:8000/api/health/>
- OpenAPI schema: <http://localhost:8000/api/schema/>
- Swagger UI: <http://localhost:8000/api/docs/>
- Customers: `GET/POST /api/customers/`, `GET/PATCH/DELETE /api/customers/{id}/`
- Products: `GET/POST /api/products/`, `GET/PATCH/DELETE /api/products/{id}/`
- Orders: `GET/POST /api/orders/`, `GET/PATCH/DELETE /api/orders/{id}/`
- Order items: `POST /api/orders/{order_id}/items/`,
  `PATCH/DELETE /api/orders/{order_id}/items/{item_id}/`
- Tasks: `GET/POST /api/tasks/`, `GET/PATCH/DELETE /api/tasks/{id}/`
- Получение JWT: `POST /api/auth/token/`
- Обновление JWT: `POST /api/auth/token/refresh/`
- Текущий пользователь: `GET /api/users/me/`

Запись в API контролируется группами Django `manager`, `sales` и `admin`.
Создать пользователей и назначить им группы можно через Django Admin. Для
Swagger нужно получить access token, нажать **Authorize** и указать
`Bearer <access_token>`.

Health endpoint возвращает:

```json
{
  "status": "ok"
}
```

## Проверки

Запуск тестов в работающем контейнере:

```bash
docker compose exec web pytest
```

Проверка кода:

```bash
docker compose exec web ruff check .
docker compose exec web ruff format --check .
```

Для локальной разработки зависимости можно установить командой
`python -m pip install -e ".[dev]"`. Настройки автоматически загружаются из
`.env` через `python-dotenv`, поэтому вручную экспортировать переменные не нужно.
Для локальных тестов контейнер `db` должен быть запущен командой
`docker compose up -d db`. Затем доступны команды `pytest`, `ruff check .` и
`pre-commit install`.
