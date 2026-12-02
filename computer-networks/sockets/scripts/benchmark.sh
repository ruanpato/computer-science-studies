#!/bin/sh
# Measures the round trip of each echo server on localhost, with one client and with several, and prints a table.
#
#   sh scripts/benchmark.sh [ROUND_TRIPS]     messages sent by each client (default 20000)
set -eu
cd "$(dirname "$0")/.."
. scripts/servers.sh
round_trips=${1:-20000}

printf '%s%-15s %7s %7s %10s %10s %14s %9s %5s%s\n' \
    "$BOLD" server clients bytes 'median us' 'p99 us' 'round trips/s' MB/s lost "$RESET"
measure() { # name, option of the client, round trips, server...
    name=$1 option=$2 round_trips=$3
    shift 3
    start_server "$@"
    for size in 64 8192; do
        for clients in 1 8 32; do
            row=$(build/echo_benchmark $option --clients "$clients" --size "$size" --round-trips "$round_trips" "$PORT")
            printf '%-15s %s\n' "$name" "$row"
        done
    done
    stop_server
}
for design in poll processes threads; do
    measure "tcp $design" '' "$round_trips" build/tcp_echo_server --design "$design"
done
measure udp --udp "$round_trips" build/udp_echo_server
# Some 40 ms for each message of 8192 bytes, which the server echoes in two pieces: fewer messages are enough.
measure "tcp with nagle" '' 100 build/tcp_echo_server --nagle
