#!/bin/sh
# Сборка на Vercel. Любая ошибка прерывает её, и новая версия не публикуется.
set -eu

: "${DATABASE_URL:?подключите базу Neon на вкладке Storage}"
: "${SECRET_KEY:?добавьте переменную в Settings - Environment Variables}"

# Без DATABASE_URL тесты идут во временной базе SQLite, а не в базе магазина.
env -u DATABASE_URL python manage.py test

# Neon рекомендует выполнять миграции через прямое подключение, а не через пул.
export DATABASE_URL="${DATABASE_URL_UNPOOLED:-$DATABASE_URL}"
python manage.py migrate --noinput
python manage.py loaddata products.yaml
