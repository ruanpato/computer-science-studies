#!/bin/sh
# Builds the toolchain images and runs a hello-world per toolchain plus works of the repository in each.
# Where a run has an expected file in containers/<image>/smoke/expected, the output is compared with it.
#
#   containers/smoke-test.sh                 # every image
#   containers/smoke-test.sh c-cpp java      # only these images
#
# Uses Docker or Podman; set CONTAINER_ENGINE to choose. The repository is mounted read-only and the
# containers run without network.
set -eu

root="$(cd "$(dirname "$0")/.." && pwd)"
engine="${CONTAINER_ENGINE:-}"
if [ -z "$engine" ]; then
    if command -v docker >/dev/null 2>&1; then engine=docker
    elif command -v podman >/dev/null 2>&1; then engine=podman
    else echo "No container engine found: install Docker or Podman, or set CONTAINER_ENGINE." >&2; exit 1
    fi
fi

case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*)
        # Docker Desktop on Windows: Windows paths, no MSYS path conversion, and the default user ids
        # (file ownership does not apply to Windows folders).
        export MSYS_NO_PATHCONV=1
        root="$(cd "$root" && pwd -W)"
        uid=1000 gid=1000 check_owner=no ;;
    *)
        uid="$(id -u)" gid="$(id -g)" check_owner=yes ;;
esac

images="${*:-c-cpp python java vhdl riscv mips go rust haskell node r}"
failed=""

build() {
    echo "== building $1 with $engine (uid $uid, gid $gid)"
    "$engine" build --quiet --build-arg "USER_UID=$uid" --build-arg "USER_GID=$gid" \
        --tag "computer-science-studies/$1" --file "$root/containers/$1/Containerfile" "$root/containers/$1" >/dev/null
}

run() {
    image="$1"; shift
    "$engine" run --rm --network none --volume "$root:/work:ro" "computer-science-studies/$image" sh -c "$*"
}

check_c_cpp() {
    run c-cpp '
set -e
cd /tmp
cp /work/containers/c-cpp/smoke/* .
gcc -std=c11 -Wall -Wextra -Wpedantic -Werror hello.c -o hello_c
./hello_c
g++ -std=c++17 -Wall -Wextra -Wpedantic -Werror hello.cpp -o hello_cpp
./hello_cpp
gcc -std=c11 -Wall -Wextra -Werror -pthread hello_threads.c -o hello_threads
./hello_threads
gcc -std=c11 -Wall -Wextra -Werror -fopenmp hello_openmp.c -o hello_openmp
OMP_NUM_THREADS=2 ./hello_openmp
mpicc hello_mpi.c -o hello_mpi
mpirun --oversubscribe -n 2 ./hello_mpi > mpi.out
sort mpi.out
gcc -std=c11 -Wall -Wextra -Werror hello_ncurses.c -o hello_ncurses -lncurses
./hello_ncurses
fpc -v0 hello.pas >/dev/null
ptop hello.pas hello_formatted.pas >/dev/null
./hello
gfortran -Wall -Werror hello.f90 -o hello_fortran
./hello_fortran
fprettify --stdout hello.f90 > hello_formatted.f90
gfortran -Wall -Werror hello_formatted.f90 -o hello_formatted_fortran
./hello_formatted_fortran
valgrind --quiet --error-exitcode=1 ./hello_c >/dev/null
echo "valgrind: no errors"
gdb --batch --quiet -ex run ./hello_c > gdb.out 2>&1
grep -q "hello from C" gdb.out
echo "gdb: ran the program"
psql --version
dot -V 2>&1
dot -Tsvg hello.dot > hello.svg
[ "$(grep -c "class=.node." hello.svg)" = 2 ] && [ "$(grep -c "class=.edge." hello.svg)" = 1 ]
echo "graphviz: drew the graph"
echo "-- coursework: URI 1024 in C"
cp /work/competitive-programming/uri-online-judge/c/1024.c /work/competitive-programming/uri-online-judge/c/in/1024in0 .
gcc 1024.c -o uri1024
./uri1024 < 1024in0
echo "-- coursework: URI 1001 in C++ and in Pascal"
cp /work/competitive-programming/uri-online-judge/cpp/1001.cpp uri1001.cpp
cp /work/competitive-programming/uri-online-judge/pascal/1001.pas uri1001.pas
g++ uri1001.cpp -o uri1001_cpp
printf "10\n9\n" | ./uri1001_cpp
fpc -v0 uri1001.pas >/dev/null
printf "10\n9\n" | ./uri1001
'
}

check_python() {
    run python '
set -e
python /work/containers/python/smoke/hello.py
ruff --version
uv --version
uv venv --quiet /tmp/venv
/tmp/venv/bin/python -c "print(\"uv venv: ok\")"
python -c "import bs4, flask, flask_restful, flask_sqlalchemy, jiwer, librosa, matplotlib, nltk, numpy, pandas, piper, psycopg2, pyttsx3, pywhispercpp.model, requests, scipy, sklearn, sqlalchemy, statsmodels.api, torch, vosk" && echo "packages of packages/requirements.txt: they import"
python -c "import pyttsx3; voices = pyttsx3.init().getProperty(\"voices\"); assert any(\"pt-br\" in v.languages for v in voices)" && echo "pyttsx3: eSpeak NG has a Brazilian voice"
echo "-- coursework: iterative Fibonacci"
printf "10\n" | python /work/self-study/iterative-fibonacci/iterative_fibonacci.py
echo
'
}

check_java() {
    run java '
set -e
cd /tmp
javac -Werror -d classes -cp "$JUNIT_JAR" /work/containers/java/smoke/Greeting.java /work/containers/java/smoke/GreetingTest.java
java -cp classes Greeting
java -jar "$JUNIT_JAR" execute --disable-banner --details=summary --class-path classes --select-class GreetingTest
google-java-format --version
google-java-format --aosp --dry-run --set-exit-if-changed /work/containers/java/smoke/Greeting.java /work/containers/java/smoke/GreetingTest.java
logisim --tty table /work/containers/java/smoke/and.circ < /dev/null > and.txt
cmp and.txt /work/containers/java/smoke/and.txt
echo "logisim: the truth table of and.circ"
echo "-- coursework: bank account (deposit menu and exit)"
javac -d bank /work/object-oriented-programming/exercises/bank-account/Account.java /work/object-oriented-programming/exercises/bank-account/Program.java
printf "42\nAda Crosby\n100\n2\n6\n" | java -cp bank Program
echo
'
}

check_vhdl() {
    run vhdl '
set -e
ghdl --version | head -1
src=/work/computer-organization/digital-systems
expected=/work/containers/vhdl/smoke/expected
mkdir -p /tmp/w
cd /tmp/w
echo "-- coursework: eight-bit adder"
ghdl -a --std=08 $src/eight-bit-adder/generate_propagate_8.vhd $src/eight-bit-adder/lookahead_unit_8.vhd         $src/eight-bit-adder/adder_4_bits.vhd $src/eight-bit-adder/adder_8_bits.vhd $src/eight-bit-adder/adder_8_bits_tb.vhd
ghdl -e --std=08 adder_8_bits_tb
ghdl -r --std=08 adder_8_bits_tb --stop-time=120ns --assert-level=error --vcd=eight-bit-adder.vcd --wave=eight-bit-adder.ghw
vcd-table eight-bit-adder.vcd | diff -u $expected/eight-bit-adder.txt -
echo "waveform matches the expected table"
test -s eight-bit-adder.ghw
echo "GHW waveform written"
echo "-- coursework: Gray code converters"
ghdl -a --std=08 $src/gray-code-converters/binary_to_gray.vhd $src/gray-code-converters/gray_to_binary.vhd         $src/gray-code-converters/binary_to_gray_tb.vhd $src/gray-code-converters/gray_to_binary_tb.vhd
ghdl -e --std=08 binary_to_gray_tb
ghdl -r --std=08 binary_to_gray_tb --stop-time=170ns --assert-level=error --vcd=binary-to-gray.vcd
vcd-table binary-to-gray.vcd | diff -u $expected/binary-to-gray.txt -
echo "binary to Gray matches the expected table"
ghdl -e --std=08 gray_to_binary_tb
ghdl -r --std=08 gray_to_binary_tb --stop-time=170ns --assert-level=error --vcd=gray-to-binary.vcd
vcd-table gray-to-binary.vcd | diff -u $expected/gray-to-binary.txt -
echo "Gray to binary matches the expected table"
'
}

check_riscv() {
    run riscv '
set -e
smoke=containers/riscv/smoke
rars $smoke/sum.s | diff -u $smoke/expected/sum.txt -
echo "rars: output matches"
rars-trace /tmp/sum.trace $smoke/sum.s >/dev/null
diff -u $smoke/expected/sum.trace /tmp/sum.trace
echo "rars-trace: $(wc -l < /tmp/sum.trace) accesses, as expected"
go version
cp -r /work/containers/go/smoke /tmp/go && cd /tmp/go && go run .
python3 --version
'
}

check_mips() {
    run mips '
set -e
smoke=containers/mips/smoke
mars $smoke/sum.s | diff -u $smoke/expected/sum.txt -
echo "mars: output matches"
echo "-- coursework: minesweeper, a recorded game"
mars computer-organization/mips/minesweeper/main.s < $smoke/minesweeper.in | diff -u $smoke/expected/minesweeper.txt -
echo "the game matches the recorded output"
'
}

check_go() {
    run go '
set -e
go version
cp -r /work/containers/go/smoke /tmp/go && cd /tmp/go
go vet ./...
go test ./...
go run .
'
}

check_rust() {
    run rust '
set -e
rustc --version
cp -r /work/containers/rust/smoke /tmp/rust && cd /tmp/rust
cargo test --offline --quiet
cargo run --offline --quiet
'
}

check_haskell() {
    run haskell '
set -e
ghc --numeric-version
cabal --numeric-version
echo "$(ormolu --version | head -n 1), $(hlint --version)"
ormolu --mode check /work/containers/haskell/smoke/Main.hs && echo "ormolu: Main.hs is formatted"
hlint /work/containers/haskell/smoke/Main.hs
mkdir /tmp/hs && cd /tmp/hs
ghc -v0 -o hello /work/containers/haskell/smoke/Main.hs -outputdir .
./hello
echo "-- coursework: the Haskell exercises typecheck"
cp /work/programming-languages/exercises/*.hs .
for f in *.hs; do [ "$f" = Main.hs ] || ghc -fno-code -v0 -Wno-x-partial "$f"; done
echo "the exercises typecheck"
'
}

check_node() {
    run node '
set -e
node --version
cd /work/containers/node/smoke
node hello.mjs
node --test --test-reporter=dot hello.test.mjs
echo "node --test: passed"
echo "prettier $(prettier --version), html-validate $(html-validate --version), $(python3 --version), $(php --version | head -n 1)"
prettier --check hello.html hello-three.html hello.css
eslint --version
eslint --no-config-lookup --rule "no-unused-vars: error" hello.mjs && echo "eslint: hello.mjs passes"
echo "typescript $(tsc --version)"
tsc --noEmit --strict hello.ts && echo "tsc: hello.ts typechecks"
eslint --config eslint.config.mjs hello.ts && echo "eslint: hello.ts passes the rules of typescript-eslint"
html-validate hello.html hello-three.html && echo "html-validate: the pages are valid"
csstree-validator hello.css && echo "csstree-validator: hello.css is valid"
php hello.php
php-cs-fixer --version
php-cs-fixer check --rules=@PSR12 --using-cache=no --show-progress=none hello.php > /dev/null && echo "php-cs-fixer: hello.php follows PSR-12"
chromium-headless-shell --version
chromium-headless-shell --no-sandbox --enable-unsafe-swiftshader --allow-file-access-from-files \
    --virtual-time-budget=10000 --dump-dom "file://$PWD/hello-three.html" > /tmp/hello-three.txt 2> /tmp/chromium.log
grep -o "three.js [0-9]*: middle 255 0 0 255, corner 0 0 255 255" /tmp/hello-three.txt
'
}

check_r() {
    run r '
set -e
Rscript /work/containers/r/smoke/hello.R
'
}

check_owner() {
    [ "$check_owner" = yes ] || { echo "file owner: not checked on Windows"; return 0; }
    out="$(mktemp -d)"
    "$engine" run --rm --network none --volume "$out:/out" "computer-science-studies/$1" touch /out/created
    owner="$(ls -n "$out/created" | awk '{print $3}')"
    rm -rf "$out"
    [ "$owner" = "$uid" ] && echo "file owner: uid $owner, as on the host" || { echo "file owner: uid $owner, expected $uid"; return 1; }
}

for image in $images; do
    case "$image" in
        c-cpp | python | java | vhdl | riscv | mips | go | rust | haskell | node | r) ;;
        *) echo "Unknown image: $image" >&2; exit 2 ;;
    esac
    if build "$image" && "check_$(echo "$image" | tr - _)" && check_owner "$image"; then
        echo "== $image: ok"
    else
        echo "== $image: FAILED"
        failed="$failed $image"
    fi
done

[ -z "$failed" ] || { echo "Failed:$failed" >&2; exit 1; }
echo "All images passed."
