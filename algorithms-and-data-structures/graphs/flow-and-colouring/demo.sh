#!/bin/sh
# A scripted session of the program. It plays by itself, says what each step shows and stops with an error at the first
# step that does not end or print as it should.
set -eu
cd "$(dirname "$0")"
step=0

show() { # what the step shows, how the program ends, a piece of text that it has to print, its arguments
    step=$((step + 1))
    says=$1 code=$2 text=$3
    shift 3
    printf '\n== %d. %s\n\n$ flow_and_colouring %s\n' "$step" "$says" "$*"
    ended=0
    build/flow_and_colouring "$@" > build/demo.out 2>&1 || ended=$?
    cat build/demo.out
    [ "$ended" -eq "$code" ] || { echo "error: the step ended with $ended, and not with $code" >&2; exit 1; }
    grep -qF -- "$text" build/demo.out || { echo "error: the step did not print: $text" >&2; exit 1; }
}

show "How much soup gets from the kitchen to the banquet. Each path is the shortest one with room left, and the last one
   takes back a litre that the first one sent the wrong way. The pipes of the cut are those that would have to grow." \
    0 "Kitchen -> Armoury -> Library <- Dungeon -> Tower -> Belfry -> Banquet" \
    flow graphs/soup-pipes.graph Kitchen Banquet --steps
show "Soup does not flow back: from the banquet to the kitchen there is no path, and the cut has no pipe." \
    0 "The flow from Banquet to Kitchen is 0" flow graphs/soup-pipes.graph Banquet Kitchen
show "The roads of the bread round, which go both ways, with their numbers as carts per hour." \
    0 "Dragon-Cave -> Castle        5   6" flow ../shortest-paths/graphs/bread-round.graph Dragon-Cave Bakery
show "Monsters and quests. The three trolls want the same two quests, so one of them stays at the tavern, and the vertices
   at the end prove that nobody could do better." \
    0 "Without a pair: Third-Troll" match graphs/quest-board.graph
show "The map of the kingdoms has no two sides: three of them have a border with each other." \
    1 "The graph is not bipartite." match graphs/kingdoms.graph

show "Paint for the map. The greedy algorithm goes by the list of the painter and needs a fifth pot, and DSATUR goes where
   the most colours are already taken." \
    0 "Greedy, in the order of the file: 5 colours" colour graphs/kingdoms.graph --steps
show "Tables for the masked ball. As the couples come in, the greedy algorithm uses a table for each." \
    0 "Greedy, in the order of the file: 4 colours" colour graphs/masked-ball.graph --algorithm greedy
show "The counts first, and two tables are enough: all is in the order." \
    0 "Greedy, in the order of the command: 2 colours" \
    colour graphs/masked-ball.graph Count-Owl Count-Newt Count-Moth Count-Crab --algorithm greedy
show "DSATUR is a good rule and not a proof. At the camp of the wizards it puts up four tents." \
    0 "DSATUR: 4 colours" colour graphs/wizard-camp.graph --algorithm dsatur
show "The exact search tries everything that could be better, and three tents are enough." \
    0 "The fewest possible: 3 colours" colour graphs/wizard-camp.graph --algorithm exact
show "The same contest on random graphs, with the fewest colours next to it where the exact search is quick." \
    0 "DSATUR beats greedy" compare 10 20 50

printf '\nThe demo is over. flow_and_colouring help lists the commands, and the README has the format of the files.\n'
