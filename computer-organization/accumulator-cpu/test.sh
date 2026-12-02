#!/bin/sh
# Synthesises each block with GHDL and runs its testbench, which stops at the first failed assertion.
set -u
cd "$(dirname "$0")"
passed=0 failed=0
sh build.sh || exit 1

result() { # status, description, file with the details
    if [ "$1" -eq 0 ]; then
        passed=$((passed + 1)); echo "ok      $2"
    else
        failed=$((failed + 1)); echo "FAILED  $2"; sed 's/^/        | /' "$3"
    fi
}

step() { # description, command...
    desc=$1; shift
    "$@" >build/step.log 2>&1 </dev/null
    result $? "$desc" build/step.log
}

synthesise() { ghdl --synth --std=08 --workdir=build/work --out=none "$1"; }
bench() { ghdl --elab-run --std=08 --workdir=build/work "$1" --assert-level=error --ieee-asserts=disable-at-0; }
for design in word_register alu multiply_divide datapath control_unit cpu memory random_source computer; do
    step "synthesise $design" synthesise "$design"
done
step "a register loads on an edge with load at 1, and clear needs no edge" bench word_register_tb
step "the ALU adds, subtracts and combines bits as integers and std_logic do" bench alu_tb
step "MUL, DIV and REM give what VHDL integers give, 16 edges after the start" bench multiply_divide_tb
step "each control signal loads its register from the right place" bench datapath_tb
step "every opcode and mode goes through its states, with the signals of each" bench control_unit_tb
step "the memory starts with the image and keeps every word" bench memory_tb
step "the random source goes through 65535 values before it repeats" bench random_source_tb

echo
echo "$passed steps passed, $failed failed."
[ "$failed" -eq 0 ]
