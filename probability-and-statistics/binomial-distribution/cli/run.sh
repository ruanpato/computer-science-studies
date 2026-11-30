#!/bin/sh
# Runs the binomial calculator in C, or the one in Fortran with --fortran; make builds both into build/.
case "${1:-}" in
    "") exec build/binomial-distribution ;;
    --fortran) exec build/binomial-distribution-fortran ;;
    *)
        echo "Usage: sh run.sh [--fortran]: the calculator in C, or in Fortran with --fortran." >&2
        exit 2
        ;;
esac
