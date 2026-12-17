# Zinnia demo image - Django 5.2 LTS on Python 3.12
# docker build -t zinnia . && docker run -p 8000:8000 \
#   -e DJANGO_SECRET_KEY=... -e ZINNIA_LOAD_DEMO=1 zinnia
FROM python:3.15-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 1. locked dependencies first (layer cached while the lock is unchanged)
COPY requirements/prod.txt requirements/prod.txt
COPY vendor/ vendor/
RUN pip install -r requirements/prod.txt

# 2. application
COPY pyproject.toml README.rst ./
COPY zinnia/ zinnia/
COPY demo/ demo/
COPY docker/entrypoint.sh /entrypoint.sh
RUN pip install --no-deps . \
 && useradd --create-home --uid 10001 zinnia \
 && mkdir -p /data /app/demo/static \
 && chown -R zinnia /data /app/demo/static

USER zinnia
ENV DJANGO_DB_PATH=/data/demo.db \
    DJANGO_MEDIA_ROOT=/data/media \
    DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/blog/')"
ENTRYPOINT ["/entrypoint.sh"]
