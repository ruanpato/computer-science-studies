#!/bin/sh
# Runs each program of programs/ in RARS with rars-trace and records its memory accesses in
# <name>.trace, with dashes for underscores. What the program prints is compared with
# expected/<name>.txt.
#
#   sh record.sh           record the traces again
#   sh record.sh --check   record them in build/ and fail when one differs from the committed one
set -u
cd "$(dirname "$0")"
check=no
[ "${1:-}" = --check ] && check=yes
mkdir -p build
failed=0
for program in programs/*.s; do
    name=$(basename "$program" .s | tr _ -)
    trace=$name.trace
    [ "$check" = yes ] && trace=build/$name.trace
    if ! rars-trace "$trace" "$program" < /dev/null > "build/$name.txt"; then
        echo "FAILED  $name: RARS stopped with an error"; failed=1; continue
    fi
    if ! diff -u "expected/$name.txt" "build/$name.txt"; then
        echo "FAILED  $name: the program printed something else"; failed=1; continue
    fi
    if [ "$check" = yes ] && ! cmp -s "$name.trace" "$trace"; then
        echo "FAILED  $name: the trace differs from $name.trace"; failed=1; continue
    fi
    echo "ok      $name: $(wc -l < "$trace" | tr -d ' ') accesses, prints $(tr -d '\n' < "build/$name.txt")"
done
exit "$failed"
