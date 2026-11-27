[English](README.md) · **Português**

# Simulador de SGBD

O primeiro arquivo de um simulador de SGBD em C, de 2019: inclui os cabeçalhos padrão de entrada e saída,
de strings e de memória, e o seu `main` devolve 0. Nada mais do simulador está no repositório.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11, GCC e clang-format |
| Roda em | `c-cpp` |

## O que pede

O repositório não diz o que o simulador deveria fazer: o arquivo guarda só o seu começo.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [dbms.c](dbms.c) | os includes de `stdio.h`, `string.h` e `stdlib.h`, e um `main` vazio |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run databases/dbms-simulator test     # compila, confere a formatação e roda
./run databases/dbms-simulator run      # compila e roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` do gerenciador de pacotes | `mkdir -p build && gcc -std=c11 -Wall -Wextra -Wpedantic -o build/dbms dbms.c && build/dbms` |
| macOS | as Xcode Command Line Tools (`xcode-select --install`) | o mesmo |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Esses comandos foram conferidos dentro do container, e não no macOS nem no Windows.

### Exemplo

```text
$ ./run databases/dbms-simulator test
== databases/dbms-simulator: build
== databases/dbms-simulator: test
ok      dbms.c follows .clang-format
ok      build/dbms ran and exited with 0
```

## Conceitos

O arquivo ainda não usa nenhuma ideia de bancos de dados. Os conceitos da área estão em
[DDL, triggers e PL/pgSQL](../notes/ddl-triggers-and-plpgsql.pt-BR.md).

## Testes

```sh
./run databases/dbms-simulator test
```

O teste confere que o `dbms.c` segue o [.clang-format](../../.clang-format) do repositório, que ele compila
com `-Wall -Wextra -Wpedantic` e que o programa termina com 0.

## Limitações

- O programa não faz nada: o `main` devolve assim que começa.
