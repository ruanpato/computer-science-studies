[English](README.md) · **Português**

# Versões em C dos programas RISC-V

Os oito programas de [computer-organization/riscv](../README.pt-BR.md) em C11, rotina por rotina: o
mínimo, a troca e a ordenação por seleção de um vetor, o fatorial e o Fibonacci recursivos, a
multiplicação por deslocamentos e somas, a tabuada e o triângulo de Floyd. Para a mesma entrada eles
imprimem os mesmos bytes que os programas RISC-V, o que os testes conferem com os mesmos arquivos esperados.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11, gcc, make, clang-format, Valgrind |
| Roda em | `c-cpp` |

## O que pede

Uma versão em C de cada rotina recursiva, fatorial e Fibonacci, para comparar com o assembly, que dá os
mesmos resultados para as mesmas entradas. Os outros programas também têm a sua, para que todo caso do
trabalho RISC-V seja comparado.

## Conteúdo

| Arquivo | O que contém | Correspondente em RISC-V |
|---|---|---|
| [array.c](array.c), [array.h](array.h) | `read_values`, `print_array`, `min_index`, `swap`, `selection_sort` | [lib/array.s](../lib/array.s) |
| [recursion.c](recursion.c), [recursion.h](recursion.h) | `factorial`, `fibonacci` e `fib_calls` | [lib/recursion.s](../lib/recursion.s) |
| [arithmetic.c](arithmetic.c), [arithmetic.h](arithmetic.h) | `multiply` | [lib/arithmetic.s](../lib/arithmetic.s) |
| [io.c](io.c), [io.h](io.h) | `read_int_between`, `read_int`, `digit_count`, `print_padded`; usados também pelos [triângulos de Stirling em C](../../stirling-triangles/c-version/README.pt-BR.md) | [lib/io.s](../lib/io.s) |
| [programs/](programs/) | um programa por exercício, com os nomes dos programas RISC-V | [programs/](../programs/) |
| [Makefile](Makefile) | compila cada programa e os testes de unidade em `build/` | |
| [tests/](tests/) | `unit_tests.c`, os arquivos esperados das verificações próprias e o script que as roda | |

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/riscv/c-versions test     # compila, confere a formatação, roda cada caso
./run computer-organization/riscv/c-versions shell    # abre um shell na imagem c-cpp
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. No shell, `make` compila os programas, e
`build/sort` roda um deles.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make && build/sort` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) | `make CC=cc && build/sort` |
| Windows | WSL, com os requisitos do Linux | o comando do Linux |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Exemplo

```text
$ build/fibonacci < ../tests/input/fibonacci.example.in
Recursive Fibonacci. Type n (0 to 24).
fib(10) = 55, computed in 177 calls
```

## Conceitos

- **O mesmo algoritmo, escrito duas vezes.** Cada função em C tem o laço e os desvios da sua rotina em
  assembly, para que as saídas possam ser comparadas byte a byte; `selection_sort` também passa
  `values + i` para `min_index`, a aritmética de ponteiros que o assembly faz com `slli` e `add`.
- **Dar a volta como um registrador.** `multiply` trabalha com `uint32_t`, cuja aritmética é definida
  módulo $2^{32}$, e volta para `int32_t` no fim; na aritmética com sinal do C, um estouro seria indefinido.
- **Comparação com uma referência.** Os testes de unidade comparam cada rotina com uma referência escrita
  de outro jeito: o operador `*` do C, o tamanho que `snprintf` escreve, laços para o fatorial e o
  Fibonacci, uma varredura simples para o mínimo, e `qsort` para a ordenação.

O lado do assembly está explicado em [RISC-V: acesso à memória, recursão e a pilha](../../notes/riscv-memory-and-recursion.pt-BR.md).

## Testes

`tests/run-tests.sh` compila com `gcc -std=c11 -Wall -Wextra -Wpedantic -Werror`, por meio do `make`, e roda:

- `format`: os arquivos C seguem o `.clang-format` do repositório;
- `unit-tests`: `multiply` contra o produto do C em 100 pares de borda e 100000 pseudoaleatórios,
  `digit_count` contra `snprintf`, `factorial` e `fibonacci` contra laços (com a contagem de chamadas
  $`2\,\text{fib}(n+1) - 1`$), e `min_index`, `swap` e `selection_sort` em 2000 vetores pseudoaleatórios cada,
  a ordenação contra `qsort`. Os números vêm de um gerador xorshift fixo, então toda execução é igual;
- `valgrind`: os testes de unidade de novo, no Valgrind, que não pode achar leitura inválida nem vazamento;
- uma verificação por caso de [`../tests/cases.txt`](../tests/cases.txt): o programa em C lê
  `../tests/input/<caso>.in`, e a saída dele tem de ser igual a `../tests/expected/<caso>.txt`, o arquivo
  com que o programa RISC-V é conferido.

## Limitações

- O `scanf` lê inteiros separados por qualquer espaço, não só um por linha como os programas RISC-V
  precisam; diante de um texto que não é número, os programas em C imprimem `Expected an integer.` e
  terminam com status 1, onde o RARS para com um erro de execução.
- Os programas leem no máximo 32 valores, como os RISC-V.
- Não há compilador cruzado nas imagens, então o código C não é compilado para RISC-V aqui; ele roda no
  processador do contêiner.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.

Veja as [referências de organização de computadores](../../../docs/references/computer-organization.md).
