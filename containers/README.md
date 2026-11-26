**English** · [Português](README.pt-BR.md)

# Toolchain images

One image per toolchain. The works of the repository run inside them, so that nothing but a container
engine (Docker or Podman) is needed on the host. Each `Containerfile` works with both engines.

| Image | For | Containerfile |
|---|---|---|
| `c-cpp` | C, C++, POSIX threads, OpenMP, MPI, ncurses, Free Pascal, Fortran | [c-cpp/Containerfile](c-cpp/Containerfile) |
| `python` | Python, with `uv` for dependencies | [python/Containerfile](python/Containerfile) |
| `java` | Java, with JUnit | [java/Containerfile](java/Containerfile) |

## Versions

Base images are pinned by digest. The Debian and Ubuntu packages come from the release of the base image,
so their versions are the ones below as long as the digest does not change.

| Image | Base image | Digest (`sha256:`) |
|---|---|---|
| `c-cpp` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `python` | `python:3.14-slim-trixie` | `22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` |
| `python` | `ghcr.io/astral-sh/uv:0.13.10` (the `uv` and `uvx` binaries) | `a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |
| `java` | `eclipse-temurin:25.0.5.1_2-jdk` (Ubuntu 26.04.1 LTS) | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |

| Image | Tool | Version |
|---|---|---|
| `c-cpp` | GCC and G++ | 14.2.0 (Debian 14.2.0-19) |
| `c-cpp` | GNU Make | 4.4.1 |
| `c-cpp` | GDB | 16.3 |
| `c-cpp` | Valgrind | 3.24.0 |
| `c-cpp` | ncurses | 6.5 (6.5+20250216-2) |
| `c-cpp` | Open MPI | 5.0.7 |
| `c-cpp` | Free Pascal | 3.2.2 |
| `c-cpp` | GNU Fortran | 14.2.0 |
| `python` | Python | 3.14.10 |
| `python` | uv | 0.13.10 |
| `java` | OpenJDK (Temurin) | 25.0.5.1+2 LTS |
| `java` | JUnit Platform Console Standalone | 6.1.3, SHA-256 `e62b96ac475dbcde8599ea905d088f65d90778f86e259b856a49fa5c4ea256ec` |

The JUnit jar is downloaded from Maven Central when the image is built, and the build fails if its SHA-256
differs from the one above.

## Building and testing the images

```sh
containers/smoke-test.sh               # build every image and test it
containers/smoke-test.sh c-cpp java    # only these images
```

The script builds each image and, in it, compiles and runs a hello-world for each tool, then one work of
the repository: a URI Online Judge solution in C, C++ and Pascal, the iterative Fibonacci in Python and
the bank account in Java. The repository is mounted read-only and the containers run without network.
`CONTAINER_ENGINE=podman` selects Podman when both engines are installed. On Windows, run it from Git Bash.

To build one image by hand:

```sh
docker build --build-arg USER_UID="$(id -u)" --build-arg USER_GID="$(id -g)" \
    --tag computer-science-studies/c-cpp --file containers/c-cpp/Containerfile containers/c-cpp
```

## The user inside the images

The images run as a user named `dev`, whose user and group ids come from the build arguments `USER_UID`
and `USER_GID` (1000 by default). Building with the ids of the host user makes the files that a work
writes in the mounted repository belong to that user. On Windows the ids do not matter, and the default is
used.

## Python dependencies

A Python work with dependencies declares them in its own `pyproject.toml` and commits its `uv.lock`; inside
the image, `uv sync --locked` installs exactly those versions. `uv` uses the Python of the image and does
not download another one (`UV_PYTHON_DOWNLOADS=never`).

## Removing the images

Every image carries the label `io.github.ruanpato.computer-science-studies.toolchain`. To list and remove
them:

```sh
docker image ls --filter label=io.github.ruanpato.computer-science-studies.toolchain
docker image rm $(docker image ls --quiet --filter label=io.github.ruanpato.computer-science-studies.toolchain)
```

The build cache is shared with other projects; `docker builder prune` clears all of it, not only the part
of these images. With Podman, use `podman` in place of `docker`.
