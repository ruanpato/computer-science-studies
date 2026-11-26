#!/bin/sh
# Analyses and elaborates the three designs with GHDL, runs the testbenches that come with them and compares
# each waveform, as a table of values (vcd-table), with the table in expected/. The waveforms are written to
# build/ as VCD and GHW files. The four-bit adder and its testbench do not elaborate as they were written;
# the script checks that this is still the case.
set -u
cd "$(dirname "$0")"
mkdir -p build
work=build/work
mkdir -p "$work"
passed=0 failed=0

step() { # description, command...
    desc=$1; shift
    if "$@" > build/step.log 2>&1; then
        passed=$((passed + 1)); echo "ok      $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $desc"; sed 's/^/        | /' build/step.log
    fi
}

ghdl_a() { ghdl -a --workdir="$work" "$@"; }
ghdl_e() { ghdl -e --workdir="$work" "$1"; }
simulate() { # testbench, stop time, name of the expected table
    ghdl --elab-run --workdir="$work" "$1" --stop-time="$2" --vcd="build/$3.vcd" --wave="build/$3.ghw" &&
        vcd-table "build/$3.vcd" | diff -u "expected/$3.txt" -
}
fails() { ! "$@"; }

step "eight-bit adder: analyse" ghdl_a eight-bit-adder/GAP8.vhd eight-bit-adder/UCL8.vhd eight-bit-adder/SUM4Bits.vhd \
    eight-bit-adder/SUM8Bits.vhd eight-bit-adder/TSUM8Bits.vhd
step "eight-bit adder: elaborate SUM8Bits" ghdl_e SUM8Bits
step "eight-bit adder: elaborate the testbench TSUM8Bits" ghdl_e TSUM8Bits
step "eight-bit adder: the waveform matches expected/eight-bit-adder.txt" simulate TSUM8Bits 120ns eight-bit-adder

step "Gray code converters: analyse" ghdl_a gray-code-converters/BinToGray.vhd gray-code-converters/GrayToBin.vhd \
    gray-code-converters/TBBinToGray.vhd gray-code-converters/TBGrayToBin.vhd
step "Gray code converters: elaborate BinToGray" ghdl_e BinToGray
step "Gray code converters: elaborate GrayToBin" ghdl_e GrayToBin
step "Gray code converters: elaborate the testbench TBBinToGray" ghdl_e TBBinToGray
step "Gray code converters: elaborate the testbench TBGrayToBin" ghdl_e TBGrayToBin
step "binary to Gray: the waveform matches expected/binary-to-gray.txt" simulate TBBinToGray 170ns binary-to-gray
step "Gray to binary: the waveform matches expected/gray-to-binary.txt" simulate TBGrayToBin 170ns gray-to-binary

step "four-bit adder: analyse" ghdl_a four-bit-adder/Cgp.vhd four-bit-adder/ucl.vhd four-bit-adder/Somador4Bits.vhd
step "four-bit adder: UL still does not elaborate (its instance of Cgp names ports Cgp does not have)" fails ghdl_e UL
step "four-bit adder: TSoma still does not elaborate (its component UL has other ports than the entity)" fails ghdl_e TSoma

echo
echo "$passed steps passed, $failed failed."
[ "$failed" -eq 0 ]
