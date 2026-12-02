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
    printf '\n== %d. %s\n\n$ shortest_paths %s\n' "$step" "$says" "$*"
    ended=0
    build/shortest_paths "$@" > build/demo.out 2>&1 || ended=$?
    cat build/demo.out
    [ "$ended" -eq "$code" ] || { echo "error: the step ended with $ended, and not with $code" >&2; exit 1; }
    grep -qF -- "$text" build/demo.out || { echo "error: the step did not print: $text" >&2; exit 1; }
}

show "The roads of Crumbwick, with the minutes that each one takes. Two roads go from the square to the castle, one goes
   around the fountain, and none goes to the lighthouse." \
    0 "Lighthouse   nothing" show graphs/bread-round.graph
show "The bread round, by Dijkstra's algorithm: the nearest vertex comes out of the heap, its cost is final, and its
   roads may lower the costs of its neighbours." \
    0 "Bakery -> Bridge -> Square -> Castle -> Swamp -> Dragon-Cave" path graphs/bread-round.graph Bakery --steps
show "The dragon gets its bread in 13 minutes, road by road." \
    0 "Cost 13, by Dijkstra's algorithm." path graphs/bread-round.graph Bakery Dragon-Cave
show "Nobody has bread at the lighthouse. The program ends with 1 when there is no answer." \
    1 "There is no path from Bakery to Lighthouse." path graphs/bread-round.graph Bakery Lighthouse

show "The wizard pays 4 coins to whoever takes his cat to the market: a negative weight, which Dijkstra's algorithm
   refuses." \
    2 "the edge from Wizard to Market has weight -4" path graphs/wizard-errands.graph Farm Inn --algorithm dijkstra
show "The Bellman-Ford algorithm goes through all the edges again and again, until no cost goes down. It is right to go
   to the wizard first: the cat pays for the trip." \
    0 "Farm -> Wizard -> Market -> Palace -> Inn" path graphs/wizard-errands.graph Farm --steps
show "The Floyd-Warshall algorithm finds the costs between all the pairs: it lets the paths go through one more vertex
   each time. A * marks what changed." \
    0 "Also through Palace" matrix graphs/wizard-errands.graph --steps

show "The goblin market, where cheese becomes a candle, the candle a cat and the cat cheese, with one coin more each
   time. No path to the crown is the cheapest." \
    1 "Negative cycle: Cheese -> Candle -> Cat -> Cheese, -1 each time around" path graphs/goblin-market.graph Purse Crown
show "Who starts with the umbrella never meets the goblins, and the cycle changes nothing." \
    0 "Umbrella -> Soup" path graphs/goblin-market.graph Umbrella

show "Tea with a dragon: a task waits for the ones before it. Kahn's algorithm takes a task when nothing before it is
   left, and the depth-first search puts each task in front of everything that waits for it." \
    0 "Depth-first search" sort graphs/dragon-tea.graph
show "The permit office: the form needs a signature, the signature a stamp, and the stamp the form. There is no order,
   and both algorithms show why." \
    1 "form -> stamp -> signature -> form" sort graphs/permit-office.graph

show "The files of the search and of the spanning tree programs work too. This one is an incidence matrix." \
    0 "Cost 22, by Dijkstra's algorithm." \
    path ../minimum-spanning-tree/tests/minimum_spanning_tree/case_0_incidence.in 0 6
show "The three algorithms against the clock, on small graphs. Without sizes, times goes up to 400 vertices." \
    0 "The worst case of Bellman-Ford" times 50 100

printf '\nThe demo is over. shortest_paths help lists the commands, and the README has the format of the files.\n'
