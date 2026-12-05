[English](README.md) · **Português**

# Soluções do URI Online Judge em C

27 soluções em C para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o nome do número do seu problema, e um script compila cada solução e a roda nas
entradas guardadas ao lado.

| | |
|---|---|
| Área | [Programação competitiva](../../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make, clang-format e Valgrind |
| Roda em | `c-cpp` |

## O que pede

Um problema de juiz online descreve uma tarefa, o formato da entrada e o formato exato da saída. O juiz roda a
solução em entradas que mantém escondidas e a aceita quando cada saída é a esperada, byte a byte. O texto de
cada problema está no site do juiz, ligado ao número dele na tabela abaixo.

- Ler a entrada no formato que o problema dá, que pode ser um caso, uma contagem de casos ou casos até o fim
  da entrada.
- Imprimir exatamente o que o problema pede, com as palavras, os espaços e o número de casas decimais dele.
- Responder dentro do limite de tempo do juiz.

### Arquivos

- `<problema>.c`: a solução do problema com aquele número. Dois nomes têm uma palavra depois do número:
  `1050DDD.c` e `1052Month.c`.
- `in/<problema>in<n>`: uma entrada do problema, numerada a partir de 0.
- `out/<problema>out<n>`: a saída gravada para a entrada de mesmo número. Um problema que não lê nada tem
  saída e não tem entrada.
- `known-warnings.txt` e `known-memory-errors.txt`: os arquivos que podem compilar com avisos e os problemas
  que podem falhar no Valgrind; os dois estão vazios.

O número é o que o juiz dá ao problema, então o mesmo problema tem o mesmo número em todas as linguagens dos
[trabalhos do URI Online Judge](../README.pt-BR.md) e no [índice de
técnicas](../../techniques/README.pt-BR.md).

### Os problemas

O nome é o que está escrito no comentário da solução e não foi conferido no site do juiz; "O que a solução
faz" foi lido no código. As duas últimas colunas contam as entradas e as saídas gravadas.

| Problema | Arquivo | Nome | O que a solução faz | Técnica | Entradas | Saídas |
|---|---|---|---|---|---|---|
| [1024](https://judge.beecrowd.com/en/problems/view/1024) | [`1024.c`](1024.c) |  | codifica cada linha em três passos: desloca as letras em 3, inverte e volta a segunda metade em 1 | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 1 | 1 |
| [1050](https://judge.beecrowd.com/en/problems/view/1050) | [`1050DDD.c`](1050DDD.c) | DDD | a cidade de um código de área do Brasil, de uma lista de oito | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1052](https://judge.beecrowd.com/en/problems/view/1052) | [`1052Month.c`](1052Month.c) | Month | o nome de um mês pelo número | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1059](https://judge.beecrowd.com/en/problems/view/1059) | [`1059.c`](1059.c) | Even Numbers | os números pares de 2 a 100; não lê nada | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 0 | 1 |
| [1064](https://judge.beecrowd.com/en/problems/view/1064) | [`1064.c`](1064.c) | Positives and Average | conta os positivos entre seis números e tira a média deles | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1065](https://judge.beecrowd.com/en/problems/view/1065) | [`1065.c`](1065.c) | Even Between Five Numbers | conta os pares entre cinco números | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1067](https://judge.beecrowd.com/en/problems/view/1067) | [`1067.c`](1067.c) | Odd Numbers | os números ímpares de 1 a $N$ | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1078](https://judge.beecrowd.com/en/problems/view/1078) | [`1078.c`](1078.c) | Multiplication Table | a tabuada de $N$, de 1 a 10 | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1115](https://judge.beecrowd.com/en/problems/view/1115) | [`1115.c`](1115.c) | S Sequence | soma $1/1 + 1/2 + \dots + 1/100$; não lê nada | [Matemática: sequências, fórmulas e contagem](../../techniques/README.pt-BR.md#matemática-sequências-fórmulas-e-contagem) | 0 | 1 |
| [1145](https://judge.beecrowd.com/en/problems/view/1145) | [`1145.c`](1145.c) | Logical Sequence 2 | os números de 1 a $N$, $K$ por linha | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1150](https://judge.beecrowd.com/en/problems/view/1150) | [`1150.c`](1150.c) | Exceeding Z | quantos inteiros, a partir de $X$, a soma leva para passar de $Z$ | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [1151](https://judge.beecrowd.com/en/problems/view/1151) | [`1151.c`](1151.c) | Easy Fibonacci | os primeiros $N$ números de Fibonacci | [Matemática: sequências, fórmulas e contagem](../../techniques/README.pt-BR.md#matemática-sequências-fórmulas-e-contagem) | 1 | 1 |
| [1153](https://judge.beecrowd.com/en/problems/view/1153) | [`1153.c`](1153.c) | Simple Factorial | o fatorial de $N$ | [Matemática: sequências, fórmulas e contagem](../../techniques/README.pt-BR.md#matemática-sequências-fórmulas-e-contagem) | 1 | 1 |
| [1165](https://judge.beecrowd.com/en/problems/view/1165) | [`1165.c`](1165.c) | Prime Number | se cada número é primo, contando os divisores | [Teoria dos números](../../techniques/README.pt-BR.md#teoria-dos-números) | 1 | 1 |
| [1234](https://judge.beecrowd.com/en/problems/view/1234) | [`1234.c`](1234.c) |  | alterna maiúsculas e minúsculas, letra a letra, em cada linha | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 1 | 1 |
| [1235](https://judge.beecrowd.com/en/problems/view/1235) | [`1235.c`](1235.c) |  | inverte cada metade de cada linha | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 1 | 1 |
| [1238](https://judge.beecrowd.com/en/problems/view/1238) | [`1238.c`](1238.c) |  | intercala os caracteres de duas cadeias | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 1 | 1 |
| [1239](https://judge.beecrowd.com/en/problems/view/1239) | [`1239.c`](1239.c) |  | troca pares de `_` e `*` pelas tags HTML `<i>` e `<b>` | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 3 | 3 |
| [1241](https://judge.beecrowd.com/en/problems/view/1241) | [`1241.c`](1241.c) |  | se o segundo número é sufixo do primeiro | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 2 | 2 |
| [1272](https://judge.beecrowd.com/en/problems/view/1272) | [`1272.c`](1272.c) |  | a primeira letra de cada palavra de uma linha | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 3 | 3 |
| [1437](https://judge.beecrowd.com/en/problems/view/1437) | [`1437.c`](1437.c) |  | a direção depois de uma sequência de giros à direita e à esquerda, partindo do norte | [Simulação](../../techniques/README.pt-BR.md#simulação) | 3 | 3 |
| [1930](https://judge.beecrowd.com/en/problems/view/1930) | [`1930.c`](1930.c) |  | soma quatro números e subtrai 3 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1987](https://judge.beecrowd.com/en/problems/view/1987) | [`1987.c`](1987.c) |  | a soma dos dígitos de um número e se ele é múltiplo de 3 | [Teoria dos números](../../techniques/README.pt-BR.md#teoria-dos-números) | 1 | 1 |
| [2242](https://judge.beecrowd.com/en/problems/view/2242) | [`2242.c`](2242.c) |  | se as vogais de uma palavra se leem igual nos dois sentidos | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 4 | 4 |
| [2252](https://judge.beecrowd.com/en/problems/view/2252) | [`2252.c`](2252.c) |  | as posições dos $N$ maiores de dez números, do maior para o menor | [Ordenação e seleção](../../techniques/README.pt-BR.md#ordenação-e-seleção) | 4 | 4 |
| [2766](https://judge.beecrowd.com/en/problems/view/2766) | [`2766.c`](2766.c) |  | o 3º, o 7º e o 9º de dez nomes | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 1 | 1 |
| [2808](https://judge.beecrowd.com/en/problems/view/2808) | [`2808.c`](2808.c) |  | se um movimento de uma casa do tabuleiro de xadrez para outra é um movimento de cavalo | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |

- A 1115 soma $1/1 + 1/2 + \dots + 1/100$; o número no nome do arquivo não foi conferido no juiz.
- A 1153 também imprime cada fator antes do fatorial.
- `in/1120in0` e `in/2004in0` são entradas de problemas que não têm solução nesta pasta; a checagem as lista
  como observações.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras que ela imprime ficam em
português quando o problema é em português; os nomes no código estão em inglês.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../../docs/running.md) explica a primeira configuração):

```sh
./run competitive-programming/uri-online-judge/c test     # compila cada solução e a roda nas suas entradas
./run competitive-programming/uri-online-judge/c shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com uma das suas entradas: `make build/2808 && build/2808 < in/2808in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Com entradas escritas para este README, nesta pasta:

```text
$ make -s build/2808 build/1987
$ printf 'a1 b3\n' | build/2808
VALIDO
$ printf 'c3 c5\n' | build/2808
INVALIDO
$ printf '4 1236\n3 1001\n' | build/1987
12 sim
2 nao
```

## Conceitos

As soluções usam poucas ideias, muitas vezes: ler a entrada no formato que o problema dá, imprimir números com
um número fixo de casas decimais, dividir um valor com a divisão inteira e o resto, e testar a solução em
entradas próprias antes de enviá-la. O [índice de técnicas](../../techniques/README.pt-BR.md) agrupa as
soluções por técnica.

A explicação completa está em [Resolver problemas de juiz](../../notes/judge-problems.pt-BR.md).

## Testes

O [`../check-solutions.sh`](../check-solutions.sh) compila cada solução e a roda em cada entrada do seu
problema. Um caso com saída gravada passa quando a solução imprime essa saída; um caso sem saída gravada passa
quando a solução termina sem erro. Quando o Valgrind está instalado, cada caso também roda nele, com a
checagem de vazamentos. O script imprime uma linha por solução e um resumo:

```text
== c
ok      1024.c: built; ran on 1 input, 1 recorded output matched
ok      1050DDD.c: built; ran on 1 input, 1 recorded output matched
...
ok      2808.c: built; ran on 2 inputs, 2 recorded outputs matched
note    in/1120in0: an input of problem 1120, which has no solution here
note    in/2004in0: an input of problem 2004, which has no solution here
c: 27 of 27 solutions built, 27 ran on 43 cases, 0 failed.
```

Uma linha que começa com `FAILED` dá a solução e o caso, e mostra a diferença entre a saída gravada e o que a
solução imprimiu; uma linha que começa com `note` é uma entrada sem solução aqui.

```sh
./run competitive-programming/uri-online-judge/c test
```

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- Os links apontam para as páginas dos problemas no beecrowd; foram escritos a partir do número de cada
  problema e não foram abertos um a um.
- A maior parte das soluções lê com `scanf` e não confere o que ele devolve, então uma entrada noutro formato
  que o do problema dá resultados sem sentido.

## Referências

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. Veja as [referências de programação
  competitiva](../../../docs/references/competitive-programming.md).
