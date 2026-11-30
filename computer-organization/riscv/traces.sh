#!/bin/sh
# Runs each program with its example input, tests/input/<program>.example.in, and records every memory
# access of the run in build/traces/<program>.trace, in the format of rars-trace (containers/README.md):
# one access per line, I for an instruction fetch, R for a data read and W for a data write, then the
# address and the size in bytes. Then it writes build/counts.txt, a table taken from the traces:
#
#   instructions   instruction fetches, one per instruction executed
#   data reads     loads, and the reads of system calls such as printing a string
#   data writes    stores
#   stack bytes    how far below its first value sp went, in whole frames of 16 bytes
set -u
cd "$(dirname "$0")"
mkdir -p build/traces

failed=0
for file in programs/*.s; do
    program=$(basename "$file" .s)
    rars-trace "build/traces/$program.trace" "$file" lib/*.s \
        <"tests/input/$program.example.in" >"build/traces/$program.out" 2>&1 || {
        echo "rars-trace failed on $program:" >&2
        cat "build/traces/$program.out" >&2
        failed=1
    }
done
[ "$failed" -eq 0 ] || exit 1

# The stack starts at sp = 0x7fffeffc in RARS and grows down; the data segment is far below it.
{
    printf '%-12s %13s %11s %12s %12s\n' program instructions "data reads" "data writes" "stack bytes"
    for file in programs/*.s; do
        program=$(basename "$file" .s)
        awk -v program="$program" '
            function hex(text,    i, value) {
                value = 0
                for (i = 3; i <= length(text); i++)
                    value = value * 16 + index("0123456789abcdef", substr(text, i, 1)) - 1
                return value
            }
            { count[$1]++ }
            $1 != "I" && hex($2) >= hex("0x70000000") {
                address = hex($2)
                if (lowest == "" || address < lowest) lowest = address
            }
            END {
                depth = lowest == "" ? 0 : hex("0x7fffeffc") - lowest
                frames = int((depth + 15) / 16)
                printf "%-12s %13d %11d %12d %12d\n", program, count["I"], count["R"], count["W"], 16 * frames
            }' "build/traces/$program.trace"
    done
} >build/counts.txt
cat build/counts.txt
echo "The traces are in build/traces/."
