#!/bin/sh
# Compiles every program folder of the area, or of the work named as argument, with javac into
# build/<folder>, one folder at a time. Folders listed in known-build-failures.txt do not build as they
# were written; the script fails when a folder fails that is not on that list, or when one on the list
# starts to build.
#
#   sh build.sh                 every work of the area
#   sh build.sh store-system    one work
set -u
cd "$(dirname "$0")"
scope=${1:-.}
failed="" unexpected=0
dirs=$(find "$scope" -name '*.java' -not -path './build/*' -not -path '*/tests/*' \
    -not -path './test-support/*' -exec dirname {} \; | sed 's#^\./##' | LC_ALL=C sort -u)
for dir in $dirs; do
    mkdir -p build
    log=build/build-$$.log
    if javac -encoding UTF-8 -Xlint:all -Werror -d "build/$dir" "$dir"/*.java > "$log" 2>&1; then
        status=builds
    else
        status=fails
        failed="$failed $dir"
    fi
    if grep -qx "$dir" known-build-failures.txt; then expected=fails; else expected=builds; fi
    if [ "$status" = "$expected" ]; then
        echo "ok      $dir ($status)"
    else
        unexpected=$((unexpected + 1))
        echo "CHANGED $dir: it $status, and known-build-failures.txt says it $expected"
        sed "s/^/        | /" "$log"
    fi
done
rm -f "build/build-$$.log"
echo
echo "Folders that do not build:${failed:- none}"
[ "$unexpected" -eq 0 ]
