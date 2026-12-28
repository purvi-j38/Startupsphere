#!/bin/sh
set -eu

# Wait briefly for managed MySQL cold starts (e.g. TiDB Cloud Serverless)
python - <<'PY'
import os
import time
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "startupsphere.settings")
django.setup()
from django.db import connection

max_attempts = int(os.getenv("DB_WAIT_ATTEMPTS", "10"))
delay = float(os.getenv("DB_WAIT_DELAY_SECONDS", "3"))

for attempt in range(1, max_attempts + 1):
    try:
        connection.ensure_connection()
        print(f"Database connected on attempt {attempt}/{max_attempts}.", flush=True)
        break
    except Exception as exc:
        print(f"DB wait {attempt}/{max_attempts}: {exc.__class__.__name__}", flush=True)
        if attempt == max_attempts:
            raise
        time.sleep(delay)
PY

python manage.py migrate --noinput

# Single worker keeps NLP models warm in RAM; 4 threads serve concurrent requests.
exec gunicorn startupsphere.wsgi:application \
    --bind "0.0.0.0:${PORT:-7860}" \
    --workers 1 \
    --threads 4 \
    --timeout 120 \
    --graceful-timeout 30 \
    --access-logfile - \
    --error-logfile -
