#!/bin/sh
# A scripted session of the cache simulator. It plays by itself, says what each step shows and
# stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m cachesim
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m cachesim %s\n\n' "$step" "$what" "$*"
    python -m cachesim "$@"
}

show "Where an address goes: 1 KiB of 32-byte blocks in 2 ways is 16 sets, so 4 index bits." \
    explain 0x10010044 --cache-size 1KiB --block-size 32 --ways 2
show "Ada's and Bo's books are 64 bytes apart: in a 64-byte direct-mapped cache they evict each other on every access." \
    run traces/ping-pong.trace --cache-size 64 --mapping direct --sets all
show "With two ways, both books fit in set 0 and only the first touch of each block misses." \
    run traces/ping-pong.trace --cache-size 64 --ways 2 --sets all
show "One access at a time: tag, set and offset, the outcome, and the set afterwards with its LRU age." \
    step traces/snack-drawer.trace --cache-size 64 --ways 2 --limit 8
show "A RISC-V program that walks a matrix by rows misses once per 16-byte block (data accesses only)." \
    run traces/matrix-rows.trace --cache-size 256 --mapping direct --skip-fetches --sets none --miss-penalty 50
show "The same work by columns jumps 64 bytes each time and misses on almost every access." \
    run traces/matrix-columns.trace --cache-size 256 --mapping direct --skip-fetches --sets none --miss-penalty 50
show "Write-through without allocation: writes reach memory at once and no line is dirty." \
    run traces/snack-drawer.trace --cache-size 64 --ways 2 --write write-through --sets all
show "Every policy and number of ways on the row walk: MRU wins, as the loop is larger than the cache." \
    compare traces/matrix-rows.trace --cache-size 256 --skip-fetches

printf '\nThe demo is over; python -m cachesim --help lists every option.\n'
