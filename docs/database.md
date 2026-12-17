# База данных

SQLite хранит четыре модели. Структура определяется SQLAlchemy. Схема создаётся и обновляется Alembic; при запуске FastAPI также создаются недостающие таблицы. Alembic хранит номер версии в служебной таблице `alembic_version`.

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
        string priority
        boolean is_favorite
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

В модели Application заданы ORM-связи с интервью и историей с каскадом all, delete-orphan. Поэтому при удалении заявки через сервис удаляются связанные записи. Удаление компании с вакансиями запрещено сервисом; внешние ключи SQLite включены. После удаления или переноса всех связанных вакансий компанию можно удалить.

## Ограничения

SQLite используется для компактной однопользовательской версии. Тесты работают с отдельной базой в памяти. Автоматическое создание таблиц не заменяет миграции: изменение структуры уже созданной таблицы требует отдельной миграции. Миграции реализованы: `0001_baseline` регистрирует исходную схему, `0002_preferences` добавляет `priority` (medium по умолчанию) и `is_favorite` (false). Перед обновлением рабочей базы необходимо создать резервную копию. Разграничение многопользовательских данных пока не реализовано.
