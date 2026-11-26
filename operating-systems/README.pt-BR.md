[English](README.md) · **Português**

# Sistemas operacionais

Concorrência em C com threads POSIX: evitar um deadlock, o jantar dos filósofos, threads revezando a vez,
uma barreira e o barbeiro dorminhoco.

| | |
|---|---|
| Área | Sistemas operacionais |
| Linguagem e ferramentas | C (GNU C11), threads e semáforos POSIX, GCC |
| Roda em | `c-cpp` |

## Conteúdo

| Pasta | Programa | O que faz | Sincronização |
|---|---|---|---|
| [assignment-1](assignment-1/) | `deadlock.c` | duas threads que precisam das mesmas duas travas em ordem inversa, escritas para nunca esperarem uma pela outra para sempre | mutexes; `pthread_mutex_trylock`, soltando a primeira trava quando a segunda está ocupada |
| [assignment-2](assignment-2/) | `philosopher.c` | o jantar dos filósofos, para um número de filósofos lido da entrada, com quantos comeram e quantos comeram ao mesmo tempo | um semáforo por garfo e um que deixa no máximo n - 1 filósofos sentarem à mesa |
| | `trabalho2.c` | o jantar dos filósofos com cinco filósofos que pensam, ficam com fome e comem, para sempre, em cores | um semáforo por filósofo e um usado como mutex sobre os estados compartilhados |
| [assignment-3](assignment-3/) | `increment_with_mutex_variables.c` | três threads que revezam a vez somando 1 a um contador compartilhado, até 100 | um mutex e uma variável de condição |
| | `increment_with_mutex_semaphore.c` | o mesmo revezamento | um mutex pego com `pthread_mutex_trylock` quando é a vez da thread; o semáforo é iniciado e não é usado |
| [assignment-4](assignment-4/) | `trabalho4.c` | média iterativa unidimensional: cada valor vira a média dos vizinhos, rodada após rodada, com o vetor dividido entre threads | uma barreira entre as rodadas |
| [assignment-5](assignment-5/) | `trabalho5.c` | o barbeiro dorminhoco: clientes chegam, esperam numa cadeira ou vão embora quando as cadeiras estão cheias | semáforos para os clientes e o barbeiro, e um mutex |

Cada pasta de 2 a 5 também tem um texto curto (`trabalhoN.md`) com o comando para compilar e rodar.

## Como rodar

A pasta é um trabalho só: `run-each.sh` compila todos os programas com a biblioteca de threads em `build/`,
depois roda cada um três vezes e confere que toda execução termina, isto é, que nenhuma trava num deadlock.
`trabalho2.c` nunca termina sozinho; ele roda por dezesseis segundos e passa quando os cinco filósofos
comeram.

Em container, na raiz do repositório:

```sh
./run operating-systems test
```

Um programa à mão, nativo ou em `./run operating-systems shell`:

```sh
mkdir -p build
gcc -o build/trabalho5 assignment-5/trabalho5.c -lpthread && build/trabalho5 4 10     # 4 cadeiras, 10 clientes
gcc -o build/trabalho4 assignment-4/trabalho4.c -lpthread -lm && build/trabalho4 10 4 1000   # tamanho, threads, rodadas
printf '5\n' | ./build/philosopher                                                    # depois de compilá-lo do mesmo jeito
```

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` do gerenciador de pacotes | `sh run-each.sh` |
| macOS | Xcode Command Line Tools; `timeout` e `stdbuf` do GNU coreutils | `sh run-each.sh` |
| Windows | WSL, com os requisitos do Linux | `sh run-each.sh` |

Os comandos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows. O macOS não
implementa semáforos POSIX sem nome (`sem_init`), então os programas 2, 3 e 5 não devem funcionar lá de
forma nativa.

## Limitações

- `deadlock.c` termina com status 1, e os dois programas de incremento terminam por `exit(1)` quando o
  contador chega a 100, mesmo terminando como deveriam.
- `trabalho2.c` só para quando é interrompido.
- Vários programas compilam com avisos do compilador (`deadlock.c` 6, `trabalho5.c` 3).
- `run-each.sh` confere que os programas terminam, não o que imprimem.
- O `.gitignore` da pasta ignora todo arquivo sem extensão.
