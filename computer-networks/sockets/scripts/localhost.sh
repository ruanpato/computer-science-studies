#!/bin/sh
# Starts a server on 127.0.0.1, runs its client against it and shows what both printed. The help is below.
set -eu
cd "$(dirname "$0")/.."

help() {
    cat << 'END'
Starts a server on 127.0.0.1, runs its client and shows what each one did.

  tcp [MESSAGE...]          TCP echo: without a message, type lines and end with Ctrl+D
  udp [MESSAGE...]          UDP echo, the same way
  udp-lossy [MESSAGE...]    UDP echo through a server that ignores every second datagram
  http [PATH]               GET of a fixed response: /, /teapot, /chunked, /until-close, /missing...
  benchmark                 latency and throughput of each server
  help                      this text

The programs also run on their own: build/tcp_echo_server --help, build/http_client --help and so on.

  DESIGN=threads            the design of the TCP server: poll, processes or threads
END
}

command=${1:-help}
[ $# -eq 0 ] || shift
case $command in
help | --help | -h) help; exit 0 ;;
benchmark) exec sh scripts/benchmark.sh "$@" ;;
tcp | udp | udp-lossy | http) ;;
*)
    echo "There is no command '$command'." >&2
    help >&2
    exit 2
    ;;
esac

. scripts/servers.sh
case $command in
tcp)
    start_server build/tcp_echo_server --trace --design "${DESIGN:-poll}"
    set -- build/tcp_echo_client --trace "$PORT" "$@"
    ;;
udp)
    start_server build/udp_echo_server --trace
    set -- build/udp_echo_client --trace "$PORT" "$@"
    ;;
udp-lossy)
    start_server build/udp_echo_server --trace --drop 2
    set -- build/udp_echo_client --trace "$PORT" "$@"
    ;;
http)
    start_server python3 tests/fixed_http_server.py
    set -- build/http_client --trace "http://127.0.0.1:$PORT${1:-/}"
    ;;
esac
echo "${BOLD}client${RESET} ${DIM}$*${RESET}"
status=0
"$@" || status=$?
stop_server
echo "${BOLD}server${RESET}"
indent < "$LOG"
exit "$status"
