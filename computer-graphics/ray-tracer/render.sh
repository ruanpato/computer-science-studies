#!/bin/sh
# Draws every sample scene, with 9 samples in each pixel, or passes its arguments to the program.
#
#   sh render.sh                                 write build/pictures/<scene>.ppm for each scene
#   sh render.sh scenes/glass.scene --bounces 2  run build/tracer with these options
cd "$(dirname "$0")" || exit 1
[ $# -gt 0 ] && exec build/tracer "$@"
for scene in scenes/*.scene ../software-rasteriser/scenes/*.scene; do
    build/tracer --samples 3 "$scene" || exit 1
done
echo "Each picture is a PPM file; with -o picture.bmp the program writes one that Windows opens."
