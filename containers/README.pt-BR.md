[English](README.md) · **Português**

# Imagens das toolchains

Uma imagem por toolchain. Os trabalhos do repositório rodam dentro delas, então na máquina basta um motor
de containers (Docker ou Podman). Cada `Containerfile` funciona com os dois.

| Imagem | Para | Containerfile |
|---|---|---|
| `c-cpp` | C, C++, threads POSIX, OpenMP, MPI, ncurses, Free Pascal, Fortran com fprettify, o cliente do PostgreSQL, o Graphviz | [c-cpp/Containerfile](c-cpp/Containerfile) |
| `python` | Python, com `uv` para as dependências e `ruff` para formatação e lint; NumPy, SciPy, matplotlib, pandas, scikit-learn, statsmodels, PyTorch, NLTK e librosa, reconhecedores e sintetizadores de fala, e os pacotes do raspador de páginas e da API Flask, fixados em [python/packages/requirements.txt](python/packages/requirements.txt) | [python/Containerfile](python/Containerfile) |
| `java` | Java, com JUnit e google-java-format; o simulador de circuitos Logisim Evolution | [java/Containerfile](java/Containerfile) |
| `vhdl` | VHDL, simulado pelo GHDL, com formas de onda em arquivos VCD ou GHW | [vhdl/Containerfile](vhdl/Containerfile) |
| `riscv` | assembly RISC-V, rodado pelo RARS, com traces de acesso à memória; Go e Python 3, para o compilador que escreve o assembly e o simulador de cache que reproduz os traces | [riscv/Containerfile](riscv/Containerfile) |
| `mips` | assembly MIPS, rodado pelo MARS | [mips/Containerfile](mips/Containerfile) |
| `go` | Go | [go/Containerfile](go/Containerfile) |
| `rust` | Rust, com Cargo | [rust/Containerfile](rust/Containerfile) |
| `haskell` | Haskell, com GHC e Cabal; o ormolu, o formatador, e o hlint, o linter | [haskell/Containerfile](haskell/Containerfile) |
| `node` | JavaScript e TypeScript no Node.js, com npm; o formatador e os validadores de HTML, CSS e PHP; o eslint com o typescript-eslint, o linter de JavaScript e TypeScript, e o typescript; o three.js, e o Chromium sem janela, que desenha as cenas dele nos testes; o cliente do MariaDB | [node/Containerfile](node/Containerfile) |
| `r` | R | [r/Containerfile](r/Containerfile) |

## Versões

As imagens base estão fixadas por digest. Os pacotes do Debian e do Ubuntu vêm da versão da imagem base,
então as versões são as de baixo enquanto o digest não mudar.

| Imagem | Imagem base | Digest (`sha256:`) |
|---|---|---|
| `c-cpp` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `python` | `python:3.14-slim-trixie` | `22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b` |
| `python` | `ghcr.io/astral-sh/uv:0.13.10` (os binários `uv` e `uvx`) | `a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f` |
| `python` | `ghcr.io/astral-sh/ruff:0.17.6` (o binário `ruff`) | `2671e9bf3e50c24a88e731f209f9bf01c0360da6857ae36bca680b222efc3528` |
| `java` | `eclipse-temurin:25.0.5.1_2-jdk` (Ubuntu 26.04.1 LTS) | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |
| `vhdl` | `debian:trixie-slim` (Debian 13.8) | `8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| `riscv`, `mips` | `eclipse-temurin:25.0.5.1_2-jre` (Ubuntu 26.04.1 LTS) | `4ed132f6832e9804b123e89a849a7b4502756ae64a4ee08ebab939d9d5d0a9fa` |
| `riscv` (etapa de construção) | `eclipse-temurin:25.0.5.1_2-jdk` | `ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3` |
| `go`, `riscv` | `golang:1.27.4-trixie` (Debian 13); a `riscv` copia só `/usr/local/go` | `430985542100b871e108ccc00e8dcc5eef08ca14ee5825e98ebf563d8ffec4ee` |
| `rust` | `rust:1.100.0-slim-trixie` (Debian 13) | `3b199fd6db7d709274df56565b8f4003f9e30d7bfcff9d53148c86053b7855e2` |
| `haskell` | `haskell:9.14.1-slim-bookworm` (Debian 12) | `c81e5b148480cd1b72da75b948d49e513787b6f5f768de981a9ef81f82f55e17` |
| `node` | `node:26.13.1-trixie-slim` (Debian 13) | `abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5` |
| `r` | `r-base:4.6.2` (Debian testing) | `5e9d21c92dc45630f439aa9931212387d0852227bcfbd1615b10286c4552d12d` |

| Imagem | Ferramenta | Versão |
|---|---|---|
| `c-cpp` | GCC e G++ | 14.2.0 (Debian 14.2.0-19) |
| `c-cpp` | GNU Make | 4.4.1 |
| `c-cpp` | GDB | 16.3 |
| `c-cpp` | Valgrind | 3.24.0 |
| `c-cpp` | ncurses | 6.5 (6.5+20250216-2) |
| `c-cpp` | Open MPI | 5.0.7 |
| `c-cpp` | Free Pascal | 3.2.2 |
| `c-cpp` | ptop, o formatador do Free Pascal | 3.2.2 |
| `c-cpp` | GNU Fortran | 14.2.0 |
| `c-cpp` | fprettify, o formatador do Fortran | 0.3.7, SHA-256 `56f0a64c43dc47134ce32af2e5da8cd7a1584897be29d19289ec5d87510d1daf` |
| `c-cpp` | Python, para o fprettify | 3.13.5 (Debian 3.13.5-1) |
| `c-cpp` | clang-format | 19.1.7 |
| `c-cpp` | Cliente do PostgreSQL (`psql`) | 17.12 (Debian 17.12-0+deb13u1) |
| `c-cpp` | Graphviz (`dot`), EPL-1.0 | 2.42.4 (Debian 2.42.4-3) |
| `python` | Python | 3.14.10 |
| `python` | uv | 0.13.10 |
| `python` | ruff | 0.17.6 |
| `python` | requests, beautifulsoup4, Flask, Flask-RESTful, Flask-SQLAlchemy, SQLAlchemy e psycopg2-binary, do PyPI, com os pacotes de que dependem (fixados em [python/packages/requirements.txt](python/packages/requirements.txt)) | 2.34.2, 4.15.0, 3.1.3, 0.3.10, 3.1.1, 2.1.9 e 2.9.13 |
| `python` | NumPy, SciPy, matplotlib e scikit-learn, do PyPI, fixados no mesmo arquivo | 2.5.5, 1.18.1, 3.11.2 e 1.9.1 |
| `python` | pandas e statsmodels, do PyPI, fixados no mesmo arquivo | 3.1.2 e 0.15.0 |
| `python` | PyTorch, na versão só para processadores, do [índice dele](https://download.pytorch.org/whl/cpu), fixado no mesmo arquivo, sem nenhum modelo | 2.15.0 |
| `python` | NLTK, do PyPI, fixado no mesmo arquivo, sem nenhum dado do `nltk_data` | 3.10.4 |
| `python` | librosa, do PyPI, fixado no mesmo arquivo com numba, llvmlite, soundfile e soxr | 1.0.1 (numba 0.68.1, llvmlite 0.50.0, soundfile 0.14.0, soxr 1.1.0) |
| `python` | Vosk, pywhispercpp (whisper.cpp) e JiWER, do PyPI, fixados no mesmo arquivo, sem nenhum modelo | 0.3.45, 1.5.1 e 4.0.0 |
| `python` | Piper (`piper-tts`, GPL-3.0) com o ONNX Runtime, e pyttsx3, do PyPI, fixados no mesmo arquivo, sem nenhuma voz | 1.8.0 (ONNX Runtime 1.32.0) e 2.99 |
| `python` | eSpeak NG (`libespeak-ng1`, GPL-3.0-or-later), a voz do pyttsx3 | 1.52.0 (Debian 1.52.0+dfsg-5) |
| `java` | OpenJDK (Temurin) | 25.0.5.1+2 LTS |
| `java` | JUnit Platform Console Standalone | 6.1.3, SHA-256 `e62b96ac475dbcde8599ea905d088f65d90778f86e259b856a49fa5c4ea256ec` |
| `java` | google-java-format | 2.0.0, SHA-256 `c78feb48c549fa7114b7ea11db3b456808f7b371ffe84e6643a44dd2f9588639` |
| `java` | Logisim Evolution, da [página da versão](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v5.1.0) | 5.1.0, SHA-256 `1f5916bebb792600236127d8de3470ef5fbb1a58b669843e63f4b52a16df48f5` |
| `vhdl` | GHDL, back end mcode | 5.0.1 (Debian 5.0.1+dfsg-1+b1) |
| `riscv` | RARS | 1.6, SHA-256 `780f730eb457b1ba609e968accc2c8b77d8f92c3d9dbf30cc7fdb3cfb14e8c24` |
| `riscv`, `mips` | OpenJDK runtime (Temurin) | 25.0.5.1+2 LTS |
| `riscv` | Python, para o simulador de cache | 3.14.4 (Ubuntu 3.14.4-1ubuntu0.2) |
| `mips` | MARS | 4.5 (versão v.4.5.1), SHA-256 `ac340b676ba2b62246b9df77e62f81ad4447bcfd329ab539716bcd09950b7096` |
| `go`, `riscv` | Go | 1.27.4 |
| `rust` | rustc e Cargo | 1.100.0 |
| `haskell` | GHC | 9.14.1 |
| `haskell` | Cabal | 3.16.1.0 |
| `haskell` | ormolu, da sua [página de versões](https://github.com/tweag/ormolu/releases) | 0.9.0.0, SHA-256 `367eb4969986504cf171f71f91e24ea5d7d9d97c41701e8e6eef9b642fd0d201` |
| `haskell` | hlint, da sua [página de versões](https://github.com/ndmitchell/hlint/releases) | 3.10, SHA-256 `ccabc8802a58154699a3583b8dddc5ea2e6d65753a62c45c0e80088ebb16b42b` |
| `node` | Node.js e npm | 26.13.1 e 11.20.0 |
| `node` | prettier, eslint, typescript-eslint, typescript, html-validate e csstree-validator, do npm (travados em [node/web-tools/package-lock.json](node/web-tools/package-lock.json)) | 3.10.1, 10.15.0, 8.74.0, 6.0.3, 11.21.1 e 4.0.1 |
| `node` | Python, para os testes de páginas | 3.13.5 (Debian 3.13.5-1) |
| `node` | PHP de linha de comando | 8.4.28 (Debian 8.4.28-1~deb13u1) |
| `node` | php-cs-fixer | 3.95.29, SHA-256 `5ec1e3b9dae2d3a7e4af11580501e29738968d4b986caf2cb14a2e04e6bb650c` |
| `node` | Cliente do MariaDB, para os esquemas dos trabalhos em PHP | 11.8.9 (Debian 11.8.9+ds-0+deb13u1) |
| `node` | three.js, do npm (travado em [node/three/package-lock.json](node/three/package-lock.json)) | 0.187.0 |
| `node` | Chromium sem janela, `chromium-headless-shell` | 156.0.8078.114 (Debian 156.0.8078.114-1~deb13u1) |
| `r` | R | 4.6.2 |

Os jars do JUnit, do google-java-format, do Logisim Evolution, do RARS e do MARS, o phar do php-cs-fixer e o wheel do fprettify são
baixados quando a imagem é construída, e a construção falha se um SHA-256 for diferente do de cima. Eles vêm
do Maven Central, do [PyPI](https://pypi.org/project/fprettify/0.3.7/) e das versões publicadas no GitHub do
[google-java-format](https://github.com/google/google-java-format/releases/tag/v2.0.0), do
[php-cs-fixer](https://github.com/PHP-CS-Fixer/PHP-CS-Fixer/releases/tag/v3.95.29), do
[RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6) e do
[MARS](https://github.com/dpetersanderson/MARS/releases/tag/v.4.5.1), o repositório de um dos seus autores.

Na imagem `node`, `/node_modules` aponta para os pacotes de `web-tools`, para que o `eslint.config.js` de um
trabalho em `/work` possa importar o `typescript-eslint`. O three.js fica à parte, em `/opt/three/node_modules/three`: um
trabalho copia de lá os arquivos que a sua página carrega.

O `chromium-headless-shell` abre uma página sem janela. Os contêineres não o deixam montar o seu isolamento (*sandbox*),
então ele precisa de `--no-sandbox`, que serve para as páginas deste repositório e não para outras. Com
`--enable-unsafe-swiftshader`, ele desenha WebGL no processador. O teste da imagem abre
[uma página](node/smoke/hello-three.html) e compara as cores desenhadas. O Debian atualiza esse pacote com frequência,
então uma construção posterior da imagem pode ter uma versão mais nova.

| Simulador | Licença |
|---|---|
| GHDL | GPL-2.0 ou posterior (pacote do Debian) |
| Logisim Evolution | GPL-3.0 |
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
Python, a conta bancária em Java, o somador de 8 bits e os conversores de código Gray em VHDL, o campo
minado em assembly MIPS, com uma partida gravada, e a checagem de tipos dos exercícios de Haskell. Saídas, formas de onda e traces são comparados com os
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

### Portas lógicas

```sh
logisim --tty table --toplevel-circuit and and.circ    # a tabela verdade de um circuito do arquivo
```

`logisim` é o Logisim Evolution sem janela. O `--tty table` experimenta todas as entradas de um circuito e imprime as
saídas, no formato dos vetores de teste dele, então a tabela pode ser comparada com um arquivo de vetores. O
`--test-vector` abre uma janela e não funciona no contêiner.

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
| Logisim Evolution | os arquivos `.circ` dos circuitos | `java -jar logisim-evolution-5.1.0-all.jar` | `java -jar logisim-evolution-5.1.0-all.jar` | `java -jar logisim-evolution-5.1.0-all.jar` |
| RARS | programas RISC-V, com as ferramentas de registradores, memória e cache | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` | `java -jar rars1_6.jar` |
| MARS | programas MIPS, com o mesmo tipo de ferramentas | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` | `java -jar Mars4_5.jar` |

O Logisim Evolution, o RARS e o MARS precisam de um Java instalado, o primeiro do Java 21 ou mais novo. Os jars são os da tabela de versões, das páginas de versão
indicadas acima.

## Cache de dependências

As imagens `go`, `rust`, `haskell`, `node` e `r` guardam o que os gerenciadores de pacotes baixam em `/cache`
(`GOMODCACHE`, `CARGO_HOME`, `CABAL_DIR`, o cache do npm e `R_LIBS_USER` apontam para lá) e dizem isso no
rótulo `io.github.ruanpato.computer-science-studies.cache`. O `./run` monta um volume nomeado,
`computer-science-studies-cache-<imagem>`, nessa pasta, para que uma segunda execução não baixe tudo de
novo. Baixar precisa de rede, que um trabalho liga com `network = true` no seu `work.toml`.

O Cabal consulta o índice de pacotes do Hackage mesmo para um pacote que só depende de `base`, então um
trabalho em Haskell compilado com `cabal` precisa de `network = true`, ou de um arquivo vazio em
`--config-file` quando só usa os pacotes que vêm com o GHC, como no
[interpretador de Scheme](../programming-languages/scheme-interpreter/container.sh). O `ghc` sozinho funciona
sem rede.

## Serviços

Alguns trabalhos precisam de um banco de dados, de um broker de mensagens ou de um servidor web. O
[`compose.yaml`](../compose.yaml) declara esses serviços, um perfil para cada, e o trabalho lista os que usa
no seu `work.toml` (`services = ["postgres"]`). Antes de rodar o trabalho, o `./run` sobe esses perfis,
espera as verificações de saúde e roda o trabalho na rede deles, onde ele chega a cada serviço pelo nome.
Essa rede não tem acesso à internet, então um trabalho não pode pedir serviços e `network = true` ao mesmo
tempo.

| Perfil | Nomes na rede | Imagem | Versão | Porta dentro da rede |
|---|---|---|---|---|
| `postgres` | `postgres` | `timescale/timescaledb:latest-pg17`, `sha256:2f5e6969faa5cd7f4b075d65f124e30dc50d456b7b807e5c1acd9d51ba7df51c` | PostgreSQL 17.12 com TimescaleDB 2.32.1 | 5432 |
| `neo4j` | `neo4j` | `neo4j:2026.10.2-community`, `sha256:eedb3acecd599df040cc3eef195f7b2bc723876b12dbef87de470989a3104bf0` | Neo4j 2026.10.2 Community | 7687 (Bolt), 7474 (HTTP) |
| `mqtt` | `mqtt` | `eclipse-mosquitto:2`, `sha256:fa12172a051310efe5bcb7a6a11b77bd5faacb82cbacd7742aa758bf024fd8e4` | Mosquitto 2.1.4 | 1883 |
| `web` | `web`, `web-db` | [web/Containerfile](web/Containerfile), a partir de `php:apache`, `sha256:17e914da4f48db2a395f3a9e69206cd311b2d8dfdebc802477a31a69a246ecff`; `mariadb:12.3.3`, `sha256:4aaf88b3106382c8c18e49f0cec60267be618fc22f858c4503afb2a2555afed3` | PHP 8.6.0 com `mysqli` e `pdo_mysql`, Apache 2.4.71; MariaDB 12.3.3 | 80; 3306 |

- As credenciais estão no `compose.yaml`: usuário `study`, senha `study-local-only` e banco `study` (no
  Neo4j, usuário `neo4j`). Elas são locais e descartáveis, para serviços que só rodam nesta máquina, e não
  devem ser reaproveitadas em nenhum outro lugar.
- O perfil `web` serve o repositório, montado só para leitura, em <http://127.0.0.1:8080/>, e só nesta
  máquina. O PHP lê a configuração do banco de `DB_HOST`, `DB_NAME`, `DB_USER` e `DB_PASSWORD`. O `./run`
  reconstrói a imagem quando `containers/web/` muda.
- O broker aceita clientes sem senha (`containers/mqtt/mosquitto.conf`), o que só é aceitável porque ele não
  é publicado fora da rede dos serviços.
- Os dados ficam em volumes nomeados (`computer-science-studies_postgres-data` e parecidos) entre uma
  execução e outra.

```sh
./run --stop-services     # para os serviços, mantendo os dados
./run --reset-services    # para os serviços e apaga os dados
docker compose --profile postgres up --detach --wait    # sobe um perfil à mão
docker compose --profile postgres exec postgres psql -U study study
```

Os serviços foram testados com o Docker Desktop 29.9.3 e com o Podman 5.8.10, sem root, no Windows; nos dois
casos o Docker Compose 5.7.1 rodou o arquivo, chamado pelo `podman compose` no segundo. O `podman-compose` não
foi experimentado.

## O usuário dentro das imagens

As imagens rodam com um usuário chamado `dev`, cujos ids de usuário e de grupo vêm dos argumentos de
construção `USER_UID` e `USER_GID` (1000 por padrão). Construir com os ids do usuário da máquina faz os
arquivos que um trabalho grava no repositório montado pertencerem a esse usuário. No Windows os ids não
importam, e vale o padrão.

## Dependências de Python

Um trabalho em Python com dependências declara-as no seu próprio `pyproject.toml` e versiona o seu
`uv.lock`; dentro da imagem, `uv sync --locked` instala exatamente essas versões. O `uv` usa o Python da
imagem e não baixa outro (`UV_PYTHON_DOWNLOADS=never`).

O OpenBLAS, que o NumPy e o SciPy chamam para a álgebra linear, roda com uma thread
(`OPENBLAS_NUM_THREADS=1`). Um trabalho que queira mais threads define a variável com outro valor.

## Remover as imagens

`./run --clean-images` remove as imagens deste repositório e o cache de dependências. À mão: toda imagem leva
o rótulo `io.github.ruanpato.computer-science-studies.toolchain`, e todo volume de cache se chama
`computer-science-studies-cache-<imagem>`. Para listar e remover:

```sh
docker image ls --filter label=io.github.ruanpato.computer-science-studies.toolchain
docker image rm $(docker image ls --quiet --filter label=io.github.ruanpato.computer-science-studies.toolchain)
docker volume ls --filter name=computer-science-studies-cache-
docker volume rm $(docker volume ls --quiet --filter name=computer-science-studies-cache-)
```

O cache de construção é compartilhado com outros projetos; `docker builder prune` limpa todo ele, não só a
parte destas imagens. Com o Podman, use `podman` no lugar de `docker`.
