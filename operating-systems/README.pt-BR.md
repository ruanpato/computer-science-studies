[English](README.md) · **Português**

# Sistemas operacionais

Concorrência em C com threads POSIX: evitar um deadlock, o jantar dos filósofos, threads revezando a vez,
uma barreira e o barbeiro dorminhoco. Cada pasta tem o nome do problema que os seus programas resolvem.

| | |
|---|---|
| Área | Sistemas operacionais |
| Linguagem e ferramentas | C (GNU C11), threads e semáforos POSIX, GCC, Valgrind (Helgrind e Memcheck), clang-format |
| Roda em | `c-cpp` |

## Conteúdo

| Pasta | Programa | O que faz | Sincronização |
|---|---|---|---|
| [deadlock-avoidance](deadlock-avoidance/) | `deadlock.c` | duas threads que precisam das mesmas duas travas em ordem inversa, escritas para nunca esperarem uma pela outra para sempre | mutexes; cada thread solta a primeira trava antes de tentar a segunda com `pthread_mutex_trylock` |
| [dining-philosophers](dining-philosophers/) | `philosopher.c` | o jantar dos filósofos, para um número de filósofos lido da entrada, cada um com um nome sorteado de uma lista de 101, com quantos comeram e quantos comeram ao mesmo tempo | um semáforo por garfo, um que deixa no máximo n - 1 filósofos sentarem à mesa e um mutex sobre os contadores |
| | `philosopher_states.c` | cinco filósofos que pensam, ficam com fome e comem, para sempre, em cores | um estado por filósofo, um mutex sobre os estados e um semáforo por filósofo, que um vizinho libera quando ele pode comer |
| [taking-turns](taking-turns/) | `increment_with_mutex_variables.c` | três threads que revezam a vez somando 1 a um contador compartilhado, até 100 | um mutex e uma variável de condição |
| | `increment_with_mutex_semaphore.c` | o mesmo revezamento | um mutex pego com `pthread_mutex_trylock` e mantido quando é a vez da thread; o semáforo é inicializado e não é usado |
| [iterative-averaging](iterative-averaging/) | `iterative_averaging.c` | média iterativa em uma dimensão: cada valor vira a média dos vizinhos, rodada após rodada, com o vetor dividido entre as threads | uma barreira entre as rodadas |
| [sleeping-barber](sleeping-barber/) | `sleeping_barber.c` | o barbeiro dorminhoco: clientes chegam, esperam numa cadeira ou vão embora quando as cadeiras estão cheias, e o programa imprime a espera média | semáforos para os clientes, o barbeiro e as cadeiras, e um mutex sobre o atendimento |

## Como rodar

A pasta é um trabalho só. Em contêiner, da raiz do repositório (veja o
[guia de execução](../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems test     # compila, confere o formato e compara o que cada programa imprime
./run operating-systems shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Um programa à mão, nesse shell ou
nativamente, nesta pasta:

```sh
mkdir -p build
# 4 cadeiras e 10 clientes
gcc -o build/sleeping_barber sleeping-barber/sleeping_barber.c -lpthread && build/sleeping_barber 4 10
# 10 casas, 4 threads e 1000 rodadas
gcc -o build/iterative_averaging iterative-averaging/iterative_averaging.c -lpthread -lm &&
    build/iterative_averaging 10 4 1000
# 5 filósofos
gcc -o build/philosopher dining-philosophers/philosopher.c -lpthread && printf '5\n' | build/philosopher
```

| Sistema | Requisitos | Compilar e rodar os testes |
|---|---|---|
| Linux | `gcc`, `valgrind` e `clang-format` do gerenciador de pacotes | `sh tests/run-tests.sh` |
| macOS | as ferramentas de linha de comando do Xcode; `timeout` e `stdbuf` do GNU coreutils | os comandos `gcc` acima |
| Windows | WSL, com os requisitos do Linux | `sh tests/run-tests.sh` |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows. O macOS não
implementa os semáforos POSIX sem nome (`sem_init`), então o jantar dos filósofos, o revezamento com
semáforo e o barbeiro dorminhoco não devem funcionar nele de forma nativa.

### Exemplo

```text
$ build/iterative_averaging 2 1 2
0.000000 , 0.250000 , 0.500000 , 1.000000 ,
```

## Testes

O `tests/run-tests.sh` compila cada programa com `gcc -std=gnu11 -Wall -Wextra -Wpedantic`, que não pode
imprimir nenhum aviso, confere o formato com o `clang-format`, roda cada programa e compara o que ele imprime
com `tests/expected/`. As threads imprimem em qualquer ordem, com ids e nomes que mudam de uma execução para
outra, então cada conferência guarda o que não muda:

- `deadlock`: as linhas ordenadas, com os ids das threads trocados, e o código de saída;
- `philosopher-5` e `philosopher-retry`: as linhas de cada filósofo sem os nomes, ordenadas, quantos
  comeram e se no máximo n / 2 comeram ao mesmo tempo; o segundo digita antes um número menor que 2;
- `increment-semaphore` e `increment-variables`: as cem linhas, que saem numa ordem fixa;
- `averaging-*`: as casas depois de uma, duas e mil rodadas, e a mensagem de argumentos faltando;
- `barber`, `barber-same-count` e `barber-one-argument`: quantos clientes sentaram ou foram embora, se todos
  que sentaram foram atendidos e se a contagem impressa dos que foram embora confere, e as mensagens de
  argumentos errados;
- `dining-forever`: dezesseis segundos do `philosopher_states`, depois dos quais os cinco têm de ter comido,
  e o registro, impresso com os estados travados, não pode mostrar dois vizinhos comendo ao mesmo tempo.

Quatro conferências rodam um programa no Helgrind, o detector de erros de threads do Valgrind, e contam o
que ele relata: os desbloqueios de um mutex que não estava travado no `deadlock.c`, e as possíveis
condições de corrida de cinco filósofos, do revezamento com semáforo e do barbeiro com quatro cadeiras e dez
clientes; duas delas usam o escalonamento justo, que intercala as threads. Uma conferência roda a média no
Memcheck e conta os erros dele, e uma compila o `philosopher.c` com o AddressSanitizer. Cada contagem tem de
ser 0.

O `sh tests/run-tests.sh --record` grava de novo os arquivos esperados depois de uma mudança intencional.

## Limitações

- O `deadlock.c` termina com código de saída 1, e os dois programas de incremento terminam por `exit(1)`
  quando o contador chega a 100, mesmo terminando como deveriam.
- O `philosopher_states.c` só para quando é interrompido.
- O `increment_with_mutex_semaphore.c` espera a sua vez num laço ocupado, e o
  `increment_with_mutex_variables.c` sinaliza a variável de condição depois de soltar o mutex.
- O `iterative_averaging.c` não confere os argumentos, então com zero threads o tamanho de uma fatia fica
  indefinido; e o main não espera as threads, que terminam depois da última barreira.
- O `philosopher.c` limpa a tela com `clear`, que imprime "TERM environment variable not set." quando o
  `TERM` está vazio; os testes o definem como `dumb`.
- O `sleeping_barber.c` guarda a soma das esperas num `time_t`, então cada espera é cortada em milissegundos
  inteiros, e ele recusa tantas cadeiras quanto clientes, ou mais.
- O ThreadSanitizer do GCC 14 para com "unexpected memory mapping" no contêiner sobre o WSL 2, então as
  condições de corrida são conferidas com o Helgrind.
- O `.gitignore` da pasta ignora todo arquivo sem extensão.

## Créditos

- `deadlock-avoidance/deadlock.c`: The starter code came with the assignment.
