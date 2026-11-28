#!/bin/sh
# Runs each MIPS program in MARS, without its window, and compares what it prints with tests/expected/:
# for for_loop.s, the ten words of vector A after the loop; for tests/encodings.s, the machine code of each
# instruction, which MARS assembles without running it; for midi, its output; for menu, its output with
# the answer of tests/input/menu.in; and for the minesweeper, one game per file of tests/input.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

check for-loop "vector A holds B[x] + x after the loop" \
    mars 0x10010000-0x10010024 assembly-exercises/for_loop.s
check encodings "MARS assembles tests/encodings.s into the machine code of the note" sh -c '
    mars a dump .text HexText build/encodings.hex tests/encodings.s > /dev/null &&
    grep -E "^    [a-z]" tests/encodings.s | sed "s/^ *//; s/  */ /" | paste build/encodings.hex -'
check midi "the MIDI test plays a note and prints nothing" mars assembly-exercises/midi.s
check menu "the menu shows the field sizes and reads an option" sh -c 'mars assembly-exercises/menu.s < tests/input/menu.in'
for input in tests/input/minesweeper-*.in; do
    name=$(basename "$input" .in)
    check "$name" "a recorded game" sh -c "mars minesweeper/main.s < $input"
done

[ "$record" = yes ] && exit 0
echo
echo "$passed programs passed, $failed failed."
[ "$failed" -eq 0 ]
