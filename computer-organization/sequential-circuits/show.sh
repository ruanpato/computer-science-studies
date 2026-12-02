#!/bin/sh
# Simulates one circuit with the input given on the command line and shows what it did.
#
#   sh show.sh knock [beats]     the Moore and the Mealy machine, on beats such as 1101101 or 110^1101
#   sh show.sh shift [bits]      the 4-bit shift register, on bits such as 10110000
#   sh show.sh counter           the 3-bit asynchronous counter
#   sh show.sh add <a> <b>       the 6-bit adder, on numbers from -32 to 31
#
# The waveform of the first three is also written to build/<name>.vcd and build/<name>.ghw, for GTKWave.
set -eu
cd "$(dirname "$0")"
work=build/players

usage() {
    cat <<'TEXT'
Usage: ./run computer-organization/sequential-circuits run <circuit> [input]

  knock [beats]   plays beats to the Moore and to the Mealy machine that know the secret knock 1101:
                  1 is a knock, 0 a rest, ^ a knock that stops before the clock edge (default 1101101)
  shift [bits]    sends bits into the 4-bit shift register (default 10110000)
  counter         runs the 3-bit asynchronous counter, with 2 ns per flip-flop
  add <a> <b>     adds two numbers from -32 to 31 in six bits

The waveforms are drawn with two nanoseconds per column: _ is 0, ~ is 1, / and \ are the edges.
TEXT
}

refuse() { # message
    echo "$1" >&2
    echo "Run it without arguments to see what it accepts." >&2
    exit 2
}

only() { # what, text, characters it may have: a bracket expression without the brackets
    case "$2" in
        '') refuse "$1 must have at least one character." ;;
        *[!"$3"]*) refuse "$1 may have only the characters $3, and not '$2'." ;;
    esac
}

number() { # text
    case "$1" in
        '' | - | *[!0-9-]* | ?*-*) refuse "'$1' is not a whole number." ;;
    esac
    [ "${#1}" -le 3 ] && [ "$1" -ge -32 ] && [ "$1" -le 31 ] || refuse "$1 does not fit in six bits: use a number from -32 to 31."
}

simulate() { # player, generics and options of GHDL...
    mkdir -p "$work"
    ghdl -a --std=08 -Wall --warn-error --workdir="$work" signed-adder/full_adder.vhd signed-adder/signed_adder.vhd \
        registers/d_flip_flop.vhd registers/shift_register.vhd registers/ripple_counter.vhd \
        state-machines/knock_states.vhd state-machines/knock_detector_moore.vhd \
        state-machines/knock_detector_mealy.vhd players/*.vhd
    ghdl --elab-run --std=08 --workdir="$work" "$@"
}

draw() { # player
    echo
    vcd-table "build/$1.vcd" | awk -f waveform
}

circuit=${1:-}
[ $# -eq 0 ] || shift
case "$circuit" in
    '' | -h | --help)
        usage
        ;;
    knock)
        beats=${1:-1101101}
        only "The beats" "$beats" '01^'
        simulate knock_player "-gbeats=$beats" --vcd=build/knock_player.vcd --wave=build/knock_player.ghw
        draw knock_player
        ;;
    shift)
        bits=${1:-10110000}
        only "The bits" "$bits" '01'
        simulate shift_player "-gbits=$bits" --vcd=build/shift_player.vcd --wave=build/shift_player.ghw
        draw shift_player
        ;;
    counter)
        simulate counter_player --vcd=build/counter_player.vcd --wave=build/counter_player.ghw
        draw counter_player
        ;;
    add)
        [ $# -eq 2 ] || refuse "add takes two numbers, such as: add 20 -7"
        number "$1"
        number "$2"
        simulate adder_player "-ga=$1" "-gb=$2"
        ;;
    *)
        refuse "There is no circuit named '$circuit'."
        ;;
esac
