#!/bin/sh
# Creates the database of the web service again, loads database.sql into it, then each SQL file named, and
# gives every user the password local-only. Run it in the services network; the variables DB_HOST, DB_NAME,
# DB_USER and DB_PASSWORD name another server. The files are read from the folder of the work.
#
#   sh tests/load.sh                    # the schema and the sample rows of database.sql
#   sh tests/load.sh sample-data.sql    # and the fictitious clients, animals and appointments
set -u
cd "$(dirname "$0")/.."
name=${DB_NAME:-study}
export MYSQL_PWD="${DB_PASSWORD:-study-local-only}"
db() { mariadb --host="${DB_HOST:-web-db}" --user="${DB_USER:-study}" "$@"; }
db -e "DROP DATABASE IF EXISTS $name; CREATE DATABASE $name" || exit 1
db "$name" < database.sql || { echo "database.sql did not load into $name." >&2; exit 1; }
for file in "$@"; do
    db "$name" < "$file" || { echo "$file did not load into $name." >&2; exit 1; }
done
db "$name" < tests/test-passwords.sql || exit 1
