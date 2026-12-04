#!/bin/sh
# Checks the format of the sources, runs the unit tests, which simulate the circuits, compares the files that
# the program makes with the ones here, and tries the commands. JUNIT_JAR names the JUnit Platform Console
# Standalone jar; the java image sets it. Run it after build.sh.
set -eu
cd "$(dirname "$0")"
: "${JUNIT_JAR:?point it at junit-platform-console-standalone.jar}"

echo "== format"
if command -v google-java-format > /dev/null; then
    google-java-format --aosp --skip-reflowing-long-strings --dry-run --set-exit-if-changed \
        src/*.java tests/*.java
else
    echo "google-java-format is not here: the format was not checked"
fi

echo "== unit tests"
mkdir -p build/tests
javac -encoding UTF-8 -Xlint:all -Werror -cp "build/classes:$JUNIT_JAR" -d build/tests tests/*.java
java -jar "$JUNIT_JAR" execute --disable-banner --disable-ansi-colors --details=tree \
    --class-path "build/classes:build/tests" --scan-class-path build/tests

echo "== circuits, vectors and READMEs"
sh logic.sh check

echo "== commands"
expect() { # what it shows, expected exit status, text that the output must have, then the command
    what=$1 status=$2 text=$3
    shift 3
    got=0
    sh logic.sh "$@" > build/command.txt 2>&1 || got=$?
    if [ "$got" -ne "$status" ] || ! grep -qF -- "$text" build/command.txt; then
        echo "FAILED  $what (exit status $got)"
        sed 's/^/        | /' build/command.txt
        exit 1
    fi
    echo "ok      $what"
}
expect "a word goes through the converter and comes out in braille" 0 "⠉⠁⠋⠑" write cafe
expect "capitals give the cells of the small letters" 0 "⠉⠁⠋⠑" write CAFE
expect "a digit in a text is refused, with the letter it would look like" 2 "the letter r" write "room 2"
expect "a price goes through the decoder to the display" 0 " 1    9    9" digits 199
expect "a letter after F is refused by the display" 2 "not 'G'" digits G
expect "an output that a circuit does not have is refused with the list of them" 2 "dot6" map braille dot7
expect "without a command, the program lists them" 0 "map <circuit> <output>"
echo
echo "Everything passed."
