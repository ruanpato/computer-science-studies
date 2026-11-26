[English](README.md) · **Português**

# Fundamentos de programação

Os primeiros programas em C: código sequencial, condicionais, laços e vetores, em cinco listas de
exercícios, e uma lista posterior (`list-00`) que refaz alguns deles com funções e tabelas formatadas.

| | |
|---|---|
| Área | Algoritmos e estruturas de dados |
| Linguagem e ferramentas | C (GNU C11), um programa em C++, um script em Python; GCC e Make |
| Roda em | `c-cpp` |

## Conteúdo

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
| `CExercicio1.c` | imprime o produto de 28 e 43 |
| `CExercicio2.c` | lê três números e imprime a média aritmética |
| `CExercicio3.c` | lê um número e imprime-o com o antecessor e o sucessor |
| `CExercicio4.c` | lê dois números e imprime a soma |
| `CExercicio5.c` | lê um número e imprime a terça parte dele |
| `CExercicio6___.c` | lê dois inteiros e imprime-os, com o quociente e o resto da divisão |
| `CExercicio7___.c` | lê quatro números e imprime a média com pesos 1, 2, 3 e 4 |
| `CExercicio8.c` | lê um preço e imprime-o com aumento de 10% |
| `CExercicio9.c` | lê os lados de um retângulo e imprime o perímetro e a área |
| `CExercicio10.c` | lê um raio e imprime o perímetro e a área do círculo |
| `CExercicio11.c` | lê a base e a altura de um triângulo e imprime a área |
| `CExercicio12.c` | lê um horário como horas.minutos e imprime os minutos desde a meia-noite |

### selection

| Arquivo | O que faz |
|---|---|
| `ExerciciosDeSelecaoLista2Exer1.c` | lê dois inteiros e imprime o maior menos o menor |
| `ExerciciosDeSelecaoLista2Exer2.c` | lê um inteiro e diz se é par ou ímpar, positivo ou negativo |
| `ExerciciosDeSelecaoLista2Exer3.c` | lê dois inteiros e imprime o maior, ou diz que são iguais |

### repetition

| Arquivo | O que faz |
|---|---|
| `Lista-Exercicio1.c` | lê quantos números virão e imprime o fatorial de cada um numa tabela |
| `Lista-Exercicio2.c` | imprime os primos de 92 a 1477 |
| `Lista-Exercicio3.c` | lê um código e três notas de 75 alunos e imprime um conceito para cada média |
| `Lista-Exercicio4.c` | conta os anos até uma pessoa que cresce 3 cm por ano passar outra que cresce 2 cm |
| `Lista-Exercicio5.c` | lê números até um negativo e imprime a média |

### repetition-while

| Arquivo | O que faz |
|---|---|
| `ESER1.c` | soma a série 1/1 + 3/2 + 5/3 + ... + 97/49 |
| `ESER2.c` | lê código, horas e dependentes de 10 funcionários e imprime descontos e salário líquido |
| `ESER3.c` | lê idade, identificação e nota de 200 pessoas de uma plateia e imprime estatísticas |
| `ESER4.c` | lê a série, os livros lidos e se cada aluno gosta de redação, até 0, e imprime estatísticas |
| `ESER5.c` | desenha em texto um padrão de barras com moldura |
| `ESER8.c` | lê um tamanho e desenha um losango de asteriscos |
| `ESER9ComEntrada.c` | lê um tamanho e desenha uma pirâmide de números |
| `ESER9SemEntrada.c` | a mesma pirâmide, com o tamanho fixo em 9 |

### arrays

| Arquivo | O que faz |
|---|---|
| `ListaVetoresExer1.c` | lê um vetor e imprime-o ao contrário |
| `ListaVetoresExer2.c` | lê 10 inteiros e imprime-os em ordem crescente |
| `ListaVetoresExer3.c` | lê dois números como vetores de dígitos e imprime a soma, dígito a dígito |
| `ListaVetoresExer4.cpp` | lê uma sequência e imprime a maior soma de um segmento contíguo |

### list-00

| Arquivo | O que faz |
|---|---|
| `00lista_1.c` | lê números e imprime uma tabela com o fatorial de cada um, até 20 |
| `00lista_2.c` | imprime os primos de 92 a 1478 ligados por `*`, como a expressão do produto deles |
| `00lista_2.py` | calcula esse produto em Python, com inteiros de precisão arbitrária |
| `00lista_3.c` | lê o código e a nota final de 75 alunos e imprime uma tabela com um conceito para cada |
| `00lista_4.c` | um programa vazio |
| `00lista_5.c` | lê números até um negativo e imprime a média |

## Como rodar

As cinco listas de `c-exercises` são um trabalho só: `make` compila todos os programas em
`c-exercises/build/`, com os avisos ligados, e `make test` também roda cada programa uma vez com uma
entrada pequena e confere que ele termina.

Em container, na raiz do repositório:

```sh
./run algorithms-and-data-structures/programming-fundamentals/c-exercises test
```

Nativo, em `c-exercises`, com GCC (ou Clang) e Make instalados:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- `repetition/Lista-Exercicio1.c` imprime a tabela com um formato quebrado (`%ll2d`): a linha de um
  fatorial mostra `|%2d|` e o número em vez do fatorial. O compilador avisa.
- `repetition/Lista-Exercicio5.c` e `repetition-while/ESER1.c` somam numa variável que nunca recebe zero;
  os resultados saem certos com o compilador do container, por acaso.
- `make test` confere que cada programa termina, não o que ele imprime.
- `list-00` não faz parte do trabalho `c-exercises`, e o `make` não a compila.
