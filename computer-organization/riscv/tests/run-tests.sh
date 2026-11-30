#!/bin/sh
# Runs the RISC-V programs in RARS, without its window, and compares what they print with tests/expected/:
# that no file uses an instruction outside RV32I; the unit tests of lib/, which also check the calling
# convention; each case of tests/cases.txt; and the table of build/counts.txt, which traces.sh takes from
# the memory traces of the examples. ./run builds the traces before the tests.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build/out
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" >"build/out/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/out/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/out/$name.txt" >build/diff.txt; then
        passed=$((passed + 1))
        echo "ok      $name: $desc"
    else
        failed=$((failed + 1))
        echo "FAILED  $name: $desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

run_case() { # case: the program reads tests/input/<case>.in; a status other than 0 ends the output
    sh run-program.sh "${1%%.*}" <"tests/input/$1.in"
    status=$?
    [ "$status" -eq 0 ] || echo "(exit status $status)"
}

# The M extension adds mul, mulh, mulhsu, mulhu, div, divu, rem and remu; F and D add the f* instructions.
check rv32i "the programs use only instructions of RV32I and its pseudo-instructions" sh -c '
    grep -n -E "^[[:space:]]*([a-z_]+:)?[[:space:]]*(mul|mulh|mulhsu|mulhu|div|divu|rem|remu|f[a-z.]+)[[:space:]]" \
        lib/*.s programs/*.s tests/*.s || echo "none outside RV32I"'
check unit-tests "each routine of lib/ returns what it should and keeps s0 to s11 and sp" sh -c '
    rars ae2 se3 me tests/unit_tests.s lib/*.s 2>build/unit-tests.err
    status=$?
    grep -v -x -e "" -e "Program terminated by calling exit" build/unit-tests.err
    [ "$status" -eq 0 ] || echo "(exit status $status)"'

grep -v -e '^#' -e '^$' tests/cases.txt >build/cases.txt
while read -r case desc; do
    check "$case" "$desc" run_case "$case" </dev/null
done <build/cases.txt

check counts "instructions, data reads and writes and stack of each example, from its trace" cat build/counts.txt

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
