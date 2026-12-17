#!/bin/sh
set -eu

mkdir -p /data
python -m alembic upgrade head
exec python -m uvicorn app.cloud:app --host 0.0.0.0 --port "${PORT:-8080}" --workers 1
