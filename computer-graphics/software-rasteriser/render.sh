#!/bin/sh
# Draws every sample scene, with 9 samples in each pixel, or passes its arguments to the program.
#
#   sh render.sh                                     write build/pictures/<scene>.ppm for each scene
#   sh render.sh scenes/marbles.scene --shading flat run build/rasteriser with these options
cd "$(dirname "$0")" || exit 1
[ $# -gt 0 ] && exec build/rasteriser "$@"
for scene in scenes/*.scene; do
    build/rasteriser --samples 3 "$scene" || exit 1
done
echo "Each picture is a PPM file; with -o picture.bmp the program writes one that Windows opens."
