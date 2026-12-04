#!/bin/sh
# A scripted session of the circuits. It plays by itself, says what each step shows and stops with an error at
# the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the command
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ logic.sh %s\n\n' "$step" "$what" "$*"
    sh logic.sh "$@"
}

show "Three friends vote on pizza. The table of the majority has a 1 where two or more say yes." table majority
show "Its map: each pair of neighbours is a group, and a group is one AND gate." map majority m
show "The converter takes the last five bits of a letter. Its map for dot 3 comes in two halves." map braille dot3
show "The order of the kitchen in braille, read from the circuit in Logisim Evolution." write "More coffee please"
show "Segment a of the display. The x cells are the inputs 10 to 15, and a group may take them." map seven-segment a
show "The price of the coffee on the display, read from the other circuit." digits 1990
show "Nobody asked for 10 to 15, so the circuit draws there whatever came out cheapest." digits ABCDEF
show "What the simplification saves: the gates of the decoder, before and after." gates seven-segment

printf '\nThe demo is over; logic.sh without arguments lists the commands.\n'
