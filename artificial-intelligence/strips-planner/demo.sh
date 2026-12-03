#!/bin/sh
# A scripted session of the STRIPS planner.
# It plays by itself, says what each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m strips
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m strips %s\n\n' "$step" "$what" "$*"
    python -m strips "$@"
}

blocks=worlds/blocks
sussman=worlds/blocks/sussman.problem

show "The blocks world: what can be true, and the four things a hand can do." show $blocks/blocks.domain
show "The Sussman anomaly: three blocks, and a goal with two facts." show $sussman
show "Breadth-first search finds a shortest plan, and a validator checks it." plan $sussman --draw
show "Each fact of the goal alone is easy, and solving one undoes the other." in-turn $sussman
show "What an estimate sees: the same problem when nothing is ever deleted." relax $sussman
show "Towers of three to eight blocks, turned upside down by five methods." \
    compare $blocks/turn-?.problem $blocks/fridge.problem
show "The estimates against the true distance of every state of four blocks." measure $blocks/turn-4.problem
show "A tray carries three things at once. Counting goals walks past it." \
    plan worlds/sofa/film-night.problem --method goal-count
show "Breadth-first search takes the tray." plan worlds/sofa/film-night.problem
show "Another world, with the same planner: a kombi, a goat and a piano." \
    plan worlds/delivery/lookout.problem --method relaxed-plan
show "The cake is under the lunchboxes, as an animation." \
    animate $blocks/fridge.problem --method relaxed-plan --delay 0.2

printf '\nThe demo ended, and every step worked.\n'
