#!/bin/sh
# Runs each program once, with a small input that walks its menu to the exit option, and checks that it
# finishes within five seconds. It does not check the output. The domino game is only built: it deals
# pieces at random and plays against the user. Run it after make.
set -u
export TERM="${TERM:-dumb}"
passed=0 failed=0

run() { # program (path under build/), input
    if printf '%b' "$2" | timeout 5 "build/$1" > /dev/null 2>&1; then
        passed=$((passed + 1)); echo "ok      $1"
    else
        status=$?
        failed=$((failed + 1)); echo "FAILED  $1 (exit $status)"
    fi
}

run pointers-and-dynamic-allocation/T2_Exercicio1 '3\nabc\n'
run pointers-and-dynamic-allocation/T2_Exercicio2 '1\nAda Crosby\nFictional Street, 1\n7\n'
run pointers-and-dynamic-allocation/T2_Exercicio3 '5\n6\n0\n'
run pointers-and-dynamic-allocation/T2_Exercicio4 '1\n2\n0\n2\n3\n0\n'
run stack/Pilhas 'hello stack world\n'
run stack/stack '2\n0\n'
run singly-linked-list/Aula4 '3 1 2 0\n1 0\n'
run singly-linked-list/simpleList '3\n0\n'
run doubly-linked-list/doubleList '3\n0\n'
run circular-linked-list/ListaCircular ''
run sorting/T6 '4\n10\n5\n0\n0\n'
run binary-search/T7_BuscaBinaria '1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n1\n7\n2\n0\n'
run hashing/Hash '3\n0\n'
run binary-search-tree/arvBin '1\n5\n1\n3\n3\n20\n4\n0\n'
run ArvoreAVL-EDII-Trabalho '1\n2\n10\n2\n5\n4\n5\n'

echo
echo "$passed programs ran, $failed failed; domino-game/domino was built and not run."
[ "$failed" -eq 0 ]
