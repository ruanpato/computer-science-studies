#!/bin/sh
# A scripted session of the pipeline simulator. It plays by itself, says what each step shows and
# stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m pipesim
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m pipesim %s\n\n' "$step" "$what" "$*"
    python -m pipesim "$@"
}

show "Five instructions that need nothing from each other: one finishes in every cycle after the fourth." \
    diagram independent
show "Without forwarding, each result must reach the register file, and the next instruction waits two cycles." \
    diagram chain --no-forwarding
show "With forwarding, the same program never waits." \
    diagram chain
show "A branch on a value just loaded: one cycle waiting for it, and two instructions thrown away." \
    diagram load-branch
show "Cycle 7 of that run in detail: execute takes t1 from the pipeline register, and the branch is decided." \
    step load-branch --from 7 --cycles 1
show "A loop with the two-bit predictor and a target buffer: only its first and last turns are guessed wrong." \
    diagram countdown --predictor two-bit --btb 16
show "The selection sort of the RISC-V exercises, compared with a plain interpreter at the end." \
    run sort --predictor two-bit --check
show "The same sort with two small caches: the misses become stalls." \
    run sort --predictor two-bit --icache 512 --dcache 256
show "The predictors on five programs. A branch guessed taken still costs a cycle, as its target is known in decode." \
    predictors sort fibonacci matrix-rows tatu-factorial tatu-gcd
show "With a target buffer the fetch knows the target by itself, and the better guesses turn into cycles." \
    predictors sort fibonacci matrix-rows tatu-factorial tatu-gcd --btb 64
show "What forwarding is worth, on every program." \
    forwarding

printf '\nThe demo is over; python -m pipesim --help lists every option.\n'
