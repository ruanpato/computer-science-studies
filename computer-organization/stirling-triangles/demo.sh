#!/bin/sh
# A scripted session: runs the programs with recorded inputs, says what each step shows, and ends with the
# table of instructions, stack and calls. It needs no input and stops with an error when a step fails.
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
title() { # what the step shows
    step=$((step + 1))
    printf '\n%s%d. %s%s\n' "$bold" "$step" "$1" "$reset"
}

show() { # case, expected status, what the step shows
    title "$3"
    printf '%s   $ ./run computer-organization/stirling-triangles run %s    input: %s%s\n' \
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

printf '%sStirling number triangles, in RISC-V assembly run in RARS%s\n' "$bold" "$reset"
echo "The programs ask for the kind, the method and the rows; the input gives one number for each."

show triangle.example 0 \
    "Five odd socks and some equal drawers, none left empty: two drawers take 15 ways, three take 25."
show triangle.first-recursive 0 \
    "Ten capybaras at k round tables, where only who sits at whose left counts: 10 rows of the first kind."
show triangle.first-memoised 0 \
    "The same capybaras, but the hostess writes every answer down: 145 calls instead of 4017."
show triangle.first-iterative 0 \
    "The same again, by loops: each row comes from the one above it, and nobody calls anybody."
show triangle.recursive-largest 0 \
    "Sixteen socks by the plain recursion, its limit here: 261972 calls to fill one table."
show triangle.third-kind 1 \
    "Somebody asks for the third kind of Stirling number, and is told which ones there are."
show triangle.first-too-many 1 \
    "Twenty-two capybaras do not fit in 64 bits: 21! is already too large."
show words.second 0 \
    "The second kind alone, one 32-bit value per line: the form to compare with compiled code."

title "What 4, 8 and 12 rows cost, counted from the memory traces (build/traces/)"
sh traces.sh >build/demo.txt 2>&1 || {
    cat build/demo.txt >&2
    exit 1
}
sed 's/^/   /' build/demo.txt
echo
echo "Every step ran as expected."
