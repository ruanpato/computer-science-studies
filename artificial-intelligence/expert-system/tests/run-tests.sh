#!/bin/sh
# Checks the expert system shell: format and lint, the unit tests (both strategies worked by hand, on every
# sample case, and against each other on random bases; the answers to how, why and why not; every mistake of
# the language), then end-to-end runs of the command line, compared with tests/expected/, and the demo.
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

ex() { python -m expert "$@"; }
answer() { # the answers, then the arguments
    answers=$1
    shift
    printf '%b' "$answers" | ex "$@"
}
car=knowledge/pamonha-car.rules
yard=knowledge/creatures.rules
gossip=knowledge/gossip.rules

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: both strategies agree on every goal, and every explanation is the expected one" \
        python -m unittest discover -s tests
fi

check consult "a consultation with answers from a script: why, three times, an answer by its first letters, \
an answer that does not exist, then how, why not and the known facts" \
    answer 'why\nwhy\nwhy\nbri\npurple\n1\n1\n4\n2\nunknown\nhow fault is the volume knob\nwhy not fault is a blown fuse\nknown\nhow fault is love\nquit\n' consult $car
check consult-quit "leaving in the middle of the questions" answer '1\nquit\n' consult $yard
check consult-case "a consultation answered by a case, with what else follows" \
    ex consult $car --case cases/pamonha-car/farofa.case
check consult-all "with --all it goes on after the first fault and finds both" \
    ex consult $car --case cases/pamonha-car/two-faults.case --all
check consult-unknown "an answer that nobody remembers leaves the fault unknown" \
    ex consult $car --case cases/pamonha-car/speed-bump.case
check consult-goal "another goal than the one of the base" \
    ex consult $car --goal battery --case cases/pamonha-car/flat-battery.case
check forward "forward chaining, pass by pass, and how it reached a conclusion" \
    ex forward $car cases/pamonha-car/farofa.case --how 'remedy is a biscuit at the other end of the car'
check forward-circle "rules in a circle fire once each" ex forward $gossip cases/gossip/cake.case
check prove-circle "backward chaining cuts the circle, learns something and tries the goal again" \
    ex prove $gossip 'party is no surprise' cases/gossip/cake.case --trace
check prove-no "a circle without an outside source proves nothing, and why not says what is missing" \
    ex prove $gossip 'party is no surprise' cases/gossip/bread.case
check prove-asking "without a case the questions go to the person" \
    answer '1\n' prove $gossip 'neide is informed'
check compare-car "both strategies agree on every fact of every case of the pamonha car" \
    ex compare $car cases/pamonha-car/*.case
check compare-yard "and of the creatures in the yard" ex compare $yard cases/creatures/*.case
check compare-gossip "and of the gossip, with its circle" ex compare $gossip cases/gossip/*.case
check check-car "nothing suspicious in the pamonha car" ex check $car
check check-gossip "the circle and the unused question of the gossip are remarks" ex check $gossip
check check-suspicious "rules that never fire are problems, and the exit status says so" \
    ex check tests/bases/suspicious.rules
check draw-base "a drawing of every rule, in Mermaid" ex draw $gossip
check draw-reasoning "a drawing of one line of reasoning, for Graphviz" \
    ex draw $car cases/pamonha-car/farofa.case 'fault is an unplugged cable' --format dot
check error-base "every mistake of a base, with its line and what to write" ex check tests/bases/broken.rules
check error-case "a case of another base" ex forward $car cases/gossip/cake.case
check error-fact "a fact that the base never mentions" ex prove $car 'fault is bad luck'
check error-file "a missing file is named" ex check knowledge/nothing.rules

if [ "$record" = no ]; then
    quiet demo "the demo plays to the end without input" sh demo.sh
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
