#!/bin/sh
# Runs each program on recorded inputs and compares what it prints with the recorded output. For the
# program whose main class <Main> is in <folder>, each <folder>/tests/<Main>/<case>.in is an input and
# <folder>/tests/<Main>/<case>.expected the output it gives. Run it after build.sh.
#
# The programs run through test-support/TerminalInput.java, which hands the input over one line at a time,
# as a terminal does, and with the locale set to English (United States), so that numbers are read and
# written with a decimal point. Escape sequences that clear the screen are left out of the output. A
# program that stops with an error leaves the line "[exit status N]" at the end of its output, and the
# error message goes to the standard error, which is not compared.
#
#   sh run-tests.sh [<work>]             compare, for every work of the area or for one
#   sh run-tests.sh --record [<work>]    write the .expected files from the current programs
set -u
cd "$(dirname "$0")"
record=no scope=.
for arg in "$@"; do
    if [ "$arg" = --record ]; then record=yes; else scope=$arg; fi
done
passed=0 failed=0

mkdir -p build/test-support
javac -encoding UTF-8 -Xlint:all -Werror -d build/test-support test-support/TerminalInput.java || exit 1

inputs=$(find "$scope" -path ./build -prune -o -path '*/tests/*/*.in' -print | sed 's#^\./##' | LC_ALL=C sort)
for input in $inputs; do
    main_dir=${input%/*}
    main=${main_dir##*/}
    folder=${main_dir%/tests/*}
    expected=${input%.in}.expected
    name=$folder/$main/$(basename "$input" .in)
    status=0
    timeout 10 java -Dstdout.encoding=UTF-8 -Duser.language=en -Duser.country=US \
        -cp "build/$folder:build/test-support" TerminalInput "$main" \
        < "$input" > build/actual.raw 2> /dev/null || status=$?
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' build/actual.raw > build/actual.out
    [ "$status" -eq 0 ] || printf '[exit status %s]\n' "$status" >> build/actual.out
    if [ "$record" = yes ]; then
        cp build/actual.out "$expected"
    elif ! cmp -s "$expected" build/actual.out; then
        failed=$((failed + 1)); echo "FAILED  $name"
        diff -u "$expected" build/actual.out | head -30 | sed 's/^/        | /'
        continue
    fi
    passed=$((passed + 1)); echo "ok      $name"
done

echo
echo "$passed cases passed, $failed failed."
[ "$failed" -eq 0 ]
