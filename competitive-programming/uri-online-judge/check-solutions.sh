#!/bin/sh
# Builds every solution of the URI Online Judge works and runs each one on its inputs.
#
#   sh check-solutions.sh                 the four folders next to this script: c, cpp, pascal and python
#   sh check-solutions.sh <folder>...     only these folders; a work runs `sh ../check-solutions.sh .`
#
# A solution is a source file whose name starts with the number of its problem: 1001.cpp, 1050DDD.c.
# A C, C++ or Pascal solution is built with `make build/<name>` in its folder, so the flags and the list of
# files allowed to warn are the ones of that Makefile; a Python solution is compiled by python3 without
# writing anything.
#
# The cases of problem <p> are in/<p>in<n> (an input) and out/<p>out<n> (the output recorded for it). For each
# case the solution runs on the input, or on no input when there is none, and:
#   - when the output is recorded, what it prints must be that output;
#   - when it is not, the solution must end without an error.
# A problem listed in the unfinished.txt of its folder has a solution that is not finished: its cases run,
# and a case that fails is reported without failing the check.
# In a folder with a known-memory-errors.txt (C and C++), when Valgrind is installed, each case also runs
# under it and fails on any memory error or leak, except for the problems that file lists.
#
# One line per solution says whether it was built and how many cases ran. The script ends with 1 when a
# solution does not build, a case fails, or a recorded output has no solution.
set -u
here=$(cd "$(dirname "$0")" && pwd)
[ "$#" -gt 0 ] || set -- "$here/c" "$here/cpp" "$here/pascal" "$here/python"

memcheck=no
command -v valgrind > /dev/null 2>&1 && memcheck=yes
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
total_failed=0

# Prints the case numbers of a problem, from its inputs and its recorded outputs, in numeric order.
case_ids() { # problem
    for f in in/"$1"in* out/"$1"out*; do
        [ -e "$f" ] || continue
        name=${f##*/}
        echo "${name##*[a-z]}"
    done | sort -n -u
}

check_folder() { # folder
    cd "$1" || { echo "FAILED  $1: no such folder"; total_failed=$((total_failed + 1)); return; }
    folder=$(basename "$(pwd)")
    sources=$(ls -- *.c *.cpp *.pas *.py 2> /dev/null | LC_ALL=C sort)
    built=0 not_built=0 ran=0 matched=0 failed=0 cases_run=0 problems=" "
    folder_memcheck=no
    [ "$memcheck" = yes ] && [ -e known-memory-errors.txt ] && folder_memcheck=yes
    echo "== $folder"
    for source in $sources; do
        stem=${source%.*}
        problem=$(echo "$stem" | sed 's/[^0-9].*//')
        problems="$problems$problem "
        case "$source" in
            *.py)
                set -- python3 "$source"
                python3 -c 'import sys; compile(open(sys.argv[1]).read(), sys.argv[1], "exec")' "$source" \
                    > "$tmp/build.log" 2>&1 ;;
            *)
                set -- "build/$stem"
                make -s "build/$stem" > "$tmp/build.log" 2>&1 ;;
        esac
        if [ "$?" -ne 0 ]; then
            not_built=$((not_built + 1)); failed=$((failed + 1))
            echo "FAILED  $source: does not build"; head -20 "$tmp/build.log" | sed 's/^/        | /'
            continue
        fi
        built=$((built + 1))
        inputs=0 outputs=0 run_only=0 unfinished_failed=0 problem_failed=no
        unfinished=no
        [ -e unfinished.txt ] && grep -qx "$problem" unfinished.txt && unfinished=yes
        for id in $(case_ids "$problem"); do
            input=in/${problem}in$id expected=out/${problem}out$id
            [ -e "$input" ] && inputs=$((inputs + 1))
            [ -e "$input" ] || input=/dev/null
            cases_run=$((cases_run + 1))
            status=0
            timeout 5 "$@" < "$input" > "$tmp/actual" 2> "$tmp/stderr" || status=$?
            if [ "$unfinished" = yes ]; then
                if [ "$status" -ne 0 ]; then
                    unfinished_failed=$((unfinished_failed + 1))
                    echo "note    $source (case $id): unfinished, ended with status $status"
                elif [ -e "$expected" ] && ! cmp -s "$expected" "$tmp/actual"; then
                    unfinished_failed=$((unfinished_failed + 1))
                    echo "note    $source (case $id): unfinished, the output differs from $expected"
                elif [ -e "$expected" ]; then
                    outputs=$((outputs + 1))
                else
                    run_only=$((run_only + 1))
                fi
                continue
            fi
            if [ -e "$expected" ]; then
                if ! diff -u "$expected" "$tmp/actual" > "$tmp/diff"; then
                    problem_failed=yes
                    echo "FAILED  $source (case $id): the output differs from $expected"
                    head -20 "$tmp/diff" | sed 's/^/        | /'
                    continue
                fi
                outputs=$((outputs + 1))
            elif [ "$status" -ne 0 ]; then
                problem_failed=yes
                echo "FAILED  $source (case $id): ended with status $status"
                head -5 "$tmp/stderr" | sed 's/^/        | /'
                continue
            else
                run_only=$((run_only + 1))
            fi
            if [ "$folder_memcheck" = yes ] && ! grep -qx "$problem" known-memory-errors.txt; then
                if ! timeout 60 valgrind --quiet --leak-check=full --error-exitcode=99 "$@" < "$input" \
                        > /dev/null 2> "$tmp/valgrind"; then
                    problem_failed=yes
                    echo "FAILED  $source (case $id): memory errors under Valgrind"
                    head -20 "$tmp/valgrind" | sed 's/^/        | /'
                fi
            fi
        done
        if [ "$problem_failed" = yes ]; then
            failed=$((failed + 1)); continue
        fi
        if [ "$inputs" -eq 0 ] && [ "$outputs" -eq 0 ]; then
            echo "ok      $source: built; no input"
            continue
        fi
        ran=$((ran + 1))
        report="built; ran on $inputs input"; [ "$inputs" -eq 1 ] || report="${report}s"
        [ "$inputs" -gt 0 ] || report="built; ran on no input"
        report="$report, $outputs recorded output"; [ "$outputs" -eq 1 ] || report="${report}s"
        report="$report matched"
        [ "$run_only" -eq 0 ] || report="$report, $run_only with no recorded output"
        [ "$unfinished_failed" -eq 0 ] || report="$report, $unfinished_failed failed (unfinished.txt)"
        echo "ok      $source: $report"
    done
    for f in in/* out/*; do
        [ -e "$f" ] || continue
        name=${f##*/}
        problem=$(echo "$name" | sed 's/[^0-9].*//')
        case "$problems" in *" $problem "*) continue ;; esac
        case "$f" in
            in/*) echo "note    $f: an input of problem $problem, which has no solution here" ;;
            *) failed=$((failed + 1)); echo "FAILED  $f: a recorded output of problem $problem, which has no solution here" ;;
        esac
    done
    echo "$folder: $built of $((built + not_built)) solutions built, $ran ran on $cases_run cases, $failed failed."
    echo
    total_failed=$((total_failed + failed))
}

start=$(pwd)
for folder in "$@"; do
    case "$folder" in /*) ;; *) folder=$start/$folder ;; esac
    check_folder "$folder"
done
[ "$total_failed" -eq 0 ]
