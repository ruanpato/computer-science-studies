#!/bin/sh
# Checks that every Java source of the area is formatted by google-java-format in its AOSP style, the style
# of docs/conventions.md, with long string literals kept whole. Two sources do not parse as they were
# written and are left out: classes-and-objects/Medicine.java and exercises/quadratic-equation/Program.java.
#
#   sh check-format.sh           list the files that are not formatted, and fail if there is one
#   sh check-format.sh --fix     format them in place
set -u
cd "$(dirname "$0")"
mode="--dry-run --set-exit-if-changed"
[ "${1:-}" = --fix ] && mode="--replace"
files=$(find . -name '*.java' -not -path './build/*' \
    -not -path './classes-and-objects/Medicine.java' -not -path './exercises/quadratic-equation/Program.java' \
    | LC_ALL=C sort)
# shellcheck disable=SC2086
if google-java-format --aosp --skip-reflowing-long-strings $mode $files; then
    echo "All Java sources are formatted."
else
    echo "The files above are not formatted; sh check-format.sh --fix formats them."
    exit 1
fi
