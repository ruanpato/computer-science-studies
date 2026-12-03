#!/bin/sh
# A scripted session of the fuzzy controller.
# It plays by itself, says what each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")"

step=0
show() { # what the step shows, then the arguments of python -m fuzzy
    step=$((step + 1))
    what=$1
    shift
    printf '\n== %d. %s\n$ python -m fuzzy %s\n\n' "$step" "$what" "$*"
    python -m fuzzy "$@"
}

stall=controllers/brigadeiro-stall.fuzzy
split=controllers/brigadeiro-split.fuzzy
cat=controllers/cat-and-keyboard.fuzzy

show "A fan for a stall that sells brigadeiros: its words, as fuzzy sets, and its rules." show $stall
show "28 degrees and 55 % of humidity, from the sensors to the fan in five steps." \
    infer $stall temperature=28 humidity=55
show "The same curve read in five ways." methods $stall temperature=28 humidity=55
show "How many points the curve needs, against the exact centroid." errors $stall temperature=28 humidity=55
show "The fan for every temperature and humidity." surface $stall
show "Every rule says 'the same or faster' when it gets damper. With a rule split in two, the fan slows down." \
    sweep $split humidity temperature=27.25
show "How far the output goes against the rules, for three ways to write them." \
    monotone controllers/brigadeiro-*.fuzzy
show "A cat that sits where nobody wrote a rule: the check finds the gap." check $cat
show "And the controller answers with its 'otherwise'." infer $cat distance=100
show "An afternoon at the stall, beside a thermostat and a fan that never changes." simulate $stall

printf '\nThe demo ended, and every step worked.\n'
