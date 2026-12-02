#!/bin/sh
# Copies the files of three.js that the page loads to build/three, with the licence. They come from node_modules,
# after `npm ci`, or from the node image, and have to be of the version of package-lock.json.
set -eu
cd "$(dirname "$0")"
for from in node_modules/three /opt/three/node_modules/three; do
    [ -d "$from" ] && break
done
if [ ! -d "$from" ]; then
    echo "error: three.js is not here. Run npm ci in this folder first, or build the work with ./run." >&2
    exit 1
fi
version() { sed -n 's/^ *"version": "\(.*\)",*$/\1/p' "$1" | head -n 1; }
wanted=$(version package-lock.json) found=$(version "$from/package.json")
if [ "$wanted" != "$found" ]; then
    echo "error: $from is three.js $found, and package-lock.json asks for $wanted." >&2
    exit 1
fi
rm -rf build/three
mkdir -p build/three/addons/controls build/three/addons/libs
cp "$from/LICENSE" "$from/build/three.module.js" "$from/build/three.core.js" build/three/
cp "$from/examples/jsm/controls/OrbitControls.js" build/three/addons/controls/
cp "$from/examples/jsm/libs/lil-gui.module.min.js" "$from/examples/jsm/libs/stats.module.js" build/three/addons/libs/
echo "three.js $found is in build/three"
