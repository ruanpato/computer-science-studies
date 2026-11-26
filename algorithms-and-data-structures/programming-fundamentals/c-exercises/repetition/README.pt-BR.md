[English](README.md) · **Português**

# Repetição

Cinco programas feitos de laços: um laço contado, um laço que para num valor sentinela e laços que rodam até
uma condição mudar.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `factorial_table.c` | Lê quantos números vêm e depois cada um deles, e imprime o fatorial de cada um numa linha de tabela; um fatorial maior que 2<sup>32</sup> ganha uma mensagem no lugar. |
| `primes_in_range.c` | Procura os primos de 92 a 1477, mas imprime os quadrados de primos nesse intervalo (veja as limitações). |
| `letter_grades.c` | Lê um código e três notas de cada um de 75 alunos e imprime uma letra de A a D para a média de cada um. |
| `years_until_taller.c` | Conta os anos até o Zé, com 110 cm e crescendo 3 cm por ano, alcançar o Chico, com 150 cm e crescendo 2 cm por ano. |
| `mean_until_negative.c` | Lê números até aparecer um negativo e imprime a média dos outros. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`factorial_table.c`:

```text
$ make -s build/c-exercises/repetition/factorial_table && printf '3\n5\n10\n20\n' | build/c-exercises/repetition/factorial_table
---------------------------------------------------------
| 5|120|
---------------------------------------------------------
---------------------------------------------------------
|10|3628800|
---------------------------------------------------------
---------------------------------------------------------
|20!|Factorial exceeds the limit of long int or is negative|
---------------------------------------------------------
```

`primes_in_range.c` (não lê entrada):

```text
$ make -s build/c-exercises/repetition/primes_in_range && build/c-exercises/repetition/primes_in_range
121
169
289
361
529
841
961
1369
```

`letter_grades.c`:

```text
$ make -s build/c-exercises/repetition/letter_grades && build/c-exercises/repetition/letter_grades < tests/c-exercises/repetition/letter_grades.c.in | head -n 6
|Student number: 2001|
|Grade : D|
|Student number: 2002|
|Grade : C|
|Student number: 2003|
|Grade : B|
```

`years_until_taller.c` (não lê entrada):

```text
$ make -s build/c-exercises/repetition/years_until_taller && build/c-exercises/repetition/years_until_taller
It will take 40 years for Ze to be taller than Chico
```

`mean_until_negative.c`:

```text
$ make -s build/c-exercises/repetition/mean_until_negative && echo "4 5 6 -1" | build/c-exercises/repetition/mean_until_negative
Arithmetic mean: 5.00
```

## Conceitos

- **Laço contado.** O `while (count--)` roda `count` vezes, e o `count` vale 0 quando ele termina.
- **Sentinela.** Um laço lê até um valor que só marca o fim, e esse valor não é usado:

  ```c
  while (scanf("%lf", &value), value >= 0) {
      total += value;
      count++;
  }
  ```

- **Divisão por tentativa.** `primes_in_range.c` conta os divisores de cada número tentando todos os
  candidatos menores que ele, o que leva cerca de $n$ passos para o número $n$ e cerca de $\frac{N^2}{2}$ para
  o intervalo inteiro até $N$.

## Testes

Cada programa tem a saída gravada em `tests/c-exercises/repetition/<arquivo>.expected`, e os que leem entrada
a têm em `tests/c-exercises/repetition/<arquivo>.in`. O `make test` roda cada programa da área com a sua
entrada, compara a saída e roda os programas em C e C++ no Valgrind; o [README da
área](../../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `primes_in_range.c` conta os divisores menores que cada número, sem o próprio número, e imprime os números
  que têm dois deles. Esses são os quadrados de primos, então ele imprime 121, 169, 289, 361, 529, 841, 961 e
  1369 no lugar dos primos.
- `factorial_table.c` não imprime nada para o 0, e diz que 20! passa do limite de um `long int`, embora fique
  abaixo do limite do `long long` que ele usa: o limite dele é 2<sup>32</sup>.
- `years_until_taller.c` para quando as duas alturas ficam iguais, em 230 cm, e não quando o Zé fica mais
  alto.
- `mean_until_negative.c` imprime `-nan` quando o primeiro número é negativo.
- `letter_grades.c` sempre lê 75 alunos, e não imprime nada para uma média fora de 0 a 10.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
