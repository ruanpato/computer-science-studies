#!/bin/sh
# Builds the site of GitHub Pages in pages/build/site/: builds with ./run the works whose pages go in it, puts those
# pages and the front page together (run assemble) and checks the result (run check). What the builds print goes to
# pages/build/works.txt. Run it from the root of the repository: sh pages/build.sh
set -eu
cd "$(dirname "$0")/.."
log=pages/build/works.txt
mkdir -p pages/build
: > "$log"

step() { # what, command...
    what=$1
    shift
    printf '%s... ' "$what"
    if "$@" >> "$log" 2>&1; then
        echo "ok"
    else
        echo "failed, see $log"
        exit 1
    fi
}

step "the bus stop, whose copy of three.js gives the hashes" ./run computer-graphics/threejs-scene build
step "the finite automata visualiser" ./run theory-of-computation/automata-visualiser build
step "the binomial calculator" ./run probability-and-statistics/binomial-distribution/web build
step "the page of the support vector machines" ./run self-study/machine-learning/support-vector-machines run page
step "the page of the central limit theorem" ./run probability-and-statistics/monte-carlo run page
step "the six sequences of the drawings of graph algorithms" \
    ./run algorithms-and-data-structures/graphs/graph-drawings demo
./run pages run assemble
./run pages run check
echo
echo "To look at it: docker compose --profile web up --detach --wait, and then open"
echo "http://127.0.0.1:8080/pages/build/site/"
