#!/bin/sh
# Analyses the two designs with GHDL, with every warning as an error, synthesises them and checks every row of
# the vector files of the circuits of Logisim Evolution. A vector with one wrong bit must make each testbench
# fail.
set -u
cd "$(dirname "$0")"
work=build/work
mkdir -p "$work"
failed=0

step() { # description, command...
    what=$1
    shift
    if "$@" > build/step.log 2>&1; then
        echo "ok      $what"
    else
        failed=$((failed + 1))
        echo "FAILED  $what"
        sed 's/^/        | /' build/step.log
    fi
}

simulate() { # entity, vector file
    ghdl --elab-run --std=08 --workdir="$work" "$1_tb" -gvectors="$2" --assert-level=error
}

rejects() { # entity, vector file: its last bit of the second row of the table is changed
    sed '4{s/0$/z/;s/1$/0/;s/z$/1/}' "$2" > build/wrong.txt
    if cmp -s "$2" build/wrong.txt; then
        echo "the vector file was not changed"
        return 1
    fi
    ! simulate "$1" build/wrong.txt
}

step "analyse" ghdl -a --std=08 -Wall --warn-error --workdir="$work" vector_files.vhd \
    braille_converter.vhd braille_converter_tb.vhd seven_segment_decoder.vhd seven_segment_decoder_tb.vhd
check() { # entity, circuit
    vectors=../vectors/$2.txt
    step "$1: synthesise" ghdl --synth --std=08 --workdir="$work" --out=none "$1"
    step "$1: every row of $2.txt" simulate "$1" "$vectors"
    step "$1: a wrong vector is noticed" rejects "$1" "$vectors"
}
check braille_converter braille
check seven_segment_decoder seven-segment

echo
echo "$failed steps failed."
[ "$failed" -eq 0 ]
