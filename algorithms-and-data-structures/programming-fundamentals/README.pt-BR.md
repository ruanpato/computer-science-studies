[English](README.md) · **Português**

# Fundamentos de programação

Os primeiros programas em C: código sequencial, condicionais, laços e vetores, em cinco listas de
exercícios, e uma lista posterior (`list-00`) que refaz alguns deles com funções e tabelas formatadas.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C11, um programa em C++17, um script em Python; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## Conteúdo

O README de cada pasta diz o que cada exercício pede, mostra um exemplo de cada programa e lista o que os
programas dela não tratam.

| Pasta | Assunto | Programas |
|---|---|---|
| [c-exercises/intro-to-c](c-exercises/intro-to-c/) | programas sequenciais: ler, calcular, imprimir | 12 |
| [c-exercises/selection](c-exercises/selection/) | condicionais | 3 |
| [c-exercises/repetition](c-exercises/repetition/) | laços contados e condicionais | 5 |
| [c-exercises/repetition-while](c-exercises/repetition-while/) | laços `while` e padrões em texto | 8 |
| [c-exercises/arrays](c-exercises/arrays/) | vetores | 4 |
| [list-00](list-00/) | funções, structs e tabelas formatadas | 5 em C, 1 em Python |

### intro-to-c

| Arquivo | O que faz |
|---|---|
| `product_of_two_constants.c` | imprime o produto de 28 e 43 |
| `mean_of_three.c` | lê três números e imprime a média aritmética |
| `predecessor_and_successor.c` | lê um número e imprime-o com o antecessor e o sucessor |
| `sum_of_two.c` | lê dois números e imprime a soma |
| `third_of_a_number.c` | lê um número e imprime a terça parte dele |
| `quotient_and_remainder.c` | lê dois inteiros e imprime-os, com o quociente e o resto da divisão |
| `weighted_mean.c` | lê quatro números e imprime a média com pesos 1, 2, 3 e 4 |
| `ten_percent_increase.c` | lê um preço e imprime-o com aumento de 10% |
| `rectangle_perimeter_and_area.c` | lê os lados de um retângulo e imprime o perímetro e a área |
| `circle_perimeter_and_area.c` | lê um raio e imprime o perímetro e a área do círculo |
| `triangle_area.c` | lê a base e a altura de um triângulo e imprime a área |
| `minutes_since_midnight.c` | lê um horário como horas.minutos e imprime os minutos desde a meia-noite |

### selection

| Arquivo | O que faz |
|---|---|
| `absolute_difference.c` | lê dois inteiros e imprime o maior menos o menor |
| `parity_and_sign.c` | lê um inteiro e diz se é par ou ímpar, positivo ou negativo |
| `larger_of_two.c` | lê dois inteiros e imprime o maior, ou diz que são iguais |

### repetition

| Arquivo | O que faz |
|---|---|
| `factorial_table.c` | lê quantos números virão e imprime o fatorial de cada um numa tabela |
| `primes_in_range.c` | procura os primos de 92 a 1477 e imprime os quadrados de primos nesse intervalo |
| `letter_grades.c` | lê um código e três notas de 75 alunos e imprime um conceito para cada média |
| `years_until_taller.c` | conta os anos até uma pessoa que cresce 3 cm por ano passar outra que cresce 2 cm |
| `mean_until_negative.c` | lê números até um negativo e imprime a média |

### repetition-while

| Arquivo | O que faz |
|---|---|
| `series_sum.c` | soma a série 1/1 + 3/2 + 5/3 + ... + 97/49 |
| `payroll_deductions.c` | lê código, horas e dependentes de 10 funcionários e imprime descontos e salário líquido |
| `audience_statistics.c` | lê idade, identificação e nota de 200 pessoas de uma plateia e imprime estatísticas |
| `reading_survey.c` | lê a série, os livros lidos e se cada aluno gosta de redação, até 0, e imprime estatísticas |
| `slash_pattern.c` | desenha em texto um padrão de barras com moldura |
| `asterisk_diamond.c` | lê um tamanho e desenha um losango de asteriscos |
| `number_pyramid.c` | lê um tamanho e desenha uma pirâmide de números |
| `number_pyramid_of_nine.c` | a mesma pirâmide, com o tamanho fixo em 9 |

### arrays

| Arquivo | O que faz |
|---|---|
| `reverse_array.c` | lê um vetor e imprime-o ao contrário |
| `sort_ten_numbers.c` | lê 10 inteiros e imprime-os em ordem crescente |
| `digit_by_digit_sum.c` | lê dois números como vetores de dígitos e imprime a soma, dígito a dígito |
| `maximum_segment_sum.cpp` | lê uma sequência e imprime a maior soma de um segmento contíguo |

### list-00

| Arquivo | O que faz |
|---|---|
| `factorial_table.c` | lê números e imprime uma tabela com o fatorial de cada um, até 20 |
| `prime_product_expression.c` | imprime os primos de 92 a 1478 ligados por `*`, como a expressão do produto deles |
| `prime_product.py` | calcula esse produto em Python, com inteiros de precisão arbitrária |
| `letter_grades.c` | lê o código e a nota final de 75 alunos e imprime uma tabela com um conceito para cada |
| `empty_program.c` | um programa vazio |
| `mean_until_negative.c` | lê números até um negativo e imprime a média |

## Como rodar

A pasta é um trabalho só. `make` compila todos os programas em C e C++ em `build/` com
`-Wall -Wextra -Wpedantic` e para em qualquer aviso. `make test` depois roda cada programa com a sua entrada
em `tests/` e compara o que ele imprime com a saída gravada ao lado (`tests/<arquivo>.in` e
`tests/<arquivo>.expected`), e roda cada programa em C e C++ no Valgrind, falhando em qualquer erro de
memória. O script em Python roda quando o `python3` está instalado.

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

Um programa à mão, nesta pasta: `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array`.

Nativo, nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `g++`, `make`, `valgrind` e `python3` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`); o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

`tests/known-warnings.txt` e `tests/known-memory-errors.txt` listam arquivos que podem compilar com avisos
ou falhar no Valgrind; as duas listas estão vazias.

## Limitações

- `digit_by_digit_sum.c` só leva o "vai um" para o dígito seguinte: 099 + 001 imprime `0 0 10 0` em vez de
  `1 0 0`.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido, e um menu ou laço fica esperando uma entrada que não vem.
- O README de cada lista aponta as entradas que os programas dela não tratam.
- `make test` compara a saída para uma entrada por programa; não confere a aritmética de cada programa com
  outras entradas.
