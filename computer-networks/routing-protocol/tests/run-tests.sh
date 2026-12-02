#!/bin/sh
# Builds the routing protocol with its Makefile and each source file on its own, runs what builds and
# compares what it prints with tests/expected/. Then tests/test_network.py runs whole networks of routers.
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
sanitizers="-g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all"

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

# Builds a test with every service, under AddressSanitizer and UBSan, and runs it; prints "does not build" if gcc
# fails. A read or write out of place, undefined behaviour or memory that is not freed makes the output differ.
build_and_run() { # program
    if gcc $flags $sanitizers -o "build/$1" "tests/$1.c" src/services/*.c -lpthread 2> "build/$1.log"; then
        timeout 300 "build/$1" 2>&1
        echo "exit $?"
    else
        echo "does not build"
    fi
}

check make "the Makefile builds the program" make_build
check program "the program built by the Makefile asks for the id of a router" sh -c '
    ./sockets-and-routing; echo "exit $?"'

for source in src/main.c src/services/*.c; do
    check "compile-$(basename "$source" .c)" "$source compiles with gcc -Wall -Wextra -Wpedantic" \
        compile "$source"
done

for file in src/headers/*.h; do
    check "header-$(basename "$file" .h)" "$file compiles when it is the only include" header "$file"
done

check format "the C files follow the .clang-format of the repository" \
    clang-format --dry-run --Werror src/main.c src/headers/*.h src/services/*.c tests/*.c tests/*.h

check queue-and-messages "messages pushed to a queue and popped, printed after each step" \
    build_and_run queue_and_messages
check message-json "the first message that to_string_message prints is valid JSON" sh -c '
    sed -n "2,10p" build/queue-and-messages.txt | python3 -m json.tool > /dev/null && echo "valid JSON"'
check messages "messages as JSON and back, and the queue shared by threads" build_and_run messages
check messages-and-json "the JSON of the messages is the same for the json module of Python" \
    python3 tests/messages_and_json.py build/messages
check config-files "the files of routers and links, right and wrong" build_and_run config_files
check socket "datagrams between two sockets, and an address that is not valid" build_and_run socket_addresses
check routing-tables "tables that exchange vectors in memory, compared with the Floyd-Warshall algorithm" \
    build_and_run routing_tables

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ] || exit 1

make -s checked || exit 1
for program in build/checked/sockets-and-routing sockets-and-routing; do
    echo
    echo "== networks of $program"
    PROGRAM=$program python3 tests/test_network.py -v 2>&1 || exit 1
done
echo
echo "Every test passed."
