#!/bin/sh
# Checks that the pages and stylesheets are formatted by prettier and the PHP script follows PSR-12, as
# php-cs-fixer checks it. Run it from the folder of the work; it needs prettier and php-cs-fixer.
#
#   sh tests/check_style.sh          check
#   sh tests/check_style.sh --fix    format the files in place
set -u
cd "$(dirname "$0")/.."
status=0
if [ "${1:-}" = --fix ]; then
    prettier --write --log-level warn "**/*.html" "**/*.css" || status=1
    php-cs-fixer fix --rules=@PSR12 --using-cache=no --show-progress=none forms-and-php/program.php || status=1
    exit "$status"
fi
prettier --check "**/*.html" "**/*.css" || status=1
if php-cs-fixer check --rules=@PSR12 --using-cache=no --show-progress=none forms-and-php/program.php \
        > /dev/null 2>&1; then
    echo "forms-and-php/program.php follows PSR-12"
else
    echo "forms-and-php/program.php does not follow PSR-12; sh tests/check_style.sh --fix formats it"
    status=1
fi
exit "$status"
