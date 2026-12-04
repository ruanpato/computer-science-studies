#!/bin/sh
# Builds operating-systems/cpu-scheduling, as it is, and compares it with the Python package of the folder above. Each check
# passes when its command exits with 0, and shows what the command printed when it fails.
#
#   sh run-checks.sh            check
#   sh run-checks.sh --record   write the files of ../tests/cpu-scheduling again, from what the scheduler prints now
set -u
cd "$(dirname "$0")"
mkdir -p build
export PYTHONDONTWRITEBYTECODE=1
scheduler=../../../operating-systems/cpu-scheduling
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' "build/$name.txt"
    fi
}

build() {
    gcc -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror -o build/schedule "$scheduler"/*.c
}

if [ "${1:-}" = --record ]; then
    build && python3 compare.py record build/schedule
    exit
fi

check build "the scheduler builds without warnings" build
check saved "the files that the Python tests read are what the scheduler prints now" \
    python3 compare.py saved build/schedule
check random "300 random workloads have the same times in both programs, to the last byte" \
    python3 compare.py random build/schedule
check summary "the use of the CPU and the length of the ready queue are the ones of the simulated line" \
    python3 compare.py summary build/schedule
check wrong "both programs refuse the same wrong files, at the same line" \
    python3 compare.py wrong build/schedule

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
