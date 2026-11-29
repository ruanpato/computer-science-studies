[English](README.md) · **Português**

# O jantar dos filósofos

Filósofos sentam em volta de uma mesa com um garfo entre cada par de vizinhos, e um filósofo precisa dos
dois garfos ao seu lado para comer. Dois programas resolvem o problema de dois jeitos: um com um semáforo
por garfo e um limite de quantos podem sentar à mesa, o outro com um estado por filósofo que só um vizinho
pode mudar para "comendo".

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), threads e semáforos POSIX, GCC, Make, Valgrind (Helgrind), AddressSanitizer, clang-format |
| Roda em | `c-cpp` |

## O que pede

$n$ filósofos alternam entre pensar e comer. Entre cada dois deles fica um garfo, então há $n$ garfos, e um
filósofo só come segurando o garfo da esquerda e o da direita. Se todos pegam o garfo da esquerda no mesmo
instante, todos esperam o da direita para sempre. Os programas têm de deixar os filósofos comerem sem esse
deadlock e sem dois vizinhos comendo ao mesmo tempo.

- `philosopher.c`: lê o número de filósofos, de 2 a 101, dá a cada um um nome sorteado de uma lista de 101
  filósofos, deixa cada um pensar e comer uma vez e imprime quantos comeram e o máximo que comeu ao mesmo
  tempo;
- `philosopher_states.c`: cinco filósofos que pensam, ficam com fome e comem para sempre, com cada estado
  na sua cor.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/dining-philosophers test     # compila, confere o formato e roda as conferências
./run operating-systems/dining-philosophers run      # roda o philosopher.c, que pede o número
./run operating-systems/dining-philosophers shell    # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. No shell, `build/philosopher_states`
roda o segundo programa até o Ctrl+C.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind`, `clang-format` e o GNU coreutils para os testes | `make && build/philosopher`, `build/philosopher_states`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | não deve funcionar: o macOS não implementa os semáforos POSIX sem nome (`sem_init`) |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ printf '3\n' | build/philosopher
Please type the amount of philosophers:
-> [THINKING] - {0} Max Stirner IS THINKING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {0} Max Stirner IS EATING
[THINKING] - {1} Jaegwon Kim IS THINKING
[FINISHED] # {0} Max Stirner HAS FINISHED EATING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {1} Jaegwon Kim IS EATING
[THINKING] - {2} Antony Flew IS THINKING
[FINISHED] # {1} Jaegwon Kim HAS FINISHED EATING
[INFO]     ! PHILOSOPHERS EATING: 1
[EATING]   @ {2} Antony Flew IS EATING
[FINISHED] # {2} Antony Flew HAS FINISHED EATING

[INFO]     ! PHILOSOPHERS ALREADY EAT: 3
[INFO]     ! PHILOSOPHERS EATING AT SAME TIME: 1
```

Os primeiros segundos do `build/philosopher_states`, sem as cores:

```text
Philosopher 1 is thinking
...
Philosopher 5 is thinking
Philosopher 1 is hungry
Philosopher 1 picks up forks 1 and 2
Philosopher 1 is eating
Philosopher 3 is hungry
Philosopher 3 picks up forks 3 and 4
Philosopher 3 is eating
Philosopher 4 is hungry
Philosopher 2 is hungry
Philosopher 5 is hungry
Philosopher 1 puts down forks 1 and 2
Philosopher 1 is thinking
```

Os nomes, e a ordem em que os filósofos comem, mudam de uma execução para outra.

## Conceitos

- **Um semáforo por garfo.** Um semáforo guarda uma contagem: o `sem_wait` tira uma unidade, bloqueando
  enquanto a contagem é 0, e o `sem_post` devolve uma. Um garfo é um semáforo que começa em 1, então só um
  filósofo pode segurá-lo.
- **No máximo $n - 1$ à mesa.** No `philosopher.c`, o semáforo `desk` começa em $n - 1$, e um filósofo tira
  uma unidade dele antes de pegar os garfos. Com sempre um lugar vazio, as esperas por garfos não fecham um
  ciclo em volta da mesa, então sempre há um filósofo que consegue os dois garfos.
- **Um estado por filósofo.** No `philosopher_states.c`, um filósofo com fome só come se nenhum vizinho
  estiver comendo; senão espera no seu próprio semáforo, que um vizinho libera quando larga os garfos e vê
  que o faminto já pode comer. Os estados só são lidos e mudados com o mutex `table` travado.

A explicação completa, com um diagrama de cada solução, está em
[sincronizar threads](../notes/synchronisation.pt-BR.md#o-jantar-dos-filósofos).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build-philosopher` e `build-philosopher_states`: a compilação com `gcc -std=gnu11 -Wall -Wextra
  -Wpedantic` não imprime nenhum aviso;
- `format`: os dois arquivos seguem o `.clang-format` do repositório;
- `philosopher-5` e `philosopher-retry`: as linhas de cada filósofo sem os nomes, ordenadas, quantos
  comeram e se no máximo $\lfloor n / 2 \rfloor$ comeram ao mesmo tempo; a segunda conferência digita antes
  1, que é pedido de novo;
- `philosopher-helgrind`: cinco filósofos no Helgrind, o detector de erros de threads do Valgrind, sem
  nenhuma possível condição de corrida;
- `philosopher-asan`: o `philosopher.c` compilado com o AddressSanitizer e o UndefinedBehaviorSanitizer, que
  não podem relatar nada enquanto os nomes são embaralhados;
- `dining-forever`: dezesseis segundos do `philosopher_states`, depois dos quais os cinco têm de ter comido,
  e o registro, impresso com os estados travados, nunca pode mostrar dois vizinhos comendo ao mesmo tempo.

```sh
./run operating-systems/dining-philosophers test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- No `philosopher.c` cada filósofo pensa e come uma vez só.
- O `philosopher.c` limpa a tela com `clear`, que imprime "TERM environment variable not set." quando o
  `TERM` está vazio; os testes o definem como `dumb`.
- O `philosopher_states.c` só para quando é interrompido.
- Nada no `philosopher_states.c` impede um filósofo de ficar com fome por muito tempo enquanto os dois
  vizinhos comem um depois do outro.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
