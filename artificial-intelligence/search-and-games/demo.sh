#!/bin/sh
# A scripted session of the search and game playing: first the minefield, then dominoes.
# It plays by itself, says what each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m searchgames
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m searchgames %s\n\n' "$step" "$what" "$*"
    python -m searchgames "$@"
}

show "Jurema, a capybara with pliers, disarms a small field: every action, with the live bombs around." \
    solve --field fields/lettuce-patch.txt --frames
show "The heuristic 'sum' overestimates, and the same field costs one action more." \
    solve --field fields/lettuce-patch.txt --heuristic sum
show "A* disarms a 9x9 field of the game, where a step among live bombs costs more." \
    solve --size 9 --seed 4 --costs nerves
show "BFS, uniform cost and A* on the same fields: the same cost, and far fewer states expanded." \
    compare --size 7 --boards 10
show "Each heuristic against the exact cost of every state: only 'sum' is ever above it." \
    admissible --boards 5
show "Minimax and alpha-beta agree on every position, and pruning expands a part of the tree." \
    think --depth 6 --deals 10
show "A match: Dona Zuleide, who imagines the hidden pieces, against the player of the game in C." \
    match fair course --seed 5
show "A tournament: each pair of players meets on the same deals, once on each side." \
    tournament --deals 8

step=$((step + 1))
printf '\n== %d. A game against Dona Zuleide, with the answers typed by this script.\n' "$step"
printf '$ python -m searchgames play --seed 2\n\n'
printf '%s\n' hint '6 6' '0 0' '4 6' quit | python -m searchgames play --seed 2

printf '\nThe demo is over; python -m searchgames --help lists every command.\n'
