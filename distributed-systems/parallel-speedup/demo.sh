#!/bin/sh
# A session without input: what the programs do, step by step. Ends with an error when a step fails.
set -eu
cd "$(dirname "$0")"

step=0
scene() { # title, what it shows
    step=$((step + 1))
    printf '\n━━━ %d. %s\n%s\n\n' "$step" "$1" "$2"
}
play() { # the arguments of speedup
    echo "\$ speedup $*"
    build/speedup "$@"
}

scene "A prefix sum that does not wait for its left side" \
    "Each sum needs the one before it, so the loop looks sequential. In two steps over blocks it is not."
play explain

scene "What can be gained at all" \
    "The two steps do nearly every addition twice. The limit is there before the first measurement."
play limits

scene "Why the numbers are integers" \
    "Blocks mean other groups of additions, and doubles round differently in each of them."
play rounding --size 64Ki

scene "Three orders of three loops" \
    "The same products, added in the same order, with the same bits. Only the walk through memory changes."
play kernels --size 64,256 --runs 3

scene "Matrix multiplication: threads and processes" \
    "The threads share the matrices. The processes get copies, and the last column says what is left without them."
play multiply --size 256 --workers 1,2,4 --runs 5

scene "More processes than rows" \
    "Two rows and five workers: three of them have nothing to do, and the result is still right."
play multiply --size 2 --workers 5 --runs 1

scene "Prefix sum: threads and processes" \
    "An addition is cheap and memory is not: sending the array to the processes costs more than summing it."
play scan --size 4Mi --workers 1,2,4 --runs 5

scene "The sums of the processes" \
    "A chain sends few messages, one after the other. Doubling sends more of them, several at a time."
play join --workers 4,8 --runs 1

scene "A study in small" \
    "Several sizes, the same work for more workers, more work for more workers, and charts of all that."
play study --quick --workers 1,2,4 --runs 3 --out build/demo > build/demo.log 2>&1
head -1 build/demo.log
tail -7 build/demo.log

echo
echo "The end. The charts are in build/demo; ./run distributed-systems/parallel-speedup run study makes the real ones."
