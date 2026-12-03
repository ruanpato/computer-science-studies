#!/bin/sh
# Scripted sessions of the structures with a command program. It plays by itself, says what each step shows and
# stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
step=0

show() { # program, what the step shows, the commands, a line that it has to print
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$2"
    printf "$3" | "build/$1" | tee build/demo.out | sed 1d
    grep -qxF -- "$4" build/demo.out || { echo "error: the step did not print the line: $4" >&2; exit 1; }
}

queue_and_deque() {
    show queue-and-deque/queues \
        "A queue for the bathroom of a monster hostel. The Duck came first, so the Duck goes first." \
        'enqueue Duck Moose Yeti\ndequeue\n' 'Duck left.'
    show queue-and-deque/queues \
        "The front moves, and nobody is shifted: the back goes around into the slot that the Duck gave up. One more
   than fits makes the array double, with everybody in order from slot 0." \
        'enqueue Duck Moose Yeti\ndequeue\nenqueue Gnome Kraken\nenqueue Bigfoot\n' \
        '  order  Moose, Yeti, Gnome, Kraken, Bigfoot'
    show queue-and-deque/queues \
        "The same array works at both ends. The Kraken has a reservation and goes in at the front; the Gnome, last
   in the line, gives up and leaves by the back." \
        'push-back Duck Gnome\npush-front Kraken\npop-back\n' '  order  Kraken, Duck'
}

heap() {
    show heap/priority_queue \
        "A to-do list that always knows the most urgent task. A new task goes in at the end of the array and climbs
   while it goes before its parent: 2 comparisons take the fire to the top." \
        "insert 5 water the plastic plants\ninsert 3 feed the dragon\ninsert 8 alphabetise the spice rack
insert 1 put out the dragon's fire\n" 'Added with 2 comparisons.'
    show heap/priority_queue \
        "Taking the first task out puts the last one at the top, and it goes down to its place." \
        "insert 1 put out the dragon's fire\ninsert 3 feed the dragon\ninsert 8 alphabetise the spice rack
insert 5 water the plastic plants\nnext\n" "Next: put out the dragon's fire (priority 1), taken out with 2 comparisons."
    show heap/priority_queue \
        "A heap from 15 numbers at once, in the worst order, takes fewer than 2 comparisons for each." \
        'build 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1\n' \
        'Built from 15 numbers with 22 comparisons, less than 2 per number.'
    show heap/priority_queue "The heap sort: the same heap, over the array to sort." \
        'sort 5 3 8 1 9 2\n' 'Sorted with 15 comparisons: 1 2 3 5 8 9'
    step=$((step + 1))
    printf '\n== %d. What each operation of the heap costs, as the number of keys grows.\n\n' "$step"
    build/heap/heap_costs
}

sorting() {
    step=$((step + 1))
    printf '\n== %d. Nine sorts put 2048 numbered socks in order, from four baskets: shuffled, already in order, backwards, and
   with only 16 different numbers. Twice the socks take 4 times the comparisons, or little more than 2.\n\n' "$step"
    BENCH_OUT=build/demo-bench sh sorting-bench/bench.sh --largest 2048 --runs 3 2> /dev/null | tee build/demo.out
    grep -q '^merge sort  *random  *2,048 ' build/demo.out || { echo "error: the table has no merge sort" >&2; exit 1; }
    step=$((step + 1))
    printf '\n== %d. The quick sort with 256 KiB of stack: 8192 shuffled socks are fine, and 8192 socks that were already in
   order are too deep for it.\n\n' "$step"
    quick="build/sorting-bench/sorting_bench --algorithm quick --largest 8192 --runs 1"
    (ulimit -s 256 && $quick --input random 2> /dev/null | tail -1)
    if sh -c "ulimit -c 0; ulimit -s 256; $quick --input sorted; exit \$?" > build/demo.out 2> /dev/null; then
        echo "error: the stack was enough" >&2
        exit 1
    fi
    tail -1 build/demo.out
    echo "and at twice that size the system stops the program: there is no stack left."
}

red_black_tree() {
    show red-black-tree/red_black_set \
        "A red-black tree, with the red nodes in parentheses. Seven keys in ascending order would be a list in a plain
   search tree; here the rotations and the colours keep it short." \
        'insert 1 2 3 4 5 6 7\nlevels\n' '  level 3: (5) (7)'
    show red-black-tree/red_black_set \
        "Without the 1, the paths on its side have a black node less than the others. One rotation gives it back." \
        'insert 1 2 3 4 5\nremove 1\norder\n' '2 3 4 5'
}

b_tree() {
    show b-tree/b_tree_index \
        "The index of a library in a haunted castle, by the year of the book. A node holds up to 3 years. A full one is
   cut in two before another year goes into it, and the tree grows at the root." \
        'insert 1764 1818 1847\ninsert 1886 1897\ninsert 1898 1911 1922 1931\nfind 1897\n' \
        '1897 is in row 5: 3 nodes read.'
    show b-tree/b_tree_index \
        "The ghosts borrow some books forever. A node left with too few years gets one from a sibling, or joins it." \
        'insert 1764 1818 1847 1886 1897\nremove 1764\nremove 1818 1847\norder\n' '1886 1897'
    show b-tree/b_tree_index \
        "With up to 5 years in a node, the same index has one level less, and a range reads only the nodes it needs." \
        'degree 3\ninsert 1764 1818 1847 1886 1897 1898 1911 1922 1931\nrange 1890 1915\n' \
        '3 keys: 3 nodes read.'
}

comparison() {
    step=$((step + 1))
    printf '\n== %d. The same keys in the AVL tree, in the red-black tree and in two B-trees.\n\n' "$step"
    build/red-black-tree/tree_comparison
}

queue_and_deque
heap
sorting
red_black_tree
b_tree
comparison

echo "The demo is over. The README of each folder shows how to type the commands by hand."
