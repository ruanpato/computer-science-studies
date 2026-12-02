#!/bin/sh
# A scripted session of the computer. It plays by itself, says what each step shows and stops with an error at
# the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
say() { # what the step shows, the command as it would be typed
    step=$((step + 1))
    printf '\n== %d. %s\n$ acc %s\n\n' "$step" "$1" "$2"
}
show() { # what the step shows, then the arguments of acc.pl, which reads the input of the step
    what=$1
    shift
    say "$what" "$*"
    perl tools/acc.pl "$@" 2>&1
}

show "The programs, each one an .asm file with a comment that says what it does." programs </dev/null
show "The sum of 1 to 100, on the processor that GHDL simulates from the VHDL." run sum </dev/null
show "One turn of its loop, cycle by cycle: PC picks the instruction, MAR the word, W takes the result." \
    step sum --from 6 --cycles 26 </dev/null
show "Where the cycles of the sieve went: a division takes 20, a jump that stays takes 2." count primes </dev/null
show "Numbers found through a pointer, and the same run on the model: both agree on every word and cycle." \
    check largest </dev/null
show "The end of a raid: Mochi the raccoon plays 'sssddsdddwdddawwwd' and eats everything." \
    run pantry <tests/input/pantry-won.txt | tail -n 34
show "The same moves by Zorro, who waits outside for another while and meets the dog." \
    run pantry <tests/input/pantry-caught.txt | tail -n 24

printf '\nThe demo is over; play it yourself with: ./run computer-organization/accumulator-cpu run run pantry\n'
