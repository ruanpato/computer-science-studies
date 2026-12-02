#!/bin/sh
# Checks the search and game playing: format and lint, the unit tests (cases worked by hand, every heuristic
# against exact costs, alpha-beta against minimax, the rules against the program in C), then end-to-end runs
# of the command line, compared with tests/expected/, and the demo.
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

sg() { python -m searchgames "$@"; }
answer() { # the answers, then the arguments of play
    answers=$1
    shift
    printf '%b' "$answers" | sg play "$@"
}

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: exact costs, pruning without a change of value, the rules of the program in C" \
        python -m unittest discover -s tests
fi

check solve "A* disarms a 7x7 field and says what the search took" sg solve
check solve-bfs "BFS finds a path of the same cost on the same field and expands far more states" \
    sg solve --algorithm bfs
check solve-nerves "with costs, uniform-cost search finds the cheapest path of a 5x5 field" \
    sg solve --size 5 --costs nerves --algorithm uniform
check solve-frames "a field from a file, with the board after every action" \
    sg solve --field fields/lettuce-patch.txt --frames
check solve-sum "an inadmissible heuristic pays one action more on that field, and says so" \
    sg solve --field fields/lettuce-patch.txt --heuristic sum
check solve-weight "a weight of 3 stops earlier and states its bound" \
    sg solve --costs nerves --weight 3
check solve-ring "a bomb inside a ring of bombs is reached after one of the ring is disarmed" \
    sg solve --field fields/piggy-bank.txt
check compare "on unit costs, BFS and A* agree on the cost and not on the work" sg compare
check compare-nerves "on other costs, BFS misses the cheapest path on most fields" \
    sg compare --costs nerves --boards 10
check admissible "no state has an exact cost below an admissible heuristic" sg admissible
check think "minimax and alpha-beta give the same value, and pruning saves expansions" sg think --depth 6
check match "a whole match, one row per turn" sg match fair course --seed 5
check match-frames "a match with the table and both hands after every action" \
    sg match open random --seed 3 --frames
check play "a game with answers from a script: a hint, refused pieces, a move and leaving" \
    answer 'hint\n6 6\n3 x\n0 0\n2 4\n4 6\nquit\n' --seed 2
check play-to-the-end "a game played to the end against the player of the program in C" \
    answer "$(cat tests/play-to-the-end.txt)\n" --seed 4 --against course --second
check tournament "a small tournament of three players" sg tournament open course random --deals 6
check error-player "a player that does not exist says which ones do" sg match wizard course
check error-field "a field that cannot be read says which line and what to write" \
    sg solve --field tests/broken-field.txt
check error-file "a missing file is named" sg solve --field fields/nowhere.txt
check error-size "a size out of range is refused by the parser" sg compare --size 40

if [ "$record" = no ]; then
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
