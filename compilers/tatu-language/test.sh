#!/bin/sh
# Checks the format with gofmt, the code with go vet, and runs every test; then builds and runs every
# sample with samples.sh. TATU_REQUIRE_RARS makes the tests fail, instead of skipping, where rars,
# rars-trace or python3 is missing.
set -e
unformatted=$(gofmt -l .)
if [ -n "$unformatted" ]; then
    echo "gofmt would change these files; run gofmt -w . to fix them:"
    echo "$unformatted"
    exit 1
fi
go vet ./...
TATU_REQUIRE_RARS=1 go test ./...
sh samples.sh
