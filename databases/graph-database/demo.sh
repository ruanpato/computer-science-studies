#!/bin/sh
# A scripted session of the program. It plays by itself, says what each step shows and stops with an error at the first
# step that does not end or print as it should. The graphs have labels that start with Demo, and are removed in the end.
set -eu
cd "$(dirname "$0")"
samples=../../algorithms-and-data-structures/graphs/shortest-paths/graphs
bread=$samples/bread-round.graph errands=$samples/wizard-errands.graph goblins=$samples/goblin-market.graph
step=0
out=$(mktemp)
trap 'rm -f "$out"; python3 -m graphdb remove "$bread" "$errands" "$goblins" --prefix Demo > /dev/null 2>&1 || true' EXIT

show() { # what the step shows, how the program ends, a piece of text that it has to print, its arguments
    step=$((step + 1))
    says=$1 code=$2 text=$3
    shift 3
    printf '\n== %d. %s\n\n$ graphdb %s\n' "$step" "$says" "$*"
    ended=0
    python3 -m graphdb "$@" > "$out" 2>&1 || ended=$?
    cat "$out"
    [ "$ended" -eq "$code" ] || { echo "error: the step ended with $ended, and not with $code" >&2; exit 1; }
    grep -qF -- "$text" "$out" || { echo "error: the step did not print: $text" >&2; exit 1; }
}

show "Three graphs of the C++ programs go into the database. Each one has its own label." \
    0 "DemoBreadRound: 8 vertices and 12 edges, undirected" load "$bread" "$errands" "$goblins" --prefix Demo
show "The bread round. The database searches for the fewest edges by itself. The lowest cost takes rounds, as in Bellman-Ford." \
    0 "Swamp -> Dragon-Cave" path "$bread" Bakery --prefix Demo
show "The errands of the wizard, with the queries. The walk with two edges costs 8, and the one with four only 5." \
    0 "Farm -> Wizard -> Market -> Palace -> Inn" path "$errands" Farm Inn --cypher --prefix Demo
show "The goblins pay whoever goes around the market, so the crown has no lowest price." \
    1 "Lowest cost: none" path "$goblins" Purse Crown --prefix Demo
show "Who can meet whom. The tide took the road to the lighthouse." \
    0 "1  Lighthouse" components "$bread" --prefix Demo
show "Where to sell bread. The square is the closest to everybody." \
    0 "Square           5.000" closeness "$bread" --prefix Demo
show "What the database chose to do for that: from each vertex, a search in breadth." \
    0 "ShortestPath" closeness "$bread" --plan --prefix Demo
show "The same questions for the C++ programs, on these three graphs." \
    0 "give the same answers" compare "$bread" "$errands" "$goblins" --prefix Demo
show "And on random graphs, with the time of each side." \
    0 "The costs are the same" times 10 20 --prefix Demo
show "The graphs leave the database." 0 "DemoGoblinMarket: removed" remove "$bread" "$errands" "$goblins" --prefix Demo

printf '\nThe demo is over.\n'
