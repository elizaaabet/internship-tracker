# Развёртывание через systemctl

Нужен Linux с systemd, например Ubuntu в виртуальной машине или отдельный сервер. На macOS systemctl штатно отсутствует. Команды ниже предназначены для Linux, а не для терминала Mac.

Предполагается право sudo, свободные локальные порты 8000 и 8080, доступ к GitHub, совместимые Python и Node.js. На Mac локальная сборка проверена с Python 3.13.6 и Node.js 24.5.0. Linux-окружение нужно проверить отдельно. Данный сервис не имеет регистрации и авторизации, поэтому оба процесса привязаны к loopback, и доступ из сети не открывается.

## 1. Подготовка сервера

```bash
sudo apt update
sudo apt install -y git python3 python3-venv nginx
python3 --version
node --version
npm --version
```

Если Node.js не установлен или версия несовместима с package.json, используйте согласованную с администратором версию Node.js либо перенесите уже собранный frontend/dist с Mac.

## 2. Загрузка репозитория

Сначала отправьте последнюю версию проекта вместе с каталогом deploy на GitHub.

На Linux для новой установки:

```bash
sudo useradd --system --create-home --shell /usr/sbin/nologin tracker
sudo install -d -o tracker -g tracker -m 755 /opt/internship-tracker
sudo -u tracker -H git clone https://github.com/elizaaabet/internship-tracker.git /opt/internship-tracker
```

Если пользователя или каталоги создали ранее, не повторяйте создание: проверьте права и обновите существующую копию репозитория. Приватный репозиторий требует авторизованного доступа — не храните токены в исходном коде и командной истории.

## 3. Backend

```bash
cd /opt/internship-tracker/backend
sudo -u tracker -H python3 -m venv .venv
sudo -u tracker -H .venv/bin/python -m pip install -r requirements.txt
sudo -u tracker -H .venv/bin/python -m alembic upgrade head
sudo -u tracker -H .venv/bin/python -m pytest -v
```

Миграции создают или обновляют локальную SQLite до запуска FastAPI. Владелец каталога backend — tracker.

## 4. Сборка Frontend

Если на Linux установлен совместимый Node.js:

```bash
cd /opt/internship-tracker/frontend
sudo -u tracker -H npm ci
sudo -u tracker -H npm run build
```

Иначе соберите frontend/dist на Mac и передайте только эту папку в /opt/internship-tracker/frontend/dist через доступный администратору способ переноса файлов. Nginx должен иметь право чтения статической сборки, а каталоги на пути к ней должны быть доступны для прохода.

## 5. Установка systemd-службы

```bash
cd /opt/internship-tracker
sudo install -m 644 deploy/internship-tracker.service /etc/systemd/system/internship-tracker.service
sudo systemctl daemon-reload
sudo systemctl enable --now internship-tracker
sudo systemctl status internship-tracker --no-pager
curl http://127.0.0.1:8000/health
```

Ожидаемый ответ health: `{"status":"ok"}`. Служба запускает Uvicorn без reload, от отдельного непривилегированного пользователя tracker. Она автоматически запускается после загрузки Linux. Просмотр логов:

```bash
sudo journalctl -u internship-tracker -n 50 --no-pager
```

## 6. Nginx

```bash
cd /opt/internship-tracker
sudo install -m 644 deploy/nginx.conf /etc/nginx/sites-available/internship-tracker
sudo ln -sfn /etc/nginx/sites-available/internship-tracker /etc/nginx/sites-enabled/internship-tracker
sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx
curl http://127.0.0.1:8080/api/health
```

Nginx отдаёт production-сборку React на http://127.0.0.1:8080/ и перенаправляет /api/ на FastAPI, удаляя префикс.

Если Linux работает на удалённом сервере с SSH-доступом, для просмотра с Mac откройте локальный SSH-туннель в отдельном терминале Mac (замените username и SERVER_IP на выданные параметры):

```bash
ssh -N -L 8080:127.0.0.1:8080 username@SERVER_IP
```

Затем откройте http://localhost:8080/ на Mac. Это не требует открытия портов приложения для всех пользователей сети. Если сервер университета имеет собственные правила, согласуйте с администратором порт и доступ.

## 7. Демонстрация systemctl

На Linux:

```bash
sudo systemctl status internship-tracker --no-pager
sudo systemctl restart internship-tracker
sudo systemctl is-active internship-tracker
sudo systemctl is-enabled internship-tracker
curl http://127.0.0.1:8080/api/health
```

При необходимости остановить или запустить службу вручную:

```bash
sudo systemctl stop internship-tracker
sudo systemctl start internship-tracker
```

Для проекта с существующей базой сохраняйте резервную копию SQLite перед обновлениями структуры. Миграции Alembic запускаются отдельной командой перед стартом службы.

Конфигурация является подготовленной инструкцией. Факт реального развёртывания должен быть подтверждён выводом systemctl и проверкой интерфейса в выбранном Linux-окружении.


## 8. Обновление с v1.1 на v1.2

Соберите frontend на Mac, сохраните исходники в GitHub и перенесите архив сборки на Linux, как ранее. Перед изменением базы остановите службу. Не удаляйте существующую SQLite.

На Linux (команды выполнять последовательно и остановиться при любой ошибке):

```bash
cd /opt/internship-tracker
sudo -u tracker -H git pull --ff-only
sudo systemctl stop internship-tracker
sudo install -d -m 700 /var/backups/internship-tracker
sudo cp -p backend/internship_tracker.db "/var/backups/internship-tracker/tracker-$(date +%Y%m%d-%H%M%S).db"
cd backend
sudo -u tracker -H .venv/bin/python -m alembic upgrade head
sudo -u tracker -H .venv/bin/python -m pytest -q
sudo systemctl start internship-tracker
sudo systemctl status internship-tracker --no-pager
curl http://127.0.0.1:8000/analytics/
```

Перенесите новую сборку `frontend/dist` и проверьте интерфейс. Не открывайте порт для доступа из Интернета: версия 1.2 ещё однопользовательская, без авторизации. Если миграция завершилась ошибкой, сохраните резервную копию, не удаляйте данные и разберите сообщение об ошибке перед повторным запуском.


## 9. Обновление структуры и логирования

После установки изменений из GitHub достаточно перезапустить backend:

```bash
cd /opt/internship-tracker
sudo -u tracker -H git pull --ff-only
sudo systemctl restart internship-tracker
sudo systemctl is-active internship-tracker
curl --retry 5 --retry-connrefused --retry-delay 1 -fsS http://127.0.0.1:8080/api/health
sudo journalctl -u internship-tracker -n 30 --no-pager
```

Схема базы не менялась, повторная миграция и сборка frontend не нужны. По умолчанию используется прежний файл базы в backend. Создавать .env необязательно; если нужен другой путь, задайте `TRACKER_DATABASE_URL` в backend/.env (одинаковый для приложения и Alembic). Все библиотеки, необходимые для новых настроек, уже входят в requirements.txt. Не размещайте приложение публично без дополнительных мер защиты.
