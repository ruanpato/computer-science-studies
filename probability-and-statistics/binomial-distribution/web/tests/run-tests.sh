#!/bin/sh
# Checks the web version of the binomial calculator without the network, so without its dependencies, and
# compares what each check prints with tests/expected/.
#
#   sh tests/run-tests.sh            check
#   sh tests/run-tests.sh --record   write the expected files from what the checks print now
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

# Each import of src/, and whether it is found: a relative one in src/, a package in node_modules/.
imports() {
    for source in src/*.ts src/*.tsx; do
        sed -n "s/^import .*['\"]\([^'\"]*\)['\"];*\$/\1/p" "$source" | while read -r module; do
            case $module in
                ./*)
                    path=src/${module#./}
                    if [ -f "$path" ] || [ -f "$path.ts" ] || [ -f "$path.tsx" ]; then state=found; else state=missing; fi
                    ;;
                @*/*) package=$(echo "$module" | cut -d/ -f1-2)
                    if [ -d "node_modules/$package" ]; then state=installed; else state="not installed"; fi
                    ;;
                *) package=${module%%/*}
                    if [ -d "node_modules/$package" ]; then state=installed; else state="not installed"; fi
                    ;;
            esac
            echo "$source: $module: $state"
        done
    done
}

# What eslint finds with eslint.config.mjs, without the line and column of each finding, so that a change of
# layout does not show.
lint() {
    eslint src eslint.config.mjs > build/eslint.log 2>&1
    status=$?
    sed -e "s#^$(pwd)/##" -e 's/^ *[0-9]*:[0-9]* *//' -e 's/  */ /g' build/eslint.log
    echo "exit $status"
}

check format "the sources follow prettier, with the indentation of the .editorconfig of the repository" \
    prettier --check --log-level warn package.json tsconfig.json eslint.config.mjs public/index.html src
check lint "what eslint finds with the rules of eslint.config.mjs" lint
check imports "the imports of src/ that are found without installing the dependencies" imports

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
