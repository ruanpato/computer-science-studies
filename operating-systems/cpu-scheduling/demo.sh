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
    printf '$ build/schedule %s\n\n' "$*"
    build/schedule "$@"
}

lunch=workloads/office-microwave.txt
say "The workload: five lunches and one microwave."
cat $lunch
show "First come, first served: the coffee needs one minute and waits for seven." run $lunch
show "Shortest remaining time first: the coffee goes at once, and the lasagna pays for it." \
    run $lunch --policy srtf --explain
show "Round-robin: everybody gets two minutes at a time, so everybody starts early and finishes late." \
    run $lunch --policy rr --quantum 2
show "Every policy on the same lunches. No policy has the best of every column." \
    compare $lunch --quantum 2 --ageing 4
show "The quantum: short ones answer fast and switch a lot, long ones end up as first come, first served." \
    quanta workloads/convoy.txt
show "Starvation: with fixed priorities, the old backup waits for the last selfie." \
    run workloads/starvation.txt --policy priority-preemptive
show "Ageing: every five units of waiting move the backup up one queue, until it gets its turn." \
    run workloads/starvation.txt --policy multilevel --ageing 5

say "A random workload, the same for everybody who uses the seed 87, given to the simulator through a pipe."
printf '$ build/schedule generate --seed 87 --count 10 | build/schedule run - --policy sjf\n\n'
build/schedule generate --seed 87 --count 10 > build/demo-workload.txt
build/schedule run - --policy sjf < build/demo-workload.txt

printf '\nThe demo is over; build/schedule help lists every command and option.\n'
