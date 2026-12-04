**English** · [Português](README.pt-BR.md)

# Toolchain images

One image per toolchain. The works of the repository run inside them, so that nothing but a container
engine (Docker or Podman) is needed on the host. Each `Containerfile` works with both engines.

| Image | For | Containerfile |
|---|---|---|
| `c-cpp` | C, C++, POSIX threads, OpenMP, MPI, ncurses, Free Pascal, Fortran with fprettify, the PostgreSQL client, Graphviz | [c-cpp/Containerfile](c-cpp/Containerfile) |
| `python` | Python, with `uv` for dependencies and `ruff` for format and lint; NumPy, SciPy, matplotlib, pandas, scikit-learn, statsmodels, PyTorch, NLTK and librosa, recognisers and synthesisers of speech, and the packages of the web scraper and of the Flask API, pinned in [python/packages/requirements.txt](python/packages/requirements.txt) | [python/Containerfile](python/Containerfile) |
| `java` | Java, with JUnit and google-java-format; the circuit simulator Logisim Evolution | [java/Containerfile](java/Containerfile) |
| `vhdl` | VHDL, simulated by GHDL, with waveforms as VCD or GHW files | [vhdl/Containerfile](vhdl/Containerfile) |
| `riscv` | RISC-V assembly, run by RARS, with memory-access traces; Go and Python 3, for the compiler that writes the assembly and the cache simulator that replays the traces | [riscv/Containerfile](riscv/Containerfile) |
| `mips` | MIPS assembly, run by MARS | [mips/Containerfile](mips/Containerfile) |
| `go` | Go | [go/Containerfile](go/Containerfile) |
| `rust` | Rust, with Cargo | [rust/Containerfile](rust/Containerfile) |
| `haskell` | Haskell, with GHC and Cabal; ormolu, the formatter, and hlint, the linter | [haskell/Containerfile](haskell/Containerfile) |
| `node` | JavaScript and TypeScript on Node.js, with npm; the formatter and validators of HTML, CSS and PHP; eslint with typescript-eslint, the linter of JavaScript and TypeScript, and typescript; three.js, and Chromium without a window, which draws its scenes in the tests; the MariaDB client | [node/Containerfile](node/Containerfile) |
| `r` | R | [r/Containerfile](r/Containerfile) |

## Versions

Base images are pinned by digest. The Debian and Ubuntu packages come from the release of the base image,
so their versions are the ones below as long as the digest does not change.

| Image | Base image | Digest (`sha256:`) |
|---|---|---|
| `c-cpp` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `python` | `python:3.14-slim-trixie` | `22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` |
| `python` | `ghcr.io/astral-sh/uv:0.13.10` (the `uv` and `uvx` binaries) | `a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |
| `python` | `ghcr.io/astral-sh/ruff:0.17.6` (the `ruff` binary) | `2671e9bf3e50c24a88e731f209f9bf01c0360da6857ae36bca680b222efc3528` |
| `java` | `eclipse-temurin:25.0.5.1_2-jdk` (Ubuntu 26.04.1 LTS) | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |
| `vhdl` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `riscv`, `mips` | `eclipse-temurin:25.0.5.1_2-jre` (Ubuntu 26.04.1 LTS) | `4ed132f6832e9804b123e89a849a7b4502756ae64a4ee08ebab939d9d5d0a9fa` |
| `riscv` (build stage) | `eclipse-temurin:25.0.5.1_2-jdk` | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |
| `go`, `riscv` | `golang:1.27.4-trixie` (Debian 13); `riscv` copies only `/usr/local/go` | `430985542100b871e108ccc00e8dcc5eef08ca14ee5825e98ebf563d8ffec4ee` |
| `rust` | `rust:1.100.0-slim-trixie` (Debian 13) | `3b199fd6db7d709274df56565b8f4003f9e30d7bfcff9d53148c86053b7855e2` |
| `haskell` | `haskell:9.14.1-slim-bookworm` (Debian 12) | `c81e5b148480cd1b72da75b948d49e513787b6f5f768de981a9ef81f82f55e17` |
| `node` | `node:26.13.1-trixie-slim` (Debian 13) | `abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5` |
| `r` | `r-base:4.6.2` (Debian testing) | `5e9d21c92dc45630f439aa9931212387d0852227bcfbd1615b10286c4552d12d` |

| Image | Tool | Version |
|---|---|---|
| `c-cpp` | GCC and G++ | 14.2.0 (Debian 14.2.0-19) |
| `c-cpp` | GNU Make | 4.4.1 |
| `c-cpp` | GDB | 16.3 |
| `c-cpp` | Valgrind | 3.24.0 |
| `c-cpp` | ncurses | 6.5 (6.5+20250216-2) |
| `c-cpp` | Open MPI | 5.0.7 |
| `c-cpp` | Free Pascal | 3.2.2 |
| `c-cpp` | ptop, the formatter of Free Pascal | 3.2.2 |
| `c-cpp` | GNU Fortran | 14.2.0 |
| `c-cpp` | fprettify, the formatter of Fortran | 0.3.7, SHA-256 `56f0a64c43dc47134ce32af2e5da8cd7a1584897be29d19289ec5d87510d1daf` |
| `c-cpp` | Python, for fprettify | 3.13.5 (Debian 3.13.5-1) |
| `c-cpp` | clang-format | 19.1.7 |
| `c-cpp` | PostgreSQL client (`psql`) | 17.12 (Debian 17.12-0+deb13u1) |
| `c-cpp` | Graphviz (`dot`), EPL-1.0 | 2.42.4 (Debian 2.42.4-3) |
| `python` | Python | 3.14.10 |
| `python` | uv | 0.13.10 |
| `python` | ruff | 0.17.6 |
| `python` | requests, beautifulsoup4, Flask, Flask-RESTful, Flask-SQLAlchemy, SQLAlchemy and psycopg2-binary, from PyPI, with the packages they need (pinned in [python/packages/requirements.txt](python/packages/requirements.txt)) | 2.34.2, 4.15.0, 3.1.3, 0.3.10, 3.1.1, 2.1.9 and 2.9.13 |
| `python` | NumPy, SciPy, matplotlib and scikit-learn, from PyPI, pinned in the same file | 2.5.5, 1.18.1, 3.11.2 and 1.9.1 |
| `python` | pandas and statsmodels, from PyPI, pinned in the same file | 3.1.2 and 0.15.0 |
| `python` | PyTorch, in the build for processors only, from [its own index](https://download.pytorch.org/whl/cpu), pinned in the same file, without any model | 2.15.0 |
| `python` | NLTK, from PyPI, pinned in the same file, without any data of `nltk_data` | 3.10.4 |
| `python` | librosa, from PyPI, pinned in the same file with numba, llvmlite, soundfile and soxr | 1.0.1 (numba 0.68.1, llvmlite 0.50.0, soundfile 0.14.0, soxr 1.1.0) |
| `python` | Vosk, pywhispercpp (whisper.cpp) and JiWER, from PyPI, pinned in the same file, without any model | 0.3.45, 1.5.1 and 4.0.0 |
| `python` | Piper (`piper-tts`, GPL-3.0) with ONNX Runtime, and pyttsx3, from PyPI, pinned in the same file, without any voice | 1.8.0 (ONNX Runtime 1.32.0) and 2.99 |
| `python` | eSpeak NG (`libespeak-ng1`, GPL-3.0-or-later), the voice of pyttsx3 | 1.52.0 (Debian 1.52.0+dfsg-5) |
| `java` | OpenJDK (Temurin) | 25.0.5.1+2 LTS |
| `java` | JUnit Platform Console Standalone | 6.1.3, SHA-256 `e62b96ac475dbcde8599ea905d088f65d90778f86e259b856a49fa5c4ea256ec` |
| `java` | google-java-format | 2.0.0, SHA-256 `c78feb48c549fa7114b7ea11db3b456808f7b371ffe84e6643a44dd2f9588639` |
| `java` | Logisim Evolution, from its [release page](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v5.1.0) | 5.1.0, SHA-256 `1f5916bebb792600236127d8de3470ef5fbb1a58b669843e63f4b52a16df48f5` |
| `vhdl` | GHDL, mcode back end | 5.0.1 (Debian 5.0.1+dfsg-1+b1) |
| `riscv` | RARS | 1.6, SHA-256 `780f730eb457b1ba609e968accc2c8b77d8f92c3d9dbf30cc7fdb3cfb14e8c24` |
| `riscv`, `mips` | OpenJDK runtime (Temurin) | 25.0.5.1+2 LTS |
| `riscv` | Python, for the cache simulator | 3.14.4 (Ubuntu 3.14.4-1ubuntu0.2) |
| `mips` | MARS | 4.5 (release v.4.5.1), SHA-256 `ac340b676ba2b62246b9df77e62f81ad4447bcfd329ab539716bcd09950b7096` |
| `go`, `riscv` | Go | 1.27.4 |
| `rust` | rustc and Cargo | 1.100.0 |
| `haskell` | GHC | 9.14.1 |
| `haskell` | Cabal | 3.16.1.0 |
| `haskell` | ormolu, from its [release page](https://github.com/tweag/ormolu/releases) | 0.9.0.0, SHA-256 `367eb4969986504cf171f71f91e24ea5d7d9d97c41701e8e6eef9b642fd0d201` |
| `haskell` | hlint, from its [release page](https://github.com/ndmitchell/hlint/releases) | 3.10, SHA-256 `ccabc8802a58154699a3583b8dddc5ea2e6d65753a62c45c0e80088ebb16b42b` |
| `node` | Node.js and npm | 26.13.1 and 11.20.0 |
| `node` | prettier, eslint, typescript-eslint, typescript, html-validate and csstree-validator, from npm (locked in [node/web-tools/package-lock.json](node/web-tools/package-lock.json)) | 3.10.1, 10.15.0, 8.74.0, 6.0.3, 11.21.1 and 4.0.1 |
| `node` | Python, for the page tests | 3.13.5 (Debian 3.13.5-1) |
| `node` | PHP command line | 8.4.28 (Debian 8.4.28-1~deb13u1) |
| `node` | php-cs-fixer | 3.95.29, SHA-256 `5ec1e3b9dae2d3a7e4af11580501e29738968d4b986caf2cb14a2e04e6bb650c` |
| `node` | MariaDB client, for the schemas of the PHP works | 11.8.9 (Debian 11.8.9+ds-0+deb13u1) |
| `node` | three.js, from npm (locked in [node/three/package-lock.json](node/three/package-lock.json)) | 0.187.0 |
| `node` | Chromium without a window, `chromium-headless-shell` | 156.0.8078.114 (Debian 156.0.8078.114-1~deb13u1) |
| `r` | R | 4.6.2 |

The JUnit, google-java-format, Logisim Evolution, RARS and MARS jars, the php-cs-fixer phar and the fprettify wheel are
downloaded when the image is built, and the build fails if a SHA-256 differs from the one above. They come from
Maven Central, from [PyPI](https://pypi.org/project/fprettify/0.3.7/) and from the GitHub releases of [google-java-format](https://github.com/google/google-java-format/releases/tag/v2.0.0), of
[php-cs-fixer](https://github.com/PHP-CS-Fixer/PHP-CS-Fixer/releases/tag/v3.95.29), of
[RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6) and of
[MARS](https://github.com/dpetersanderson/MARS/releases/tag/v.4.5.1), the repository of one of its authors.

In the `node` image, `/node_modules` points to the packages of `web-tools`, so that the `eslint.config.js` of a
work under `/work` can import `typescript-eslint`. three.js is apart, in `/opt/three/node_modules/three`: a work copies
from there the files that its page loads.

`chromium-headless-shell` opens a page without a window. The containers do not let it build its sandbox, so it needs
`--no-sandbox`, which is for the pages of this repository and not for others. With `--enable-unsafe-swiftshader`, it
draws WebGL on the processor. The smoke test opens [a page](node/smoke/hello-three.html) and compares the colours drawn.
Debian updates this package often, so a later build of the image can have a newer version.

| Simulator | Licence |
|---|---|
| GHDL | GPL-2.0-or-later (Debian package) |
| Logisim Evolution | GPL-3.0 |
| RARS | MIT |
| MARS | MIT |

## Building and testing the images

```sh
./run containers test                  # build every image and test it
containers/smoke-test.sh c-cpp java    # only these images
```

`./run` builds an image the first time a work needs it, and again when the files of its folder change.

The script builds each image and, in it, compiles and runs a hello-world for each tool, then works of the
repository: a URI Online Judge solution in C, C++ and Pascal, the iterative Fibonacci in Python, the bank
account in Java, the eight-bit adder and the Gray code converters in VHDL, the Minesweeper in MIPS
assembly with a recorded game, and a typecheck of the Haskell exercises. Outputs, waveforms and traces are compared with the files in
`containers/<image>/smoke/expected/`. The repository is mounted read-only and the containers run without network.
`CONTAINER_ENGINE=podman` selects Podman when both engines are installed. On Windows, run it from Git Bash.

To build one image by hand:

```sh
docker build --build-arg USER_UID="$(id -u)" --build-arg USER_GID="$(id -g)" \
    --tag computer-science-studies/c-cpp --file containers/c-cpp/Containerfile containers/c-cpp
```

## Hardware simulation from the command line

### VHDL

```sh
ghdl -a adder.vhd adder_tb.vhd                 # analyse
ghdl -e adder_tb                               # elaborate the testbench
ghdl -r adder_tb --stop-time=100ns --vcd=wave.vcd --wave=wave.ghw
vcd-table wave.vcd                             # the waveform as a table of values
```

`vcd-table` prints the signals of the top-level scope of a VCD file, one row per instant at which one of
them changes, with times in nanoseconds. Without the date of the VCD header, the table can be compared with
an expected file.

### Logic gates

```sh
logisim --tty table --toplevel-circuit and and.circ    # the truth table of one circuit of the file
```

`logisim` is Logisim Evolution without a window. `--tty table` tries every input of a circuit and prints the outputs,
in the format of its test vectors, so that the table can be compared with a vector file. `--test-vector` opens a window
and does not work in the container.

### RISC-V

```sh
rars program.s                                 # run, reading standard input
rars-trace program.trace program.s             # run and record every memory access
```

`rars` is the RARS command line (`java -jar rars.jar nc`), so its options also work. `rars-trace` writes one
access per line: `I` for an instruction fetch, `R` for a data read and `W` for a data write, then the address
and the size in bytes:

```text
I 0x00400014 4
R 0x10010000 4
W 0x10010024 4
```

Reads made by system calls, such as printing a string, are data reads.

### MIPS

```sh
mars program.s                                 # run, reading standard input
```

`mars` is the MARS command line (`java -jar mars.jar nc`). MARS exits with status 0 even when the program
stops with a runtime error, so a test compares the output.

## Opening the same programs in the graphical tools

These are the native tools; they were not tested on the three systems.

| Tool | For | Linux | macOS | Windows |
|---|---|---|---|---|
| [GTKWave](https://gtkwave.github.io/gtkwave/) | the `.vcd` and `.ghw` files written by GHDL | `sudo apt install gtkwave` on Debian and Ubuntu | see the GTKWave site | see the GTKWave site |
| Logisim Evolution | the `.circ` files of the circuits | `java -jar logisim-evolution-5.1.0-all.jar` | `java -jar logisim-evolution-5.1.0-all.jar` | `java -jar logisim-evolution-5.1.0-all.jar` |
| RARS | RISC-V programs, with the register, memory and cache tools | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` |
| MARS | MIPS programs, with the same kind of tools | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` |

Logisim Evolution, RARS and MARS need a Java runtime, the first one Java 21 or later. Their jars are the ones in the table of versions, from the release pages
linked above.

## Dependency caches

The images `go`, `rust`, `haskell`, `node` and `r` keep what their package managers download in `/cache`
(`GOMODCACHE`, `CARGO_HOME`, `CABAL_DIR`, the npm cache and `R_LIBS_USER` point there) and say so in the
label `io.github.ruanpato.computer-science-studies.cache`. `./run` mounts a named volume,
`computer-science-studies-cache-<image>`, on that folder, so that a second run does not download again.
Downloading needs the network, which a work turns on with `network = true` in its `work.toml`.

Cabal looks up the package index of Hackage even for a package that only needs `base`, so a Haskell work
built with `cabal` needs `network = true`, or an empty file in `--config-file` when it uses only the packages
that come with GHC, as in the [Scheme interpreter](../programming-languages/scheme-interpreter/container.sh).
`ghc` alone works without the network.

## Services

Some works need a database, a message broker or a web server. [`compose.yaml`](../compose.yaml) declares
them, one profile each, and a work lists the ones it uses in its `work.toml` (`services = ["postgres"]`).
Before the work runs, `./run` starts those profiles, waits for their health checks and runs the work in their
network, where it reaches each service by its name. That network has no internet access, so a work cannot
ask for both services and `network = true`.

| Profile | Host names | Image | Version | Port inside the network |
|---|---|---|---|---|
| `postgres` | `postgres` | `timescale/timescaledb:latest-pg17`, `sha256:2f5e6969faa5cd7f4b075d65f124e30dc50d456b7b807e5c1acd9d51ba7df51c` | PostgreSQL 17.12 with TimescaleDB 2.32.1 | 5432 |
| `neo4j` | `neo4j` | `neo4j:2026.10.2-community`, `sha256:eedb3acecd599df040cc3eef195f7b2bc723876b12dbef87de470989a3104bf0` | Neo4j 2026.10.2 Community | 7687 (Bolt), 7474 (HTTP) |
| `mqtt` | `mqtt` | `eclipse-mosquitto:2`, `sha256:fa12172a051310efe5bcb7a6a11b77bd5faacb82cbacd7742aa758bf024fd8e4` | Mosquitto 2.1.4 | 1883 |
| `web` | `web`, `web-db` | [web/Containerfile](web/Containerfile), from `php:apache`, `sha256:17e914da4f48db2a395f3a9e69206cd311b2d8dfdebc802477a31a69a246ecff`; `mariadb:12.3.3`, `sha256:4aaf88b3106382c8c18e49f0cec60267be618fc22f858c4503afb2a2555afed3` | PHP 8.6.0 with `mysqli` and `pdo_mysql`, Apache 2.4.71; MariaDB 12.3.3 | 80; 3306 |

- The credentials are in `compose.yaml`: user `study`, password `study-local-only` and database `study`
  (Neo4j: user `neo4j`). They are local and throwaway, for services that only run on this machine, and must
  not be reused anywhere else.
- The `web` profile serves the repository, mounted read-only, at <http://127.0.0.1:8080/>, and only on this
  machine. Its PHP reads the database settings from `DB_HOST`, `DB_NAME`, `DB_USER` and `DB_PASSWORD`.
  `./run` rebuilds its image when `containers/web/` changes.
- The broker accepts clients without a password (`containers/mqtt/mosquitto.conf`), which is acceptable
  only because it is not published outside the services network.
- The data stays in named volumes (`computer-science-studies_postgres-data` and the like) between runs.

```sh
./run --stop-services     # stop the services, keeping their data
./run --reset-services    # stop them and delete their data
docker compose --profile postgres up --detach --wait    # start one profile by hand
docker compose --profile postgres exec postgres psql -U study study
```

The services were tested with Docker Desktop 29.9.3 and with Podman 5.8.10, rootless, on Windows; in both
cases Docker Compose 5.7.1 ran the file, called by `podman compose` in the second. `podman-compose` was not
tried.

## The user inside the images

The images run as a user named `dev`, whose user and group ids come from the build arguments `USER_UID`
and `USER_GID` (1000 by default). Building with the ids of the host user makes the files that a work
writes in the mounted repository belong to that user. On Windows the ids do not matter, and the default is
used.

## Python dependencies

A Python work with dependencies declares them in its own `pyproject.toml` and commits its `uv.lock`; inside
the image, `uv sync --locked` installs exactly those versions. `uv` uses the Python of the image and does
not download another one (`UV_PYTHON_DOWNLOADS=never`).

OpenBLAS, which NumPy and SciPy call for linear algebra, runs on one thread (`OPENBLAS_NUM_THREADS=1`). A
work that wants more threads sets the variable to another value.

## Removing the images

`./run --clean-images` removes the images of this repository and its dependency caches. By hand: every image
carries the label `io.github.ruanpato.computer-science-studies.toolchain`, and every cache volume is named
`computer-science-studies-cache-<image>`. To list and remove them:

```sh
docker image ls --filter label=io.github.ruanpato.computer-science-studies.toolchain
docker image rm $(docker image ls --quiet --filter label=io.github.ruanpato.computer-science-studies.toolchain)
docker volume ls --filter name=computer-science-studies-cache-
docker volume rm $(docker volume ls --quiet --filter name=computer-science-studies-cache-)
```

The build cache is shared with other projects; `docker builder prune` clears all of it, not only the part
of these images. With Podman, use `podman` in place of `docker`.
