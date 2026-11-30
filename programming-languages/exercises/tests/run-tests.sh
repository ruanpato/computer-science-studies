#!/bin/sh
# Builds the Haskell modules with ghc -Wall, checks them with ormolu and hlint and evaluates, in GHCi, each
# line of tests/cases/<Module>.ghci with that module loaded; what GHCi prints is compared with
# tests/expected/<Module>.txt. Each expression is printed after "> ", followed by its value or by the
# exception it raises. Then it builds and runs tests/Properties.hs, the properties and examples of the
# functions.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the modules print now
set -u
cd "$(dirname "$0")/.."
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build
passed=0 failed=0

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

# Source positions are left out, so that a change of layout does not show.
strip_positions() {
    sed -e 's/\.hs:([0-9]*,[0-9]*)-([0-9]*,[0-9]*)/.hs/g' \
        -e 's/\.hs:[0-9]*:[0-9]*\(-[0-9]*\)\{0,1\}/.hs/g'
}

# The warnings and errors of ghc, one line each.
build() {
    ghc -fno-code -Wall -fno-diagnostics-show-caret -outputdir build/ghc ./*.hs > build/ghc.log 2>&1
    status=$?
    grep -E '^[^ ]+\.hs:[0-9]+:[0-9]+: (warning|error)' build/ghc.log | strip_positions
    echo "exit $status"
}

# The hints of hlint, without their positions.
lint() {
    hlint --no-summary . > build/hlint.log 2>&1
    status=$?
    strip_positions < build/hlint.log
    echo "exit $status"
}

# Each line of the case file becomes a putStrLn of the line, followed by the line itself. Warnings are
# left to the build check, and an exception is shown without its backtrace.
evaluate() { # module
    awk '/^[[:space:]]*$/ { next }
         { s = $0; gsub(/\\/, "\\\\", s); gsub(/"/, "\\\"", s); print "putStrLn \"> " s "\""; print }' \
        "tests/cases/$1.ghci" > "build/$1.ghci"
    ghci -v0 -w -ignore-dot-ghci -outputdir build/ghci "$1.hs" < "build/$1.ghci" 2>&1 \
        | sed -e "/^HasCallStack backtrace:/,/^$/d" -e "/^$/d" | strip_positions
}

check build "every module builds with ghc -Wall" build
check format "every module follows ormolu" sh -c 'ormolu --mode check ./*.hs tests/*.hs; echo "exit $?"'
check lint "hlint has no hints for the modules" lint
for input in tests/cases/*.ghci; do
    module=$(basename "$input" .ghci)
    check "$module" "the values of the expressions of tests/cases/$module.ghci" evaluate "$module"
done
check properties "the properties and examples of tests/Properties.hs hold" sh -c '
    ghc -v0 -w -i. -fno-diagnostics-show-caret -outputdir build/ghc-tests -o build/properties tests/Properties.hs \
        && build/properties; echo "exit $?"'

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
