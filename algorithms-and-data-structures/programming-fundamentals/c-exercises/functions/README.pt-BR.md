[English](README.md) · **Português**

# Funções

Oito programas sobre funções: dividir um problema em outros menores, passar cópias e endereços, devolver
valores e funções que chamam a si mesmas. Os dados falam de cochilos, piratas, anões de jardim e panquecas.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede | Sobre o que é |
|---|---|---|
| `number_classification.c` | Lê números até um 0 e diz se cada um é perfeito, deficiente ou abundante, comparando-o com a soma dos seus divisores próprios. | decomposição: uma função para cada pergunta |
| `split_the_bill.c` | Lê a conta de uma taverna em moedas de ouro, a gorjeta em porcentagem e o número de piratas, e diz quantos pagam cada valor, sem cortar moeda. | um valor devolvido e mais um por ponteiro |
| `swap_two_values.c` | Lê dois números, troca-os numa função que recebe cópias e numa que recebe endereços, e mostra as variáveis dos dois lados de cada chamada. | parâmetros por valor e por ponteiro |
| `seconds_to_clock.c` | Lê uma quantidade de segundos, imprime-a em horas, minutos e segundos, e faz o caminho de volta. | três valores devolvidos por ponteiros |
| `order_three_values.c` | Lê três alturas e as imprime em ordem crescente, com o número de trocas que isso custou. | funções que repassam os endereços que receberam |
| `array_statistics.c` | Lê quantos cochilos um gato tirou e quanto durou cada um, e imprime o mais curto, o mais longo, a média e quantos ficaram acima dela. | vetores como argumentos, e `const` |
| `reduce_fraction.c` | Lê uma fração de pizza e a reduz pelo máximo divisor comum, mostrando cada chamada recursiva. | recursão com uma chamada |
| `pancake_tower.c` | Lê o tamanho de uma pilha de panquecas e a leva para outro prato, uma por vez e nunca uma maior sobre uma menor. | recursão com duas chamadas |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. O `tail` só esconde as
perguntas que o programa faz.

`number_classification.c`:

```text
$ make -s build/c-exercises/functions/number_classification && printf '6\n8\n12\n0\n' | build/c-exercises/functions/number_classification
Type a number, or 0 to stop:
6 is perfect: its proper divisors add up to 6
Type a number, or 0 to stop:
8 is deficient: its proper divisors add up to 7
Type a number, or 0 to stop:
12 is abundant: its proper divisors add up to 16
Type a number, or 0 to stop:
```

`split_the_bill.c`:

```text
$ make -s build/c-exercises/functions/split_the_bill && printf '95\n10\n6\n' | build/c-exercises/functions/split_the_bill | tail -n 4
Tip: 10
Total: 105
Pirates who pay 17: 3
Pirates who pay 18: 3
```

`swap_two_values.c`:

```text
$ make -s build/c-exercises/functions/swap_two_values && printf '3\n14\n' | build/c-exercises/functions/swap_two_values | tail -n 5
main, at the start          3   14
swap_copies, at its end    14    3
main, after swap_copies     3   14
swap_values, at its end    14    3
main, after swap_values    14    3
```

`seconds_to_clock.c`:

```text
$ make -s build/c-exercises/functions/seconds_to_clock && echo 7384 | build/c-exercises/functions/seconds_to_clock
How many seconds did the nap last?
7384 s is 2:03:04
Back to seconds: 7384
```

`order_three_values.c`:

```text
$ make -s build/c-exercises/functions/order_three_values && printf '42\n17\n30\n' | build/c-exercises/functions/order_three_values | tail -n 2
For the photo, from left to right: 17 30 42
Swaps: 2
```

`array_statistics.c`:

```text
$ make -s build/c-exercises/functions/array_statistics && printf '5\n20\n95\n15\n240\n30\n' | build/c-exercises/functions/array_statistics | tail -n 4
Shortest nap: 15 min
Longest nap: 240 min
Mean: 80.00 min
Naps above the mean: 2
```

`reduce_fraction.c`:

```text
$ make -s build/c-exercises/functions/reduce_fraction && printf '18\n48\n' | build/c-exercises/functions/reduce_fraction | tail -n 6
gcd(18, 48)
  gcd(48, 18)
    gcd(18, 12)
      gcd(12, 6)
        gcd(6, 0) = 6
18/48 of a pizza is 3/8 of a pizza
```

`pancake_tower.c`:

```text
$ make -s build/c-exercises/functions/pancake_tower && echo 2 | build/c-exercises/functions/pancake_tower
How many pancakes are in the pile?
pancake 1: A -> B
pancake 2: A -> C
pancake 1: B -> C
Moves: 3, and the fewest possible is 3
```

## Conceitos

- **Decomposição.** Cada função responde a uma pergunta, e a seguinte é escrita com a resposta dela. Em
  `number_classification.c`, `main()` só lê; `classification()` compara; `sum_of_proper_divisors()` soma;
  `divides()` testa um divisor.
- **Por valor.** O C copia cada argumento para o parâmetro, então uma função que muda o seu parâmetro muda só
  a cópia. `swap_copies()` troca duas cópias, e as variáveis de `main()` ficam como estavam.
- **Por ponteiro.** Quando o argumento é um endereço, a função alcança a variável de quem a chamou:

  ```c
  void swap_values(long *a, long *b) {
      long kept = *a;
      *a = *b;
      *b = kept;
  ```

- **Mais de uma resposta.** O `return` devolve um valor. `share()` devolve o que cada pirata paga e escreve em
  `*missing` as moedas que ainda faltam.
- **Recursão.** O algoritmo de Euclides usa $\gcd(a, b) = \gcd(b, a \bmod b)$ e $\gcd(a, 0) = a$. A torre
  precisa de $`T(n) = 2\,T(n-1) + 1 = 2^n - 1`$ movimentos, já que a pilha acima de cada panqueca se move duas
  vezes.

A explicação completa está em [Funções e registros](../../../notes/functions-and-records.pt-BR.md).

## Testes

Cada programa tem uma entrada em `tests/c-exercises/functions/<arquivo>.in` e a saída que ele dá em
`tests/c-exercises/functions/<arquivo>.expected`; o `make test` compara as duas e roda cada programa no
Valgrind. Mais dois arquivos testam esta lista:

- `tests/unit/functions_test.c` chama as funções diretamente. Ele compara o algoritmo de Euclides com tentar
  todos os divisores, ordena todos os trios de números de 1 a 3, e confere que as partes de uma conta sempre
  somam a conta.
- `tests/wrong-inputs.sh` dá a cada programa uma entrada que ele não aceita, e espera o código de saída 1 e uma
  mensagem que diz o que digitar.

Uma falha imprime o programa e a diferença, ou o arquivo e a linha da conferência.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- Uma entrada errada encerra o programa, que não pergunta de novo.
- Cada número tem os limites que a mensagem dele dá, como de 1 a 10 panquecas e até 100 cochilos.
- `number_classification.c` tenta todos os divisores até a metade do número, o que custa $\Theta(n)$ passos
  para cada um.
- `reduce_fraction.c` não aceita números negativos.

## Além do enunciado

- **As chamadas, desenhadas.** `reduce_fraction.c` imprime cada chamada recursiva mais à direita do que a que a
  fez.
- **Testes de unidade com propriedades.** `tests/unit/functions_test.c` confere as funções com muitas
  entradas, e não só com a gravada.
- **Entrada conferida.** O [`input.h`](../input.h), que a [lista de structs](../structs/README.pt-BR.md) também
  usa, lê um valor, confere os limites dele e o devolve por um ponteiro, como fazem as funções da lista.
- **Um programa com as duas listas.** O [inventário](../../inventory/README.pt-BR.md) junta funções e structs
  atrás de um menu.

## Referências

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005.
- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009.

Veja as [referências da área](../../../../docs/references/algorithms-and-data-structures.md).
