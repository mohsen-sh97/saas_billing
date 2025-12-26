#!/usr/bin/env sh
set -e

echo "Waiting for Postgres at ${DB_HOST}:${DB_PORT}..."
python - <<'PY'
import os, time
import psycopg

host = os.getenv("DB_HOST", "db")
port = os.getenv("DB_PORT", "5432")
db   = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
pwd  = os.getenv("DB_PASSWORD")

for i in range(60):
    try:
        conn = psycopg.connect(
            host=host, port=port, dbname=db, user=user, password=pwd,
            connect_timeout=2
        )
        conn.close()
        print("Postgres is ready.")
        break
    except Exception:
        time.sleep(1)
else:
    raise SystemExit("Postgres not ready after 60s")
PY

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static..."
python manage.py collectstatic --noinput || true

echo "Starting Gunicorn..."
exec gunicorn saas_billing.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 4
