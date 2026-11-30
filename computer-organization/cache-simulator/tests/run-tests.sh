#!/bin/sh
# Checks the cache simulator: format and lint, the unit tests (with the hand-worked traces and the
# comparison with the list-based model of tests/reference.py), then end-to-end runs of the command
# line whose output is compared with tests/expected/, and the demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0
export NO_COLOR=1

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; }

# A command that must succeed; its output is shown only when it fails.
quiet() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

# A command whose standard output, standard error and exit status are compared with
# tests/expected/<name>.txt.
check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    {
        cat build/stdout.txt
        sed 's/^/stderr: /' build/stderr.txt
        echo "exit $status"
    } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

sim() { python -m cachesim "$@"; }

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests, hand-worked traces and the comparison with the list-based model" \
        python -m unittest discover -s tests
fi

check run-default "the snack drawer in the default cache: 1 KiB, 4-way, LRU, write-back" \
    sim run traces/snack-drawer.trace
check run-ping-pong-direct "two books 64 bytes apart in a 64-byte direct-mapped cache: all 16 accesses miss" \
    sim run traces/ping-pong.trace --cache-size 64 --mapping direct --sets all
check run-ping-pong-2way "the same books with two ways: only the first touch of each of the 4 blocks misses" \
    sim run traces/ping-pong.trace --cache-size 64 --ways 2 --sets all
check run-matrix-rows "the RISC-V row walk misses once per block: 129 misses in 524 data accesses" \
    sim run traces/matrix-rows.trace --cache-size 256 --mapping direct --skip-fetches \
    --flush --miss-penalty 50 --sets none
check run-matrix-columns "the column walk misses on every word of the matrix: 513 misses in 524" \
    sim run traces/matrix-columns.trace --cache-size 256 --mapping direct --skip-fetches \
    --flush --miss-penalty 50 --sets none
check run-matrix-rows-unified "fetches and data share one cache, and the loop code stays in it" \
    sim run traces/matrix-rows.trace --cache-size 512 --block-size 32 --ways 2 --sets none
check run-write-through "write-through without allocation: writes go to memory and nothing is dirty" \
    sim run traces/snack-drawer.trace --cache-size 64 --ways 2 --write write-through --sets all
check run-fifo-counters "FIFO shows the order of arrival of each line" \
    sim run traces/snack-drawer.trace --cache-size 64 --mapping fully-associative --policy fifo
printf 'R 0x10\nW 0x14 2\nr 32 # a comment\n' > build/stdin.trace
check run-stdin "a trace read from standard input" \
    sh -c 'python -m cachesim run - --cache-size 64 --sets none < build/stdin.trace'
check step-ping-pong "each access shows its fields and the set after it" \
    sim step traces/ping-pong.trace --cache-size 64 --ways 2 --limit 6
check compare-snack-drawer "hit rate of every policy for each number of ways" \
    sim compare traces/snack-drawer.trace --cache-size 64
check compare-matrix-rows "MRU wins when the loop is larger than the cache" \
    sim compare traces/matrix-rows.trace --cache-size 256 --skip-fetches
check explain "the tag, index and offset of an address, and where its block may go" \
    sim explain 0x10010044 --cache-size 1KiB --block-size 32 --ways 2
check explain-direct "the same address in a direct-mapped cache" \
    sim explain 0x10010044 --cache-size 1KiB --block-size 32 --mapping direct

printf 'R 0x10\nQ 0x20\n' > build/bad.trace
check error-trace "a wrong trace line is named with its line number" sim run build/bad.trace
check error-missing "a missing trace file" sim run traces/no-such-file.trace
check error-config "a cache that cannot be built says what to change" \
    sim run traces/snack-drawer.trace --cache-size 100
check error-memory "an access outside a small main memory" \
    sim run traces/snack-drawer.trace --memory-size 4KiB
check error-size "a size that cannot be read" sim run traces/snack-drawer.trace --cache-size lots

if [ "$record" = no ]; then
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
