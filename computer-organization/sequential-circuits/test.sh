#!/bin/sh
# Analyses the designs with GHDL, with every warning as an error; synthesises them; runs the testbenches,
# which stop at the first failed assertion.
set -u
cd "$(dirname "$0")"
work=build/work
mkdir -p "$work"
passed=0 failed=0

result() { # status, description, file with the details
    if [ "$1" -eq 0 ]; then
        passed=$((passed + 1)); echo "ok      $2"
    else
        failed=$((failed + 1)); echo "FAILED  $2"; sed 's/^/        | /' "$3"
    fi
}

step() { # description, command...
    desc=$1; shift
    "$@" >build/step.log 2>&1
    result $? "$desc" build/step.log
}

analyse() { ghdl -a --std=08 -Wall --warn-error --workdir="$work" "$@"; }
synthesise() { ghdl --synth --std=08 --workdir="$work" --out=none "$1"; }
bench() { ghdl --elab-run --std=08 --workdir="$work" "$1" --assert-level=error; }

step "analyse the adder" analyse signed-adder/full_adder.vhd signed-adder/signed_adder.vhd signed-adder/signed_adder_tb.vhd
step "analyse the registers" analyse registers/d_flip_flop.vhd registers/shift_register.vhd \
    registers/ripple_counter.vhd registers/d_flip_flop_tb.vhd registers/shift_register_tb.vhd \
    registers/ripple_counter_tb.vhd
step "analyse the state machines" analyse state-machines/knock_states.vhd state-machines/knock_detector_moore.vhd \
    state-machines/knock_detector_mealy.vhd state-machines/knock_detector_tb.vhd \
    state-machines/pattern_progress.vhd state-machines/sequence_detector_moore.vhd \
    state-machines/sequence_detector_mealy.vhd state-machines/sequence_detector_tb.vhd
for design in full_adder signed_adder d_flip_flop shift_register ripple_counter knock_detector_moore \
    knock_detector_mealy sequence_detector_moore sequence_detector_mealy; do
    step "synthesise $design" synthesise "$design"
done
step "every pair of 6-bit numbers adds up, wraps and overflows as integers say" bench signed_adder_tb
step "the D flip-flop stores on the rising edge only, and clear needs no edge" bench d_flip_flop_tb
step "the shift register holds the last four bits of every sequence of eight" bench shift_register_tb
step "the counter wraps after 7, and from 3 to 4 its carry passes through 2 and 0" bench ripple_counter_tb
step "both machines open on 1101 in every song of ten beats, Mealy before the edge" bench knock_detector_tb
step "the parameterised detectors find every pattern of up to five bits" bench sequence_detector_tb


echo
echo "$passed steps passed, $failed failed."
[ "$failed" -eq 0 ]
