#!/bin/sh
# Checks that the pages and stylesheets of every work of the area, or of the work named as argument, are
# formatted by prettier, and that the PHP scripts follow PSR-12, as php-cs-fixer checks it. It needs
# prettier and php-cs-fixer.
#
#   sh tests/check_style.sh [<work>]          check
#   sh tests/check_style.sh --fix [<work>]    format the files in place
set -u
cd "$(dirname "$0")/.."
fix=no scope=.
for arg in "$@"; do
    if [ "$arg" = --fix ]; then fix=yes; else scope=$arg; fi
done
status=0
php=$(find "$scope" -name '*.php' | sed 's#^\./##' | LC_ALL=C sort)
if [ "$fix" = yes ]; then
    prettier --write --log-level warn --no-error-on-unmatched-pattern \
        "$scope/**/*.html" "$scope/**/*.css" || status=1
    for file in $php; do
        php-cs-fixer fix --rules=@PSR12 --using-cache=no --show-progress=none "$file" || status=1
    done
    exit "$status"
fi
prettier --check --no-error-on-unmatched-pattern "$scope/**/*.html" "$scope/**/*.css" || status=1
for file in $php; do
    if php-cs-fixer check --rules=@PSR12 --using-cache=no --show-progress=none "$file" > /dev/null 2>&1; then
        echo "$file follows PSR-12"
    else
        echo "$file does not follow PSR-12; sh tests/check_style.sh --fix formats it"
        status=1
    fi
done
exit "$status"
