#!/bin/sh
# A scripted session: shadows, mirrors and glass one at a time, drawn as text. It needs no input, and stops with an error
# when a step fails. In a shell of the container, where the output is a terminal, the pictures have colours.
set -e
cd "$(dirname "$0")"
mkdir -p build/pictures
rasteriser=../software-rasteriser
wide=96

say() {
    printf '\n%s\n\n' "$*"
}

draw() { # options...
    build/tracer "$@" --preview "$wide" --quiet
}

say "1. The marbles of the rasteriser, drawn with rays and without shadows: the same picture, with rounder borders."
draw "$rasteriser/scenes/marbles.scene" --no-shadows -o build/pictures/demo-plain.ppm

say "2. A ray from each point to the lamp and to the sun says whether something is in the way: shadows."
draw "$rasteriser/scenes/marbles.scene" -o build/pictures/demo-shadows.ppm

say "3. The same rays when they start exactly on the surface. Many of them meet the surface that they come from."
draw "$rasteriser/scenes/marbles.scene" --no-offset -o build/pictures/demo-acne.ppm

say "4. The snowman between two mirrors, with one bounce for each ray, and then with 12."
draw scenes/two-mirrors.scene --bounces 1 -o build/pictures/demo-one-bounce.ppm
draw scenes/two-mirrors.scene --bounces 12 -o build/pictures/demo-bounces.ppm

say "5. A ball of glass turns the board behind it upside down. The steel ball behind the red pane sees all of it."
draw scenes/glass.scene --samples 2 -o build/pictures/demo-glass.ppm

say "6. The lake in front of the bus stop has been announced for years."
build/tracer scenes/mirage.scene --samples 2 --preview "$wide" -o build/pictures/demo-mirage.ppm

say "7. How much work each pixel of that picture was: how many boxes and shapes its rays asked."
draw scenes/mirage.scene --show work -o build/pictures/demo-work.ppm

say "8. Both programs draw the glass. The rays get one thing more each time, and the pixels that differ are counted."
build/tracer scenes/glass.scene --size 320x200 --compare | tail -n 7

say "9. A mirror that gives back more light than it gets."
printf 'material m #ffffff mirror 1.5\nsphere 1 material m\n' > build/pictures/mistake.scene
if build/tracer build/pictures/mistake.scene 2>&1; then
    echo "the mistake was not found"
    exit 1
fi

say "The pictures are in build/pictures/. The end."
