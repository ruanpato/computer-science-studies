#!/bin/sh
# Checks the planner: format and lint, the unit tests (the actions against the schemas tried one by one, the plans
# against every sequence of actions, the estimates against the true distances, every mistake of the files, the
# sessions and the numbers of the documents), then end-to-end runs of the command line, compared with
# tests/expected/, and the demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build tests/expected
passed=0 failed=0
export NO_COLOR=1

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; }

# A command that must succeed; its output is shown only when it fails.
quiet() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

# A command whose standard output, standard error and exit status are compared with
# tests/expected/<name>.txt.
check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    {
        cat build/stdout.txt
        sed 's/^/stderr: /' build/stderr.txt
        echo "exit $status"
    } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

st() { python -m strips "$@"; }
blocks=worlds/blocks
sussman=worlds/blocks/sussman.problem
sofa=worlds/sofa/film-night.problem
bad=tests/problems

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: actions, plans and estimates agree with searches that know no shortcut" \
        python -m unittest discover -s tests
fi

check show-domain "the blocks world: what can be true and what can be done" st show $blocks/blocks.domain
check show-problem "the towers at the start, the goal and the size of the problem" st show $sussman
check show-constant "in a world of vehicles, the ways and who fits where never change" \
    st show worlds/delivery/lookout.problem
check plan "the Sussman anomaly solved in six actions, drawn one by one" st plan $sussman --draw
check plan-long "the cake under the lunchboxes: a finished tower is taken apart and built again" \
    st plan $blocks/fridge.problem --method relaxed-plan --draw
check plan-longer "counting goals misses the tray, and the planner says that it may" \
    st plan $sofa --method goal-count
check plan-delivery "a kombi and a goat meet in the square" st plan worlds/delivery/lookout.problem
check plan-none "two blocks on top of each other: every state is visited, and there is no plan" \
    st plan $blocks/knot.problem
check plan-hopeless "a goal that no action gives is refused before the search" \
    st plan worlds/sofa/no-popcorn.problem
check plan-limit "a search that reaches its limit says that it knows nothing" \
    st plan $blocks/turn-6.problem --limit 100
check compare "the states that each method expands, as the tower grows" \
    st compare $blocks/turn-?.problem $sussman $blocks/fridge.problem $blocks/knot.problem $sofa
check compare-limit "a method that did not finish is not compared as if it had" \
    st compare $blocks/turn-6.problem --limit 100
check relax "the rounds of the anomaly without deletes, and a plan that is one action too short" \
    st relax $sussman
check in-turn "one goal at a time, each undoes the other" st in-turn $sussman
check measure "the estimates against the distance of all the 125 states of four blocks" \
    st measure $blocks/turn-4.problem
check measure-sofa "with the tray, two of the estimates are too high" st measure $sofa
check validate "a plan written by hand is accepted" st validate $sussman $bad/good.plan
check validate-wrong "a plan that cannot happen is refused at the line where it fails" \
    st validate $sussman $bad/greedy.plan
check validate-short "a plan that stops too early is refused at the end" st validate $sussman $bad/short.plan
check animate "without a terminal the animation is a list of pictures" st animate $sussman
check error-domain "every mistake of a domain, with its line and what to write" \
    st show $bad/broken.domain
check error-problem "every mistake of a problem" st plan $bad/broken.problem
check error-orphan "a mistake in the domain of a problem is shown in the file of the domain" \
    st plan $bad/orphan.problem
check error-missing "a missing file is named" st plan $blocks/nothing.problem
check error-measure "a problem too large to visit in full says what to do" \
    st measure $blocks/turn-6.problem --limit 1000
check error-animate "a world without towers cannot be animated" st animate $sofa

if [ "$record" = no ]; then
    st plan $blocks/fridge.problem --bare > build/fridge.plan
    quiet bare "a plan that the planner writes to a file is accepted by the validator" \
        python -m strips validate $blocks/fridge.problem build/fridge.plan
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
