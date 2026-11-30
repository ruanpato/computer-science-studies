#!/bin/sh
# A scripted session of the binomial calculator: each scene gives the same input to the C and the Fortran
# programs, shows what the C program prints and checks that the Fortran one prints exactly the same. The
# session stops with exit status 1 at the first scene where they differ or where the exit status is not the
# expected one. make builds both programs before it.
set -u
cd "$(dirname "$0")"
mkdir -p build
scene=0

if [ -n "${NO_COLOR:-}" ] || [ ! -t 1 ]; then
    strip() { sed 's/\x1b\[[0-9;]*m//g'; }
else
    strip() { cat; }
fi

play() { # expected exit status, story, input
    expected=$1 story=$2 input=$3
    scene=$((scene + 1))
    echo "== Scene $scene. $story"
    echo "   Input, one value per line: $(printf '%s' "$input" | tr '\n' ' ')"
    echo
    printf '%s\n' "$input" | build/binomial-distribution > build/demo-c.txt 2>&1
    c_status=$?
    printf '%s\n' "$input" | build/binomial-distribution-fortran > build/demo-fortran.txt 2>&1
    fortran_status=$?
    strip < build/demo-c.txt | sed 's/^/   | /'
    echo
    if ! cmp -s build/demo-c.txt build/demo-fortran.txt; then
        echo "   The Fortran program printed something else:"
        diff build/demo-c.txt build/demo-fortran.txt | strip | sed 's/^/   | /'
        exit 1
    fi
    if [ "$c_status" -ne "$expected" ] || [ "$fortran_status" -ne "$expected" ]; then
        echo "   Expected exit status $expected; C gave $c_status and Fortran gave $fortran_status."
        exit 1
    fi
    echo "   C and Fortran printed the same lines and both exited with status $expected."
    echo
}

play 0 "Sir Pounce, the office cat, knocks a mug off the desk on 42% of his walks across it. He crosses \
it 20 times a day: how likely are exactly 13 broken mugs, and at most, fewer than, at least or more than 13?" \
    "$(printf '20\n13\n0.42\n-1')"
play 0 "The goalkeeper of the Sleepy Sloths Football Club stops one penalty in ten. In a shoot-out of five \
penalties, how likely is it that she stops at least two?" \
    "$(printf '5\n2\n0.1\n2')"
play 0 "Aunt Zuleica's lottery ticket wins nothing, ever: p = 0. The chance of no win in 7 draws is exactly 1." \
    "$(printf '7\n0\n0\n0')"
play 1 "A bakery wants to know about 25 croissants, but the calculator stops at 20 trials, so it says so \
and exits with status 1." \
    "$(printf '25\n3\n0.5\n0')"

echo "All $scene scenes passed: the C and Fortran versions agree."
