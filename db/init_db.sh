#!/bin/bash
# Скрипт создания базы данных и наполнения её тестовыми данными.
# Использование: ./init_db.sh [имя_пользователя] [имя_базы]
#
# По умолчанию: пользователь postgres, база equipment_db

set -e

DB_USER="${1:-postgres}"
DB_NAME="${2:-equipment_db}"

echo ">> Создаю базу данных '$DB_NAME' (если ещё не существует)..."
psql -U "$DB_USER" -h localhost -tc "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'" | grep -q 1 || \
    psql -U "$DB_USER" -h localhost -c "CREATE DATABASE $DB_NAME"

echo ">> Применяю схему (schema.sql)..."
psql -U "$DB_USER" -h localhost -d "$DB_NAME" -f schema.sql

echo ">> Загружаю тестовые данные (seed.sql)..."
psql -U "$DB_USER" -h localhost -d "$DB_NAME" -f seed.sql

echo ">> Готово! База данных '$DB_NAME' создана и наполнена данными."
