[English](README.md) · **Português**

# Revezar a vez

Três threads somam 1 a um contador compartilhado, uma depois da outra numa ordem fixa, 0, 1, 2, 0, 1, 2…,
até ele chegar a 100. Dois programas fazem isso: um espera a sua vez tentando um mutex de novo e de novo, o
outro dorme numa variável de condição até outra thread acordá-lo.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), threads POSIX, GCC, Make, Valgrind (Helgrind), clang-format |
| Roda em | `c-cpp` |

## O que pede

Um contador dividido por três threads tem de ir de 1 a 100 com cada thread somando 1 na sua vez: a thread 0
escreve 1, a thread 1 escreve 2, a thread 2 escreve 3, a thread 0 escreve 4, e assim por diante. Só a
exclusão mútua não basta, porque ela impede duas threads de escreverem ao mesmo tempo mas não diz quem vem
depois; cada thread também tem de esperar a thread anterior escrever.

- três threads e um contador, protegido por um mutex;
- cada thread imprime o seu id e o valor que escreveu;
- as vezes seguem a ordem dos ids, e o programa para em 100;
- o `increment_with_mutex_semaphore.c` espera a vez com o `pthread_mutex_trylock`, e o
  `increment_with_mutex_variables.c` com uma variável de condição.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/taking-turns test     # compila, confere o formato e roda as conferências
./run operating-systems/taking-turns run      # roda a versão com variável de condição
./run operating-systems/taking-turns shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. No shell,
`build/increment_with_mutex_semaphore` roda a outra versão.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && build/increment_with_mutex_variables`, `build/increment_with_mutex_semaphore`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | `make && build/increment_with_mutex_variables`; a outra versão chama o `sem_init`, que o macOS não implementa |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ build/increment_with_mutex_variables
Thread 0 : global = 1
Thread 1 : global = 2
Thread 2 : global = 3
Thread 0 : global = 4
...
Thread 2 : global = 99
Thread 0 : global = 100
```

As duas versões imprimem as mesmas cem linhas, na mesma ordem, em toda execução.

## Conceitos

- **Seção crítica.** O `counter++` lê o contador, soma 1 e escreve de volta; duas threads fazendo isso ao
  mesmo tempo podem ler o mesmo valor, e um incremento se perde. O código entre pegar um mutex e soltá-lo
  roda em uma thread de cada vez.
- **Esperar a vez tentando.** No `increment_with_mutex_semaphore.c` uma thread pega o mutex com o
  `pthread_mutex_trylock`, olha de quem é a vez e o solta de novo se não for a sua; quando é, fica com o
  mutex, escreve e o solta. A thread nunca dorme, então mantém um núcleo ocupado enquanto espera.
- **Variável de condição.** No `increment_with_mutex_variables.c` uma thread cuja vez não chegou chama o
  `pthread_cond_wait`, que solta o mutex e dorme num passo só, e pega o mutex de volta antes de retornar. A
  thread confere a vez de novo num laço `while` depois de acordar, porque a thread acordada pelo
  `pthread_cond_signal` pode não ser a da vez; essa thread passa o sinal adiante antes de dormir de novo.

A explicação completa, com um diagrama das vezes, está em
[sincronizar threads](../notes/synchronisation.pt-BR.md#variáveis-de-condição).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build-increment_with_mutex_semaphore` e `build-increment_with_mutex_variables`: a compilação com
  `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não imprime nenhum aviso;
- `format`: os dois arquivos seguem o `.clang-format` do repositório;
- `increment-semaphore` e `increment-variables`: as cem linhas, na ordem delas, e o código de saída;
- `increment-semaphore-helgrind`: a versão com `pthread_mutex_trylock` no Helgrind, o detector de erros de
  threads do Valgrind, com o escalonamento justo, sem nenhuma possível condição de corrida.

```sh
./run operating-systems/taking-turns test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- Os dois programas terminam por `exit(1)` quando o contador chega a 100, mesmo terminando como deveriam.
- O `increment_with_mutex_semaphore.c` espera a sua vez num laço ocupado, e o semáforo que ele inicializa
  nunca é usado.
- O `increment_with_mutex_variables.c` sinaliza a variável de condição depois de soltar o mutex e acorda uma
  thread de cada vez, então uma vez pode levar alguns despertares até chegar à thread certa.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
