#!/bin/sh
# Runs the programs of the functions list on inputs they do not accept. Each one has to stop with
# exit status 1 and say what to type, and not go on with a value that it did not read. Run make first.
set -u
cd "$(dirname "$0")/.."
passed=0 failed=0

refuses() { # program, input, part of the message
    status=0
    message=$(printf -- "$2" | timeout 10 "build/c-exercises/$1" 2>&1 > /dev/null) || status=$?
    case "$status $message" in
        "1 "*"$3"*) passed=$((passed + 1)) ;;
        *) failed=$((failed + 1)); echo "FAILED  $1 with '$2': exit $status, $message" ;;
    esac
}

refuses functions/seconds_to_clock 'a while\n' 'from 0 to 1000000'
refuses functions/seconds_to_clock '-1\n' 'from 0 to 1000000'
refuses functions/number_classification '6\n' 'from 0 to 1000000'
refuses functions/split_the_bill '95\n10\n0\n' 'from 1 to 1000'
refuses functions/swap_two_values '3\n' 'from 0 to 1000'
refuses functions/order_three_values '1 2 x\n' 'from 1 to 300'
refuses functions/array_statistics '101\n' 'from 1 to 100'
refuses functions/array_statistics '2\n20\n' 'from 1 to 1440'
refuses functions/reduce_fraction '1\n0\n' 'from 1 to 1000000000'
refuses functions/pancake_tower '99999999999999999999\n' 'from 1 to 10'

echo "wrong inputs: $passed refused, $failed failed."
[ "$failed" -eq 0 ]
