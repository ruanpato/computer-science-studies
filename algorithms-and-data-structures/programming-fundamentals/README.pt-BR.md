[English](README.md) · **Português**

# Fundamentos de programação

Os primeiros programas em C: código sequencial, condicionais, laços, vetores, funções e structs, em sete listas
de exercícios, uma lista (`list-00`) que refaz alguns deles com tabelas formatadas, e um inventário com menu que
junta funções e structs.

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
| [c-exercises/functions](c-exercises/functions/) | funções, parâmetros por valor e por ponteiro, recursão | 8 |
| [c-exercises/structs](c-exercises/structs/) | registros, vetores de registros e registros aninhados | 6 |
| [list-00](list-00/) | funções, structs e tabelas formatadas | 5 em C, 1 em Python |
| [inventory](inventory/) | um programa com menu, em vários arquivos-fonte | 1 |
| [lunchtime](lunchtime/) | um jogo para o terminal, com as regras em funções que não conhecem a tela; um trabalho à parte | 1 |

O texto sobre [funções e registros](../notes/functions-and-records.pt-BR.md) explica as ideias das últimas
listas, e o texto sobre [laços de jogo](../notes/game-loops.pt-BR.md) as do jogo.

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

### functions

| Arquivo | O que faz |
|---|---|
| `number_classification.c` | lê números até 0 e diz se cada um é perfeito, deficiente ou abundante |
| `split_the_bill.c` | divide uma conta e a gorjeta entre piratas, em moedas inteiras |
| `swap_two_values.c` | troca dois números por valor e por ponteiro, e mostra o que cada chamada mudou |
| `seconds_to_clock.c` | transforma segundos em horas, minutos e segundos, e de volta |
| `order_three_values.c` | imprime três alturas em ordem crescente e conta as trocas |
| `array_statistics.c` | imprime o menor, o maior e a média de um vetor |
| `reduce_fraction.c` | reduz uma fração com um máximo divisor comum recursivo, mostrando cada chamada |
| `pancake_tower.c` | leva uma pilha de panquecas de prato em prato, como na torre de Hanói |

### structs

| Arquivo | O que faz |
|---|---|
| `segment_midpoint.c` | imprime a distância entre dois pontos e o ponto no meio do caminho |
| `recipe_scaling.c` | muda uma receita para outro número de porções, numa cópia e na própria receita |
| `days_later.c` | imprime a data alguns dias depois de outra |
| `favourite_bands.c` | guarda cinco bandas num vetor e as acha por posição, gênero e nome |
| `rectangle_overlap.c` | imprime a parte comum de dois retângulos |
| `library_fines.c` | imprime os dias de atraso e a multa de cada empréstimo de uma biblioteca |

### list-00

| Arquivo | O que faz |
|---|---|
| `factorial_table.c` | lê números e imprime uma tabela com o fatorial de cada um, até 20 |
| `prime_product_expression.c` | imprime os primos de 92 a 1478 ligados por `*`, como a expressão do produto deles |
| `prime_product.py` | calcula esse produto em Python, com inteiros de precisão arbitrária |
| `letter_grades.c` | lê o código e a nota final de 75 alunos e imprime uma tabela com um conceito para cada |
| `empty_program.c` | um programa vazio |
| `mean_until_negative.c` | lê números até um negativo e imprime a média |

### inventory

| Arquivo | O que faz |
|---|---|
| `main.c` | o menu, as perguntas e as tabelas |
| `inventory.c` | os registros dos itens e as operações sobre eles |
| `storage.c` | transforma itens em linhas de texto e os guarda num arquivo |

### lunchtime

| Arquivo | O que faz |
|---|---|
| `rules.c` | um passo da partida: o andar, os tiros, as bolas, o dano, o fim e os pontos |
| `session.c` | a abertura, a escolha do lado, a contagem, a pausa e o fim |
| `scene.c` | desenha tudo isso numa tabela de caracteres |
| `terminal.c`, `frame_clock.c` | o laço do jogo num terminal, com a ncurses |
| `pilot.c`, `demo.c` | a máquina joga, e algumas telas dela viram texto |

## Como rodar

A pasta é um trabalho só, menos o [LunchTime](lunchtime/README.pt-BR.md), que tem os seus comandos.
`make` compila todos os programas em C e C++ em `build/` com
`-Wall -Wextra -Wpedantic` e para em qualquer aviso. `make test` depois roda cada programa com a sua entrada
em `tests/` e compara o que ele imprime com a saída gravada ao lado (`tests/<arquivo>.in` e
`tests/<arquivo>.expected`), e roda cada programa em C e C++ no Valgrind, falhando em qualquer erro de
memória. O script em Python roda quando o `python3` está instalado. Depois vêm os testes de unidade das listas de
funções e de structs (`tests/unit/`) e do inventário, as entradas erradas que as duas listas têm de recusar
(`tests/wrong-inputs.sh`), e as sessões gravadas do inventário (`inventory/tests/sessions.sh`).

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/programming-fundamentals test                       # compila e testa tudo
./run algorithms-and-data-structures/programming-fundamentals run inventory/lair.txt     # o menu do inventário
./run algorithms-and-data-structures/programming-fundamentals demo                       # o inventário, tocado sozinho
./run algorithms-and-data-structures/programming-fundamentals/lunchtime run              # o jogo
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
- Fora as listas de funções e de structs e o inventário, os programas leem com `scanf` e não conferem o que ele
  devolve, então uma entrada que não é número dá
  resultados sem sentido, e um menu ou laço fica esperando uma entrada que não vem.
- O README de cada lista aponta as entradas que os programas dela não tratam.
- `make test` compara a saída para uma entrada por programa. Só as listas de funções e de structs e o inventário
  têm testes de unidade que conferem outras entradas.

## Referências

Os livros estão nas [referências da área](../../docs/references/algorithms-and-data-structures.md).
