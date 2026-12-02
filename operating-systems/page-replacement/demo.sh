#!/bin/sh
# A scripted session of the simulator. It plays by itself, says what each step shows and stops with an error at
# the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
say() {
    step=$((step + 1))
    printf '\n== %d. %s\n' "$step" "$1"
}
show() { # what the step shows, then the arguments of the program
    say "$1"
    shift
    printf '$ build/paging %s\n\n' "$*"
    build/paging "$@"
}

cookbook=strings/cookbook.txt
say "The references: a cook, a cookbook, and a stand that holds three open pages."
cat $cookbook
show "FIFO throws away whatever has been there the longest, even the index that the cook keeps using." \
    run $cookbook --policy fifo --verbose
show "LRU looks at the last use, so the index stays while it is in use." run $cookbook --policy lru --verbose
show "The clock comes close to LRU with one bit per page and a hand that goes around." \
    run $cookbook --policy clock --verbose
show "The optimal policy knows the rest of the recipe. Nobody can do better." \
    run $cookbook --policy optimal --verbose
show "The four of them, for every size of the stand." table $cookbook
show "Belady's anomaly: one more frame, one more fault." table strings/belady.txt
show "Five songs in a loop and four frames: the next song is always the one that has just left." \
    table strings/karaoke.txt
show "A trace of the cache simulator, a matrix read by columns, seen as references to pages of 256 bytes." \
    table ../../computer-organization/cache-simulator/traces/matrix-columns.trace --page-size 256

say "A process with locality: for a while it uses 4 neighbouring pages out of 60, and then 4 others."
printf '$ build/paging generate --seed 88 --count 2000 --pages 60 > build/phases.txt\n'
build/paging generate --seed 88 --count 2000 --pages 60 > build/phases.txt
show "With fewer frames than the locality every policy suffers; after that, more frames help less and less." \
    plot build/phases.txt --min-frames 2 --max-frames 16 --step 1
show "The working set: keep the pages of the last references, however many they are." \
    working-set build/phases.txt

printf '\nThe demo is over; build/paging help lists every command and option.\n'
