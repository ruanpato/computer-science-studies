# Functions that start servers on 127.0.0.1 and stop them, for the other scripts. They set PORT and LOG.
#
#   . scripts/servers.sh
#   start_server build/tcp_echo_server --trace      waits for the line with the port
#   build/tcp_echo_client "$PORT" oi
#   stop_server                                     stops the last one; every one stops when the script ends

SERVERS=
FILES=$(mktemp -d)
trap 'for pid in $SERVERS; do kill "$pid" 2> /dev/null || true; done; rm -rf "$FILES"' EXIT
trap 'exit 130' INT TERM

if [ -t 1 ] && [ -z "${NO_COLOR:-}" ]; then
    BOLD=$(printf '\033[1m') DIM=$(printf '\033[2m') RESET=$(printf '\033[0m')
else
    BOLD='' DIM='' RESET=''
fi

# Waits until the file has a line with the text, for at most 60 seconds.
wait_for_line() { # text, file
    tries=0
    until grep -q "$1" "$2"; do
        tries=$((tries + 1))
        if [ "$tries" -gt 1200 ]; then
            echo "No line '$1' came in 60 seconds. The server printed:" >&2
            cat "$2" >&2
            return 1
        fi
        sleep 0.05
    done
}

start_server() { # command...
    LOG=$FILES/server-$(echo "$SERVERS" | wc -w | tr -d ' ').txt
    : > "$LOG"
    "$@" > "$LOG" 2>&1 &
    SERVER=$!
    SERVERS="$SERVERS $SERVER"
    wait_for_line '^listening on 127.0.0.1:' "$LOG"
    PORT=$(sed -n 's/^listening on 127\.0\.0\.1:\([0-9]*\).*/\1/p' "$LOG")
}

stop_server() {
    kill "$SERVER"
    wait "$SERVER" || true
}

# Prints the lines of a command or of a log under the one that made them.
indent() {
    sed 's/^/    /'
}
