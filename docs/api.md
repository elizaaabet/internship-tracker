# HTTP API

Интерактивная документация OpenAPI доступна при работающем Backend по адресу http://127.0.0.1:8000/docs. В таблице приведены пути Backend без префикса `/api`; при запросах из Frontend Vite или Nginx удаляет этот префикс.

| Метод | Путь | Назначение | Успех |
| --- | --- | --- | --- |
| GET | / | Приветственное сообщение | 200 |
| GET | /health | Проверка сервера | 200 |
| GET | /companies/ | Список компаний | 200 |
| POST | /companies/ | Создание компании | 201 |
| GET | /companies/{company_id} | Компания по ID | 200 |
| GET | /applications/ | Список вакансий | 200 |
| POST | /applications/ | Создание вакансии | 201 |
| GET | /applications/{application_id} | Вакансия по ID | 200 |
| PUT | /applications/{application_id} | Полное обновление редактируемых полей | 200 |
| DELETE | /applications/{application_id} | Удаление вакансии | 204 |
| PATCH | /applications/{application_id}/status | Изменение статуса | 200 |
| GET | /applications/{application_id}/history | История статусов | 200 |
| GET | /interviews/ | Собеседования; необязательный query application_id | 200 |
| POST | /interviews/ | Добавление интервью | 201 |
| PUT | /interviews/{interview_id} | Редактирование интервью | 200 |
| DELETE | /interviews/{interview_id} | Удаление интервью | 204 |
| GET | /statistics/ | Агрегированная статистика | 200 |

Коды ошибок: 404 — объект не найден; 409 — имя компании уже имеется в базе; 422 — входные данные не прошли проверку Pydantic.

## Примеры запросов

Создание компании:
```json
{"name":"Example Company","industry":"Technology"}
```

Создание вакансии (company_id необходимо заменить действительным ID):
```json
{"company_id":1,"title":"Data Science Intern","status":"saved"}
```

Изменение статуса:
```json
{"status":"applied","comment":"Отправлено резюме"}
```

Создание собеседования (application_id необходимо заменить действительным ID):
```json
{"application_id":1,"scheduled_at":"2027-01-20T14:00:00","stage":"hr"}
```

Допустимые статусы: saved, applied, hr_screening, interview, offer, rejected, withdrawn.
Этапы интервью: hr, technical, final, other. Результаты: planned, passed, failed, cancelled.
