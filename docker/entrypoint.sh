#!/usr/bin/env sh
# Start the Zinnia demo: migrate, collect static files, optionally load the
# demo content, then run gunicorn. Fails fast on any error.
set -eu
cd "${APP_DIR:-/app}"
python demo/manage.py migrate --noinput
python demo/manage.py collectstatic --noinput -v0
if [ "${ZINNIA_LOAD_DEMO:-0}" = "1" ]; then
  # the helloworld fixture belongs to the user with pk=1
  python demo/manage.py shell -c "from django.contrib.auth.models import User; User.objects.get_or_create(pk=1, defaults={'username': 'admin'})"
  python demo/manage.py loaddata helloworld
fi
exec gunicorn demo.wsgi:application --bind 0.0.0.0:8000 \
  --workers "${GUNICORN_WORKERS:-2}" --access-logfile -
