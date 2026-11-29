#!/bin/sh
# Loads the SQL scripts of each case into a new, empty database of the postgres service, then compares what
# its queries print with tests/<case>.expected. The cases are in tests/cases.sh. Run it in the services
# network. It drops and creates the databases test_<case>, and imarket2017, which the schema creates.
#
#   sh tests/run-tests.sh [<work>]            every case, or the cases of one work
#   sh tests/run-tests.sh --record [<work>]   write the .expected files from the current output
set -u
cd "$(dirname "$0")/.."
. tests/cases.sh

# The local, throwaway credentials of compose.yaml.
export PGHOST="${PGHOST:-postgres}" PGUSER="${PGUSER:-study}" PGPASSWORD="${PGPASSWORD:-study-local-only}"
export PGDATABASE="${PGDATABASE:-study}" PGOPTIONS="-c client_min_messages=warning"
record=no works=$SQL_WORKS
for arg in "$@"; do
    case $arg in
    --record) record=yes ;;
    *)
        case " $SQL_WORKS " in
        *" $arg "*) works=$arg ;;
        *) echo "usage: sh tests/run-tests.sh [--record] [<work>], with <work> one of: $SQL_WORKS" >&2; exit 2 ;;
        esac
        ;;
    esac
done
failed=0
out=$(mktemp)
trap 'rm -f "$out" "$out.exercise_2.sql"' EXIT
exercise_2 "$out.exercise_2.sql"

sql() { psql -X -q -v ON_ERROR_STOP=1 "$@"; }

case_run() { # name, script files... ; the last one is the exercise that prints
    name=$1; shift
    db="test_$name"
    sql -c "DROP DATABASE IF EXISTS $db" -c "DROP DATABASE IF EXISTS imarket2017" -c "CREATE DATABASE $db" || return 1
    ok=yes
    for f in "$@"; do
        sql -d "$db" -f "$f" > "$out.load" 2>&1 || { ok=no; echo "FAILED  $name: $f did not load"; sed 's/^/        | /' "$out.load"; break; }
        cat "$out.load" >> "$out"
    done
    sql -c "DROP DATABASE IF EXISTS $db" -c "DROP DATABASE IF EXISTS imarket2017" > /dev/null
    rm -f "$out.load"
    [ "$ok" = yes ] || return 1
    if [ "$record" = yes ]; then
        cp "$out" "tests/$name.expected"; echo "recorded tests/$name.expected"
    elif diff -u "tests/$name.expected" "$out" > "$out.diff"; then
        echo "ok      $name"
    else
        echo "FAILED  $name: the output differs from tests/$name.expected"; sed 's/^/        | /' "$out.diff"
        rm -f "$out.diff"; return 1
    fi
    rm -f "$out.diff"
}

for work in $works; do
    cases "$work" "$out.exercise_2.sql" > "$out.cases"
    while read -r line; do
        : > "$out"
        # shellcheck disable=SC2086 # the line holds the name and the files, split on spaces
        case_run $line < /dev/null || failed=$((failed + 1))
    done < "$out.cases"
    rm -f "$out.cases"
done

# Two sessions book the last three seats of flight 2 at the same time: the first holds its transaction open
# for two seconds after its booking, and the second books in that time. Then it prints the free seats of
# flight 2 and how many bookings it has.
concurrent_bookings() {
    name=flights-concurrent db=test_flights_concurrent
    sql -c "DROP DATABASE IF EXISTS $db" -c "CREATE DATABASE $db" || return 1
    sql -d "$db" -f "$out.exercise_2.sql" > /dev/null || return 1
    booking="INSERT INTO bookings VALUES (2, CURRENT_DATE, 3, 0)"
    sql -d "$db" -c "BEGIN" -c "$booking" -c "SELECT pg_sleep(2)" -c "COMMIT" > /dev/null &
    sleep 1
    sql -d "$db" -c "$booking" > /dev/null
    wait
    sql -d "$db" -c "SELECT num_flight, number_of_free_seats FROM available_flights WHERE num_flight = 2" \
        -c "SELECT count(*) AS bookings FROM bookings WHERE num_flight = 2" > "$out"
    sql -c "DROP DATABASE IF EXISTS $db" > /dev/null
    if [ "$record" = yes ]; then
        cp "$out" "tests/$name.expected"; echo "recorded tests/$name.expected"
    elif diff -u "tests/$name.expected" "$out" > "$out.diff"; then
        echo "ok      $name"
    else
        echo "FAILED  $name: the output differs from tests/$name.expected"; sed 's/^/        | /' "$out.diff"
        rm -f "$out.diff"; return 1
    fi
    rm -f "$out.diff"
}
case " $works " in
*" triggers "*) concurrent_bookings < /dev/null || failed=$((failed + 1)) ;;
esac

[ "$failed" -eq 0 ] || { echo "$failed failed."; exit 1; }
echo "every script loaded on an empty database"
