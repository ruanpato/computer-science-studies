[English](README.md) · **Português**

# Imagens das toolchains

Uma imagem por toolchain. Os trabalhos do repositório rodam dentro delas, então na máquina basta um motor
de containers (Docker ou Podman). Cada `Containerfile` funciona com os dois.

| Imagem | Para | Containerfile |
|---|---|---|
| `c-cpp` | C, C++, threads POSIX, OpenMP, MPI, ncurses, Free Pascal, Fortran | [c-cpp/Containerfile](c-cpp/Containerfile) |
| `python` | Python, com `uv` para as dependências | [python/Containerfile](python/Containerfile) |
| `java` | Java, com JUnit | [java/Containerfile](java/Containerfile) |
| `vhdl` | VHDL, simulado pelo GHDL, com formas de onda em arquivos VCD ou GHW | [vhdl/Containerfile](vhdl/Containerfile) |
| `riscv` | assembly RISC-V, rodado pelo RARS, com traces de acesso à memória | [riscv/Containerfile](riscv/Containerfile) |
| `mips` | assembly MIPS, rodado pelo MARS | [mips/Containerfile](mips/Containerfile) |

## Versões

As imagens base estão fixadas por digest. Os pacotes do Debian e do Ubuntu vêm da versão da imagem base,
então as versões são as de baixo enquanto o digest não mudar.

| Imagem | Imagem base | Digest (`sha256:`) |
|---|---|---|
| `c-cpp` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `python` | `python:3.14-slim-trixie` | `22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` |
| `python` | `ghcr.io/astral-sh/uv:0.13.10` (os binários `uv` e `uvx`) | `a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |
| `java` | `eclipse-temurin:25.0.5.1_2-jdk` (Ubuntu 26.04.1 LTS) | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |
| `vhdl` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `riscv`, `mips` | `eclipse-temurin:25.0.5.1_2-jre` (Ubuntu 26.04.1 LTS) | `4ed132f6832e9804b123e89a849a7b4502756ae64a4ee08ebab939d9d5d0a9fa` |
| `riscv` (etapa de construção) | `eclipse-temurin:25.0.5.1_2-jdk` | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |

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
| `vhdl` | GHDL, back end mcode | 5.0.1 (Debian 5.0.1+dfsg-1+b1) |
| `riscv` | RARS | 1.6, SHA-256 `780f730eb457b1ba609e968accc2c8b77d8f92c3d9dbf30cc7fdb3cfb14e8c24` |
| `riscv`, `mips` | OpenJDK runtime (Temurin) | 25.0.5.1+2 LTS |
| `mips` | MARS | 4.5 (versão v.4.5.1), SHA-256 `ac340b676ba2b62246b9df77e62f81ad4447bcfd329ab539716bcd09950b7096` |

Os jars do JUnit, do RARS e do MARS são baixados quando a imagem é construída, e a construção falha se um
SHA-256 for diferente do de cima. Eles vêm do Maven Central e das versões publicadas no GitHub do
[RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6) e do
[MARS](https://github.com/dpetersanderson/MARS/releases/tag/v.4.5.1), o repositório de um dos seus autores.

| Simulador | Licença |
|---|---|
| GHDL | GPL-2.0 ou posterior (pacote do Debian) |
| RARS | MIT |
| MARS | MIT |

## Construir e testar as imagens

```sh
./run containers test                  # constrói e testa todas as imagens
containers/smoke-test.sh c-cpp java    # só estas imagens
```

O `./run` constrói uma imagem na primeira vez que um trabalho precisa dela, e de novo quando os arquivos da
pasta dela mudam.

O script constrói cada imagem e, dentro dela, compila e roda um "olá, mundo" para cada ferramenta e depois
trabalhos do repositório: uma solução do URI Online Judge em C, C++ e Pascal, o Fibonacci iterativo em
Python, a conta bancária em Java, o somador de 8 bits e os conversores de código Gray em VHDL e o campo
minado em assembly MIPS, com uma partida gravada. Saídas, formas de onda e traces são comparados com os
arquivos de `containers/<imagem>/smoke/expected/`. O repositório é montado só para leitura e os containers rodam sem rede.
`CONTAINER_ENGINE=podman` escolhe o Podman quando os dois estão instalados. No Windows, rode pelo Git Bash.

Para construir uma imagem à mão:

```sh
docker build --build-arg USER_UID="$(id -u)" --build-arg USER_GID="$(id -g)" \
    --tag computer-science-studies/c-cpp --file containers/c-cpp/Containerfile containers/c-cpp
```

## Simulação de hardware pela linha de comando

### VHDL

```sh
ghdl -a somador.vhd somador_tb.vhd             # analisa
ghdl -e somador_tb                             # elabora o testbench
ghdl -r somador_tb --stop-time=100ns --vcd=onda.vcd --wave=onda.ghw
vcd-table onda.vcd                             # a forma de onda como tabela de valores
```

`vcd-table` imprime os sinais do escopo de mais alto nível de um arquivo VCD, uma linha por instante em que
algum deles muda, com o tempo em nanossegundos. Sem a data do cabeçalho do VCD, a tabela pode ser comparada
com um arquivo esperado.

### RISC-V

```sh
rars programa.s                                # roda, lendo a entrada padrão
rars-trace programa.trace programa.s           # roda e grava cada acesso à memória
```

`rars` é a linha de comando do RARS (`java -jar rars.jar nc`), então as opções dele também funcionam.
`rars-trace` grava um acesso por linha: `I` para busca de instrução, `R` para leitura de dado e `W` para
escrita de dado, depois o endereço e o tamanho em bytes:

```text
I 0x00400014 4
R 0x10010000 4
W 0x10010024 4
```

As leituras feitas por chamadas de sistema, como imprimir um texto, são leituras de dado.

### MIPS

```sh
mars programa.s                                # roda, lendo a entrada padrão
```

`mars` é a linha de comando do MARS (`java -jar mars.jar nc`). O MARS sai com status 0 mesmo quando o
programa para por erro de execução, então um teste compara a saída.

## Abrir os mesmos programas nas ferramentas gráficas

São as ferramentas nativas; não foram testadas nos três sistemas.

| Ferramenta | Para | Linux | macOS | Windows |
|---|---|---|---|---|
| [GTKWave](https://gtkwave.github.io/gtkwave/) | os arquivos `.vcd` e `.ghw` gravados pelo GHDL | `sudo apt install gtkwave` no Debian e no Ubuntu | veja o site do GTKWave | veja o site do GTKWave |
| RARS | programas RISC-V, com as ferramentas de registradores, memória e cache | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` |
| MARS | programas MIPS, com o mesmo tipo de ferramentas | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` |

O RARS e o MARS precisam de um Java instalado. Os jars são os da tabela de versões, das páginas de versão
indicadas acima.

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
