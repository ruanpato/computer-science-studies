#!/bin/sh
# Checks that every PHP page parses (php -l) and follows PSR-12, as php-cs-fixer checks it, and that the
# stylesheet and the script are formatted by prettier. It needs PHP, php-cs-fixer and prettier.
#
#   sh tests/check_style.sh           check
#   sh tests/check_style.sh --fix     format the files in place
set -u
cd "$(dirname "$0")/.."
status=0
if [ "${1:-}" = --fix ]; then
    for file in *.php; do
        php-cs-fixer fix --rules=@PSR12 --using-cache=no --show-progress=none "$file" || status=1
    done
    prettier --write --log-level warn style.css datetime-picker.js || status=1
    exit "$status"
fi
for file in *.php; do
    if ! php -l "$file" > /dev/null; then
        echo "$file does not parse"
        status=1
    elif php-cs-fixer check --rules=@PSR12 --using-cache=no --show-progress=none "$file" > /dev/null 2>&1; then
        echo "ok      $file parses and follows PSR-12"
    else
        echo "$file does not follow PSR-12; sh tests/check_style.sh --fix formats it"
        status=1
    fi
done
prettier --check --log-level warn style.css datetime-picker.js && echo "ok      style.css and datetime-picker.js are formatted by prettier" || status=1
exit "$status"
