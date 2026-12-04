#!/bin/sh
# Builds the tests, runs them, and compares what the programs print with tests/expected/. No test looks at how long
# something took or at a speedup: they check results, counts of the work and tables of invented measurements.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.." || exit 1
record=no
[ "${1:-}" = --record ] && record=yes
out=build/tests
rm -rf "$out"
mkdir -p "$out"
export TERM="${TERM:-dumb}" NO_COLOR=1
# The threads sleep while they wait, so that the tests do not depend on how busy the machine is.
export OMP_WAIT_POLICY=passive
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2
    shift 2
    "$@" > "$out/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "$out/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "$out/$name.txt" > "$out/diff.txt"; then
        passed=$((passed + 1))
        echo "ok      $name: $desc"
    else
        failed=$((failed + 1))
        echo "FAILED  $name: $desc"
        sed 's/^/        | /' "$out/diff.txt" | head -60
    fi
}

flags="-std=c11 -D_POSIX_C_SOURCE=200809L -ffp-contract=off -Wall -Wextra -Wpedantic -Wshadow -Isrc"
loops="src/input.c src/matrix.c src/memory.c src/scan.c src/stats.c"
openmp="src/matrix_openmp.c src/scan_openmp.c"
mpi="src/matrix_mpi.c src/scan_mpi.c src/mpi_common.c"
sanitizers="-g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all"

with_status() { # command...: what it prints, then its exit status
    "$@"
    echo "exit status $?"
}

# ---- the build ----

warnings() { # the warnings of all files, without their lines, so that a change of layout does not show
    make -s -B > /dev/null 2> "$out/make.log"
    status=$?
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "$out/make.log"
    echo "exit status $status"
}
check build "both programs build without a warning" warnings
check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror src/*.c src/*.h tests/*.c tests/*.h

# ---- threads ----

all_passed() { # command...: whether all checks of a test program passed, without their number
    "$@" > "$out/program.log" 2>&1
    status=$?
    sed 's/^\([0-9]*\) of \1 checks passed$/all checks passed/' "$out/program.log"
    echo "exit status $status"
}

# shellcheck disable=SC2086 # the lists of flags and files have to be split
{
    gcc $flags -O2 -fopenmp -o "$out/threads" tests/threads_test.c $loops $openmp -lm &&
        gcc $flags $sanitizers -fopenmp -o "$out/threads-asan" tests/threads_test.c $loops $openmp -lm &&
        mpicc $flags -O2 -o "$out/processes" tests/processes_test.c $loops $mpi -lm &&
        mpicc $flags $sanitizers -o "$out/processes-asan" tests/processes_test.c $loops $mpi -lm
} || exit 1

check threads "OpenMP with 1 to 17 threads gives the bits of the sequential program, with the expected work" \
    all_passed "$out/threads"
check threads-sanitizers "the same without a wrong address, a leak or undefined behaviour" all_passed "$out/threads-asan"
check threads-memcheck "no value is read before it is written, in OpenMP code under Memcheck" \
    all_passed valgrind -q --error-exitcode=9 "$out/threads" --small

# ---- data races ----

# Builds the threads test on POSIX threads instead of libgomp, perhaps with a changed copy of a source, and counts how
# many places race according to Helgrind.
races() { # folder with the sources of the parallel programs
    rm -f "$out"/race-*.o
    for file in matrix_openmp scan_openmp; do
        # shellcheck disable=SC2086
        gcc $flags -g -O1 -fopenmp -c -o "$out/race-$file.o" "$1/$file.c" || return
    done
    # shellcheck disable=SC2086
    gcc $flags -g -O1 -fopenmp -c -o "$out/race-test.o" tests/threads_test.c &&
        gcc $flags -g -O1 -pthread -o "$out/race" tests/openmp_on_pthreads.c "$out"/race-*.o $loops -lm || return
    valgrind --tool=helgrind --log-file="$out/helgrind.log" "$out/race" --small > "$out/race.log" 2>&1
    sed -n 's/^==[0-9]*== ERROR SUMMARY: \([0-9]*\) errors.*/\1/p' "$out/helgrind.log"
}

changed() { # name, file, sed command: a copy of the parallel programs with a mistake
    mkdir -p "$out/$1"
    cp src/matrix_openmp.c src/scan_openmp.c "$out/$1"
    sed -i "$3" "$out/$1/$2"
    if cmp -s "src/$2" "$out/$1/$2"; then
        echo "the mistake is not in the copy"
    elif [ "$(races "$out/$1")" -gt 0 ]; then
        echo "a race"
    else
        echo "no race"
    fi
}

check races "Helgrind finds no data race in the programs with OpenMP" races src
check races-barrier "Helgrind does find one when the barrier after the first step of the scan is missing" \
    changed no-barrier scan_openmp.c '/#pragma omp barrier/d'
check races-single "and when the threads do not wait for the offsets" \
    changed no-wait scan_openmp.c 's/^#pragma omp single$/#pragma omp single nowait/'
check races-reduction "and when the threads count their work without a reduction" \
    changed no-reduction matrix_openmp.c 's/reduction(+ : total)/shared(total)/'

# ---- processes ----

processes() { # number, command...
    number=$1
    shift
    mpirun --oversubscribe --bind-to none -n "$number" "$@"
}

check processes "MPI with 1 to 17 processes gives the same bits, with the expected work and number of messages" \
    all_passed processes 17 "$out/processes"
# Open MPI does not free all of its own memory, so that the leaks are left to Memcheck.
check processes-sanitizers "the same without a wrong address or undefined behaviour" \
    all_passed env ASAN_OPTIONS=detect_leaks=0 mpirun --oversubscribe --bind-to none -n 5 "$out/processes-asan" --small
check processes-memcheck "no value is read before it is written and no memory is lost, in three processes under Memcheck" \
    all_passed processes 3 valgrind -q --leak-check=full --show-leak-kinds=definite --errors-for-leak-kinds=definite \
    --suppressions=tests/openmpi.supp --error-exitcode=9 "$out/processes" --small

lost() { # a copy of the scan that never frees its block
    sed '/free(my_x);/d' src/scan_mpi.c > "$out/scan_mpi.c"
    # shellcheck disable=SC2086
    mpicc $flags -g -O1 -o "$out/lost" tests/processes_test.c $loops src/matrix_mpi.c "$out/scan_mpi.c" \
        src/mpi_common.c -lm
    processes 2 valgrind -q --leak-check=full --show-leak-kinds=definite --errors-for-leak-kinds=definite \
        --suppressions=tests/openmpi.supp --error-exitcode=9 "$out/lost" --small 2>&1 |
        sed -n 's/.* by 0x[0-9A-F]*: \(scan_mpi\) .*/lost in \1/p' | sort -u
}
check processes-leak "Memcheck does find a block that the prefix sum forgets to free" lost

# ---- the commands that always print the same ----

check help "the help" build/speedup help
check explain "the prefix sum of 15 numbers step by step, with 4 threads and with 4 processes" build/speedup explain
check explain-uneven "more workers than numbers: some blocks are empty" build/speedup explain --size 3 --workers 5
check limits "Amdahl's law and the limits of the prefix sum" build/speedup limits
check rounding "a parallel prefix sum of doubles has other bits" build/speedup rounding

mistakes() {
    for arguments in "" "sing" "scan --size" "scan --size ten" "scan --size 1,,2" "scan --size 257Mi" "scan --kernel rows" \
        "multiply --size 8193" "multiply --workers 0" "multiply --workers 1,2,x" "multiply --runs 4" "multiply extra" \
        "multiply --kernel fast" "scan --join hands" "explain --workers 9" "limits --size 3" "report" "report tests/check.h" \
        "report no-such-file" "study --workers 200" "study --out tests/check.h/x --quick"; do
        echo "\$ speedup $arguments"
        # shellcheck disable=SC2086
        build/speedup $arguments 2>&1 | head -1
        # shellcheck disable=SC2086
        build/speedup $arguments > /dev/null 2>&1
        echo "exit status $?"
    done
}
check mistakes "each mistake in a command has a message and the exit status 2" mistakes

# ---- the tables and the charts, from invented measurements ----

check report "speedup, efficiency, limits and serial parts of measurements made up so that they can be worked out by hand" \
    build/speedup report tests/measurements.csv --out "$out/report"

svg() { # folder: what each chart has, if it is valid XML
    python3 - "$1" << 'PYTHON'
import pathlib, sys, xml.etree.ElementTree as tree
ns = "{http://www.w3.org/2000/svg}"
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.svg")):
    root = tree.parse(path).getroot()
    print(f"{path.name}: {len(root.findall(ns + 'polyline'))} lines, {len(root.findall(f'{ns}circle/{ns}title'))} tooltips")
PYTHON
}
check charts "the charts are valid XML and have their lines and points" svg "$out/report"
check chart-points "a chart has the speedups of the table as tooltips" \
    sed -n 's/.*<title>\(.*workers.*\)<.title>.*/\1/p' "$out/report/multiply-speedup.svg"

# ---- from end to end ----

numbers() { # command...: its output without the times and what follows from them
    "$@" > "$out/numbers.log" 2>&1
    status=$?
    sed -n -e 's/^\(  [A-Za-z, ]*[a-zA-Z]  *[0-9][0-9]*  *[0-9MK][0-9iMK]*\)  *[0-9].*/\1/p' -e '/^Every/p' -e '/^speedup:/p' \
        "$out/numbers.log"
    echo "exit status $status"
}
check multiply "two matrices of 7 rows with up to 9 threads and processes: some have no row" \
    numbers build/speedup multiply --size 7 --workers 1,3,9 --runs 3
check multiply-tiny "matrices of 0 and of 1" numbers build/speedup multiply --size 0,1 --workers 2 --runs 1
check scan "the prefix sum of arrays of 0, 1 and 100000 numbers" \
    numbers build/speedup scan --size 0,1,100000 --workers 1,4 --runs 3
check scan-library "the prefix sum whose processes use MPI_Scan" \
    numbers build/speedup scan --size 1000 --workers 5 --runs 1 --join library

check mpirun "mpirun starts speedup-mpi directly, and one process says what is wrong" \
    sh -c 'mpirun --oversubscribe --bind-to none -n 4 build/speedup-mpi scan --size 1000 --runs 3 |
        sed "s/median.*total/... total/"
        mpirun --oversubscribe --bind-to none -n 4 build/speedup-mpi dance 2>&1 | grep -c "^usage"'

# A program with MPI that finds a difference, and one that is not there.
broken() {
    mkdir -p "$out/broken"
    cp build/speedup "$out/broken/speedup"
    printf '#!/bin/sh\necho "%s"\n' "problem scan variant doubling size 10 processes 2 runs 1 median 1 fastest 1 slowest 1 \
distribute 0 compute 1 collect 0 total 10 busiest 10 wrong 1" > "$out/broken/speedup-mpi"
    chmod +x "$out/broken/speedup-mpi"
    with_status "$out/broken/speedup" scan --size 10 --workers 2 --runs 1
    rm "$out/broken/speedup-mpi"
    with_status "$out/broken/speedup" scan --size 10 --workers 2 --runs 1 2>&1 | grep '^speedup\|^exit'
    with_status env PATH=/nowhere "$out/broken/speedup" scan --size 10 --workers 2 --runs 1
}
check broken "a result that differs, a program that is missing and a machine without mpirun end with the exit status 1" broken

study() {
    build/speedup study --quick --workers 1,2,3 --runs 1 --out "$out/study/new folder" > "$out/study.log" 2>&1
    echo "exit status $?"
    cut -d, -f1-6,12 "$out/study/new folder/measurements.csv" | sed 1d
    svg "$out/study/new folder"
    # The report of the file has the same tables as the study.
    build/speedup report "$out/study/new folder/measurements.csv" --out "$out/study/again" > "$out/report.log" 2>&1
    grep '^   *[a-zA-Z0-9]' "$out/study.log" > "$out/study-tables.txt"
    grep '^   *[a-zA-Z0-9]' "$out/report.log" > "$out/report-tables.txt"
    cmp "$out/study-tables.txt" "$out/report-tables.txt" && echo "the report has the same tables"
}
check study "a quick study measures everything, checks every result, and writes a table and six charts" study

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
