#!/bin/sh
# Synthesises each block with GHDL, runs the testbenches of the blocks, and then runs programs on the whole
# computer: each case of tests/cases.txt, with its console compared with tests/expected/, and random programs.
# Every run is also compared with the model of tools/Emulator.pm, word by word and cycle by cycle.
#
#   sh test.sh            check
#   sh test.sh --record   write the files of tests/expected/ from what is printed now
set -u
cd "$(dirname "$0")"
record=no
[ "${1:-}" = --record ] && record=yes
mkdir -p build/out build/random tests/expected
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

same() { # name of the expected file, description, command...
    name=$1 desc=$2; shift 2
    "$@" >"build/out/$name.txt" 2>&1 </dev/null
    status=$?
    # A run that leaves the wrong values is a failure whatever the expected file says, and is not recorded.
    if [ "$status" -eq 99 ]; then result 1 "$desc" "build/out/$name.txt"; return; fi
    [ "$status" -eq 0 ] || echo "(exit status $status)" >>"build/out/$name.txt"
    if [ "$record" = yes ]; then
        cp "build/out/$name.txt" "tests/expected/$name.txt"; echo "recorded $name"; return
    fi
    diff -u "tests/expected/$name.txt" "build/out/$name.txt" >build/step.log 2>&1
    result $? "$desc" build/step.log
}

stop_if_failed() { # what the next steps need: a broken processor may run a program for ever
    [ "$failed" -eq 0 ] || { echo; echo "$passed steps passed, $failed failed; the next ones need $1."; exit 1; }
}

synthesise() { ghdl --synth --std=08 --workdir=build/work --out=none "$1"; }
bench() { ghdl --elab-run --std=08 --workdir=build/work "$1" --assert-level=error --ieee-asserts=disable-at-0; }
acc() { perl tools/acc.pl "$@"; }

run_case() { # case, program, expected values: the console, then how it stopped; both computers must agree
    input=/dev/null
    [ -f "tests/input/$1.txt" ] && input=tests/input/$1.txt
    acc check "$2" --expect "$3" --limit 200000 <"$input" >build/check.txt || { cat build/check.txt; return 99; }
    cat "build/$(basename "$2" .asm).out"
    echo
    sed 's/^.* agree\. //' build/check.txt
}

random_programs() { # how many, seed
    rm -f build/random/*
    perl tests/random_programs.pl "$1" "$2" build/random || return 1
    for program in build/random/*.asm; do
        acc check "$program" --limit 20000 || return 1
    done
}

if [ "$record" = no ]; then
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
    stop_if_failed "every block"
fi

same assembler "the assembler makes the words written in the listing" acc list tests/programs/syntax.asm
same assembler-errors "each mistake in a program gets a message with its line" acc list tests/programs/errors.asm

while IFS='|' read -r case program values desc; do
    case "$case" in '' | '#'*) continue ;; esac
    same "$case" "$desc" run_case "$case" "$program" "$values"
done <tests/cases.txt

[ "$record" = yes ] || step "40 random programs leave the same memory on the VHDL computer and on the model" random_programs 40 85
stop_if_failed "a computer that runs programs"

same programs "the list of programs" acc programs
same step "the cycles of one turn of a loop" acc step sum --from 6 --cycles 26
same animate "the screen of one cycle" acc step sum --animate --delay 0 --from 8 --cycles 1
same count "the cycles of each kind of instruction" acc count largest
same emulate "the model runs a program by itself" acc emulate snack_bill
same limit "a program that does not end is stopped by --limit" acc run tests/programs/endless.asm --limit 1000
same help "acc without arguments says what it accepts" acc
same error-command "a command that does not exist is refused" acc fly
same error-program "a program that does not exist is refused" acc run duck
same error-option "an option without its number is refused" acc step sum --from soon
[ "$record" = yes ] && exit "$failed"
step "the demo plays to its end" sh demo.sh

echo
echo "$passed steps passed, $failed failed."
[ "$failed" -eq 0 ]
