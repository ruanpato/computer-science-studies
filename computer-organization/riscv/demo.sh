#!/bin/sh
# A scripted session: runs each program with a recorded input, says what the step shows, and ends with
# the table of instruction counts. It needs no input and stops with an error when a step fails.
#
#   sh demo.sh [--no-color]       colours are also off when NO_COLOR is set
set -u
cd "$(dirname "$0")"
mkdir -p build

bold='' dim='' reset=''
if [ "${1:-}" != --no-color ] && [ -z "${NO_COLOR:-}" ]; then
    bold=$(printf '\033[1m') dim=$(printf '\033[2m') reset=$(printf '\033[0m')
fi

step=0
show() { # case, expected status, what the step shows
    step=$((step + 1))
    printf '\n%s%d. %s%s\n' "$bold" "$step" "$3" "$reset"
    printf '%s   $ ./run computer-organization/riscv run %s    input: %s%s\n' \
        "$dim" "${1%%.*}" "$(tr '\n' ' ' <"tests/input/$1.in")" "$reset"
    sh run-program.sh "${1%%.*}" <"tests/input/$1.in" >build/demo.txt 2>&1
    status=$?
    sed 's/^/   /' build/demo.txt
    if [ "$status" -ne "$2" ]; then
        echo "The step ended with exit status $status, not $2." >&2
        exit 1
    fi
    [ "$2" -eq 0 ] || printf '   %s(exit status %d, as expected)%s\n' "$dim" "$status" "$reset"
}

printf '%sRISC-V assembly exercises, run in RARS%s\n' "$bold" "$reset"
echo "Each program types its own first line; the numbers after it are the input, one per line."

show minimum.example 0 \
    "Six cakes of the village bake-off, in grams: the lightest one weighs 275, and there are two of them."
show swap.example 0 \
    "Five racing pigeons, by ring number: the judges swap the first and the last of the line."
show sort.example 0 \
    "Eggs laid this week by the twelve hens of the farm league, sorted by selection."
show factorial.example 0 \
    "Five cats and five cushions: 5! = 120 ways to seat them, through five nested calls."
show fibonacci.example 0 \
    "Rabbit pairs after ten months: fib(10) = 55, and the two recursive calls make 177 calls in all."
show fibonacci.negative 1 \
    "A negative month is refused: the program says what it expected and ends with exit status 1."
show multiply.example 0 \
    "A baker's dozen times eleven, without a multiply instruction: one addition per bit of 11 that is 1."
show multiply.negative-a 0 \
    "Minus seven times six: the same additions work for a negative a, in two's complement."
show times_table.example 0 \
    "The times table of 7, with the products padded to the width of 70."
show triangle.example 0 \
    "Five rows of Floyd's triangle: row r holds the next r numbers."

step=$((step + 1))
printf '\n%s%d. What each example costs, counted from its memory trace (build/traces/)%s\n' "$bold" "$step" "$reset"
[ -s build/counts.txt ] || sh traces.sh >/dev/null || exit 1
sed 's/^/   /' build/counts.txt
echo
echo "Every step ran as expected."
