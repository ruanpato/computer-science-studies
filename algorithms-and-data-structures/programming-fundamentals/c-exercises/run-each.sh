#!/bin/sh
# Runs each program of the five lists once, with a small input, and checks that it finishes within
# five seconds. It does not check the output. Run it after make.
set -u
passed=0 failed=0

run() { # program (path under build/), input
    if printf '%b' "$2" | timeout 5 "build/$1" > /dev/null 2>&1; then
        passed=$((passed + 1)); echo "ok      $1"
    else
        status=$?
        failed=$((failed + 1)); echo "FAILED  $1 (exit $status${status:+$( [ "$status" -eq 124 ] && echo ', timed out')})"
    fi
}

students=$(i=1; while [ $i -le 75 ]; do printf '%d %d %d %d\n' $((2000 + i)) $((i % 11)) $(((i * 3) % 11)) $(((i * 7) % 11)); i=$((i + 1)); done)
employees=$(i=1; while [ $i -le 10 ]; do printf '%d %d %d\n' $i $((150 + i)) $((i % 4)); i=$((i + 1)); done)
audience=$(i=1; while [ $i -le 200 ]; do printf '%d %d %d\n' $((15 + i % 60)) $i $((i % 11)); i=$((i + 1)); done)

run intro-to-c/CExercicio1 ''
run intro-to-c/CExercicio2 '7 8 9\n'
run intro-to-c/CExercicio3 '41\n'
run intro-to-c/CExercicio4 '2.5 4\n'
run intro-to-c/CExercicio5 '10\n'
run intro-to-c/CExercicio6___ '17 5\n'
run intro-to-c/CExercicio7___ '6 7 8 9\n'
run intro-to-c/CExercicio8 '100\n'
run intro-to-c/CExercicio9 '3 4\n'
run intro-to-c/CExercicio10 '2\n'
run intro-to-c/CExercicio11 '6 4\n'
run intro-to-c/CExercicio12 '13.45\n'
run selection/ExerciciosDeSelecaoLista2Exer1 '3 10\n'
run selection/ExerciciosDeSelecaoLista2Exer2 '-7\n'
run selection/ExerciciosDeSelecaoLista2Exer3 '4 4\n'
run repetition/Lista-Exercicio1 '3\n5\n10\n20\n'
run repetition/Lista-Exercicio2 ''
run repetition/Lista-Exercicio3 "$students"
run repetition/Lista-Exercicio4 ''
run repetition/Lista-Exercicio5 '4 5 6 -1\n'
run repetition-while/ESER1 ''
run repetition-while/ESER2 "$employees"
run repetition-while/ESER3 "$audience"
run repetition-while/ESER4 '3\n5 1\n4\n7 0\n3\n2 0\n0\n'
run repetition-while/ESER5 ''
run repetition-while/ESER8 '4\n'
run repetition-while/ESER9ComEntrada '4\n'
run repetition-while/ESER9SemEntrada ''
run arrays/ListaVetoresExer1 '3\n1 2 3\n'
run arrays/ListaVetoresExer2 '5 3 9 1 7 2 8 4 6 0\n'
run arrays/ListaVetoresExer3 '3\n1 2 3\n9 9 9\n'
run arrays/ListaVetoresExer4 '5\n2 -1 3 -4 5\n'

echo
echo "$passed programs ran, $failed failed."
[ "$failed" -eq 0 ]
