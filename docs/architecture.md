# Архитектура и объектно-ориентированное программирование

## Общая схема

```mermaid
flowchart TD
    Browser[Браузер пользователя] --> React[React: страницы, формы, статистика]
    React --> Client[Модуль api.js]
    Client --> Proxy[Vite или Nginx: /api]
    Proxy --> API[FastAPI: HTTP-маршруты]
    API --> Schemas[Pydantic: валидация]
    API --> Services[Классы бизнес-логики]
    Services --> ORM[SQLAlchemy: ORM и сессии]
    ORM --> Database[(SQLite)]
```

Frontend получает данные только через HTTP API. В локальной разработке Vite удаляет префикс `/api` и передаёт запрос FastAPI; при развёртывании эту функцию выполняет Nginx. Pydantic проверяет входные данные. API-маршруты вызывают сервисы, которые управляют моделями SQLAlchemy через сессию базы данных.

## UML-диаграмма классов

```mermaid
classDiagram
    class Base {
        <<SQLAlchemy>>
    }
    class Company {
        +int id
        +str name
        +str website
        +str industry
        +str description
        +datetime created_at
    }
    class Application {
        +int id
        +int company_id
        +str title
        +str description
        +str location
        +str job_url
        +str employment_type
        +int salary_min
        +int salary_max
        +str currency
        +ApplicationStatus status
        +ApplicationPriority priority
        +bool is_favorite
        +datetime applied_at
        +datetime deadline
        +datetime created_at
    }
    class Interview {
        +int id
        +int application_id
        +datetime scheduled_at
        +InterviewStage stage
        +InterviewOutcome outcome
        +str meeting_link
        +str notes
    }
    class StatusHistory {
        +int id
        +int application_id
        +ApplicationStatus old_status
        +ApplicationStatus new_status
        +datetime changed_at
        +str comment
    }
    class CompanyService {
        +create_company(data)
        +get_companies()
        +get_company(company_id)
        +update_company(company_id, data)
        +delete_company(company_id)
    }
    class ApplicationService {
        +create_application(data)
        +get_applications()
        +get_application(application_id)
        +update_application(application_id, data)
        +update_preferences(application_id, data)
        +delete_application(application_id)
        +update_status(application_id, new_status, comment)
        +get_status_history(application_id)
    }
    class InterviewService {
        +create_interview(data)
        +get_interviews(application_id)
        +update_interview(interview_id, data)
        +delete_interview(interview_id)
    }
    class StatisticsService {
        +get_statistics()
    }
    class AnalyticsService {
        +get_analytics()
    }
    class ExportService {
        +applications_csv()
    }
    Base <|-- Company
    Base <|-- Application
    Base <|-- Interview
    Base <|-- StatusHistory
    Company "1" --> "0..*" Application : applications
    Application "1" --> "0..*" Interview : interviews
    Application "1" --> "0..*" StatusHistory : status_history
    CompanyService ..> Company
    ApplicationService ..> Application
    ApplicationService ..> Company
    ApplicationService ..> StatusHistory
    InterviewService ..> Interview
    InterviewService ..> Application
    StatisticsService ..> Application
    StatisticsService ..> Company
    StatisticsService ..> Interview
    AnalyticsService ..> Application
    AnalyticsService ..> StatusHistory
    AnalyticsService ..> Interview
    ExportService ..> Application
    ExportService ..> Company
```

## Используемые принципы ООП

- **Наследование.** ORM-классы наследуются от Base. Схемы ApplicationCreate и ApplicationRead наследуют общие поля ApplicationUpdate. Аналогично организованы схемы собеседований.
- **Абстракция.** Сервисы предоставляют методы предметной области вместо прямого SQL во Frontend и HTTP-маршрутах.
- **Разделение ответственности.** Модели описывают данные, схемы отвечают за валидацию и формат ответа, сервисы — за операции с данными, маршруты — за HTTP.
- **Композиция и ассоциации.** Компания связана с заявками; заявка связана с интервью и историей статусов. Сервисы получают объект Session через конструктор, а методами используют его для доступа к данным.
- **Типизация состояния.** Enum ограничивают допустимые статусы и приоритеты заявки, этапы и результаты интервью.

В проекте не добавляются искусственные иерархии классов ради демонстрации наследования: архитектура основана на реально существующих классах и их ответственности.

## Пример бизнес-логики

При смене статуса отклика ApplicationService получает заявку, проверяет её существование, сравнивает старый и новый статус и добавляет запись StatusHistory. Изменение заявки и истории сохраняются одной транзакцией; при ошибке фиксации транзакция откатывается. Повторный выбор того же статуса не создаёт дублирующую запись.

При создании вакансии и интервью сервис проверяет наличие связанного объекта. При создании компании ограничение уникальности имени предотвращает повторное добавление записи.

AnalyticsService отдельно рассчитывает накопленную воронку по истории статусов и интервью, ExportService формирует CSV из модели и связанной компании. CompanyService запрещает удаление компании со связанными заявками.


## Конфигурация и логирование

- `app/core/config.py` — типизированный класс `Settings` на основе Pydantic Settings. Общий экземпляр `settings` используется FastAPI, SQLAlchemy и Alembic.
- По умолчанию используется файл `backend/internship_tracker.db`. Путь вычисляется относительно каталога backend, а не случайного текущего рабочего каталога.
- Конфигурация может быть переопределена через переменные окружения или необязательный файл `backend/.env`. Переменные окружения имеют приоритет над .env. Образец находится в `backend/.env.example`. Сам .env не включается в Git.
- Доступны `TRACKER_PROJECT_NAME`, `TRACKER_VERSION`, `TRACKER_DATABASE_URL` и `TRACKER_LOG_LEVEL`. Поддерживается файловая SQLite, как и в текущих миграциях.
- `app/core/logging.py` — HTTP middleware, который измеряет время обработки запросов. Используется стандартный модуль logging и логгер Uvicorn. Дополнительная запись содержит HTTP-метод, шаблон маршрута, статус ответа и длительность в миллисекундах, без тела запроса, query string или заголовков.
- В Linux журнал службы доступен командой `sudo journalctl -u internship-tracker -n 30 --no-pager`.

### Почему архитектура остаётся простой

Зависимость `get_db` внедряет сессию через `Depends`, а сервисы получают сессию в конструкторе. Обработка клиентских ошибок реализована через стандартные HTTPException и валидацию FastAPI/Pydantic. Собственные исключения, отдельный Repository-слой, асинхронный ORM, регистрация и версионирование путей API не требуются для текущего однопользовательского приложения. Версия OpenAPI сохраняется; старые HTTP-маршруты не изменены. Префикс /api обеспечивают Vite и Nginx.
