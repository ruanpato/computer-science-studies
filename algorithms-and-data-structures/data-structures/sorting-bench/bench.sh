#!/bin/sh
# Measures the sorts and draws the charts: build/sorting-bench/measurements.csv and four SVG files next to it, and
# a table of the growth of each sort. The options are those of sorting_bench; --help lists them. BENCH_OUT
# is another folder for the files. Run make first.
set -eu
cd "$(dirname "$0")/.."
out=${BENCH_OUT:-build/sorting-bench}
bench=build/sorting-bench/sorting_bench
case " $* " in
*" --help "* | *" --list "*) exec "$bench" "$@" ;;
esac
mkdir -p "$out"
"$bench" "$@" > "$out/measurements.csv"
python3 sorting-bench/charts.py "$out/measurements.csv" "$out"
