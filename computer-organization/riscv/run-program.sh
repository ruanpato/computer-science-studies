#!/bin/sh
# Runs one program of programs/ in RARS, without its window, together with the routines of lib/. The
# program reads standard input, and the exit status is the program's.
#
#   sh run-program.sh <program>     for example: sh run-program.sh sort
#   sh run-program.sh               lists the programs
#
# RARS writes its own messages on standard error; the script drops the one that says the program ended
# and passes any other on, after the output of the program.
set -u
cd "$(dirname "$0")"

describe() {
    case "$1" in
        minimum) echo "the smallest value of an array and the index where it first appears" ;;
        swap) echo "an array before and after two of its positions are swapped" ;;
        sort) echo "an array sorted by selection, built on minimum and swap" ;;
        factorial) echo "n! by a recursive routine, for n from 0 to 12" ;;
        fibonacci) echo "fib(n) by a doubly recursive routine, and how many calls it took" ;;
        multiply) echo "a product by shifts and adds, one line per addition" ;;
        times_table) echo "the times table of a number, from 1 to 10" ;;
        triangle) echo "Floyd's triangle with up to 20 rows" ;;
        *) return 1 ;;
    esac
}

list() {
    echo "Programs:"
    for file in programs/*.s; do
        name=$(basename "$file" .s)
        printf '  %-12s %s\n' "$name" "$(describe "$name")"
    done
    echo
    echo "Run one with: ./run computer-organization/riscv run <program>"
}

if [ $# -eq 0 ] || [ "$1" = --help ] || [ "$1" = -h ]; then
    list
    exit 0
fi
if [ ! -f "programs/$1.s" ]; then
    echo "There is no program named '$1'." >&2
    list >&2
    exit 2
fi

messages=$(mktemp)
trap 'rm -f "$messages"' EXIT
# ae2: exit status 2 when the program does not assemble; se3: 3 when it stops with a runtime error;
# me: RARS messages on standard error.
rars ae2 se3 me "programs/$1.s" lib/*.s 2>"$messages"
status=$?
grep -v -x -e '' -e 'Program terminated by calling exit' "$messages" >&2
exit "$status"
