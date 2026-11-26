#!/bin/sh
# Runs the entry point of each program that builds, once, with a small input that reaches its exit, and
# checks that it finishes within ten seconds. It does not check the output. Run it after build.sh.
set -u
cd "$(dirname "$0")"
passed=0 failed=0

run() { # folder, class, input
    if printf '%b' "$3" | timeout 10 java -cp "build/$1" "$2" > /dev/null 2>&1; then
        passed=$((passed + 1)); echo "ok      $1 $2"
    else
        status=$?
        failed=$((failed + 1)); echo "FAILED  $1 $2 (exit $status)"
    fi
}

run exercises/input Scan '7 2.5 1.5 x\n'
run exercises/input Teste1 '3\n1 2 3\n'
run exercises/bank-account Programa '42\nAda Crosby\n100\n2\n6\n'
run exercises/arrays JArray '3\n1 2 3\n'
run exercises/students-and-courses Programa ''
run store-system Programa '0\n'
run inheritance/payroll Principal ''
run inheritance/payroll Ternario '7\n'
run inheritance/payroll/Empresa FolhaPagamento '4\n'
run inheritance/payroll/TrabsonMesmo Program ''
run inheritance/payroll/TrabsonMesmo TesteAnimais ''
run inheritance/payroll/testeEclipse/Animais/src TesteAnimais ''
run inheritance/payroll/testeEclipse/Hello/src HelloWorld ''
run inheritance/zoo TesteAnimais '0\n0\n0\n'
run inheritance/publications Teste '0\n'

echo
echo "$passed programs ran, $failed failed."
[ "$failed" -eq 0 ]
