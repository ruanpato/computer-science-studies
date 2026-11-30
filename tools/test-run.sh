#!/bin/sh
# Tests ./run and run.ps1 with the same scenarios. It creates small works in .run-test/ (ignored by Git),
# runs every scenario with each runner and removes the works at the end. run.ps1 is tested when PowerShell
# (powershell.exe or pwsh) is on the PATH.
#
#   tools/test-run.sh            # every scenario
#   tools/test-run.sh --quick    # without ./run --all test, which also builds and tests every image
set -u

root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
quick=no
[ "${1:-}" != --quick ] || quick=yes
fixtures=.run-test
passed=0 failed=0
out=$(mktemp)
trap 'rm -rf "$fixtures" "$out"' EXIT INT TERM

# ---------------------------------------------------------------- the works

rm -rf "$fixtures"
mkdir -p "$fixtures/c-hello" "$fixtures/python-hello" "$fixtures/java-hello" "$fixtures/failing-test" "$fixtures/failing-build" \
         "$fixtures/go-cache"

mkdir -p "$fixtures/with-mqtt" "$fixtures/unknown-service" "$fixtures/lines"
cat > "$fixtures/lines/work.toml" <<'EOF'
# A work that shows each line of its standard input as sed's l command writes it: a carriage return shows as
# \r, a byte order mark as \357\273\277 and a non-ASCII character as its UTF-8 bytes.
toolchain = "c-cpp"
run = "LC_ALL=C sed -n 's/^/line: /; l'"
test = "echo ok | LC_ALL=C sed -n 's/^/line: /; l'"
EOF
cat > "$fixtures/with-mqtt/reach.py" <<'EOF'
import socket

with socket.create_connection(("mqtt", 1883), timeout=5):
    print("reached the broker")
try:
    socket.getaddrinfo("example.org", 443)
except OSError:
    print("no internet in the services network")
else:
    raise SystemExit("the services network reached the internet")
EOF
cat > "$fixtures/with-mqtt/work.toml" <<'EOF'
# A work with a service: it reaches the broker by its name and nothing outside the services network.
toolchain = "python"
services = ["mqtt"]
test = "python reach.py"
EOF
cat > "$fixtures/unknown-service/work.toml" <<'EOF'
toolchain = "python"
services = ["redis"]
test = "true"
EOF

cat > "$fixtures/go-cache/work.toml" <<'EOF'
# A work whose image keeps a dependency cache: the test leaves a mark in the cache and finds it on the next run.
toolchain = "go"
test = "if [ -f /cache/run-test-mark ]; then echo 'cache kept'; else touch /cache/run-test-mark && echo 'cache new'; fi"
clean = "rm -f /cache/run-test-mark"
EOF

cat > "$fixtures/c-hello/hello.c" <<'EOF'
#include <stdio.h>

int main(void) {
    char name[64];
    if (scanf("%63s", name) != 1) return 1;
    printf("hello, %s\n", name);
    return 0;
}
EOF
cat > "$fixtures/c-hello/work.toml" <<'EOF'
# A C work: the build output stays in build/, the test checks the output, the network and the environment.
toolchain = "c-cpp"
build = "mkdir -p build && gcc -std=c11 -Wall -Wextra -Werror -o build/hello hello.c"
test = "printf 'Ada\n' | build/hello | grep -qx 'hello, Ada' && ! getent hosts example.org && [ -z \"${HOST_SECRET_FOR_TEST:-}\" ] && echo 'c-hello: test passed'"
run = "build/hello"
demo = "printf 'Grace\n' | build/hello"
clean = "rm -rf build"
EOF

cat > "$fixtures/python-hello/greet.py" <<'EOF'
import sys


def greet(names):
    return "hello, " + " and ".join(names)


if __name__ == "__main__":
    print(greet(sys.argv[1:]))
EOF
cat > "$fixtures/python-hello/test_greet.py" <<'EOF'
import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_joins_names(self):
        self.assertEqual(greet(["Ada", "Grace"]), "hello, Ada and Grace")


if __name__ == "__main__":
    unittest.main()
EOF
cat > "$fixtures/python-hello/work.toml" <<'EOF'
toolchain = "python"
test = "python -m unittest -q test_greet && echo 'python-hello: test passed'"
run = "python greet.py"   # the arguments of ./run ... run are passed on
EOF

cat > "$fixtures/java-hello/Greeting.java" <<'EOF'
public final class Greeting {
    private Greeting() {}

    public static String hello(String name) {
        return "hello, " + name;
    }

    public static void main(String[] args) {
        System.out.println(hello(String.join(" ", args)));
    }
}
EOF
cat > "$fixtures/java-hello/GreetingTest.java" <<'EOF'
import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class GreetingTest {
    @Test
    void greetsByName() {
        assertEquals("hello, Ada", Greeting.hello("Ada"));
    }
}
EOF
cat > "$fixtures/java-hello/work.toml" <<'EOF'
toolchain = "java"
build = "mkdir -p build && javac -Werror -d build -cp \"$JUNIT_JAR\" Greeting.java GreetingTest.java"
test = "java -jar \"$JUNIT_JAR\" execute --disable-banner --details=none --class-path build --select-class GreetingTest && echo 'java-hello: test passed'"
run = "java -cp build Greeting"
clean = "rm -rf build"
EOF

cat > "$fixtures/failing-test/work.toml" <<'EOF'
toolchain = "c-cpp"
test = "echo 'this test fails on purpose'; exit 3"
EOF

cat > "$fixtures/failing-build/work.toml" <<'EOF'
toolchain = "c-cpp"
build = "echo 'this build fails on purpose'; exit 4"
test = "touch test-ran"
EOF

# ---------------------------------------------------------------- checks

check() { # description, expected status (0, nonzero), text the output must contain (or ""), command...
    desc=$1 want=$2 text=$3; shift 3
    "$@" > "$out" 2>&1 </dev/null
    status=$?
    ok=yes
    case "$want" in
        0) [ "$status" -eq 0 ] || ok=no ;;
        nonzero) [ "$status" -ne 0 ] || ok=no ;;
    esac
    if [ -n "$text" ] && ! grep -qF -- "$text" "$out"; then ok=no; fi
    if [ "$ok" = yes ]; then
        passed=$((passed + 1)); echo "ok      $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $desc (exit $status, expected $want${text:+, output containing \"$text\"})"
        sed 's/^/        | /' "$out"
    fi
}

check_with_input() { # description, input, text, command...
    desc=$1 input=$2 text=$3; shift 3
    printf '%s\n' "$input" | "$@" > "$out" 2>&1
    status=$?
    if [ "$status" -eq 0 ] && grep -qF -- "$text" "$out"; then
        passed=$((passed + 1)); echo "ok      $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $desc (exit $status, expected output containing \"$text\")"
        sed 's/^/        | /' "$out"
    fi
}

scenarios() { # runner name, runner command...
    name=$1; shift
    echo "== $name"
    check "$name: --list shows every work and its toolchain" 0 "$fixtures/java-hello" "$@" --list
    check "$name: an unknown folder is refused" nonzero "No folder named" "$@" no-such-folder test
    check "$name: a folder without work.toml is refused" nonzero "has no work.toml" "$@" docs test
    check "$name: a missing engine is reported" nonzero "no such command was found" \
        env CONTAINER_ENGINE=no-such-engine "$@" "$fixtures/c-hello" test
    HOST_SECRET_FOR_TEST=from-the-host
    export HOST_SECRET_FOR_TEST
    check "$name: the C work builds and passes, without network or host variables" 0 "c-hello: test passed" \
        "$@" "$fixtures/c-hello" test
    unset HOST_SECRET_FOR_TEST
    check "$name: the Python work passes" 0 "python-hello: test passed" "$@" "$fixtures/python-hello" test
    check "$name: the Java work builds and passes" 0 "java-hello: test passed" "$@" "$fixtures/java-hello" test
    check "$name: demo plays without input" 0 "hello, Grace" "$@" "$fixtures/c-hello" demo
    check_with_input "$name: run reads standard input" "Linus" "hello, Linus" "$@" "$fixtures/c-hello" run
    check_with_input "$name: a piped line reaches the program byte for byte" "$(printf 'Zo\303\253 Quill')" \
        'line: Zo\303\253 Quill$' "$@" "$fixtures/lines" run
    check "$name: run passes arguments with spaces and quotes" 0 "hello, Ada Lovelace and it's" \
        "$@" "$fixtures/python-hello" run "Ada Lovelace" "it's"
    check "$name: a failing test fails the command" nonzero "this test fails on purpose" "$@" "$fixtures/failing-test" test
    check "$name: a failing build stops before the test" nonzero "this build fails on purpose" "$@" "$fixtures/failing-build" test
    if [ -e "$fixtures/failing-build/test-ran" ]; then
        failed=$((failed + 1)); echo "FAILED  $name: the test ran after the build failed"; rm -f "$fixtures/failing-build/test-ran"
    else
        passed=$((passed + 1)); echo "ok      $name: the test did not run after the build failed"
    fi
    check "$name: a work without demo says so" nonzero "declares no demo command" "$@" "$fixtures/python-hello" demo
    check "$name: clean removes the build output" 0 "" "$@" "$fixtures/java-hello" clean
    if [ -e "$fixtures/java-hello/build" ]; then
        failed=$((failed + 1)); echo "FAILED  $name: build/ is still there after clean"
    else
        passed=$((passed + 1)); echo "ok      $name: build/ is gone after clean"
    fi
    check "$name: the dependency cache starts empty after clean" 0 "cache new" \
        sh -c '"$@" '"$fixtures"'/go-cache clean >/dev/null && "$@" '"$fixtures"'/go-cache test' sh "$@"
    check "$name: the dependency cache is kept between runs" 0 "cache kept" "$@" "$fixtures/go-cache" test
    "$@" "$fixtures/go-cache" clean > /dev/null 2>&1
    check "$name: a work with a service reaches it, and only it" 0 "no internet in the services network" \
        "$@" "$fixtures/with-mqtt" test
    check "$name: an unknown service is refused" nonzero "the services of compose.yaml are" \
        "$@" "$fixtures/unknown-service" test
    check "$name: --stop-services stops them" 0 "" "$@" --stop-services
    if [ "$quick" = no ]; then
        check "$name: --all test runs every work, reports the failures and exits with an error" nonzero "works, 3 failed." \
            "$@" --all test
        grep -E "^($fixtures|containers)" "$out" | sed 's/^/        | /'
    fi
}

scenarios "./run" sh ./run --no-color

if command -v pwsh >/dev/null 2>&1; then ps=pwsh
elif command -v powershell.exe >/dev/null 2>&1; then ps=powershell.exe
else ps=
fi
if [ -n "$ps" ]; then
    scenarios "run.ps1" "$ps" -NoProfile -ExecutionPolicy Bypass -File run.ps1 --no-color
    check "run.ps1: the images built by ./run are reused, not rebuilt" 0 "c-hello: test passed" \
        "$ps" -NoProfile -ExecutionPolicy Bypass -File run.ps1 --no-color "$fixtures/c-hello" test
    if grep -q "Rebuilding" "$out"; then
        failed=$((failed + 1)); echo "FAILED  run.ps1 rebuilt an image that ./run had built: the two hashes differ"
    fi
    # A PowerShell pipe, in a console that reads UTF-8: Windows PowerShell 5.1 would add a byte order mark and
    # CR LF line ends, and turn the e with diaeresis into '?', if run.ps1 passed the text on as it is.
    check "run.ps1: a PowerShell pipe reaches the program byte for byte" 0 'line: Zo\303\253 Quill$' \
        "$ps" -NoProfile -ExecutionPolicy Bypass -Command \
        "[Console]::InputEncoding = New-Object System.Text.UTF8Encoding \$true; 'Zo' + [char]0xEB + ' Quill' | ./run.ps1 --no-color $fixtures/lines run; exit \$LASTEXITCODE"
else
    echo "== run.ps1: not tested (no PowerShell on the PATH)"
fi

echo
echo "$passed passed, $failed failed."
[ "$failed" -eq 0 ]
