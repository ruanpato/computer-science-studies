[English](README.md) · **Português**

# Repetição com while

Oito programas escritos com laços `while`: uma série, duas pesquisas que resumem as respostas, uma folha de
pagamento e quatro desenhos em texto.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede |
|---|---|
| `series_sum.c` | Soma a série 1/1 + 3/2 + 5/3 + ... + 97/49 e imprime a soma. |
| `payroll_deductions.c` | Lê o código, as horas trabalhadas e os dependentes de 10 funcionários e imprime, para cada um, os descontos de INSS e de IR e o salário líquido. O salário bruto é R$ 12 por hora mais R$ 40 por dependente, e os descontos são 8,5% e 5% dele. |
| `audience_statistics.c` | Lê a idade, o identificador e a nota de 200 pessoas de uma plateia, e imprime quantas deram 10, a idade média, a parte que deu 5 ou menos e o identificador da mais velha. |
| `reading_survey.c` | Lê, para cada aluno, o ano escolar, os livros lidos e se ele gosta de escrever (1 ou 0), até um ano 0. Imprime os alunos do terceiro ano, o maior número de livros lidos por um aluno do quarto ano e a parte dos alunos do terceiro ano que não gostam de escrever. |
| `slash_pattern.c` | Desenha uma moldura de barras, sem entrada. |
| `asterisk_diamond.c` | Lê um tamanho e desenha um losango de asteriscos com essa largura. |
| `number_pyramid.c` | Lê um tamanho e desenha uma pirâmide cujas linhas contam para cima e para baixo, com um triângulo menor embaixo dela cujas linhas contam para cima. |
| `number_pyramid_of_nine.c` | A mesma pirâmide, com o tamanho fixo em 9. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. `head`, `tail` e `cut`
só encurtam saídas longas.

`series_sum.c` (não lê entrada):

```text
$ make -s build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum
S = 93.52
```

`payroll_deductions.c`:

```text
$ make -s build/c-exercises/repetition-while/payroll_deductions && build/c-exercises/repetition-while/payroll_deductions < tests/c-exercises/repetition-while/payroll_deductions.c.in | head -n 8
Code: 1:
|INSS: R$157.42|
|IR: R$92.60|
|Net salary: R$1601.98|
Code: 2:
|INSS: R$161.84|
|IR: R$95.20|
|Net salary: R$1646.96|
```

`audience_statistics.c`:

```text
$ make -s build/c-exercises/repetition-while/audience_statistics && build/c-exercises/repetition-while/audience_statistics < tests/c-exercises/repetition-while/audience_statistics.c.in
Scores of 10: 18
Average age of the audience, approximately: 42
Scores of 5 or less: 0%
ID of the oldest person: 59
```

`reading_survey.c`:

```text
$ make -s build/c-exercises/repetition-while/reading_survey && printf '3\n5 1\n4\n7 0\n3\n2 0\n0\n' | build/c-exercises/repetition-while/reading_survey
Pupils in the third year: 2
The most books read by a pupil in the fourth year: 7
Pupils in the third year who do not like writing, approximately: 50%
```

`slash_pattern.c` (não lê entrada):

```text
$ make -s build/c-exercises/repetition-while/slash_pattern && build/c-exercises/repetition-while/slash_pattern
+/\/\/\/\/\+
 |        |
+/\/\/\/\/\+
+/\/\/\/\/\+
 |        |
 |        |
 |        |
 |        |
 |        |
+/\/\/\/\/\+
```

`asterisk_diamond.c`:

```text
$ make -s build/c-exercises/repetition-while/asterisk_diamond && echo "4" | build/c-exercises/repetition-while/asterisk_diamond
   *
  **
 ***
****
 ***
  **
   *
```

`number_pyramid.c`:

```text
$ make -s build/c-exercises/repetition-while/number_pyramid && echo "4" | build/c-exercises/repetition-while/number_pyramid
      1
    1 2 1
  1 2 3 2 1
1 2 3 4 3 2 1
  1 2 3
    1 2
      1
```

`number_pyramid_of_nine.c` (não lê entrada):

```text
$ make -s build/c-exercises/repetition-while/number_pyramid_of_nine && build/c-exercises/repetition-while/number_pyramid_of_nine | head -n 4
                1
              1 2 1
            1 2 3 2 1
          1 2 3 4 3 2 1
```

## Conceitos

- **Laços aninhados para desenhos.** Cada linha de um desenho é uma volta do laço de fora; os laços de dentro
  imprimem os espaços e depois os caracteres daquela linha:

  ```c
  while (size--) {
      counter = 1;
      aux = count - size;
      while (counter <= size) {
          printf(" ");
          counter++;
      }
      while (aux--) {
          printf("*");
      }
      printf("\n");
  }
  ```

- **Acumuladores.** As pesquisas guardam contadores, somas e o maior valor visto, e os imprimem depois da
  última resposta.

## Testes

Cada programa tem a saída gravada em `tests/c-exercises/repetition-while/<arquivo>.expected`, e os que leem
entrada a têm em `tests/c-exercises/repetition-while/<arquivo>.in`. O `make test` roda cada programa da área
com a sua entrada, compara a saída e roda os programas em C e C++ no Valgrind; o [README da
área](../../README.pt-BR.md#como-rodar) descreve isso.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- `audience_statistics.c` calcula a parte das notas 5 ou menos com inteiros, como a contagem vezes 100 / 200 /
  200, que é a contagem vezes 0, então sempre imprime 0%.
- `reading_survey.c` imprime `-nan%` quando nenhum aluno é do terceiro ano.
- A folha de pagamento e a plateia sempre leem 10 funcionários e 200 pessoas.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.
