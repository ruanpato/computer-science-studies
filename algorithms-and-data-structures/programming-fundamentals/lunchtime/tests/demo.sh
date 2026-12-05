#!/bin/sh
# Runs the demo and the options of the command line, and compares what they print with the files next to this one.
set -eu
cd "$(dirname "$0")/.."
utf8=$(locale -a | grep -i -m1 -E '^(C|en_US)\.utf-?8$' || true)
memcheck=
command -v valgrind > /dev/null 2>&1 && memcheck="valgrind --quiet --error-exitcode=99"

passed=0
fail() { echo "FAILED  $1"; exit 1; }
compare() { # expected file, what it shows, command...
    expected=tests/$1 what=$2
    shift 2
    "$@" > build/demo.out 2>&1 < /dev/null || { tail -5 build/demo.out; fail "$what"; }
    diff -u "$expected" build/demo.out || fail "$what"
    passed=$((passed + 1))
}

if [ -n "$utf8" ]; then
    compare demo.expected "the demo plays two matches, and they end as they should" \
        env LC_ALL="$utf8" $memcheck build/lunchtime --demo
    compare demo-ascii.expected "--ascii draws the same screens with ASCII characters" \
        env LC_ALL="$utf8" build/lunchtime-checked --demo --ascii
fi
compare demo-ascii.expected "a locale without UTF-8 gets the ASCII screens" \
    env LC_ALL=C build/lunchtime-checked --demo
if LC_ALL=C grep -q '[^ -~]' build/demo.out; then fail "the ASCII demo has only ASCII characters"; fi

build/lunchtime --help | grep -q 'Usage: lunchtime' || fail "--help shows the usage"
status=0
message=$(build/lunchtime --dessert 2>&1) || status=$?
[ "$status" = 2 ] || fail "an option that does not exist ends with 2"
echo "$message" | grep -q -- "--dessert.*--help" || fail "the message names the wrong option and --help"
echo "demo: $((passed + 2)) runs passed."
