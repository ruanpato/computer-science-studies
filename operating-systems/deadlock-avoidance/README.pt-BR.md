[English](README.md) · **Português**

# Evitar um deadlock

Duas threads que precisam dos mesmos dois mutexes e os pedem em ordem inversa: a receita clássica de um
deadlock. Aqui cada thread solta o primeiro mutex antes de pedir o segundo, então as duas nunca esperam
uma pela outra para sempre.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), threads POSIX, GCC, Make, Valgrind (Helgrind), clang-format |
| Roda em | `c-cpp` |

## O que pede

Duas threads dividem duas travas. A primeira pega o `mutex1` e depois quer o `mutex2`; a segunda pega o
`mutex2` e depois quer o `mutex1`. Se cada uma consegue a primeira trava e fica esperando a outra, nenhuma
segue. O programa tem de deixar as duas threads pegarem as duas travas e terminarem.

- duas threads e dois mutexes, pegos em ordem inversa;
- cada thread diz qual mutex conseguiu;
- as duas threads terminam, e o main avisa quando cada uma retorna.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/deadlock-avoidance test     # compila, confere o formato e roda as conferências
./run operating-systems/deadlock-avoidance run      # roda o programa
./run operating-systems/deadlock-avoidance shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && build/deadlock`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) | `make && build/deadlock` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ build/deadlock
Thread ID124316791011008 got mutex1.
Thread ID124316782618304 got mutex2.
Thread ID124316782618304 got mutex1.
Thread ID124316791011008 got mutex2.
Thread ID124316791011008 returned
Thread ID124316782618304 returned
```

Os ids mudam de uma execução para outra, e a ordem das primeiras linhas também.

## Conceitos

- **Deadlock.** Um conjunto de threads está em deadlock quando cada uma espera algo que só outra delas pode
  dar. Ele precisa de quatro condições ao mesmo tempo: os recursos são de uso exclusivo, uma thread segura
  um enquanto espera outro, nada tira um recurso de uma thread e as esperas formam um ciclo.
- **Quebrar o segurar e esperar.** Cada thread daqui solta o primeiro mutex antes de pedir o segundo, então
  nenhuma thread segura um mutex enquanto espera o outro, e nenhum ciclo de esperas se forma.
- **`pthread_mutex_trylock`.** Pega o mutex se ele estiver livre e, se não estiver, retorna na hora com
  `EBUSY`, em vez de bloquear. As threads o chamam num laço até o segundo mutex ficar livre.

A explicação completa, com um diagrama das duas threads, está em
[sincronizar threads](../notes/synchronisation.pt-BR.md#deadlock).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build-deadlock`: a compilação com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não imprime nenhum aviso;
- `format`: o `deadlock.c` segue o `.clang-format` do repositório;
- `deadlock`: as linhas que o programa imprime, ordenadas e com os ids das threads trocados, e o código de
  saída; as duas threads imprimem em qualquer ordem, então a ordem não é conferida;
- `deadlock-helgrind`: no Helgrind, o detector de erros de threads do Valgrind, com o escalonamento justo,
  nenhuma thread destrava um mutex que não está travado.

```sh
./run operating-systems/deadlock-avoidance test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- O `main` retorna 1, mesmo com as duas threads terminando como deveriam.
- O segundo mutex é esperado num laço ocupado em volta do `pthread_mutex_trylock`, que mantém um núcleo
  ocupado.
- Uma thread nunca segura os dois mutexes ao mesmo tempo, então esse padrão não serve para um trabalho que
  precise dos dois juntos.
- Os ramos que imprimem "did not get" só rodam se o `pthread_mutex_lock` falhar, o que não acontece com
  esses mutexes.

## Créditos

- `deadlock.c`: The starter code came with the assignment.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
