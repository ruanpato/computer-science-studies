#!/bin/sh
# Builds and tests the package in the haskell image, which has no network: an empty configuration keeps
# cabal from looking for a package index, and every dependency comes with GHC.
#
#   sh container.sh build   build the program as build/prolog
#   sh container.sh test    build it, check the format and the hints, and run the tests
set -eu
cd "$(dirname "$0")"
mkdir -p build
[ -f build/cabal-config ] || : > build/cabal-config

package() { # command, arguments... ; a warning is an error
    cabal --config-file=build/cabal-config "$@" --enable-tests --ghc-options=-Werror --builddir=build/cabal
}

quietly() { # log, command... ; shows the log only when the command fails
    log=$1
    shift
    "$@" > "$log" 2>&1 || { cat "$log"; exit 1; }
}

build() {
    quietly build/cabal.log package build all -v1
    program=$(package list-bin exe:prolog -v0)
    # A copy with another name, moved over the old one, also works while the old one runs.
    cmp -s "$program" build/prolog || { cp "$program" build/prolog.new && mv -f build/prolog.new build/prolog; }
}

case ${1:-} in
    build) build ;;
    test)
        build
        find app src tests -name '*.hs' -exec ormolu --mode check {} +
        echo "ok      every module follows ormolu"
        hlint --no-summary app src tests
        echo "ok      hlint has no hint"
        quietly build/test.log package test -v1 --test-show-details=direct
        sed -n '/^-- /,/checks passed/p' build/test.log
        sh tests/program.sh
        ;;
    *) sed -n '2,7p' "$0" >&2; exit 2 ;;
esac
