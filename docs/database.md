# База данных

SQLite хранит четыре модели. Структура определяется SQLAlchemy. При запуске FastAPI недостающие таблицы создаются вызовом `Base.metadata.create_all`, без удаления существующих записей.

## ER-диаграмма

```mermaid
erDiagram
    COMPANIES ||--o{ APPLICATIONS : contains
    APPLICATIONS ||--o{ INTERVIEWS : schedules
    APPLICATIONS ||--o{ STATUS_HISTORY : records

    COMPANIES {
        int id PK
        string name UK
        string website
        string industry
        text description
        datetime created_at
    }
    APPLICATIONS {
        int id PK
        int company_id FK
        string title
        text description
        string location
        string job_url
        string employment_type
        int salary_min
        int salary_max
        string currency
        string status
        datetime applied_at
        datetime deadline
        datetime created_at
    }
    INTERVIEWS {
        int id PK
        int application_id FK
        datetime scheduled_at
        string stage
        string outcome
        string meeting_link
        text notes
        datetime created_at
    }
    STATUS_HISTORY {
        int id PK
        int application_id FK
        string old_status
        string new_status
        datetime changed_at
        text comment
    }
```

| Таблица | Назначение |
| --- | --- |
| companies | Справочник работодателей. Имя компании уникально. |
| applications | Вакансии, отклики, зарплатные вилки, ссылки, текущие статусы и даты. |
| interviews | Собеседования, этапы, результаты, ссылки и заметки. |
| status_history | История переходов между статусами откликов. |

В модели Application заданы ORM-связи с интервью и историей с каскадом all, delete-orphan. Поэтому при удалении заявки через сервис удаляются связанные записи. У компании также задан каскад для заявок, однако отдельный HTTP-маршрут удаления компании в текущей версии отсутствует.

## Ограничения

SQLite используется для компактной однопользовательской версии. Тесты работают с отдельной базой в памяти. Автоматическое создание таблиц не заменяет миграции: изменение структуры уже созданной таблицы требует отдельной миграции. Система миграций, защита многопользовательских данных и резервное копирование не являются реализованными функциями учебной версии.
