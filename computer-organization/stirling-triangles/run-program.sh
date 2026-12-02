#!/bin/sh
# Runs one program of programs/ in RARS, without its window, together with the routines of lib/ and the
# input routines of the RISC-V exercises. The program reads standard input, and the exit status is the
# program's.
#
#   sh run-program.sh [triangle]    a triangle of either kind, by one of three methods
#   sh run-program.sh words         the values alone, one per line
#   sh run-program.sh --help        says this
#
# RARS writes its own messages on standard error; the script drops the one that says the program ended
# and passes any other on, after the output of the program.
set -u
cd "$(dirname "$0")"

usage() {
    echo "Programs:"
    echo "  triangle   a triangle of either kind, by one of three methods (the default)"
    echo "  words      the values alone, one per line, by the 32-bit recursion"
    echo
    echo "Run one with: ./run computer-organization/stirling-triangles run <program>"
}

program=${1:-triangle}
case "$program" in
    triangle) ;;
    words)
        [ -t 0 ] && echo "Type the kind (1 or 2) and the rows (1 to 13 or 15), one number per line." >&2
        ;;
    --help | -h)
        usage
        exit 0
        ;;
    *)
        echo "There is no program named '$program'." >&2
        usage >&2
        exit 2
        ;;
esac

messages=$(mktemp)
trap 'rm -f "$messages"' EXIT
# ae2: exit status 2 when the program does not assemble; se3: 3 when it stops with a runtime error;
# me: RARS messages on standard error.
rars ae2 se3 me "programs/$program.s" lib/*.s ../riscv/lib/io.s 2>"$messages"
status=$?
grep -v -x -e '' -e 'Program terminated by calling exit' "$messages" >&2
exit "$status"
