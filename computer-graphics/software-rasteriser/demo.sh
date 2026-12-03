#!/bin/sh
# A scripted session: the same scene after each stage of the pipeline, drawn as text. It needs no input, and stops with an
# error when a step fails. In a shell of the container, where the output is a terminal, the pictures have colours.
set -e
cd "$(dirname "$0")"
mkdir -p build/pictures
wide=96

say() {
    printf '\n%s\n\n' "$*"
}

draw() { # options...
    build/rasteriser "$@" --preview "$wide" --quiet
}

say "1. The vertices of the bus stop, after the model, view and projection transforms: one dot each."
draw scenes/bus-stop.scene --show points -o build/pictures/demo-points.ppm

say "2. The triangles that are left after clipping and culling. The near plane cut the two of the ground."
build/rasteriser scenes/bus-stop.scene --show wireframe --preview "$wide" -o build/pictures/demo-wireframe.ppm

say "3. The z-buffer: what is near is light."
draw scenes/bus-stop.scene --show depth -o build/pictures/demo-depth.ppm

say "4. The same pixels with Phong lighting. The snowman is still waiting."
draw scenes/bus-stop.scene --samples 2 -o build/pictures/demo-bus-stop.ppm

say "5. Four marbles with one light for each triangle, and then with the light of each pixel."
draw scenes/marbles.scene --shading flat -o build/pictures/demo-flat.ppm
draw scenes/marbles.scene --shading pixel -o build/pictures/demo-pixel.ppm

say "6. The board without the division by w: the texture bends at the diagonal of the two triangles."
draw scenes/marbles.scene --interpolation affine -o build/pictures/demo-affine.ppm

say "7. A turn around the marbles in four pictures."
build/rasteriser scenes/marbles.scene --frames 4 --size 160x100 -o build/pictures/demo-turn.ppm
for number in 000 001 002 003; do
    test -s "build/pictures/demo-turn-$number.ppm"
done

say "8. An OBJ file with a mistake."
printf 'v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 4\n' > build/pictures/mistake.obj.txt
if build/rasteriser build/pictures/mistake.obj.txt 2>&1; then
    echo "the mistake was not found"
    exit 1
fi

say "9. And the bus, with 9 samples in each pixel. Look at its sign."
draw scenes/bus-arrives.scene --samples 3 -o build/pictures/demo-bus.ppm

say "The pictures are in build/pictures/. The end."
