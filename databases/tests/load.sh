#!/bin/sh
# Loads the SQL scripts of one work into a database of the postgres service named after it, runs the queries
# of its cases, which fire the triggers, and prints what they print. The database stays, to be explored with
# psql; loading again starts it over. Run it in the services network.
#
#   sh tests/load.sh <work>      for example: sh tests/load.sh triggers
set -u
cd "$(dirname "$0")/.."
. tests/cases.sh

case " $SQL_WORKS " in
*" ${1:-} "*) work=$1 ;;
*) echo "usage: sh tests/load.sh <work>, with <work> one of: $SQL_WORKS" >&2; exit 2 ;;
esac
export PGHOST="${PGHOST:-postgres}" PGUSER="${PGUSER:-study}" PGPASSWORD="${PGPASSWORD:-study-local-only}"
export PGDATABASE="${PGDATABASE:-study}" PGOPTIONS="-c client_min_messages=warning"
db=$(echo "$work" | tr - _)
tmp=$(mktemp)
trap 'rm -f "$tmp" "$tmp.exercise_2.sql"' EXIT
exercise_2 "$tmp.exercise_2.sql"

sql() { psql -X -q -v ON_ERROR_STOP=1 "$@"; }

sql -c "DROP DATABASE IF EXISTS $db" -c "DROP DATABASE IF EXISTS imarket2017" -c "CREATE DATABASE $db" || exit 1
cases "$work" "$tmp.exercise_2.sql" > "$tmp"
while read -r name files; do
    echo "-- $name"
    for f in $files; do
        sql -d "$db" -f "$f" < /dev/null || { echo "$f did not load into $db." >&2; exit 1; }
    done
done < "$tmp"
echo "Loaded $work into the database $db. From the root of the repository, while the service runs:"
echo "  docker compose --profile postgres exec postgres psql -U study $db"
echo "./run --stop-services stops PostgreSQL."
