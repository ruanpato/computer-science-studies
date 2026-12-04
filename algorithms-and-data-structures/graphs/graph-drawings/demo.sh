#!/bin/sh
# A scripted session of the program. It plays by itself, says what each step shows and stops with an error at the first
# step that does not end or print as it should. The images stay in build/demo.
set -eu
cd "$(dirname "$0")"
step=0

show() { # what the step shows, how the command ends, a piece of text that it has to print, the command
    step=$((step + 1))
    says=$1 code=$2 text=$3
    shift 3
    printf '\n== %d. %s\n\n$ %s\n' "$step" "$says" "$*"
    ended=0
    "$@" > build/demo.out 2>&1 || ended=$?
    cat build/demo.out
    [ "$ended" -eq "$code" ] || { echo "error: the step ended with $ended, and not with $code" >&2; exit 1; }
    grep -qF -- "$text" build/demo.out || { echo "error: the step did not print: $text" >&2; exit 1; }
}

draw=build/graph_drawings
bread=../shortest-paths/graphs/bread-round.graph
market=../shortest-paths/graphs/goblin-market.graph

show "Mustard, the cat of the guard, looks at the museum room by room, the nearest rooms first. There is a drawing for
   each step." \
    0 "Wrote 17 drawings" $draw bfs graphs/night-museum.graph Door --dot build/demo/bfs
show "A drawing is a text file, in the language of Graphviz. The class of a vertex says what the algorithm did with it." \
    0 'class="current", label="Umbrellas' sed -n '1,9p' build/demo/bfs/frame-004.dot
show "Graphviz turns the files into images, and a page goes through them." \
    0 "Drew 17 images" sh render.sh build/demo/bfs
show "The same museum in depth: Mustard goes on as long as there is a door to a new room, and then comes back." \
    0 "Clocks leads to nothing new: back to Gloves" $draw dfs graphs/night-museum.graph Door --dot build/demo/dfs
show "The roads of the bread round that are worth paving, from the bakery on." \
    0 "in all                    15" $draw prim $bread Bakery --dot build/demo/prim
show "The same cost with the lightest road first. The lighthouse stays alone, as no road leads there." \
    0 "Bakery -- Square (4) would close a cycle, and stays out" $draw kruskal $bread --dot build/demo/kruskal
show "The way to the dragon, with a drawing each time that a cost goes down or is final." \
    0 "Path: Bakery -> Bridge -> Square -> Castle -> Swamp -> Dragon-Cave" \
    $draw path $bread Bakery Dragon-Cave --steps --dot build/demo/path
show "At the goblin market there is no cheapest way to the crown, and the drawing shows why." \
    1 "Negative cycle: Cheese -> Candle -> Cat -> Cheese" $draw path $market Purse Crown --dot build/demo/market
for run in dfs prim kruskal path market; do
    show "The images of $run, and their page." 0 "build/demo/$run/frames.html goes through them." sh render.sh build/demo/$run
done

printf '\nThe demo is over. Open the files frames.html of build/demo in a browser to see each run step by step.\n'
