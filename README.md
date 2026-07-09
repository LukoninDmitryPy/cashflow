# Веб-сервис учёта ДДС

Веб-приложение для учёта движения денежных средств (ДДС) на Django + Django REST Framework.

## Возможности

- CRUD записей ДДС: дата, статус, тип, категория, подкатегория, сумма, комментарий
- Фильтрация списка по периоду дат, статусу, типу, категории и подкатегории
- Управление справочниками (статусы, типы, категории, подкатегории)
- Логические зависимости: тип → категория → подкатегория
- Валидация на клиенте и сервере
- REST API (`/api/`) и Django Admin (`/admin/`)

## Стек

- Python 3.12+
- Django + Django ORM
- Django REST Framework
- SQLite
- Bootstrap 5 (CDN)

## Установка и запуск

### 1. Клонирование и виртуальное окружение

```bash
cd dds
python -m venv .venv

# Windows (Git Bash / PowerShell)
source .venv/Scripts/activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Миграции базы данных

```bash
python manage.py migrate
```

### 3. Начальные справочники (опционально)

```bash
python manage.py seed_dictionaries
```

Будут созданы:

- статусы: Бизнес, Личное, Налог
- типы: Пополнение, Списание
- категории и подкатегории из примера ТЗ

### 4. Суперпользователь (для админки)

```bash
python manage.py createsuperuser
```

### 5. Запуск сервера

```bash
python manage.py runserver
```

Откройте в браузере:

- UI: http://127.0.0.1:8000/
- Справочники: http://127.0.0.1:8000/dictionaries/
- API: http://127.0.0.1:8000/api/
- Админка: http://127.0.0.1:8000/admin/

## Структура проекта

```
config/           # настройки и корневые URL
cashflow/         # записи ДДС (модели, формы, views, API)
dictionaries/     # справочники
templates/        # HTML-шаблоны
static/           # CSS/JS
```

## API (кратко)

| Метод | URL | Описание |
|-------|-----|----------|
| GET/POST | `/api/records/` | Список / создание записей |
| GET/PUT/PATCH/DELETE | `/api/records/{id}/` | Операции с записью |
| GET/POST | `/api/statuses/`, `/api/types/`, `/api/categories/`, `/api/subcategories/` | Справочники |
| GET | `/api/options/categories/?transaction_type=` | Категории по типу |
| GET | `/api/options/subcategories/?category=` | Подкатегории по категории |

Фильтры записей: `date_from`, `date_to`, `status`, `transaction_type`, `category`, `subcategory`.

## Бизнес-правила

1. Категория должна относиться к выбранному типу.
2. Подкатегория должна относиться к выбранной категории.
3. Обязательны: сумма, тип, категория, подкатегория (а также дата и статус).
4. Сумма должна быть больше нуля.
5. Удаление справочника запрещено, если на него ссылаются связанные записи (`PROTECT`).
