[English](README.md) · **Português**

# Sistemas operacionais

Concorrência em C com threads POSIX: duas threads que evitam um deadlock, o jantar dos filósofos, threads
revezando a vez, uma conta iterativa mantida junta por uma barreira e o barbeiro dorminhoco. E dois
simuladores do que o sistema operacional decide sozinho: qual processo fica com a CPU, e qual página sai da
memória. E um pequeno shell, em que os processos, os pipes e os sinais são os de verdade. Cada pasta abaixo é um
trabalho, com o nome do problema que resolve, o seu README, o seu Makefile e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [deadlock-avoidance](deadlock-avoidance/README.pt-BR.md) | duas threads que pegam dois mutexes em ordem inversa sem esperar uma pela outra para sempre | `c-cpp` |
| [dining-philosophers](dining-philosophers/README.pt-BR.md) | o jantar dos filósofos duas vezes: com um semáforo por garfo e no máximo $n - 1$ à mesa, e com um estado por filósofo | `c-cpp` |
| [taking-turns](taking-turns/README.pt-BR.md) | três threads que somam a um contador numa ordem fixa, com `pthread_mutex_trylock` e com uma variável de condição | `c-cpp` |
| [iterative-averaging](iterative-averaging/README.pt-BR.md) | cada casa de um vetor vira a média das vizinhas, com o vetor dividido entre threads e uma barreira entre as iterações | `c-cpp` |
| [sleeping-barber](sleeping-barber/README.pt-BR.md) | um barbeiro que dorme até chegar um cliente, e clientes que esperam numa cadeira ou vão embora | `c-cpp` |
| [cpu-scheduling](cpu-scheduling/README.pt-BR.md) | um simulador de escalonamento da CPU com sete políticas, da ordem de chegada a uma fila multinível com envelhecimento, com gráficos de Gantt no terminal | `c-cpp` |
| [page-replacement](page-replacement/README.pt-BR.md) | um simulador de paginação por demanda com as substituições FIFO, LRU, ótima e do relógio, a taxa de faltas para cada número de quadros, a anomalia de Belady e o conjunto de trabalho | `c-cpp` |
| [unix-shell](unix-shell/README.pt-BR.md) | um pequeno shell com pipelines, redirecionamentos, variáveis e controle de jobs, comparado com o `sh` linha a linha, e um rastro que mostra cada `fork`, `dup2` e `waitpid` | `c-cpp` |

Da raiz do repositório:

```sh
./run operating-systems/dining-philosophers test       # compila, confere o formato e roda as conferências de um trabalho
./run operating-systems/sleeping-barber run 4 10       # roda um programa: 4 cadeiras e 10 clientes
./run operating-systems/cpu-scheduling demo            # toca uma sessão roteirizada do simulador de escalonamento
./run operating-systems/page-replacement demo          # o mesmo para o simulador de substituição de páginas
./run operating-systems/unix-shell run                 # abre o shell; exit ou Ctrl-D sai dele
./run --all test                                       # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Em cada pasta, `make` compila os
programas do trabalho e `make test` roda as conferências dele; o README de cada trabalho dá os comandos
nativos. As conferências de condições de corrida usam o Helgrind, porque o ThreadSanitizer do GCC 14 para
com "unexpected memory mapping" no contêiner sobre o WSL 2.

## Conceitos

| Texto | O que explica |
|---|---|
| [Sincronizar threads](notes/synchronisation.pt-BR.md) | condições de corrida e mutexes, as quatro condições de um deadlock, semáforos, variáveis de condição e barreiras, com um diagrama para cada problema desta área |
| [Escalonamento da CPU](notes/cpu-scheduling.pt-BR.md) | rajadas e a fila de prontos, os tempos de espera, de retorno e de resposta, e as políticas clássicas resolvidas à mão sobre uma carga |
| [Memória virtual e substituição de páginas](notes/page-replacement.pt-BR.md) | páginas, quadros e faltas, as quatro políticas resolvidas à mão sobre uma sequência, por que mais quadros podem ser mais faltas, e o conjunto de trabalho |
| [Processos, descritores e pipes](notes/processes-and-descriptors.pt-BR.md) | como um shell começa programas, o que cada filho herda, por que um pipeline pode não terminar nunca, os zumbis, e quem recebe o Ctrl-C |

Os livros e manuais estão nas [referências de sistemas operacionais](../docs/references/operating-systems.md).
