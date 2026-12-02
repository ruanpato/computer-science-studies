#!/bin/sh
# Runs the programs with several sizes, records every memory access of each run in build/traces/, in the
# format of rars-trace (containers/README.md), and writes build/counts.txt, a table taken from the traces:
#
#   instructions   instruction fetches, one per instruction executed, printing included
#   data reads     loads, and the reads of system calls such as printing a string
#   data writes    stores
#   stack bytes    how far below its first value sp went, in whole frames of 16 bytes
#   calls          what the program says it took; words does not count its calls
#
# A trace is called <program>-<kind>-<method>-<rows>.trace, and words, which has one method, leaves it out.
# The traces of words are the ones to compare with those of a compiler.
set -u
cd "$(dirname "$0")"
mkdir -p build/traces

# The stack starts at sp = 0x7fffeffc in RARS and grows down; the data segment is far below it.
count='
    function hex(text,    i, value) {
        value = 0
        for (i = 3; i <= length(text); i++)
            value = value * 16 + index("0123456789abcdef", substr(text, i, 1)) - 1
        return value
    }
    { count[$1]++ }
    $1 != "I" && $2 >= "0x70000000" && (lowest == "" || $2 < lowest) { lowest = $2 }
    END {
        depth = lowest == "" ? 0 : hex("0x7fffeffc") - hex(lowest)
        printf "%-27s %5d %13d %11d %12d %12d %6s\n", name, rows, count["I"], count["R"], count["W"],
            16 * int((depth + 15) / 16), calls
    }'

record() { # name, program, kind, method or nothing, rows
    trace="build/traces/$1-$5"
    printf '%s\n' $3 $4 $5 | rars-trace "$trace.trace" "programs/$2.s" lib/*.s ../riscv/lib/io.s \
        >"$trace.out" 2>&1 || {
        echo "rars-trace failed on $1 with $5 rows:" >&2
        cat "$trace.out" >&2
        exit 1
    }
    calls=$(sed -n 's/^Recursive calls: //p' "$trace.out")
    awk -v name="$1" -v rows="$5" -v calls="${calls:--}" "$count" "$trace.trace"
}

{
    printf '%-27s %5s %13s %11s %12s %12s %6s\n' program rows instructions "data reads" "data writes" \
        "stack bytes" calls
    for rows in 4 8 12; do
        record triangle-second-recursive triangle 2 1 "$rows"
        record triangle-second-memoised triangle 2 2 "$rows"
        record triangle-second-iterative triangle 2 3 "$rows"
        record words-first words 1 "" "$rows"
        record words-second words 2 "" "$rows"
    done
} >build/counts.txt || exit 1
cat build/counts.txt
