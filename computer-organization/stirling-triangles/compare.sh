#!/bin/sh
# Runs the tests of the C programs and of the RISC-V programs, each in its own container, and then compares
# what the two printed just now, line by line, for every case of tests/cases.txt. Run it on the host, with a
# POSIX shell; on Windows, in Git Bash or WSL.
#
#   sh computer-organization/stirling-triangles/compare.sh [--no-color]
set -u
root=$(cd "$(dirname "$0")/../.." && pwd)
work=computer-organization/stirling-triangles
cd "$root" || exit 1

for folder in "$work/c-version" "$work"; do
    rm -rf "$folder/build/out"
    echo "== ./run $folder test"
    ./run "$@" "$folder" test || exit 1
done

echo "== C and RISC-V, line by line"
same=0 different=0 lines=0
for case in $(sed -n 's/^\([a-z]*\.[^ ]*\) .*/\1/p' "$work/tests/cases.txt"); do
    c="$work/c-version/build/out/$case.txt" riscv="$work/build/out/$case.txt"
    if diff -u "$c" "$riscv"; then
        same=$((same + 1))
        lines=$((lines + $(wc -l <"$riscv")))
    else
        different=$((different + 1))
        echo "DIFFERENT  $case"
    fi
done
echo "$same cases print the same $lines lines, $different differ."
[ "$same" -gt 0 ] && [ "$different" -eq 0 ]
