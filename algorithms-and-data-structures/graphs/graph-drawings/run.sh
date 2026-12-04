#!/bin/sh
# What ./run <folder> run does: "render <folder>" draws what --dot wrote, and anything else goes to the program.
cd "$(dirname "$0")"
if [ "${1:-}" = render ]; then
    shift
    exec sh render.sh "$@"
fi
exec build/graph_drawings "$@"
