#!/bin/sh
# Checks the simulator: the format of the sources, the unit tests with and without the sanitizers, sessions of
# the command line compared with tests/expected/, and the demo. `make test` builds everything first. The
# sessions run the program built with AddressSanitizer and UndefinedBehaviorSanitizer.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; sed 's/^/        | /' "$3"; }

# A command that must succeed; its output is shown only when it fails.
succeed() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc" "build/$name.txt"
    fi
}

# A command whose output, errors and exit status are compared with tests/expected/<name>.txt.
check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    { cat build/stdout.txt; sed 's/^/stderr: /' build/stderr.txt; echo "exit $status"; } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc" build/diff.txt
    fi
}

schedule() { build/schedule-checked "$@"; }

if [ "$record" = no ]; then
    succeed format "the C files follow the .clang-format of the repository" \
        clang-format --dry-run --Werror ./*.c ./*.h tests/*.c tests/*.h
    succeed unit "schedules solved by hand, ties, the simulator of ticks and the properties" build/unit_tests
    succeed unit-checked "the same tests with AddressSanitizer and UndefinedBehaviorSanitizer" \
        build/unit_tests-checked
fi

lunch=workloads/office-microwave.txt
check help "the help names every policy and every option" schedule help
check run-fcfs "without --policy, the report of first come, first served" schedule run $lunch
check run-rr "round-robin draws the turns, and the chart shows who waits at each instant" \
    schedule run $lunch --policy rr --quantum 2
check explain-srtf "--explain says who arrives and who loses the CPU, and shows the ready queue" \
    schedule run $lunch --policy srtf --explain
check csv "--csv prints only the times, for another program to read" schedule run $lunch --policy sjf --csv
check compare "the table of every policy agrees with the averages solved by hand" \
    schedule compare $lunch --quantum 2 --ageing 4
check convoy "a long process in front of the short ones costs first come, first served the most" \
    schedule compare workloads/convoy.txt
check quanta "the longer the quantum, the closer round-robin gets to first come, first served" \
    schedule quanta workloads/convoy.txt
check starvation "a stream of urgent processes holds back the least urgent one until it ends" \
    schedule run workloads/starvation.txt --policy priority-preemptive
check ageing "with ageing, the same process gets the CPU in the middle of the stream" \
    schedule run workloads/starvation.txt --policy multilevel --ageing 5 --explain
check idle "the chart, the sequence and the utilisation show the idle CPU" schedule run workloads/night-shift.txt
check generate "a seed always gives the same workload" schedule generate --seed 87 --count 10
random_run() { # options of generate, then --, then options of run
    generate=
    while [ "$1" != -- ]; do generate="$generate $1"; shift; done
    shift
    # shellcheck disable=SC2086
    schedule generate $generate | schedule run - "$@"
}
check long-chart "a long schedule fits in the chart, with several units of time per column" \
    random_run --seed 3 --count 13 --mean-burst 40 --mean-gap 20 -- --policy rr --quantum 25 --width 60
check many "a workload too large for the chart still has its averages" \
    random_run --seed 1 --count 2000 --mean-burst 8 --mean-gap 10 --

check no-command "a command that does not exist points to the help" schedule shcedule $lunch
check no-file "a file that does not exist points to the samples" schedule run workloads/dinner.txt
check no-policy "a policy that does not exist lists those that do" schedule run $lunch --policy lottery
check wrong-quantum "a quantum of zero says the range" schedule run $lunch --policy rr --quantum 0
check wrong-option "an option of another command is refused" schedule compare $lunch --seed 3
wrong_line() { printf '# snacks\ntoast 0 2\nsoup 1 half\n' | schedule run -; }
check wrong-line "a wrong line is named by its number, with what it should hold" wrong_line

# `script` gives the program a terminal. Every colour starts with the escape character.
colours() { # command line
    script -qec "$1" /dev/null < /dev/null > build/terminal.txt
    if grep -q "$(printf '\033')" build/terminal.txt; then echo colours; else echo "no colours"; fi
}
check colours "there are colours on a terminal" colours "NO_COLOR= build/schedule run $lunch"
check no-color "--no-color turns them off" colours "NO_COLOR= build/schedule run $lunch --no-color"
check no-color-variable "NO_COLOR turns them off" colours "NO_COLOR=1 build/schedule run $lunch"

[ "$record" = yes ] && exit 0
succeed demo "the demo plays to its end" sh demo.sh
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
