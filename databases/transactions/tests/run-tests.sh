#!/bin/sh
# Checks the transaction engine: format, lint and the unit tests.
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
ruff format --check .
ruff check --quiet .
python -m unittest discover -s tests
