[English](README.md) · **Português**

# Vetores

Quatro programas que guardam uma sequência num vetor: invertê-la, ordená-la, somar dois números dígito a
dígito e achar a maior soma de um segmento. O último é em C++.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11 e C++17; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `reverse_array.c` | Lê um tamanho e essa quantidade de inteiros, e os imprime na ordem inversa. |
| `sort_ten_numbers.c` | Lê 10 inteiros e os imprime em ordem crescente. |
| `digit_by_digit_sum.c` | Lê uma quantidade e depois dois números, cada um com essa quantidade de dígitos e o mais significativo primeiro, e imprime a soma dígito a dígito. |
| `maximum_segment_sum.cpp` | Lê uma sequência e imprime a maior soma de uma série de valores consecutivos dela. |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/programming-fundamentals test     # compila e testa a área
./run algorithms-and-data-structures/programming-fundamentals shell    # um terminal na imagem
```

Nesse terminal, cada comando dos exemplos abaixo compila um programa e o roda.

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/programming-fundamentals`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `g++` e `make` do gerenciador de pacotes | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`reverse_array.c`:

```text
$ make -s build/c-exercises/arrays/reverse_array && printf '3\n1 2 3\n' | build/c-exercises/arrays/reverse_array
Type the length of the array:
Type the values
3
2
1
```

`sort_ten_numbers.c`:

```text
$ make -s build/c-exercises/arrays/sort_ten_numbers && echo "5 3 9 1 7 2 8 4 6 0" | build/c-exercises/arrays/sort_ten_numbers | head -n 4
0
1
2
3
```

`digit_by_digit_sum.c`:

```text
$ make -s build/c-exercises/arrays/digit_by_digit_sum && printf '3\n1 2 3\n9 9 9\n' | build/c-exercises/arrays/digit_by_digit_sum
1 1 2 2
```

`maximum_segment_sum.cpp`:

```text
$ make -s build/c-exercises/arrays/maximum_segment_sum && printf '5\n2 -1 3 -4 5\n' | build/c-exercises/arrays/maximum_segment_sum
Type the length of the sequence:
Type the sequence:
The sum of the segment is: 5
```

## Conceitos

- **Vetores e índices.** Uma sequência vai para posições consecutivas, lidas e escritas pelo índice;
  `reverse_array.c` dimensiona o vetor com o tamanho que lê.
- **Ordenação por troca.** `sort_ten_numbers.c` compara cada posição com todas as seguintes e troca as duas
  quando estão fora de ordem, o que leva $\frac{n(n-1)}{2}$ comparações:

  ```c
  for (i = 0; i < 10; i++) {
      for (j = i + 1; j < 10; j++) {
          if (values[j] > values[i]) {
              temp = values[i];
              values[i] = values[j];
              values[j] = temp;
          }
      }
  }
  ```

- **Todos os segmentos.** `maximum_segment_sum.cpp` soma todos os segmentos que começam em cada posição, em
  tempo $O(n^2)$.

## Testes

Cada programa tem a saída gravada em `tests/c-exercises/arrays/<arquivo>.expected`, e os que leem entrada a
têm em `tests/c-exercises/arrays/<arquivo>.in`. O `make test` roda cada programa da área com a sua entrada,
compara a saída e roda os programas em C e C++ no Valgrind; o [README da
área](../../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `digit_by_digit_sum.c` só leva o "vai um" para o dígito seguinte: 099 + 001 imprime `0 0 10 0` em vez de `1
  0 0`. Ele guarda até 112 dígitos.
- `maximum_segment_sum.cpp` imprime 0 quando todos os valores são negativos, a soma de um segmento vazio.
- `sort_ten_numbers.c` sempre lê 10 valores.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
