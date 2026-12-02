#!/bin/sh
# End-to-end tests of the inventory: each session types a recorded input and compares what the program prints
# with the recorded output. Run make first.
#   sh inventory/tests/sessions.sh            compare
#   sh inventory/tests/sessions.sh --record   write the .expected files from the current program
set -u
cd "$(dirname "$0")/../.."
tests=inventory/tests
work=build/inventory/sessions
record=no
[ "${1:-}" = --record ] && record=yes
failed=0
rm -rf "$work"
mkdir -p "$work"
set --
command -v valgrind > /dev/null 2>&1 && set -- valgrind --quiet --leak-check=full --error-exitcode=99
memcheck=$*

result() { # what the test shows, 0 when it passed
    if [ "$2" -eq 0 ]; then echo "ok      $1"; else failed=$((failed + 1)); echo "FAILED  $1"; fi
}

# Runs a session and compares it. The arguments are what it shows, the name of the recorded files, the exit
# status it should have and the arguments of the program.
session() {
    what=$1 name=$2 wanted=$3
    shift 3
    status=0
    timeout 60 $memcheck build/inventory/inventory "$@" < "$tests/$name.in" > "$work/$name.out" 2>&1 || status=$?
    [ "$record" = no ] || cp "$work/$name.out" "$tests/$name.expected"
    if [ "$status" -eq "$wanted" ] && diff -u "$tests/$name.expected" "$work/$name.out" > "$work/diff"; then
        result "$what" 0
    else
        result "$what" 1
        echo "        | exit status $status, expected $wanted"
        head -20 "$work/diff" | sed 's/^/        | /'
    fi
}

same_lines() { # what the test shows, file, expected lines
    printf '%s\n' "$3" | cmp -s - "$2"
    result "$1" $?
}

session "a new storeroom starts empty, takes two items and is saved under a name typed at the end" first-day 0
same_lines "the saved file has one line for each item" "$work/first-day.txt" "# code;quantity;minimum;price;place;name
10;4;2;7.50;A1;Haunted broom
11;1;3;12.00;A2;Café for ghosts, decaf"

cp inventory/lair.txt "$work/lair.txt"
session "a day in the lair: units come in and go out, an item leaves, and the list is sorted by value" \
    day-in-the-lair 0 "$work/lair.txt"
session "the next day starts from what was saved" next-day 0 "$work/lair.txt"
session "wrong answers get a message that says what to type, and change nothing" mistakes 0 inventory/lair.txt
session "when the input ends, the program says that the changes are lost and exits with 1" input-ends 1

printf '# code;quantity;minimum;price;place;name\n1;1;1;1.00;A1;Duck\n1;1;1;1.00;A2;Impostor duck\n' > "$work/broken.txt"
session "a file with a wrong line is refused by its number and left as it was" broken-file 1 "$work/broken.txt"
grep -q 'Impostor duck' "$work/broken.txt"
result "the refused file still has its lines" $?
session "an option that does not exist shows the usage and exits with 2" wrong-option 2 --colour

NO_COLOR= sh inventory/demo.sh > "$work/demo.out" 2>&1
result "the demo plays to its end" $?

echo "inventory sessions: $([ "$failed" -eq 0 ] && echo all passed || echo "$failed failed")."
[ "$failed" -eq 0 ]
