#!/bin/sh
# Writes the circuits, the test vectors and the generated parts of the READMEs again.
set -eu
cd "$(dirname "$0")"
sh build.sh
sh logic.sh update
