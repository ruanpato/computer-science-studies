#!/bin/sh
# A scripted session of the circuits. It plays by itself, says what each step shows and stops with an error
# at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of show.sh
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ show.sh %s\n\n' "$step" "$what" "$*"
    sh show.sh "$@"
}

show "The adder takes a 20-degree kitchen down by 7 degrees: -7 is 111001 in six bits." add 20 -7
show "Six bits end at 31, so one snack more than 31 turns into -32, and overflow says so." add 31 1
show "The shift register: each bit enters at q3 and leaves at q0, one place per clock edge." shift 10110000
show "The asynchronous counter: q1 moves when q0 falls and q2 when q1 falls, each 2 ns later." counter
show "The secret knock 1101 twice, sharing a knock: Mealy opens before the edge, Moore after it." knock 1101101
show "A shy knock in beat 4 stops before the edge: Mealy flickers and Moore never hears it." knock 110^01101

printf '\nThe demo is over; show.sh without arguments lists the circuits.\n'
