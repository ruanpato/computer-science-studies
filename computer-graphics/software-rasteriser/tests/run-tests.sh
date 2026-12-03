#!/bin/sh
# Runs the tests that make built: the unit tests, the pictures of the ordinary program and of the one with AddressSanitizer
# and UBSan, the command line, Valgrind, the format of the code and the demo.
set -u
cd "$(dirname "$0")/.."
temporary=$(mktemp -d) || exit 1
trap 'rm -rf "$temporary"' EXIT
failed=0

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
    build/checked/rasteriser "$@" > "$temporary/out" 2>&1
    found=$?
    if [ "$found" -ne "$status" ] || ! grep -qF -- "$message" "$temporary/out"; then
        failed=1
        echo "FAILED  rasteriser $*: status $found instead of $status, or not the message \"$message\":"
        cat "$temporary/out"
    fi
}

run "" build/checked/unit_tests
run "" python3 tests/pictures_test.py build/rasteriser
run "" python3 tests/pictures_test.py build/checked/rasteriser

before=$failed
refuse 2 "a scene is missing"
refuse 2 "there is no option --teapot" --teapot scenes/marbles.scene
refuse 2 "--size needs something like 640x400" scenes/marbles.scene --size 640
refuse 2 "--size needs a value" scenes/marbles.scene --size
refuse 2 "--samples needs a whole number from 1 to 8, and not 9" scenes/marbles.scene --samples 9
refuse 2 "at most 4096 pixels on each side" scenes/marbles.scene --size 5000x10 --samples 4
refuse 2 "--show does not know smell" scenes/marbles.scene --show smell
refuse 2 "--shading needs pixel or flat, and not round" scenes/marbles.scene --shading round
refuse 2 "one scene at a time" scenes/marbles.scene scenes/bus-stop.scene
refuse 1 "scenes/nowhere.scene: No such file" scenes/nowhere.scene
refuse 1 "picture.ppm: No such file" scenes/marbles.scene -o "$temporary/nowhere/picture.ppm"
refuse 0 "usage: rasteriser [options]" --help
[ "$failed" -eq "$before" ] && echo "ok      a wrong command line ends with a message that says what was expected"

if command -v valgrind > /dev/null; then
    run "Valgrind finds no error and no memory that is lost, with a good scene" \
        valgrind -q --leak-check=full --show-leak-kinds=all --error-exitcode=9 \
        build/rasteriser scenes/bus-arrives.scene --size 64x40 --preview 40 --timing 2 -o "$temporary/picture.ppm"
    printf 'texture a\npixel x #ffffff\nrow xx\nbox 1 1 1 color #ffffff\nmesh nowhere.obj\n' > "$temporary/wrong.scene"
    valgrind -q --leak-check=full --show-leak-kinds=all --error-exitcode=9 \
        build/rasteriser "$temporary/wrong.scene" > "$temporary/out" 2>&1
    if [ $? -eq 1 ]; then
        echo "ok      Valgrind finds nothing with a scene that is refused half way, either"
    else
        failed=1
        cat "$temporary/out"
        echo "FAILED  Valgrind, with a scene that is refused half way"
    fi
fi
if command -v clang-format > /dev/null; then
    run "the code follows the .clang-format of the repository" \
        clang-format --dry-run --Werror src/*.c src/*.h tests/*.c tests/*.h
fi
run "the demo plays to the end" sh demo.sh

[ "$failed" -eq 0 ] && echo "All the tests passed."
exit "$failed"
