#!/bin/sh
# A scripted session with the echo servers and the HTTP client. Each step says what it shows, checks the answer and
# ends the script with an error when it is not the expected one.
set -eu
cd "$(dirname "$0")/.."
. scripts/servers.sh

step=0
title() { # text
    step=$((step + 1))
    printf '\n%s%d. %s%s\n' "$BOLD" "$step" "$1" "$RESET"
}

# Runs a command, shows what it prints and checks its exit status and its standard output.
expect() { # status, output, command...
    wanted_status=$1 wanted=$2
    shift 2
    printf '  %s$ %s%s\n' "$DIM" "$*" "$RESET"
    status=0
    "$@" > "$FILES/output.txt" 2> "$FILES/errors.txt" || status=$?
    indent < "$FILES/errors.txt"
    indent < "$FILES/output.txt"
    printf '%s\n' "$wanted" > "$FILES/wanted.txt"
    [ -n "$wanted" ] || : > "$FILES/wanted.txt"
    if [ "$status" -ne "$wanted_status" ] || ! cmp -s "$FILES/wanted.txt" "$FILES/output.txt"; then
        echo "  The step failed: status $status instead of $wanted_status, or another output than:" >&2
        indent < "$FILES/wanted.txt" >&2
        exit 1
    fi
}

server_log() {
    echo "  ${DIM}the server printed${RESET}"
    indent < "$LOG"
}

title "TCP is a stream: a server that takes 5 bytes at a time still returns all 12"
start_server build/tcp_echo_server --buffer 5 --trace
expect 0 "agua de coco" build/tcp_echo_client --trace "$PORT" "agua de coco"
wait_for_line "closed after 12 bytes" "$LOG"
stop_server
server_log

title "UDP has borders: what does not fit in the 9 bytes of this server is lost"
start_server build/udp_echo_server --buffer 9 --trace
expect 1 "" build/udp_echo_client --timeout 5000 --trace "$PORT" "agua de coco"
stop_server
server_log

title "Three designs, the same promise: a silent client does not hold the others"
for design in poll processes threads; do
    start_server build/tcp_echo_server --design "$design"
    mkfifo "$FILES/$design"
    build/tcp_echo_client "$PORT" < "$FILES/$design" > "$FILES/silent.txt" &
    silent=$!
    exec 3> "$FILES/$design"
    wait_for_line "client 1: connected" "$LOG"
    expect 0 "is anybody there?" build/tcp_echo_client "$PORT" "is anybody there?"
    echo "sorry, I was asleep" >&3
    exec 3>&-
    wait "$silent"
    [ "$(cat "$FILES/silent.txt")" = "sorry, I was asleep" ]
    echo "    the silent client woke up and got its echo too"
    stop_server
    server_log
done

title "UDP loses datagrams: this server ignores every second one, and the client sends it again"
start_server build/udp_echo_server --drop 2 --trace
expect 0 "pao
de
queijo" build/udp_echo_client --timeout 300 --tries 50 --trace "$PORT" pao de queijo
stop_server
server_log

title "Nobody is listening: TCP is refused in the handshake, UDP when the first datagram comes back as an error"
expect 1 "" build/tcp_echo_client 1 "hello?"
expect 1 "" build/udp_echo_client --timeout 5000 1 "hello?"

title "HTTP on top of TCP: the response comes in pieces and Content-Length says where the body ends"
start_server python3 tests/fixed_http_server.py
url=http://127.0.0.1:$PORT
expect 0 "HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 58

capivara burger
suco de caju
pastel de vento, extra vento" build/http_client --trace --header "X-Piece-Size: 40" "$url/"

title "The same menu without a length, in chunks that carry their own sizes"
expect 0 "capivara burger
suco de caju
pastel de vento, extra vento" build/http_client --trace --body "$url/chunked"

title "An error of the server is still a whole response"
expect 0 "HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 26

no such dish on the menu." build/http_client "$url/feijoada"

title "A body that is cut short is not: the client refuses to take 8 bytes for 58"
expect 1 "" build/http_client "$url/short-body"
stop_server

printf '\n%sEvery step gave the expected answer.%s\n' "$BOLD" "$RESET"
