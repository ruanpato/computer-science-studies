#!/bin/sh
# Compares the first six rows that the programs printed with tests/known-rows.txt, the published values. It
# reads the outputs of the cases of each kind from a folder, which the tests of the RISC-V programs and those
# of the C programs both fill.
#
#   sh known-rows.sh <folder of the outputs>
set -u
here=$(dirname "$0")
outputs=$1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
failed=0

compare() { # case, kind; the rows are on standard input as "n value value ..."
    head -n 6 | sed "s/^/$2 /" >"$work/got"
    grep "^$2 " "$here/known-rows.txt" >"$work/known"
    if diff -u "$work/known" "$work/got" >"$work/diff"; then
        echo "$1: rows 1 to 6 as published"
    else
        echo "$1: not the published rows"
        cat "$work/diff"
        failed=1
    fi
}

for kind in first second; do
    number=1
    [ "$kind" = second ] && number=2
    for method in recursive memoised iterative; do
        sed -n 's/^ *\([0-9][0-9]*\) |/\1/p' "$outputs/triangle.$kind-$method.txt" | tr -s ' ' |
            compare "triangle.$kind-$method" "$number"
    done
    # One value per line: row n takes the next n lines.
    awk 'BEGIN { n = 1 } { row = row " " $1; if (++k == n) { print n row; n++; k = 0; row = "" } }' \
        "$outputs/words.$kind.txt" | compare "words.$kind" "$number"
done
exit "$failed"
