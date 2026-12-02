#!/bin/sh
# Compiles every program of samples/ with the compiler of this repository, with and without its optimiser,
# runs each in RARS and compares what it prints with samples/expected/. The exit status is 1 when a sample
# does not compile, stops with an error or prints something else.
#
#   sh samples.sh [NAME...]     every sample, or only the ones named, such as gcd
set -e
cd "$(dirname "$0")"
mkdir -p build
go build -buildvcs=false -o build/tatu ./cmd/tatu
exec build/tatu samples "$@"
