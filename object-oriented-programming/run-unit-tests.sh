#!/bin/sh
# Compiles and runs the JUnit tests of each program folder, <folder>/tests/*.java, against the classes that
# build.sh compiled into build/<folder>, for every work of the area or for the one named as argument.
# JUNIT_JAR names the JUnit Platform Console Standalone jar; the java image sets it. Run it after build.sh.
#
#   sh run-unit-tests.sh [<work>]
set -u
cd "$(dirname "$0")"
if [ -z "${JUNIT_JAR:-}" ]; then
    echo "JUNIT_JAR is not set: point it at junit-platform-console-standalone.jar"
    exit 1
fi
folders=$(find "${1:-.}" -path ./build -prune -o -path '*/tests/*.java' -print \
    | sed 's#^\./##; s#/tests/[^/]*$##' | LC_ALL=C sort -u)
failed=0
for folder in $folders; do
    classes=build/unit-tests/$folder
    mkdir -p "$classes"
    echo "== $folder"
    if ! javac -encoding UTF-8 -Xlint:all -Werror -cp "build/$folder:$JUNIT_JAR" -d "$classes" \
            "$folder"/tests/*.java; then
        failed=$((failed + 1)); echo "FAILED  $folder: the tests do not compile"; continue
    fi
    selectors=""
    for test in "$folder"/tests/*.java; do
        selectors="$selectors --select-class $(basename "$test" .java)"
    done
    # shellcheck disable=SC2086
    if ! java -Duser.language=en -Duser.country=US -jar "$JUNIT_JAR" execute --disable-banner \
            --disable-ansi-colors --details=tree --class-path "build/$folder:$classes" $selectors; then
        failed=$((failed + 1))
    fi
done
echo
if [ "$failed" -eq 0 ]; then echo "Every folder passed its unit tests."; else echo "$failed failed."; fi
[ "$failed" -eq 0 ]
