# Internship Tracker

Веб-приложение для персонального учёта стажировок, вакансий, откликов и собеседований.

## Назначение

Приложение позволяет хранить карьерные возможности в одном месте, отслеживать этапы отбора и планировать интервью.

### Функциональность

- создание, просмотр, редактирование и безопасное удаление компаний; защита от одинаковых названий;
- создание, редактирование, удаление и просмотр вакансий;
- поиск по должности и компании, фильтрация по статусу;
- изменение статуса отклика с сохранением предыдущего и нового статуса, времени изменения и комментария;
- создание, редактирование, просмотр и удаление собеседований;
- Dashboard с количеством вакансий, компаний, интервью и офферов, распределением по текущим статусам и ближайшими собеседованиями;
- Kanban-доска с перетаскиванием карточек и сохранением истории изменения статуса;
- планер дедлайнов откликов и интервью, предупреждения о просрочке и событиях в ближайшие 24 часа;
- избранное, приоритеты, фильтры, расширенная аналитика по истории откликов и экспорт в CSV;
- миграции Alembic и автоматическая проверка сборки и тестов через GitHub Actions.

Это однопользовательская учебная версия. Авторизация, импорт вакансий с внешних сайтов и уведомления не реализованы. Не размещайте приложение без дополнительных мер защиты в открытом Интернете.

## Технологии

| Уровень | Технологии |
| --- | --- |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| База данных | SQLite, Alembic |
| Frontend | React, JavaScript, Vite, CSS |
| Тестирование | pytest, FastAPI TestClient, pytest-cov, node:test, GitHub Actions |
| Развёртывание | Linux, systemd, Nginx |

## Структура проекта

```text
internship-tracker/
├── backend/
│   ├── app/
│   │   ├── api/          # HTTP-маршруты
│   │   ├── core/         # Настройки и логирование
│   │   ├── database/     # SQLAlchemy, сессии, подключение
│   │   ├── models/       # ORM-модели
│   │   ├── schemas/      # Pydantic-схемы
│   │   ├── services/     # Бизнес-логика
│   │   └── main.py      # FastAPI и создание таблиц
│   ├── tests/
│   ├── migrations/      # Alembic
│   ├── .env.example     # Пример необязательной конфигурации
│   ├── alembic.ini
│   ├── requirements-dev.txt
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── services/api.js
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── docs/
├── deploy/
└── README.md
```

## Локальный запуск

Требуются Python и Node.js с npm. Разработка и тесты проводились на macOS с Python 3.13.6 и Node.js 24.5.0. Для воспроизводимости рекомендуются совместимые версии этих инструментов.

### Backend

Из корня репозитория:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Сервер доступен на http://127.0.0.1:8000, Swagger — на http://127.0.0.1:8000/docs.

Миграции создают или обновляют схему SQLite. Перед обновлением имеющейся базы сделайте резервную копию (см. [развёртывание](docs/deployment.md#8-обновление-с-v11-на-v12)). По умолчанию база хранится в `backend/internship_tracker.db`, независимо от рабочего каталога. Настройки читаются через Pydantic Settings (см. [конфигурацию](docs/architecture.md#конфигурация-и-логирование)).

### Frontend

Во втором терминале, из корня репозитория:

```bash
cd frontend
npm ci
npm run dev
```

Откройте адрес, указанный Vite (обычно http://localhost:5173). Запросы к `/api` проксируются на FastAPI.

### Тестирование и сборка

В папке backend с активным виртуальным окружением:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v --cov=app --cov-report=term-missing --cov-report=html
```

HTML-отчёт покрытия: `backend/htmlcov/index.html`. Тесты не используют рабочую SQLite-базу.

В папке frontend:

```bash
node --test tests/*.test.mjs
npm run build
```

Результат сборки: `frontend/dist`. Локальные зависимости, тестовая база и файлы сборки не включаются в Git.

## Развёртывание через systemctl

Инструкция для Linux: [docs/deployment.md](docs/deployment.md).
Файлы конфигурации: [deploy/internship-tracker.service](deploy/internship-tracker.service) и [deploy/nginx.conf](deploy/nginx.conf).

## Документация

- [Аналитика, приоритеты и экспорт (v1.2)](docs/features-v1.2.md)
- [Kanban и планирование](docs/planning.md)
- [Архитектура и ООП](docs/architecture.md)
- [База данных и ER-диаграмма](docs/database.md)
- [HTTP API](docs/api.md)
- [Тестирование](docs/testing.md)
- [Развёртывание](docs/deployment.md)
