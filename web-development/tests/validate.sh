#!/bin/sh
# Validates every page with html-validate, in the rules of .htmlvalidate.json, and every stylesheet with
# csstree-validator. The files listed in tests/known-invalid.txt do not validate as they were written; the
# script fails when a file fails that is not on that list, or when one on the list starts to validate.
# With the folder of a work as argument, it checks only that work. It needs html-validate and
# csstree-validator.
#
#   sh tests/validate.sh [<work>]
set -u
cd "$(dirname "$0")/.."
unexpected=0 invalid=""
log=$(mktemp)
for file in $(find "${1:-.}" -name '*.html' -o -name '*.css' | sed 's#^\./##' | LC_ALL=C sort); do
    case "$file" in
        *.html) html-validate --formatter text "$file" > "$log" 2>&1 ;;
        *.css) csstree-validator "$file" > "$log" 2>&1 ;;
    esac
    if [ $? -eq 0 ]; then status=valid; else status=invalid; invalid="$invalid $file"; fi
    if grep -qx "$file" tests/known-invalid.txt; then expected=invalid; else expected=valid; fi
    if [ "$status" = "$expected" ]; then
        echo "ok      $file ($status)"
    else
        unexpected=$((unexpected + 1))
        echo "CHANGED $file: it is $status, and tests/known-invalid.txt says it is $expected"
        sed 's/^/        | /' "$log"
    fi
done
rm -f "$log"
echo
echo "Files that do not validate:${invalid:- none}"
[ "$unexpected" -eq 0 ]
