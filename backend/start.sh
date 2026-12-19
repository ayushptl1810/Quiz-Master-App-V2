#!/bin/sh
# single container: worker+beat share the reports/ disk with web. ponytail: split services if scaling.
celery -A tasks.celery_app worker -B --loglevel=info --concurrency=1 &
exec gunicorn -w 1 -b 0.0.0.0:${PORT:-5000} app:app
