#!/bin/sh
# Checks the transaction engine: format and lint, the unit tests (with the crashes at every point), then
# end-to-end runs of the command line whose output is compared with tests/expected/, and the demo.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the program prints now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build tests/expected
passed=0 failed=0
export NO_COLOR=1 PYTHONDONTWRITEBYTECODE=1

pass() { passed=$((passed + 1)); echo "ok      $1: $2"; }
fail() { failed=$((failed + 1)); echo "FAILED  $1: $2"; }

# A command that must succeed; its output is shown only when it fails.
quiet() { # name, description, command...
    name=$1 desc=$2
    shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' "build/$name.txt"
    fi
}

# A command whose standard output, standard error and exit status are compared with tests/expected/<name>.txt.
check() { # name, description, arguments of the program...
    name=$1 desc=$2
    shift 2
    python -m transactions "$@" > build/stdout.txt 2> build/stderr.txt
    status=$?
    {
        cat build/stdout.txt
        sed 's/^/stderr: /' build/stderr.txt
        echo "exit $status"
    } > "build/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        pass "$name" "$desc"
    else
        fail "$name" "$desc"
        sed 's/^/        | /' build/diff.txt
    fi
}

if [ "$record" = no ]; then
    quiet format "the sources follow ruff format" ruff format --check .
    quiet lint "the sources pass ruff check with the settings of ruff.toml" ruff check --quiet .
    quiet unit "unit tests: crashes at every point of the workloads and of the recoveries, locks and schedules" \
        python -m unittest discover -s tests
fi

check list "the scenarios that come with the program"
check run-crash-and-recovery "a block that did not commit is on the disk, one that did is not, and the log repairs both" \
    run crash-and-recovery
check run-checkpoint "the recovery starts at the checkpoint, and goes back only for the transaction that it found active" \
    run checkpoint
check run-torn-log "a record that was cut by the crash is not part of the log" run torn-log
check run-rollback "a transaction that gave up before another one changed the key is not undone again" run rollback
check run-locks "the second transaction waits, and reads what the first one left" run locks
check run-lost-update "without locks, an update is lost, and the schedule is not serialisable" run lost-update
check run-deadlock "a circle of two transactions is found, and the youngest one is undone" run deadlock
check run-workload "waiting, stealing, giving up and two checkpoints in one workload" run workload
check crash-test "a crash before each operation on the disk leaves exactly the committed transactions" crash-test
check crash-test-no-write-ahead "without the write-ahead rule, changes that did not commit come back" \
    crash-test --break write-ahead
check crash-test-no-force "without the force at commit, commits that were answered disappear" \
    crash-test --break force-at-commit
check schedule-waits "a serialisable schedule that two-phase locking delays" \
    schedule "r1(A) w2(A) c2 w3(B) c3 r1(B) c1"
check schedule-allowed "a schedule that two-phase locking lets through as it is" \
    schedule "r1(A) r2(A) w2(B) c2 r1(B) w1(C)"
check schedule-deadlock "two readers of the same key that both want to write it" schedule "r1(A) r2(A) w1(A) w2(A)"
check census "every way to mix two transfers" census "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)"
check costs "records read and blocks moved by a recovery, with and without checkpoints" costs
check error-schedule "a word that is not an operation" schedule "r1(A) dance"
check error-scenario "a scenario that does not exist" run atlantis
cat > build/session.txt <<'S'
set A=1
T1 begin
T1 write A = A + 1
T1 read A
T1 write A = A + 1
show data
crash keeping log
T1 commit
recover
quit
S
name=shell desc="typing a scenario, with a wrong line that changes nothing"
python -m transactions shell < build/session.txt > build/shell.txt 2>&1
echo "exit $?" >> build/shell.txt
if [ "$record" = yes ]; then
    cp build/shell.txt tests/expected/shell.txt
    echo "recorded shell"
elif diff -u tests/expected/shell.txt build/shell.txt > build/diff.txt; then
    pass "$name" "$desc"
else
    fail "$name" "$desc"
    sed 's/^/        | /' build/diff.txt
fi
[ "$record" = yes ] && exit 0

quiet demo "the demo plays to the end, and each step prints what it says" sh demo.sh

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
