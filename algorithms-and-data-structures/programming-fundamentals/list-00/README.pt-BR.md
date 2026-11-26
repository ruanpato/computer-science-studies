[English](README.md) · **Português**

# Lista 0

Alguns dos exercícios anteriores escritos de novo com funções, recursão, uma struct e tabelas no terminal, e o
produto de um intervalo de primos calculado em Python.

| | |
|---|---|
| Área | [Fundamentos de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 e Python 3; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `factorial_table.c` | Lê quantos números vêm e depois cada um, e imprime uma linha de tabela com moldura com o fatorial dele, calculado por uma função recursiva; um número acima de 20 ganha uma mensagem. |
| `prime_product_expression.c` | Imprime os primos de 92 a 1478 ligados por `*`, como a expressão do produto deles. |
| `prime_product.py` | Calcula esse produto em Python, cujos inteiros não têm limite de tamanho, e o imprime. |
| `letter_grades.c` | Lê o número e a nota final de 75 alunos e imprime uma tabela com uma letra para cada um. |
| `empty_program.c` | Um programa vazio que devolve 0. |
| `mean_until_negative.c` | Lê inteiros até aparecer um negativo e imprime a média deles. |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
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
| Linux | `gcc`, `python3` e `make` do gerenciador de pacotes | `make build/list-00/factorial_table && build/list-00/factorial_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), e o Python 3 | `make build/list-00/factorial_table && build/list-00/factorial_table` |
| Windows | WSL, com os requisitos do Linux | `make build/list-00/factorial_table && build/list-00/factorial_table` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`factorial_table.c`:

```text
$ make -s build/list-00/factorial_table && printf '2\n5\n10\n' | build/list-00/factorial_table
How many numbers: Type number 1: |--------------------|
| Number | Factorial |
| 5      | 120       |
|-------------------|
Type number 2: |--------------------|
| Number | Factorial |
| 10     | 3628800   |
|-------------------|
```

`prime_product_expression.c` (não lê entrada):

```text
$ make -s build/list-00/prime_product_expression && build/list-00/prime_product_expression | cut -c 1-80
97*101*103*107*109*113*127*131*137*139*149*151*157*163*167*173*179*181*191*193*1
```

`prime_product.py` (não lê entrada):

```text
$ python3 list-00/prime_product.py | cut -c 1-80
38661760591139719569490109399460560097612006774084954125731626698743115809508849
```

`letter_grades.c`:

```text
$ make -s build/list-00/letter_grades && build/list-00/letter_grades < tests/list-00/letter_grades.c.in | tail -n 4
| 3074      | C        |
|----------------------|
| 3075      | C        |
|----------------------|
```

`empty_program.c` (não lê entrada):

```text
$ make -s build/list-00/empty_program && build/list-00/empty_program
```

`mean_until_negative.c`:

```text
$ make -s build/list-00/mean_until_negative && echo "4 5 6 -1" | build/list-00/mean_until_negative
5.000000
```

## Conceitos

- **Funções e recursão.** `factorial_table.c` calcula $n! = n \cdot (n-1)!$, com $0! = 1$, numa função que
  chama a si mesma:

  ```c
  unsigned long long int factorial(unsigned long long int n) {
      if (n >= 1)
          return n * factorial(n - 1);
      else
          return 1;
  }
  ```

  Um `unsigned long long` guarda até $2^{64} - 1$, então 20! é o maior fatorial que ele comporta.
- **Structs.** `letter_grades.c` guarda o número e a nota de cada aluno juntos numa `struct`.
- **Inteiros sem limite.** O produto dos primos de 92 a 1478 tem centenas de dígitos; os inteiros do Python
  crescem conforme a necessidade, então `prime_product.py` o imprime exato.

## Testes

Cada programa tem a saída gravada em `tests/list-00/<arquivo>.expected`, e os que leem entrada a têm em
`tests/list-00/<arquivo>.in`. O `make test` roda cada programa da área com a sua entrada, compara a saída e
roda os programas em C e C++ no Valgrind; o [README da área](../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `prime_product_expression.c` termina a expressão com `*1`, o produto com que começa e que nunca multiplica.
- Em `factorial_table.c` a borda de cima de cada linha tem um traço a mais que a de baixo.
- `letter_grades.c` dimensiona a coluna do número pelos dígitos do último aluno, e não do número mais longo, e
  sempre lê 75 alunos.
- `mean_until_negative.c` imprime `-nan` quando o primeiro número é negativo.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
