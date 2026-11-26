[English](README.md) · **Português**

# Seleção

Três programas que escolhem o que imprimir com `if` e `else`: a diferença entre dois números, a paridade e o
sinal de um, e o maior de dois.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `absolute_difference.c` | Lê dois inteiros e imprime o maior menos o menor. |
| `parity_and_sign.c` | Lê um inteiro e diz se ele é par ou ímpar, e positivo ou negativo. |
| `larger_of_two.c` | Lê dois inteiros e imprime o maior, ou diz que são iguais. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`absolute_difference.c`:

```text
$ make -s build/c-exercises/selection/absolute_difference && echo "3 10" | build/c-exercises/selection/absolute_difference
7
```

`parity_and_sign.c`:

```text
$ make -s build/c-exercises/selection/parity_and_sign && echo "-7" | build/c-exercises/selection/parity_and_sign
Odd number and negative
```

`larger_of_two.c`:

```text
$ make -s build/c-exercises/selection/larger_of_two && echo "4 9" | build/c-exercises/selection/larger_of_two
9 is the larger number
```

## Conceitos

- **Cadeias de condições.** O `if`, o `else if` e o `else` testam as condições em ordem e rodam o primeiro
  ramo cuja condição vale:

  ```c
  if (a == b) {
      printf("Equal numbers\n");
  } else if (a > b) {
      printf("%d is the larger number\n", a);
  } else {
      printf("%d is the larger number\n", b);
  }
  ```

- **Testes independentes.** `parity_and_sign.c` roda dois `if` separados, um para a paridade e um para o
  sinal, e imprime uma parte da frase em cada um.

## Testes

Cada programa tem a saída gravada em `tests/c-exercises/selection/<arquivo>.expected`, e os que leem entrada a
têm em `tests/c-exercises/selection/<arquivo>.in`. O `make test` roda cada programa da área com a sua entrada,
compara a saída e roda os programas em C e C++ no Valgrind; o [README da
área](../../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `parity_and_sign.c` diz que o 0 é negativo.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
