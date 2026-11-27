#!/bin/sh
# Loads each SQL script into a new, empty database of the postgres service, then compares what a few
# queries print with tests/<case>.expected. Run it from the folder of the work, in the services network.
# It drops and creates the databases test_<case>, and imarket2017, which the schema creates.
#
#   sh tests/run-tests.sh            # every case
#   sh tests/run-tests.sh --record   # write the .expected files from the current output
set -u

# The local, throwaway credentials of compose.yaml.
export PGHOST="${PGHOST:-postgres}" PGUSER="${PGUSER:-study}" PGPASSWORD="${PGPASSWORD:-study-local-only}"
export PGDATABASE="${PGDATABASE:-study}" PGOPTIONS="-c client_min_messages=warning"
record=no
[ "${1:-}" != --record ] || record=yes
failed=0
out=$(mktemp)
trap 'rm -f "$out" "$out.flights.sql"' EXIT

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

check() { : > "$out"; case_run "$@" || failed=$((failed + 1)); }

# The second exercise is only in the notes, whose comments start with //: load it from its heading on, without
# those lines.
sed -n '/^\/\/Atividade 2/,$p' triggers/Triggers.txt | grep -v '^//' > "$out.flights.sql"

check schema schema/scriptCriacao.sql tests/exercise-schema.sql
check auditoria triggers/functions/atividade1/empregado.sql triggers/functions/atividade1/triggerFunc.sql \
    tests/exercise-auditoria.sql
check dados tests/dados-table.sql triggers/functions/dados/atualizaN.sql \
    triggers/functions/dados/atualizasalario.plpgsql triggers/functions/dados/functionTrigger.sql \
    triggers/functions/dados/triggerFunc.sql tests/exercise-dados.sql
check flights "$out.flights.sql" tests/exercise-flights.sql

echo "-- the simulator"
if [ -x build/sgbd ] && build/sgbd; then echo "ok      build/sgbd ran and exited with 0"
else echo "FAILED  build/sgbd"; failed=$((failed + 1)); fi

[ "$failed" -eq 0 ] || { echo "$failed failed."; exit 1; }
echo "every script loaded on an empty database"
