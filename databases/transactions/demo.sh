#!/bin/sh
# A scripted session: the log, the recovery and the locks, one after the other. It plays by itself, says what each
# step shows and stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
mkdir -p build
step=0

show() { # what the step shows, a line that it has to print, the arguments of the program
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$1"
    expected=$2
    shift 2
    status=0
    python -m transactions "$@" > build/demo-step.txt || status=$?
    cat build/demo-step.txt
    grep -qF -- "$expected" build/demo-step.txt || {
        echo "error: the step did not print: $expected" >&2
        exit 1
    }
}

show "A crash in the middle of a payment, and the log that repairs it. Lines with 'log' are the records as they are
   written, with their positions, and lines with 'disk' are what moved." \
    "as expected: A=70 B=80 C=10" run crash-and-recovery

show "With a checkpoint, the recovery does not go back to the start of the log." \
    "recovery: read 8 records, from position 179" run checkpoint

show "The same idea, tried at every point: a workload crashes before each operation on the disk, and what comes back
   has to be exactly the transactions that committed." \
    "all of them right." crash-test

step=$((step + 1))
printf '\n== %d. The rules are there for a reason. An engine that writes a block before its record ends wrong.\n\n' "$step"
if python -m transactions crash-test --break write-ahead > build/demo-step.txt; then
    echo "error: nothing went wrong without the rule" >&2
    exit 1
fi
grep 'wrong' build/demo-step.txt | head -n 5
echo "..."
grep 'ended wrong' build/demo-step.txt

show "Checkpoints cost writes while the database works, and save reading when it starts again." \
    "every 100" costs

show "Two customers at the same time, without locks. Three and four loaves leave, and only four are missed." \
    "not conflict-serialisable" run lost-update

show "The same two with two-phase locking. The second one waits, and reads what the first one left." \
    "as expected: loaves=3" run locks

show "Locks have a price: two transactions can wait for each other forever. The circle is found, and one of them goes." \
    "DEADLOCK: T2 -> T1 -> T2. The youngest, T2, is aborted." run deadlock

show "A schedule that is serialisable, as if T3, T1 and T2 ran one after the other, and that two-phase locking delays." \
    "Something had to wait" schedule "r1(A) w2(A) c2 w3(B) c3 r1(B) c1"

show "Every way to mix two transfers. None of the results of two-phase locking is wrong, and it also delays many
   schedules that would have been right." \
    "results of two-phase locking that are not serialisable    0" \
    census "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)"

printf '\nThe demo is over. ./run databases/transactions run shell takes the lines of a scenario one by one.\n'
