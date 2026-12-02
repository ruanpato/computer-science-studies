[English](README.md) · **Português**

# Triângulos de números de Stirling em C

Os dois programas de [stirling-triangles](../README.pt-BR.md) em C11: `triangle`, que imprime os números de
Stirling de primeiro ou de segundo tipo por recursão, por recursão memoizada ou por laços, e `words`, que
imprime só os valores de 32 bits. Para a mesma entrada eles imprimem os mesmos bytes que os programas RISC-V, o
que os testes conferem com os mesmos arquivos esperados.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11, gcc, make, clang-format, Valgrind |
| Roda em | `c-cpp` |

## O que pede

Os dois triângulos em C, com uma versão recursiva e uma iterativa, no mesmo formato de texto do assembly. As
recorrências estão no [README do assembly](../README.pt-BR.md#o-que-pede).

## Conteúdo

| Arquivo | O que contém | Correspondente em RISC-V |
|---|---|---|
| [stirling.c](stirling.c), [stirling.h](stirling.h) | `stirling1`, `stirling2`, `stirling_memo`, `fill_iterative`, `fill_triangle`, `stirling1_word`, `stirling2_word` | [lib/recursive.s](../lib/recursive.s), [lib/table.s](../lib/table.s), [lib/words.s](../lib/words.s) |
| [output.c](output.c), [output.h](output.h) | `format_grouped` e `print_triangle` | [lib/wide.s](../lib/wide.s), [lib/output.s](../lib/output.s) |
| [programs/](programs/) | `triangle` e `words` | [programs/](../programs/) |
| [Makefile](Makefile) | compila os programas e os testes de unidade em `build/` | |
| [tests/](tests/) | `unit_tests.c`, os arquivos esperados das verificações próprias e o script que as roda | |

Os números da entrada são lidos por `read_int_between`, das
[versões em C dos exercícios RISC-V](../../riscv/c-versions/README.pt-BR.md).

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/stirling-triangles/c-version test     # compila, confere a formatação, roda cada caso
./run computer-organization/stirling-triangles/c-version run      # o triângulo, lendo a entrada do teclado
./run computer-organization/stirling-triangles/c-version shell    # abre um shell na imagem c-cpp
sh computer-organization/stirling-triangles/compare.sh            # o C e o assembly, comparados linha a linha
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos; o `compare.sh` precisa de um shell POSIX, como
o Git Bash ou o WSL. No shell da imagem, `make` compila os programas, e `build/words` roda o outro.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make && build/triangle` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) | `make CC=cc && build/triangle` |
| Windows | WSL, com os requisitos do Linux | o comando do Linux |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Exemplo

```text
$ printf '2\n3\n5\n' | build/triangle
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 26

Stirling numbers of the second kind, iterative: row n holds k = 1 to n
 1 | 1
 2 | 1  1
 3 | 1  3  1
 4 | 1  7  6  1
 5 | 1 15 25 10 1
Recursive calls: 0
```

## Conceitos

- **O mesmo algoritmo, escrito duas vezes.** Cada função em C tem os desvios da sua rotina em assembly, e conta
  as suas chamadas no mesmo lugar, então dá para comparar os números e as contagens.
- **O que o C esconde.** `same_column * factor + …` em `uint64_t` é uma linha aqui e as oito instruções de
  `mul_add` no RV32; o quadro de cada chamada, que o assembly monta à mão, é trabalho do compilador.
- **Conferir uma contagem contando.** Os testes de unidade listam todas as permutações e todas as partições de
  algumas coisas, e as contam por ciclos e por grupos, o que usa o significado dos números e não a recorrência.

As recorrências, o número de chamadas e a aritmética de 64 bits estão explicados em
[Números de Stirling: recursão e inteiros de 64 bits](../../notes/stirling-recursion-and-wide-integers.pt-BR.md).

## Testes

`tests/run-tests.sh` roda, depois do `make` com `-std=c11 -Wall -Wextra -Wpedantic -Werror`:

- `format`: os arquivos C seguem o `.clang-format` do repositório;
- `unit-tests`:
  - as linhas 0 a 6 contra as publicadas;
  - $c(n, k)$ contra as permutações de até 8 coisas, listadas uma a uma, e $S(n, k)$ contra as partições de até
    10;
  - os três métodos entre si, para todo número de linhas;
  - o número de chamadas contra $2\binom{n}{k} - 1$ e $N(3N-1)/2$;
  - as somas das linhas contra $n!$ e os números de Bell, e o produto dos dois triângulos, com sinais
    alternados, contra a matriz identidade;
  - as rotinas de 32 bits contra as de 64, e `format_grouped` contra o `printf`;
- `valgrind`: os testes de unidade de novo, no Valgrind, que não pode achar leitura inválida nem vazamento;
- uma verificação por caso de [`../tests/cases.txt`](../tests/cases.txt): o programa em C lê
  `../tests/input/<caso>.in`, e a saída dele tem de ser igual a `../tests/expected/<caso>.txt`, o arquivo com
  que o programa RISC-V é conferido;
- `known-rows`: as seis primeiras linhas que cada programa e método imprimiu são as publicadas.

## Limitações

- Os triângulos param onde param os do assembly: 21 e 26 linhas, 16 na recursão simples, e 13 e 15 em `words`.
- O `scanf` lê inteiros separados por qualquer espaço, não só um por linha como os programas RISC-V precisam;
  diante de um texto que não é número, os programas em C imprimem `Expected an integer.` e terminam com status
  1, onde o RARS para com um erro de execução.
- Não há compilador cruzado nas imagens, então o código C não é compilado para RISC-V aqui; ele roda no
  processador do contêiner.

## Além do enunciado

- **Uma versão memoizada**, o método 2 de `triangle`, ao lado da recursiva e da iterativa que o trabalho pede.
- **Testes por enumeração e por identidades**, em `tests/unit_tests.c`, descritos acima.

## Referências

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393, A008277 e A000110.

Veja as [referências de organização de computadores](../../../docs/references/computer-organization.md).
