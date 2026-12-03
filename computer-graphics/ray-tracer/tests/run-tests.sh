#!/bin/sh
# Runs the tests that make built: the unit tests, the pictures of the ordinary program and of the one with AddressSanitizer
# and UBSan, the command line, Valgrind and Helgrind, the format of the code and the demo.
set -u
cd "$(dirname "$0")/.."
temporary=$(mktemp -d) || exit 1
trap 'rm -rf "$temporary"' EXIT
failed=0
rasteriser=../software-rasteriser

run() { # description, command...
    description=$1
    shift
    if "$@" > "$temporary/out" 2>&1; then
        [ -z "$description" ] && cat "$temporary/out" || echo "ok      $description"
    else
        failed=1
        cat "$temporary/out"
        echo "FAILED  ${description:-$*}"
    fi
}

refuse() { # status, what the message has, options...
    status=$1 message=$2
    shift 2
    build/checked/tracer "$@" > "$temporary/out" 2>&1
    found=$?
    if [ "$found" -ne "$status" ] || ! grep -qF -- "$message" "$temporary/out"; then
        failed=1
        echo "FAILED  tracer $*: status $found instead of $status, or not the message \"$message\":"
        cat "$temporary/out"
    fi
}

run "" build/checked/unit_tests
run "" python3 "$rasteriser/tests/pictures_test.py" build/tracer
run "" python3 "$rasteriser/tests/pictures_test.py" build/checked/tracer

before=$failed
refuse 2 "a scene is missing"
refuse 2 "there is no option --teapot" --teapot scenes/glass.scene
refuse 2 "--bounces needs a whole number from 0 to 16, and not 17" scenes/glass.scene --bounces 17
refuse 2 "--threads needs a whole number from 1 to 256, and not 0" scenes/glass.scene --threads 0
refuse 2 "--threads needs a value" scenes/glass.scene --threads
refuse 2 "--show needs picture or work, and not smell" scenes/glass.scene --show smell
refuse 2 "at most 2048 pixels on each side" scenes/glass.scene --size 3000x10 --samples 8 --compare
refuse 1 "scenes/nowhere.scene: No such file" scenes/nowhere.scene
refuse 1 "picture.ppm: No such file" scenes/glass.scene --size 16x10 -o "$temporary/nowhere/picture.ppm"
refuse 0 "usage: tracer [options]" --help
refuse 0 "and mirrors and glass" scenes/glass.scene --size 32x20 --compare -o "$temporary/picture.ppm"
refuse 0 "the medians of 2 runs with 3 threads" scenes/glass.scene --size 32x20 --timing 2 --threads 3 -o "$temporary/picture.ppm"
[ "$failed" -eq "$before" ] && echo "ok      the options do what the help says, and a wrong one ends with what was expected"

if command -v valgrind > /dev/null; then
    run "Valgrind finds no error and no memory that is lost" \
        valgrind -q --leak-check=full --show-leak-kinds=all --error-exitcode=9 \
        build/tracer scenes/glass.scene --size 48x30 --threads 3 --preview 40 -o "$temporary/picture.ppm"
    run "Helgrind finds no data race between 8 threads" \
        valgrind -q --tool=helgrind --error-exitcode=9 \
        build/tracer scenes/glass.scene --size 48x30 --threads 8 -o "$temporary/picture.ppm"
fi
if command -v clang-format > /dev/null; then
    run "the code follows the .clang-format of the repository" \
        clang-format --dry-run --Werror src/*.c src/*.h tests/*.c
fi
run "the demo plays to the end" sh demo.sh

[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
