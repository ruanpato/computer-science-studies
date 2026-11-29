#!/bin/sh
# Builds sleeping_barber.c with the Makefile, runs it and compares what it prints with tests/expected/.
# Who sits and who leaves depends on the random service times: the checks count the kinds of line.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
export TERM="${TERM:-dumb}"
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# The warnings of a program, without their line numbers, so that a change of layout does not show.
build() { # program
    make -s -B "build/$1" > /dev/null 2> "build/$1.log"
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "build/$1.log"
    echo "exit $status"
}

check build-sleeping_barber "builds with gcc -Wall -Wextra -Wpedantic" build sleeping_barber
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror sleeping_barber.c

barber() { # arguments...
    timeout 60 build/sleeping_barber "$@" > build/sleeping_barber.out; status=$?
    sat=$(grep -c 'is waiting\.' build/sleeping_barber.out)
    left=$(grep -c 'A Customer left\.' build/sleeping_barber.out)
    served=$(grep -c 'Customer was served\.' build/sleeping_barber.out)
    reported=$(sed -n 's/^Number of customers that were forced to leave: //p' build/sleeping_barber.out)
    echo "customers who sat or left: $((sat + left))"
    [ "$served" -eq "$sat" ] && echo "every customer who sat was served" || echo "$sat sat and $served were served"
    [ "$reported" = "$left" ] && echo "the count of those who left matches" || echo "$left left, $reported reported"
    grep -o "^Average customers' waiting time: " build/sleeping_barber.out
    echo "exit $status"
}
check barber "four chairs and ten customers: each customer sits and is served, or leaves" barber 4 10
check barber-helgrind "four chairs and ten customers share the counters without a data race, under Helgrind" sh -c '
    valgrind --tool=helgrind --log-file=build/barber.helgrind build/sleeping_barber 4 10 > /dev/null
    echo "$(grep -c "Possible data race" build/barber.helgrind) possible data races"'
check barber-same-count "as many chairs as customers" sh -c 'build/sleeping_barber 5 5; echo "exit $?"'
check barber-one-argument "only the number of chairs: the program says which arguments it needs" sh -c '
    build/sleeping_barber 4 2> /dev/null; echo "exit $?"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
