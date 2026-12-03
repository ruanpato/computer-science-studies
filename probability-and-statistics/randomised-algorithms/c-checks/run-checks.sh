#!/bin/sh
# Builds security/rsa/rsa.c, as it is, and bloom.c, and compares them with the Python package of the folder above. Each check
# passes when its command exits with 0, and shows what the command printed when it fails.
set -u
cd "$(dirname "$0")"
mkdir -p build
export PYTHONDONTWRITEBYTECODE=1
rsa=../../../security/rsa/rsa.c
sanitize="-fsanitize=address,undefined -fno-sanitize-recover=all"
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    if "$@" > "build/$name.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' "build/$name.txt"
    fi
}

build() {
    gcc -std=gnu11 -Wall -Wextra -Wpedantic -Werror -o build/rsa "$rsa" &&
        gcc -std=gnu11 $sanitize -o build/rsa-sanitized "$rsa" &&
        gcc -std=c11 -Wall -Wextra -Wpedantic -Werror $sanitize -o build/bloom bloom.c
}

check format "bloom.c follows the .clang-format of the repository" clang-format --dry-run --Werror bloom.c
check build "both programs build without warnings" build
check rsa "300 random keys and the ends of the range go through rsa.c, both ways" \
    python3 round_trip.py rsa build/rsa build/rsa-sanitized
check bloom "bloom.c reaches the hashes, the positions and the bytes of the Python filter" \
    python3 round_trip.py bloom build/bloom

echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
