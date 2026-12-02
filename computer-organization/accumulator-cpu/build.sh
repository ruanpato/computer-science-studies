#!/bin/sh
# Analyses the circuits this computer takes from the sequential circuits, its own blocks and the testbenches,
# with every warning as an error, into build/work. Each simulation elaborates what it needs from there. The
# warning turned off only says that the function that reads the memory image is checked at elaboration.
set -eu
cd "$(dirname "$0")"
blocks=../sequential-circuits
mkdir -p build/work
ghdl -a --std=08 -Wall --warn-error -Wno-delayed-checks --workdir=build/work \
    "$blocks/signed-adder/full_adder.vhd" "$blocks/signed-adder/signed_adder.vhd" \
    "$blocks/registers/d_flip_flop.vhd" "$blocks/registers/shift_register.vhd" \
    hardware/cpu_types.vhd hardware/word_register.vhd hardware/alu.vhd hardware/multiply_divide.vhd \
    hardware/datapath.vhd hardware/control_unit.vhd hardware/cpu.vhd hardware/memory.vhd \
    hardware/random_source.vhd hardware/computer.vhd tests/*.vhd
