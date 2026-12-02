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

paging() { build/paging-checked "$@"; }

if [ "$record" = no ]; then
    succeed format "the C files follow the .clang-format of the repository" \
        clang-format --dry-run --Werror ./*.c ./*.h tests/*.c tests/*.h
    succeed unit "strings solved by hand, the versions with lists and the properties" build/unit_tests
    succeed unit-checked "the same tests with AddressSanitizer and UndefinedBehaviorSanitizer" \
        build/unit_tests-checked
fi

cookbook=strings/cookbook.txt
traces=../../computer-organization/cache-simulator/traces
check help "the help names every policy and every option" paging help
check run "without options, the faults of LRU with three frames" paging run $cookbook
for policy in fifo lru optimal clock; do
    check "verbose-$policy" "--verbose shows the frames after each reference, and why a page leaves" \
        paging run $cookbook --policy $policy --verbose
done
check table "the table has the faults and the fault rate of every policy for each number of frames" \
    paging table $cookbook
check belady "the table points out that FIFO and the clock fault more with four frames than with three" \
    paging table strings/belady.txt
check loop "a loop through five songs always faults with four frames, unless the policy knows the future" \
    paging table strings/karaoke.txt
check generate "a seed always gives the same references" paging generate --seed 88
paging generate --seed 88 --count 2000 --pages 60 > build/phases.txt
check long-table "with many pages, the table skips some numbers of frames" paging table build/phases.txt
check zoom "--min-frames, --max-frames and --step choose the rows" \
    paging table build/phases.txt --min-frames 3 --max-frames 8 --step 1
check plot "the plot has one mark for each policy, and its own scale" \
    paging plot build/phases.txt --min-frames 4
check working-set "the working set takes more frames when the process needs them, and fewer when it does not" \
    paging working-set build/phases.txt
check trace "a trace recorded for the cache simulator is also a string of references" \
    paging table $traces/matrix-columns.trace --page-size 256

check no-command "a command that does not exist points to the help" paging rnu $cookbook
check no-file "a file that does not exist points to the samples" paging run strings/novel.txt
check no-policy "a policy that does not exist lists those that do" paging run $cookbook --policy psychic
check no-frames "a memory without frames is refused, with the range" paging run $cookbook --frames 0
check wrong-option "an option of another command is refused" paging table $cookbook --frames 3
check wrong-page-size "a page size that is not a power of two is refused" \
    paging run $traces/ping-pong.trace --page-size 100
wrong_page() { printf '# recipe\n1 2\n3 soup 4\n' | paging run -; }
check wrong-page "a wrong page is named, with its line" wrong_page
check no-page-size "a trace without --page-size is refused at its first access" paging run $traces/ping-pong.trace

# `script` gives the program a terminal. Every colour starts with the escape character.
colours() { # command line
    script -qec "$1" /dev/null < /dev/null > build/terminal.txt
    if grep -q "$(printf '\033')" build/terminal.txt; then echo colours; else echo "no colours"; fi
}
check colours "there are colours on a terminal" colours "NO_COLOR= build/paging table $cookbook"
check no-color "--no-color turns them off" colours "NO_COLOR= build/paging table $cookbook --no-color"
check no-color-variable "NO_COLOR turns them off" colours "NO_COLOR=1 build/paging table $cookbook"

[ "$record" = yes ] && exit 0
succeed demo "the demo plays to its end" sh demo.sh
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
