#!/bin/sh
# A scripted session: the model, the dependencies, the normal forms and what goes wrong without them. It plays by
# itself, says what each step shows and stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
mkdir -p build
step=0

show() { # what the step shows, a line that it has to print, the arguments of the program
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$1"
    expected=$2
    shift 2
    status=0
    python -m store_model "$@" > build/demo-step.txt || status=$?
    cat build/demo-step.txt
    grep -qF -- "$expected" build/demo-step.txt || {
        echo "error: the step did not print: $expected" >&2
        exit 1
    }
    [ "$status" -eq 0 ] || exit "$status"
}

show "The diagrams of model.md are the tables that PostgreSQL has. Two keys are in the model and not in the schema." \
    "the model, mapped to tables, and the original schema: the same" diagram

show "What the columns of an address say about each other. Rows can be against a claim, and cannot prove it." \
    "two rows with city Mudville: Lower Nowhere; Upper Nowhere" dependencies address

show "The normal forms that follow from the claims: one table stops at 1NF, and another at 3NF." \
    "address         yes  yes  yes  no    BCNF" forms

show "The address is split on the postal code. Joined back, the rows are the same, and one dependency has no table left." \
    "no longer inside one table: {street, number, city, state} -> {postal_code}" decompose address

show "What goes wrong in tables that break the forms, in SQL, next to the decomposed ones." \
    "rows_about_boto" anomalies

printf '\nThe demo is over. The database %s stays for psql; the README says how to open it.\n' \
    "${STORE_MODEL_DATABASE:-store_model}"
