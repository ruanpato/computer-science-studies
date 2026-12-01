#!/bin/sh
# Checks the format with gofmt, the code with go vet, and runs every test. The end-to-end tests run the
# compiled programs in RARS and replay a trace in the cache simulator; TATUC_REQUIRE_RARS makes them
# fail, instead of skipping, where rars, rars-trace or python3 is missing.
set -e
unformatted=$(gofmt -l .)
if [ -n "$unformatted" ]; then
    echo "gofmt would change these files; run gofmt -w . to fix them:"
    echo "$unformatted"
    exit 1
fi
go vet ./...
TATUC_REQUIRE_RARS=1 go test ./...
