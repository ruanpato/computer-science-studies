#!/bin/sh
# Creates the database of the web service again, loads database.sql into it and gives the two users of the
# sample data the password local-only. Run it in the services network; the variables DB_HOST, DB_NAME,
# DB_USER and DB_PASSWORD name another server.
#
#   sh tests/load.sh
set -u
cd "$(dirname "$0")/.."
name=${DB_NAME:-study}
export MYSQL_PWD="${DB_PASSWORD:-study-local-only}"
db() { mariadb --host="${DB_HOST:-web-db}" --user="${DB_USER:-study}" "$@"; }
db -e "DROP DATABASE IF EXISTS $name; CREATE DATABASE $name" || exit 1
db "$name" < database.sql || { echo "database.sql did not load into $name." >&2; exit 1; }
db "$name" < tests/test-passwords.sql || exit 1
