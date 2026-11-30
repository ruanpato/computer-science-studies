#!/bin/sh
# Builds the subsets program, gives it each line of tests/cases/ and compares what it prints with
# tests/expected/. The program prints the length of the line, the set of letters in it and every subset of
# that set, and writes the subsets to a file named after the letters, in the folder where it runs. Each
# expected file holds what the program prints, then the name and the content of the file it writes.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# The warnings of the program, without their line numbers, so that a change of layout does not show.
build() {
    make -s -B build/subsets > /dev/null 2> build/subsets.log
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' build/subsets.log
    echo "exit $status"
}

# Runs the program on one case in an empty folder; prints its output, its exit status and each file it
# wrote, with the bytes that are not printable shown by cat -v.
run_case() { # input
    rm -rf build/run && mkdir build/run
    (cd build/run && timeout 30 ../subsets < "../../$1")
    echo "exit $?"
    for written in build/run/* build/run/.[!.]*; do
        [ -e "$written" ] || continue
        echo "--- wrote ${written#build/run/}"
        cat "$written"
    done
    rm -rf build/run
}

# Runs a command and shows the bytes of its output that are not printable, as cat -v does.
visible() {
    "$@" | cat -v
}

check build "builds with gcc -Wall -Wextra -Wpedantic" build
check format "subsets.c follows the .clang-format of the repository" clang-format --dry-run --Werror subsets.c
check memcheck "the subsets of Ana Banana read only memory that was written, under Memcheck" sh -c '
    rm -rf build/run && mkdir build/run && cd build/run
    valgrind -q --error-exitcode=1 ../subsets < ../../tests/cases/ana-banana.in > /dev/null 2>&1; echo "exit $?"'
for input in tests/cases/*.in; do
    name=$(basename "$input" .in)
    check "$name" "the letters and the subsets of the line in tests/cases/$name.in" visible run_case "$input"
done

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
