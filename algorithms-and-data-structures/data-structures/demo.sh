#!/bin/sh
# Scripted sessions of the structures with a command program. It plays by itself, says what each step shows and
# stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
step=0

show() { # program, what the step shows, the commands, a line that it has to print
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$2"
    printf "$3" | "build/$1" | tee build/demo.out | sed 1d
    grep -qxF -- "$4" build/demo.out || { echo "error: the step did not print the line: $4" >&2; exit 1; }
}

queue_and_deque() {
    show queue-and-deque/queues \
        "A queue for the bathroom of a monster hostel. The Duck came first, so the Duck goes first." \
        'enqueue Duck Moose Yeti\ndequeue\n' 'Duck left.'
    show queue-and-deque/queues \
        "The front moves, and nobody is shifted: the back goes around into the slot that the Duck gave up. One more
   than fits makes the array double, with everybody in order from slot 0." \
        'enqueue Duck Moose Yeti\ndequeue\nenqueue Gnome Kraken\nenqueue Bigfoot\n' \
        '  order  Moose, Yeti, Gnome, Kraken, Bigfoot'
    show queue-and-deque/queues \
        "The same array works at both ends. The Kraken has a reservation and goes in at the front; the Gnome, last
   in the line, gives up and leaves by the back." \
        'push-back Duck Gnome\npush-front Kraken\npop-back\n' '  order  Kraken, Duck'
}

queue_and_deque

echo "The demo is over. The README of each folder shows how to type the commands by hand."
