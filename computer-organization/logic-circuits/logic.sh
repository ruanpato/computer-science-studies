#!/bin/sh
# Runs a command of the program, after build.sh; without one, lists them.
set -eu
cd "$(dirname "$0")"
exec java -cp build/classes Main "$@"
