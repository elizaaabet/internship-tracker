# Internship Tracker

Веб-приложение для персонального учёта стажировок, вакансий, откликов и собеседований.

## Назначение

Приложение позволяет хранить карьерные возможности в одном месте, отслеживать этапы отбора и планировать интервью.

### Функциональность

- создание и просмотр компаний, защита от одинаковых названий;
- создание, редактирование, удаление и просмотр вакансий;
- поиск по должности и компании, фильтрация по статусу;
- изменение статуса отклика с сохранением предыдущего и нового статуса, времени изменения и комментария;
- создание, редактирование, просмотр и удаление собеседований;
- Dashboard с количеством вакансий, компаний, интервью и офферов, распределением по текущим статусам и ближайшими собеседованиями;
- Kanban-доска с перетаскиванием карточек и сохранением истории изменения статуса;
- планер дедлайнов откликов и интервью, предупреждения о просрочке и событиях в ближайшие 24 часа.

Это однопользовательская учебная версия. Авторизация, импорт вакансий с внешних сайтов и уведомления не реализованы. Не размещайте приложение без дополнительных мер защиты в открытом Интернете.

## Технологии

| Уровень | Технологии |
| --- | --- |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| База данных | SQLite |
| Frontend | React, JavaScript, Vite, CSS |
| Тестирование | pytest, FastAPI TestClient |
| Развёртывание | Linux, systemd, Nginx |

## Структура проекта

```text
internship-tracker/
├── backend/
│   ├── app/
│   │   ├── api/          # HTTP-маршруты
│   │   ├── database/     # SQLAlchemy, сессии, подключение
│   │   ├── models/       # ORM-модели
│   │   ├── schemas/      # Pydantic-схемы
│   │   ├── services/     # Бизнес-логика
│   │   └── main.py      # FastAPI и создание таблиц
│   ├── tests/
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
python -m uvicorn app.main:app --reload
```

Сервер доступен на http://127.0.0.1:8000, Swagger — на http://127.0.0.1:8000/docs.

При запуске создаются недостающие таблицы в локальной SQLite. База хранится в `backend/internship_tracker.db` при запуске из папки backend.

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
python -m pytest -v
```

В папке frontend:

```bash
node --test tests/planning.test.mjs
npm run build
```

Результат сборки: `frontend/dist`. Локальные зависимости, тестовая база и файлы сборки не включаются в Git.

## Развёртывание через systemctl

Инструкция для Linux: [docs/deployment.md](docs/deployment.md).
Файлы конфигурации: [deploy/internship-tracker.service](deploy/internship-tracker.service) и [deploy/nginx.conf](deploy/nginx.conf).

## Документация

- [Kanban и планирование](docs/planning.md)
- [Архитектура и ООП](docs/architecture.md)
- [База данных и ER-диаграмма](docs/database.md)
- [HTTP API](docs/api.md)
- [Тестирование](docs/testing.md)
- [Развёртывание](docs/deployment.md)
