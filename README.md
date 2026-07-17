# Mini CRM / Inventory API

Backend API для управления клиентами, товарами, заказами и задачами.

Сервис помогает небольшой компании вести клиентскую базу, каталог товаров,
заказы с позициями и внутренние задачи менеджеров. API построен на Django REST
Framework, использует JWT-аутентификацию и документируется через OpenAPI.

## Стек

- Python 3.12
- Django
- Django REST Framework
- PostgreSQL
- Simple JWT
- django-filter
- drf-spectacular
- Docker Compose
- pytest и pytest-django
- ruff и pre-commit

## Возможности

- управление клиентами и товарами;
- заказы и вложенные позиции заказов;
- фиксация цены товара в момент добавления позиции;
- автоматический пересчёт общей суммы заказа;
- внутренние задачи менеджеров;
- JWT-аутентификация с access и refresh token;
- роли через стандартные Django groups;
- permissions для чтения и изменения данных;
- фильтрация, поиск, сортировка и пагинация;
- Django Admin с inline-позициями заказа;
- идемпотентная команда для создания demo data;
- Swagger UI и OpenAPI schema;
- тесты моделей, API, permissions, seed-команды и OpenAPI.

## Быстрый запуск

1. Клонируйте репозиторий и перейдите в его каталог:

   ```bash
   git clone https://github.com/howmuchcanyousee/inventory-api.git
   cd inventory-api
   ```

2. Создайте локальный файл окружения:

   ```bash
   cp .env.example .env
   ```

   В PowerShell используйте `Copy-Item .env.example .env`.

3. При необходимости измените example-значения паролей и secret key в `.env`.

4. Соберите и запустите сервисы:

   ```bash
   docker compose up --build -d
   ```

   Контейнер `web` автоматически применяет миграции при запуске. Выполнить их
   вручную можно командой:

   ```bash
   docker compose exec web python manage.py migrate
   ```

5. Создайте локальные демонстрационные данные:

   ```bash
   docker compose exec web python manage.py seed_demo_data
   ```

6. Откройте интерфейсы проекта:

   - Swagger UI: <http://localhost:8000/api/docs/>
   - Django Admin: <http://localhost:8000/admin/>
   - Health check: <http://localhost:8000/api/health/>

Demo-команда создаёт пользователей `manager@example.com`, `sales@example.com`
и `admin@example.com`. Для входа используется локальный пароль из
`DEMO_USER_PASSWORD`. Эти учётные данные предназначены только для демонстрации.

Остановить контейнеры:

```bash
docker compose down
```

## Переменные окружения

Настройки загружаются из `.env` через `python-dotenv`.

| Переменная | Назначение |
| --- | --- |
| `DJANGO_SECRET_KEY` | Secret key Django. Для production должен быть случайным и закрытым. |
| `DJANGO_DEBUG` | Включает или выключает debug-режим. |
| `DJANGO_ALLOWED_HOSTS` | Список разрешённых хостов через запятую. |
| `POSTGRES_DB` | Имя базы PostgreSQL для Docker Compose. |
| `POSTGRES_USER` | Пользователь PostgreSQL. |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL. |
| `POSTGRES_HOST` | Хост PostgreSQL при локальном подключении. |
| `POSTGRES_PORT` | Порт PostgreSQL на хост-машине. |
| `DATABASE_URL` | Полная строка подключения Django к PostgreSQL. |
| `TEST_DATABASE_URL` | Необязательная отдельная строка подключения для pytest. |
| `DEMO_USER_PASSWORD` | Локальный пароль пользователей из `seed_demo_data`. |

Файл `.env` не должен попадать в Git. `.env.example` содержит только явно
демонстрационные значения и служит шаблоном.

## Миграции

Создать миграции после изменения моделей:

```bash
docker compose exec web python manage.py makemigrations
```

Применить миграции:

```bash
docker compose exec web python manage.py migrate
```

Проверить, что новые миграции не забыты:

```bash
docker compose exec web python manage.py makemigrations --check --dry-run
```

## Тесты и качество кода

Запустить полный набор тестов в контейнере:

```bash
docker compose exec web pytest
```

Запустить Ruff:

```bash
docker compose exec web ruff check .
docker compose exec web ruff format --check .
```

Запустить все pre-commit hooks:

```bash
pre-commit run --all-files
```

Для локального запуска без контейнера `web` установите dev-зависимости и
запустите PostgreSQL:

```bash
python -m pip install -e ".[dev]"
docker compose up -d db
pytest
```

Pytest использует `config.settings_test`. Если `TEST_DATABASE_URL` не задан,
Django создаёт временную базу `test_*` на основе `DATABASE_URL`, не изменяя
рабочую базу.

## Примеры API-запросов

Все изменяющие запросы требуют JWT и соответствующей роли. Ниже используется
`<access_token>`, полученный для подходящего demo-пользователя.

### Получить token

```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin@example.com","password":"<DEMO_USER_PASSWORD>"}'
```

В последующих запросах передайте access token:

```text
Authorization: Bearer <access_token>
```

### Создать клиента

```bash
curl -X POST http://localhost:8000/api/customers/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"ООО Альфа","email":"contact@alpha.example","phone":"+7 900 000-00-00","company_name":"Альфа"}'
```

### Создать товар

```bash
curl -X POST http://localhost:8000/api/products/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Wireless Mouse","sku":"MOUSE-001","description":"Wireless office mouse","price":"49.90","stock_quantity":25}'
```

### Создать заказ

```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"customer":1}'
```

### Добавить позицию заказа

```bash
curl -X POST http://localhost:8000/api/orders/1/items/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"product":1,"quantity":2}'
```

`unit_price` копируется из текущей цены товара, `total_price` рассчитывается как
`quantity * unit_price`, а `Order.total_amount` пересчитывается автоматически.

### Создать задачу

```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Позвонить клиенту","description":"Уточнить детали заказа","priority":"high","assigned_to":2,"customer":1,"order":1,"due_date":"2026-08-01T12:00:00Z"}'
```

### Фильтрация, поиск и сортировка

```bash
curl -H "Authorization: Bearer <access_token>" \
  "http://localhost:8000/api/customers/?search=alpha&ordering=name"

curl -H "Authorization: Bearer <access_token>" \
  "http://localhost:8000/api/products/?is_active=true&search=MOUSE&ordering=price"

curl -H "Authorization: Bearer <access_token>" \
  "http://localhost:8000/api/orders/?status=paid&customer=1&ordering=-total_amount"

curl -H "Authorization: Bearer <access_token>" \
  "http://localhost:8000/api/tasks/?assigned_to=2&priority=high&ordering=due_date"
```

Списки разбиты на страницы. Номер страницы передаётся параметром `page`, размер
страницы по умолчанию — 20 объектов.

## Роли и права

- **Authenticated user** может читать клиентов, товары, заказы и задачи, а
  также редактировать назначенные ему задачи.
- **Sales** может создавать и редактировать заказы и позиции заказов.
- **Manager** может создавать и редактировать клиентов, товары, заказы и любые
  задачи.
- **Admin** имеет права manager, может удалять основные сущности и управлять
  данными через Django Admin.

Дополнительно действуют бизнес-ограничения: заказы со статусом `paid` или
`shipped` нельзя удалить, а заказ со статусом `cancelled` нельзя редактировать.

## API-документация

- OpenAPI schema: <http://localhost:8000/api/schema/>
- Swagger UI: <http://localhost:8000/api/docs/>

В Swagger UI нажмите **Authorize** и вставьте только access token. Префикс
`Bearer` интерфейс добавит автоматически.

## Что можно улучшить

- добавить frontend;
- добавить Celery для уведомлений;
- реализовать экспорт данных в CSV;
- хранить историю изменений заказа;
- добавить более сложную аналитику продаж.
