#!/bin/sh
# Builds the routing protocol with its Makefile and each source file on its own, runs what builds and
# compares what it prints with tests/expected/.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the programs print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
export TERM="${TERM:-dumb}"
passed=0 failed=0
flags="-std=gnu11 -Wall -Wextra -Wpedantic"

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "build/$name.txt" "tests/expected/$name.txt"
        echo "recorded $name"
    elif diff -u "tests/expected/$name.txt" "build/$name.txt" > build/diff.txt; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' build/diff.txt
    fi
}

# The warnings and errors of a compiler log, without their line numbers, so that a change of layout does
# not show.
diagnostics() { # log
    sed -n 's/^\([^:]*\):[0-9]*:[0-9]*: \(warning\|error\): /\1: \2: /p' "$1"
}

# Builds with the Makefile and prints its diagnostics, the errors of make without their line numbers, and
# its exit status.
make_build() {
    make -s -B > build/make.log 2>&1
    status=$?
    diagnostics build/make.log
    sed -n 's/^\([^:]*\):[0-9]*: \*\*\* /\1: *** /p' build/make.log
    echo "exit $status"
}

# Compiles one source file on its own and prints its diagnostics and the exit status of gcc.
compile() { # source
    gcc $flags -c "$1" -o "build/$(basename "$1" .c).o" 2> build/compile.log
    status=$?
    diagnostics build/compile.log
    echo "exit $status"
}

# Compiles a file that only includes one header, to show whether the header stands on its own.
header() { # header
    echo "#include \"$1\"" | gcc $flags -fsyntax-only -x c - 2> build/header.log
    status=$?
    diagnostics build/header.log
    echo "exit $status"
}

# Builds a program from the given sources and runs it; prints "does not build" if gcc fails.
build_and_run() { # program, sources...
    program=$1; shift
    if gcc $flags -o "build/$program" "$@" 2> "build/$program.log"; then
        timeout 10 "build/$program"
        echo "exit $?"
    else
        echo "does not build"
    fi
}

check make "the Makefile builds the program" make_build
check program "the program built by the Makefile starts and ends without printing anything" sh -c '
    ./sockets-and-routing; echo "exit $?"'

for source in src/main.c src/services/*.c; do
    check "compile-$(basename "$source" .c)" "$source compiles with gcc -Wall -Wextra -Wpedantic" \
        compile "$source"
done

for file in src/headers/*.h; do
    check "header-$(basename "$file" .h)" "$file compiles when it is the only include" header "$file"
done

check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror src/main.c src/headers/*.h src/services/*.c tests/*.c

check main "the program starts and ends without printing anything" build_and_run main src/main.c
check queue-and-messages "messages pushed to a queue and popped, printed after each step" \
    build_and_run queue_and_messages tests/queue_and_messages.c src/services/message.c \
    src/services/queue.c src/services/custom_string.c
check message-json "the first message that to_string_message prints is valid JSON" sh -c '
    sed -n "2,9p" build/queue-and-messages.txt | python3 -m json.tool > /dev/null && echo "valid JSON"'
check queue-and-messages-asan "the same run reads and writes only memory it allocated, under AddressSanitizer" sh -c '
    gcc '"$flags"' -g -fsanitize=address -o build/queue_and_messages_asan tests/queue_and_messages.c \
        src/services/message.c src/services/queue.c src/services/custom_string.c 2> build/queue_and_messages_asan.log
    ASAN_OPTIONS=detect_leaks=0 build/queue_and_messages_asan > /dev/null 2> build/queue_and_messages.asan
    echo "$(grep -c "ERROR: AddressSanitizer" build/queue_and_messages.asan) errors"
    grep -o "ERROR: AddressSanitizer: [a-z-]*" build/queue_and_messages.asan'
check destroy-queue-memcheck "destroy_queue frees the nodes and allocates nothing that it loses, under Memcheck" sh -c '
    gcc '"$flags"' -g -o build/queue_and_messages_g tests/queue_and_messages.c src/services/message.c \
        src/services/queue.c src/services/custom_string.c 2> build/queue_and_messages_g.log
    valgrind --leak-check=full --log-file=build/queue_and_messages.memcheck build/queue_and_messages_g > /dev/null
    awk "/definitely lost in loss record/ { record = 1; next } record && /destroy_queue/ { lost++; record = 0 }
        /^==[0-9]+== \$/ { record = 0 } END { print lost + 0 \" blocks lost that destroy_queue allocated\" }" \
        build/queue_and_messages.memcheck'
check socket "a socket opens on the default server, and an address that is not valid ends the program" \
    build_and_run socket_addresses tests/socket_addresses.c src/services/socket.c

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
