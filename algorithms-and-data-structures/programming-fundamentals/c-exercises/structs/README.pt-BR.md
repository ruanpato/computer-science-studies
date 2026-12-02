[English](README.md) · **Português**

# Structs

Seis programas sobre registros: declará-los, passá-los e devolvê-los, guardá-los em vetores e pôr um dentro do
outro. Os dados falam de petiscos, iogurte, tapetes, livros atrasados e cinco bandas que não existem.

| | |
|---|---|
| Área | [Fundamentos de programação](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC e Make |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que pede | Sobre o que é |
|---|---|---|
| `segment_midpoint.c` | Lê dois pontos e imprime a distância entre eles e o ponto no meio do caminho. | declarar um registro, e devolver um de uma função |
| `recipe_scaling.c` | Lê uma receita e o número de convidados, e muda as quantidades de dois jeitos: numa cópia que é devolvida, e na própria receita. | um registro por valor e por ponteiro |
| `days_later.c` | Lê uma data e um número de dias, e imprime a data tantos dias depois. | um registro que uma função confere e outra muda |
| `favourite_bands.c` | Lê cinco bandas em ordem de preferência, cada uma com nome, gênero e número de integrantes, e as lista; depois mostra a banda de uma posição, as bandas de um gênero, e se um nome está na lista. | um vetor de registros, e funções que o percorrem |
| `rectangle_overlap.c` | Lê dois retângulos pelos cantos e imprime a parte que os dois cobrem, se houver. | um registro feito de registros |
| `library_fines.c` | Lê os empréstimos que voltaram, cada um com leitor, livro e duas datas, e imprime os dias de atraso e a multa de cada um, que nunca passa do preço do livro. | registros aninhados num vetor |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |
| Windows | WSL, com os requisitos do Linux | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada de exemplo, na pasta da área. O `tail` só esconde as
perguntas que o programa faz.

`segment_midpoint.c`:

```text
$ make -s build/c-exercises/structs/segment_midpoint && printf '0 0\n3 4\n' | build/c-exercises/structs/segment_midpoint | tail -n 2
Distance: 5.00
Put the snack table at (1.50, 2.00), 2.50 from both
```

`recipe_scaling.c`:

```text
$ make -s build/c-exercises/structs/recipe_scaling && printf 'Stone soup\n2\n100\n10\n1\n6\n' | build/c-exercises/structs/recipe_scaling | tail -n 3
What scaled() returned: Stone soup for 6, with 300.0 g of flour, 30.0 g of sugar and 3.0 eggs
The recipe after scaled(): Stone soup for 2, with 100.0 g of flour, 10.0 g of sugar and 1.0 eggs
The recipe after scale(): Stone soup for 6, with 300.0 g of flour, 30.0 g of sugar and 3.0 eggs
```

`days_later.c`:

```text
$ make -s build/c-exercises/structs/days_later && printf '28 2 2024\n366\n' | build/c-exercises/structs/days_later | tail -n 1
Opened on 2024-02-28, it lasts until 2025-02-28
```

`favourite_bands.c`:

```text
$ make -s build/c-exercises/structs/favourite_bands && build/c-exercises/structs/favourite_bands < tests/c-exercises/structs/favourite_bands.c.in | tail -n 13
1. The Segmentation Faults        Punk                    4
2. Accordion Emergency            Polka                   3
3. Null and the Pointers          Jazz                    5
4. Three Left Shoes               Polka                   6
5. The Off-by-Ones                Rock                    5
Which position do you want to see?
3. Null and the Pointers          Jazz                    5
Which genre do you want to see?
2. Accordion Emergency            Polka                   3
4. Three Left Shoes               Polka                   6
Bands that play polka: 2
Which band are you looking for?
The Off-by-Ones is number 5 in the list
```

`rectangle_overlap.c`:

```text
$ make -s build/c-exercises/structs/rectangle_overlap && printf '0\n0\n6\n4\n4\n2\n9\n7\n' | build/c-exercises/structs/rectangle_overlap | tail -n 2
Areas: 24 and 25
Disputed: from (4, 2) to (6, 4), area 4
```

`library_fines.c`:

```text
$ make -s build/c-exercises/structs/library_fines && build/c-exercises/structs/library_fines < tests/c-exercises/structs/library_fines.c.in | tail -n 5
Reader               Book                           Days late   Fine
Barnacle Bob         Knots for Beginners                    3      6
Countess Crumb       The Silent Biscuit                    31     30
Captain Oops         Fireproof Spells                       0      0
Total: 36 coins
```

## Conceitos

- **Registros.** Uma `struct` junta sob um nome valores que andam juntos, cada um no seu campo, e eles podem ter
  tipos diferentes. `loan.book.price` lê um campo de um registro dentro de um registro.
- **Cópias.** Atribuir, passar ou devolver uma struct copia todos os campos, vetores inclusive. `scaled()` muda
  a sua cópia e a devolve, e a receita de quem chamou fica como estava.
- **Endereços.** `scale(&recipe, guests)` muda a própria receita. `recipe->servings` é o campo `servings` do
  registro para o qual o ponteiro `recipe` aponta, o mesmo que `(*recipe).servings`.
- **Ponteiros `const`.** `print_recipe()` recebe `const struct recipe *`: nada é copiado, e o compilador recusa
  uma mudança.
- **Vetores de registros.** `favourite_bands.c` procura um nome ou um gênero percorrendo o vetor, o que custa
  $\Theta(n)$ comparações quando o nome não está lá.
- **Datas como números.** `library_fines.c` transforma cada data no número de dias desde o começo do ano 1.
  Depois de $p$ anos inteiros, isso é
  $365p + \lfloor p/4 \rfloor - \lfloor p/100 \rfloor + \lfloor p/400 \rfloor$, mais os dias do ano corrente, e
  uma subtração dá o atraso.

A explicação completa está em [Funções e registros](../../../notes/functions-and-records.pt-BR.md).

## Testes

Cada programa tem uma entrada em `tests/c-exercises/structs/<arquivo>.in` e a saída que ele dá em
`tests/c-exercises/structs/<arquivo>.expected`; o `make test` compara as duas e roda cada programa no Valgrind.
Mais três arquivos testam esta lista:

- `tests/unit/structs_test.c` anda de 1970 a 2400 um dia por vez e compara cada data com a que a `gmtime()` dá,
  e compara a parte comum de dois retângulos com a contagem de quadrados unitários.
- `tests/unit/library_fines_test.c` compara os números dos dias com a `gmtime()` nos mesmos anos, e confere
  empréstimos devolvidos antes, com atraso e com muito atraso.
- `tests/wrong-inputs.sh` dá a cada programa uma entrada que ele não aceita, como 29 de fevereiro de 2023, e
  espera o código de saída 1 e uma mensagem que diz o que digitar.

Uma falha imprime o programa e a diferença, ou o arquivo e a linha da conferência.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitações

- Uma entrada errada encerra o programa, que não pergunta de novo.
- Os textos têm até 30 caracteres, e até 20 para um gênero ou um leitor. Uma letra acentuada em UTF-8 conta
  como duas, então as colunas de uma tabela com uma delas ficam um espaço mais curtas.
- As datas vão de 1583 a 9999, no calendário gregoriano. `days_later.c` pode passar de 9999 ao somar dias.
- Os lados dos retângulos são números inteiros, paralelos aos eixos.
- `days_later.c` e `library_fines.c` têm cada um o seu registro de data, já que cada programa da lista é um
  arquivo só.

## Além do enunciado

- **Comparação com a biblioteca do C.** As datas são conferidas com a `gmtime()` em todos os dias de 1970 a
  2400; rode `make test`.
- **Entrada conferida.** O [`input.h`](../input.h), que a [lista de funções](../functions/README.pt-BR.md)
  também usa, recusa os textos que não cabem no campo em vez de cortá-los.
- **Um programa com as duas listas.** O [inventário](../../inventory/README.pt-BR.md) guarda um vetor de
  structs atrás de um menu, e o salva num arquivo.

## Referências

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005.
- LOPES, A.; GARCIA, G. Introdução à programação: 500 algoritmos resolvidos. Campus, 2002.

Veja as [referências da área](../../../../docs/references/algorithms-and-data-structures.md).
