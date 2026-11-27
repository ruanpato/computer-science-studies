#!/bin/sh
# Runs the main class of a program that build.sh compiled, with standard input attached. Input goes
# through test-support/TerminalInput.java, one line per read, so that the programs that read through
# several Scanner objects also work with input from a file or a pipe.
#
#   sh run-main.sh <folder> <MainClass>
#   sh run-main.sh <work> <subfolder> <MainClass>
#
# For example: sh run-main.sh store-system Program, or sh run-main.sh exercises bank-account Program.
set -u
cd "$(dirname "$0")"
if [ $# -lt 2 ]; then
    echo "usage: sh run-main.sh <folder> [<subfolder>] <MainClass>" >&2
    exit 2
fi
folder=$1
shift
if [ -d "$folder/$1" ]; then
    folder=$folder/$1
    shift
fi
if [ $# -lt 1 ]; then
    echo "name the main class to run in $folder" >&2
    exit 2
fi
if [ ! -d "build/$folder" ]; then
    echo "build/$folder does not exist: run sh build.sh first, or check the folder" >&2
    exit 2
fi
mkdir -p build/test-support
javac -encoding UTF-8 -Xlint:all -Werror -d build/test-support test-support/TerminalInput.java || exit 1
exec java -cp "build/$folder:build/test-support" TerminalInput "$1"
