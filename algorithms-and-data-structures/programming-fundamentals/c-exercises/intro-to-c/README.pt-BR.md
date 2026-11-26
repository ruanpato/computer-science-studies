[English](README.md) · **Português**

# Introdução ao C

Doze programas sequenciais: cada um lê alguns números, calcula um resultado e o imprime. São os primeiros
exercícios da área, antes de condicionais e laços.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `product_of_two_constants.c` | Imprime o produto de 28 por 43. |
| `mean_of_three.c` | Lê três números e imprime a média aritmética deles. |
| `predecessor_and_successor.c` | Lê um número e o imprime com o antecessor e o sucessor. |
| `sum_of_two.c` | Lê dois números e imprime a soma. |
| `third_of_a_number.c` | Lê um número e imprime a terça parte dele. |
| `quotient_and_remainder.c` | Lê dois inteiros e imprime os dois, o quociente inteiro e o resto. |
| `weighted_mean.c` | Lê quatro notas e imprime a média delas com os pesos 1, 2, 3 e 4. |
| `ten_percent_increase.c` | Lê um preço e o imprime com um aumento de 10%. |
| `rectangle_perimeter_and_area.c` | Lê a base e a altura de um retângulo e imprime o perímetro e a área dele. |
| `circle_perimeter_and_area.c` | Lê um raio e imprime o perímetro e a área do círculo. |
| `triangle_area.c` | Lê a base e a altura de um triângulo e imprime a área dele. |
| `minutes_since_midnight.c` | Lê um horário escrito como horas.minutos, como 13.45, e imprime quantos minutos se passaram desde a meia-noite. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`product_of_two_constants.c` (não lê entrada):

```text
$ make -s build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants
The product of 28 and 43: 1204
```

`mean_of_three.c`:

```text
$ make -s build/c-exercises/intro-to-c/mean_of_three && echo "7 8 9" | build/c-exercises/intro-to-c/mean_of_three
Arithmetic mean: 8.00
```

`predecessor_and_successor.c`:

```text
$ make -s build/c-exercises/intro-to-c/predecessor_and_successor && echo "41" | build/c-exercises/intro-to-c/predecessor_and_successor
Number: 41.00,Predecessor: 40.00, Successor: 42.00
```

`sum_of_two.c`:

```text
$ make -s build/c-exercises/intro-to-c/sum_of_two && echo "2.5 4" | build/c-exercises/intro-to-c/sum_of_two
SUM 6.50
```

`third_of_a_number.c`:

```text
$ make -s build/c-exercises/intro-to-c/third_of_a_number && echo "10" | build/c-exercises/intro-to-c/third_of_a_number
3.33
```

`quotient_and_remainder.c`:

```text
$ make -s build/c-exercises/intro-to-c/quotient_and_remainder && echo "17 5" | build/c-exercises/intro-to-c/quotient_and_remainder
17 5 3 2
```

`weighted_mean.c`:

```text
$ make -s build/c-exercises/intro-to-c/weighted_mean && echo "6 7 8 9" | build/c-exercises/intro-to-c/weighted_mean
8.00
```

`ten_percent_increase.c`:

```text
$ make -s build/c-exercises/intro-to-c/ten_percent_increase && echo "100" | build/c-exercises/intro-to-c/ten_percent_increase
R$ 110.00
```

`rectangle_perimeter_and_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/rectangle_perimeter_and_area && echo "3 4" | build/c-exercises/intro-to-c/rectangle_perimeter_and_area
Perimeter: 14.00, Area: 12.00
```

`circle_perimeter_and_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/circle_perimeter_and_area && echo "2" | build/c-exercises/intro-to-c/circle_perimeter_and_area
Perimeter: 12.566, Area: 12.566
```

`triangle_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/triangle_area && echo "6 4" | build/c-exercises/intro-to-c/triangle_area
Area: 12.00
```

`minutes_since_midnight.c`:

```text
$ make -s build/c-exercises/intro-to-c/minutes_since_midnight && echo "13.30" | build/c-exercises/intro-to-c/minutes_since_midnight
810 minutes have passed since the start of the day
```

## Conceitos

- **Ler e imprimir.** O `scanf` lê no endereço de cada variável, e o `printf` imprime com um número fixo de
  casas decimais:

  ```c
  scanf("%lf", &radius);
  printf("Perimeter: %.3lf, Area: %.3lf\n", (2 * PI * radius), (PI * (radius * radius)));
  ```

- **Divisão inteira e real.** Com operandos `int`, a `/` dá o quociente inteiro e o `%` o resto
  (`quotient_and_remainder.c`); com operandos `double`, a `/` dá o quociente real.
- **Constantes.** O `#define PI 3.14159265` dá nome a um valor que o pré-processador escreve no lugar dele.

## Testes

Cada programa tem a saída gravada em `tests/c-exercises/intro-to-c/<arquivo>.expected`, e os que leem entrada
a têm em `tests/c-exercises/intro-to-c/<arquivo>.in`. O `make test` roda cada programa da área com a sua
entrada, compara a saída e roda os programas em C e C++ no Valgrind; o [README da
área](../../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `minutes_since_midnight.c` tira os minutos da parte fracionária de um `double`, que não é exata: 13.45 dá
  824 em vez de 825.
- `quotient_and_remainder.c` para com uma exceção de ponto flutuante quando o segundo número é 0.
- `weighted_mean.c` não imprime quebra de linha depois da média.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
