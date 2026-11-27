# The cases of the works of this area, read by tests/run-tests.sh and tests/load.sh. Each line of
# `cases <work>` is a case: its name, then the scripts to load in order; the last script runs the queries
# whose output the test compares with tests/<case>.expected.

# The second trigger exercise is only in the notes, whose exercises start with a // line: write it from its
# heading on, without those lines, to the file named as argument.
exercise_2() {
    sed -n '/^\/\/Exercise 2/,$p' triggers/trigger_exercises.txt | grep -v '^//' > "$1"
}

cases() { # work, file for the second exercise
    case $1 in
    store-schema)
        echo "schema store-schema/create_schema.sql tests/exercise_schema.sql"
        ;;
    triggers)
        echo "audit triggers/functions/audit-trigger/employee.sql triggers/functions/audit-trigger/trigger_func.sql" \
            "tests/exercise_audit.sql"
        echo "data tests/data_table.sql triggers/functions/salary-raise/update_n.sql" \
            "triggers/functions/salary-raise/update_salary.sql triggers/functions/salary-raise/function_trigger.sql" \
            "triggers/functions/salary-raise/trigger_func.sql tests/exercise_data.sql"
        echo "flights $2 tests/exercise_flights.sql"
        ;;
    esac
}

# The works with SQL scripts, in the order the tests run them.
SQL_WORKS="store-schema triggers"
