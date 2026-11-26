[English](README.md) · **Português**

# Imagens das toolchains

Uma imagem por toolchain. Os trabalhos do repositório rodam dentro delas, então na máquina basta um motor
de containers (Docker ou Podman). Cada `Containerfile` funciona com os dois.

| Imagem | Para | Containerfile |
|---|---|---|
| `c-cpp` | C, C++, threads POSIX, OpenMP, MPI, ncurses, Free Pascal, Fortran | [c-cpp/Containerfile](c-cpp/Containerfile) |
| `python` | Python, com `uv` para as dependências | [python/Containerfile](python/Containerfile) |
| `java` | Java, com JUnit | [java/Containerfile](java/Containerfile) |

## Versões

As imagens base estão fixadas por digest. Os pacotes do Debian e do Ubuntu vêm da versão da imagem base,
então as versões são as de baixo enquanto o digest não mudar.

| Imagem | Imagem base | Digest (`sha256:`) |
|---|---|---|
| `c-cpp` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `python` | `python:3.14-slim-trixie` | `22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` |
| `python` | `ghcr.io/astral-sh/uv:0.13.10` (os binários `uv` e `uvx`) | `a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |
| `java` | `eclipse-temurin:25.0.5.1_2-jdk` (Ubuntu 26.04.1 LTS) | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |

| Imagem | Ferramenta | Versão |
|---|---|---|
| `c-cpp` | GCC e G++ | 14.2.0 (Debian 14.2.0-19) |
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

O jar do JUnit é baixado do Maven Central quando a imagem é construída, e a construção falha se o SHA-256
for diferente do de cima.

## Construir e testar as imagens

```sh
containers/smoke-test.sh               # constrói e testa todas as imagens
containers/smoke-test.sh c-cpp java    # só estas imagens
```

O script constrói cada imagem e, dentro dela, compila e roda um "olá, mundo" para cada ferramenta e depois
um trabalho do repositório: uma solução do URI Online Judge em C, C++ e Pascal, o Fibonacci iterativo em
Python e a conta bancária em Java. O repositório é montado só para leitura e os containers rodam sem rede.
`CONTAINER_ENGINE=podman` escolhe o Podman quando os dois estão instalados. No Windows, rode pelo Git Bash.

Para construir uma imagem à mão:

```sh
docker build --build-arg USER_UID="$(id -u)" --build-arg USER_GID="$(id -g)" \
    --tag computer-science-studies/c-cpp --file containers/c-cpp/Containerfile containers/c-cpp
```

## O usuário dentro das imagens

As imagens rodam com um usuário chamado `dev`, cujos ids de usuário e de grupo vêm dos argumentos de
construção `USER_UID` e `USER_GID` (1000 por padrão). Construir com os ids do usuário da máquina faz os
arquivos que um trabalho grava no repositório montado pertencerem a esse usuário. No Windows os ids não
importam, e vale o padrão.

## Dependências de Python

Um trabalho em Python com dependências declara-as no seu próprio `pyproject.toml` e versiona o seu
`uv.lock`; dentro da imagem, `uv sync --locked` instala exatamente essas versões. O `uv` usa o Python da
imagem e não baixa outro (`UV_PYTHON_DOWNLOADS=never`).

## Remover as imagens

Toda imagem leva o rótulo `io.github.ruanpato.computer-science-studies.toolchain`. Para listar e remover:

```sh
docker image ls --filter label=io.github.ruanpato.computer-science-studies.toolchain
docker image rm $(docker image ls --quiet --filter label=io.github.ruanpato.computer-science-studies.toolchain)
```

O cache de construção é compartilhado com outros projetos; `docker builder prune` limpa todo ele, não só a
parte destas imagens. Com o Podman, use `podman` no lugar de `docker`.
