#!/bin/sh
# Compiles the program into build/classes.
set -eu
cd "$(dirname "$0")"
mkdir -p build/classes
javac -encoding UTF-8 -Xlint:all -Werror -d build/classes src/*.java
