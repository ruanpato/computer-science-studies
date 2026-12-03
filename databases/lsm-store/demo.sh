#!/bin/sh
# A scripted session with Capybara Watch, a club that writes down what each animal of the park was last seen doing. It
# plays by itself, says what each step shows and stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
program=$PWD/build/lsm
folder=$(mktemp -d)
trap 'rm -rf "$folder"' EXIT
cd "$folder"
step=0

title() {
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$1"
}

# Runs the commands and looks for a line that they have to print. The exit status has to be the one given, 0 without it:
# 3 for a program that .crash stopped, and 1 for one that refused something.
play() { # commands, a line, exit status
    status=0
    printf '%s\n' "$1" | "$program" --page-size 256 --memtable 900 --policy tiering --fan-out 3 park > out 2>&1 || status=$?
    cat out
    if [ "$status" -ne "${3:-0}" ]; then
        echo "error: the exit status was $status" >&2
        exit 1
    fi
    grep -qF -- "$2" out || { echo "error: the step did not print: $2" >&2; exit 1; }
}

title "A change goes to the end of the log and to the memtable, which is in memory. There is no other file yet."
play "put capybara asleep in the fountain
put tapir looking for its glasses
put boto pink, as usual
get capybara
.files" "memtable: 3 keys, 94 of 900 bytes; 000001.log: 150 bytes"

title "The program stops without closing anything. Opening the store reads the log, and the memtable is back."
play "put sloth still on the way to the first meeting
.crash" "pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)" 3
play "get sloth" "still on the way to the first meeting"

title "This time the power goes off in the middle of a change: the last 5 bytes of the log never got there. The store
   drops that change, whole, and keeps the others."
play "put toucan stealing the sandwich of the guard
.crash" "pages written" 3
size=$(wc -c < park/000001.log)
head -c $((size - 5)) park/000001.log > cut && mv cut park/000001.log
play "get toucan
get sloth" "The log ended in the middle of a record"
grep -qF 'There is no such key.' out

title "The memtable goes to a sorted file when it is large enough, or when asked. The entries are in the order of their
   keys, and the memory only keeps the first key of each page."
play "put anteater reading the menu of the ant hill
put caiman pretending to be a log, the other kind
put jacana walking on water, again
put ocelot denies everything
put maned-wolf on stilts, says the visitor
.flush
.files
.run 2
.run 2 1" "The sparse index, which is in memory, has 2 of the 9 keys:"

title "The file never changes. A new value and a deletion go to the memtable, and then to another file. A lookup goes from
   the newest to the oldest, and the tombstone of the boto hides the boto of the older file."
play "put capybara running the gift shop
delete boto
.flush
.trace capybara
.trace boto" "a tombstone: it was deleted"

title "A key that nobody wrote would be looked for in every file. The Bloom filter of each file answers from the memory,
   and no page is read."
play ".trace buffalo" "the filter says no"
grep -qF 'pages read: 0, files that a filter refused: 2' out

title "A range reads all the files together, and takes the newest value of each key. Here the filters cannot help."
play "put jaguar seen by nobody, as always
scan j t" "seen by nobody, as always"

title "Merging the files drops the old capybara, and the boto with its tombstone: no older file is left for it to hide."
play ".compact
.files
.check
get boto" "Dropped on the way: 2 old values and 1 tombstone."

title "A busy summer. The files of a level become one of the next, so each sighting is written a few times, and not once
   for each change of the file. .costs counts what was written."
play ".fill 3000
.files
.costs" "Write amplification: "

title "Somebody changes one byte of a sorted file with another program. The checksum of the page notices."
file=$(for name in park/*.run; do echo "$name"; done | head -n 1)
printf 'x' | dd of="$file" bs=1 seek=600 conv=notrunc 2> dd.out || { cat dd.out; exit 1; }
play ".check" "is damaged: page 2: its checksum is wrong" 1

printf '\nThe demo is over. ./run databases/lsm-store run opens the program, and .help lists what it takes.\n'
