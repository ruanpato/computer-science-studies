#!/bin/sh
# A scripted session of the expert system shell.
# It plays by itself, says what each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
title() { # what the step shows, then the arguments of python -m expert
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m expert %s\n\n' "$step" "$what" "$*"
}
show() {
    title "$@"
    shift
    python -m expert "$@"
}

car=knowledge/pamonha-car.rules
gossip=knowledge/gossip.rules

show "A base about a car that sells pamonhas, whose loudspeaker went silent. First, is the base sound?" \
    check $car
title "A consultation. Asked why, the shell shows the rule that needs the answer; asked how, its reasoning." \
    consult $car
printf '%s\n' 1 why why 1 3 1 1 'how battery is charged' 'why not fault is a blown fuse' quit |
    python -m expert consult $car
show "Forward chaining: from all the answers to everything that follows from them." \
    forward $car cases/pamonha-car/farofa.case --how 'fault is an unplugged cable'
show "Backward chaining: from the goal to the questions that matter, and a circle of rules on the way." \
    prove $gossip 'party is no surprise' cases/gossip/cake.case --trace
show "When nothing starts the circle, nothing follows, and the shell says what is missing." \
    prove $gossip 'party is no surprise' cases/gossip/bread.case
show "Both strategies on every case: they agree, and they do different amounts of work." \
    compare $car cases/pamonha-car/*.case
show "The same shell with other rules: who was in the yard last night?" \
    consult knowledge/creatures.rules --case cases/creatures/pipe.case
show "The reasoning as a drawing, in Mermaid." \
    draw knowledge/creatures.rules cases/creatures/footprints.case 'creature is the curupira'

printf '\nThe demo is over; python -m expert --help lists every command.\n'
