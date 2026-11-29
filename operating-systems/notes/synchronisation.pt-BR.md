[English](synchronisation.md) · **Português**

# Sincronizar threads

As threads de um processo dividem a memória dele, então podem trabalhar nos mesmos dados ao mesmo tempo, e
é assim também que os estragam. Este texto explica as ferramentas que mantêm os dados compartilhados certos
e as threads andando: exclusão mútua, semáforos, variáveis de condição e barreiras, e o deadlock em que as
esperas podem cair. Cada ideia vem com um dos problemas clássicos, resolvido por um programa desta área.

**Antes de ler:** C, ponteiros e o que é uma thread: uma sequência de instruções com a sua própria pilha,
que roda dentro de um processo e divide as variáveis globais e o heap do processo com as outras threads.
**Neste repositório:** [evitar um deadlock](../deadlock-avoidance/README.pt-BR.md),
[o jantar dos filósofos](../dining-philosophers/README.pt-BR.md), [revezar a vez](../taking-turns/README.pt-BR.md),
[média iterativa](../iterative-averaging/README.pt-BR.md) e [o barbeiro dorminhoco](../sleeping-barber/README.pt-BR.md).

## Condições de corrida e exclusão mútua

O `counter++` parece um passo só, mas são três: ler o contador num registrador, somar 1 e escrever de volta.
O escalonador pode parar uma thread entre quaisquer dois deles e rodar outra. Quando o resultado depende de
como as threads se intercalaram, o programa tem uma **condição de corrida**.

### Exemplo resolvido

Duas threads somam 1 a um contador que vale 5:

| Passo | Thread A | Thread B | counter |
|---|---|---|---|
| 1 | lê 5 | | 5 |
| 2 | | lê 5 | 5 |
| 3 | escreve 6 | | 6 |
| 4 | | escreve 6 | 6 |

Rodaram dois incrementos e o contador subiu um.

### Exclusão mútua

A parte do código que mexe nos dados compartilhados é uma **seção crítica**, e a correção é deixar só uma
thread por vez rodá-la. Um **mutex** (trava de exclusão mútua) faz isso: o `pthread_mutex_lock` o pega, e
bloqueia enquanto outra thread o segura; o `pthread_mutex_unlock` o solta. O `pthread_mutex_trylock` o pega
se estiver livre e, se não estiver, retorna `EBUSY` na hora.

```c
pthread_mutex_lock(&lock);
counter++; // só uma thread por vez chega aqui
pthread_mutex_unlock(&lock);
```

Um mutex garante que duas threads nunca rodam a seção crítica juntas; não diz em que ordem elas a rodam.
[Revezar a vez](#variáveis-de-condição) precisa das duas coisas.

### No código

O `philosopher.c` protege os seus três contadores com o mutex `counters`, e o `philosopher_states.c`
protege os estados dos cinco filósofos com o mutex `table`. Os testes rodam os programas no Helgrind, o
detector de erros de threads do Valgrind, que relata uma "possible data race" quando duas threads mexem na
mesma memória sem uma trava em comum.

## Deadlock

Um conjunto de threads está em **deadlock** quando cada uma delas espera algo que só outra thread do conjunto
pode dar, então nenhuma delas segue nunca. Quatro condições têm de valer ao mesmo tempo:

1. **exclusão mútua**: um recurso fica com uma thread por vez;
2. **segurar e esperar**: uma thread segura um recurso enquanto espera outro;
3. **sem preempção**: um recurso nunca é tirado de uma thread; a thread é que tem de soltá-lo;
4. **espera circular**: as esperas formam um ciclo, $T_1$ espera $T_2$, que espera … $T_1$.

Tirar qualquer uma delas torna o deadlock impossível.

### Exemplo resolvido

Duas threads e dois mutexes, pegos em ordem inversa. Se cada uma consegue o seu primeiro mutex antes de a
outra pedi-lo, as esperas formam um ciclo:

```mermaid
flowchart LR
    T1([thread 1]) -- segura --> M1[mutex1]
    T1 -. espera .-> M2[mutex2]
    T2([thread 2]) -- segura --> M2
    T2 -. espera .-> M1
```

### No código

O [`deadlock.c`](../deadlock-avoidance/deadlock.c) tira o segurar e esperar: cada thread solta o primeiro
mutex antes de pedir o segundo, e pede com o `pthread_mutex_trylock` num laço, então nunca segura um mutex
enquanto espera o outro.

```mermaid
sequenceDiagram
    participant T1 as thread 1
    participant M1 as mutex1
    participant M2 as mutex2
    participant T2 as thread 2
    T1->>M1: lock
    T2->>M2: lock
    T1->>M1: unlock
    T2->>M2: unlock
    T1->>M2: trylock, até estar livre
    T2->>M1: trylock, até estar livre
    T1->>M2: unlock
    T2->>M1: unlock
```

A outra correção comum tira a espera circular: toda thread pega os mutexes na mesma ordem global, `mutex1`
antes do `mutex2`, e aí um ciclo não se forma.

## Semáforos

Um **semáforo** é um contador que nunca fica abaixo de zero, com duas operações:

- `sem_wait` (também chamada P, ou down): se a contagem está acima de 0, tira 1 e segue; se está em 0,
  bloqueia até outra thread liberar;
- `sem_post` (também chamada V, ou up): soma 1 e acorda uma thread bloqueada no `sem_wait`, se houver.

O que um semáforo significa depende do valor inicial:

| Começa em | Usado como | Nesta área |
|---|---|---|
| 1 | uma trava: uma thread por vez | cada garfo do `philosopher.c`, o `seats_lock` do barbeiro |
| 0 | um sinal: uma thread espera até outra dizer que ela pode seguir | o `may_eat` do `philosopher_states.c`, o `customer_ready` e o `barber_ready` do barbeiro |
| $k$ | $k$ unidades de um recurso | o `desk` do `philosopher.c`, que começa em $n - 1$ |

Um mutex tem de ser solto pela thread que o pegou; um semáforo pode ser liberado por qualquer thread, e é
isso que o faz servir de sinal de uma thread para outra.

## O jantar dos filósofos

$n$ filósofos sentam em volta de uma mesa com um garfo entre cada dois deles, e cada um precisa dos dois
garfos ao seu lado para comer. Se cada garfo é uma trava e cada filósofo pega primeiro o garfo da esquerda,
todos podem pegar o da esquerda no mesmo instante e esperar o da direita para sempre: a espera circular de
um deadlock, em volta da mesa.

### No máximo n − 1 à mesa

O [`philosopher.c`](../dining-philosophers/philosopher.c) faz de cada garfo um semáforo que começa em 1 e
acrescenta um semáforo `desk` que começa em $n - 1$: um filósofo espera no `desk` antes de pegar os garfos e
o libera depois de largá-los. Com no máximo $n - 1$ filósofos buscando $n$ garfos, um deles sempre acha os
dois garfos livres, então as esperas não fecham o ciclo.

```mermaid
sequenceDiagram
    participant P as filósofo i
    participant D as desk (começa em n − 1)
    participant L as garfo i
    participant R as garfo i + 1
    P->>D: sem_wait: senta
    P->>L: sem_wait
    P->>R: sem_wait
    Note over P: come
    P->>D: sem_post: levanta
    P->>R: sem_post
    P->>L: sem_post
```

### Um estado por filósofo

O [`philosopher_states.c`](../dining-philosophers/philosopher_states.c) nunca trava os garfos um a um. Cada
filósofo tem um estado, pensando, com fome ou comendo, lido e mudado só com o mutex `table` travado, e um
semáforo seu que começa em 0. Um filósofo com fome só come se nenhum vizinho estiver comendo; se um estiver,
ele espera no próprio semáforo, e o vizinho que larga os garfos olha os dois lados e libera o semáforo de um
filósofo com fome que já pode comer.

```mermaid
sequenceDiagram
    participant P as filósofo 2
    participant T as table (mutex)
    participant S as may_eat[2]
    participant N as filósofo 1
    P->>T: lock, estado = com fome
    Note over P,T: o filósofo 1 está comendo: ainda não
    P->>T: unlock
    P->>S: sem_wait: dorme
    N->>T: lock, estado = pensando
    N->>T: o filósofo 2 está com fome e os vizinhos dele não comem
    N->>S: estado de 2 = comendo, sem_post
    N->>T: unlock
    S-->>P: acorda e come
```

Os dois garfos são pegos num passo só, sob o mutex, então nenhum filósofo segura um garfo enquanto espera o
outro: o segurar e esperar some.

## Variáveis de condição

Um mutex mantém duas threads separadas; muitas vezes uma thread também tem de esperar os dados
compartilhados chegarem a um estado, como "é a minha vez". Girar no mutex até isso acontecer mantém um núcleo
ocupado. Uma **variável de condição** deixa a thread dormir até outra thread dizer que o estado pode ter
mudado:

- o `pthread_cond_wait(&cv, &lock)` solta o `lock` e põe a thread para dormir num passo só, e pega o `lock`
  de volta antes de retornar;
- o `pthread_cond_signal(&cv)` acorda uma thread que dorme na `cv`, e o `pthread_cond_broadcast(&cv)` acorda
  todas.

A condição é sempre conferida de novo num laço `while` depois de acordar: a thread acordada pode não ser
aquela cuja condição agora vale, e uma espera também pode retornar sem sinal.

```c
pthread_mutex_lock(&lock);
while (!my_turn())
    pthread_cond_wait(&cv, &lock);
// é a minha vez, e a trava está comigo
pthread_mutex_unlock(&lock);
```

### Revezar a vez

Em [revezar a vez](../taking-turns/README.pt-BR.md) três threads somam 1 a um contador na ordem 0, 1, 2, 0,
…; a thread $i$ pode escrever quando `(previous_thread + 1) % 3 == i`. O
[`increment_with_mutex_variables.c`](../taking-turns/increment_with_mutex_variables.c) usa uma variável de
condição e o `pthread_cond_signal`, que acorda uma thread, talvez a errada; uma thread acordada fora da vez
sinaliza de novo antes de voltar a dormir, então o despertar segue adiante até chegar à thread certa.

```mermaid
sequenceDiagram
    participant T0 as thread 0
    participant T1 as thread 1
    participant T2 as thread 2
    Note over T1,T2: esperando na variável de condição
    T0->>T0: counter = 1, previous = 0
    T0-->>T2: signal
    T2->>T2: não é a minha vez
    T2-->>T1: signal
    T1->>T1: counter = 2, previous = 1
    T1-->>T2: signal
    T2->>T2: counter = 3, previous = 2
```

O [`increment_with_mutex_semaphore.c`](../taking-turns/increment_with_mutex_semaphore.c) faz o mesmo sem
dormir: tenta o mutex com o `pthread_mutex_trylock`, olha a vez e solta o mutex de novo quando não é a sua.
Ele dá a mesma saída e mantém um núcleo ocupado enquanto espera.

## Barreiras

Algumas contas andam em passos, e toda thread tem de terminar o passo $k$ antes de qualquer thread começar o
passo $k + 1$. Uma **barreira** é criada para um número de threads; o `pthread_barrier_wait` bloqueia cada
thread até essa quantidade tê-lo chamado e então libera todas juntas.

### Média iterativa

A [média iterativa](../iterative-averaging/README.pt-BR.md) troca cada casa interna de um vetor pela média
das duas vizinhas, com as duas pontas fixas em 0 e 1:

$$
x_j^{(k+1)} = \frac{x_{j-1}^{(k)} + x_{j+1}^{(k)}}{2}
$$

Cada thread é dona de uma fatia de casas, mas as casas da borda de uma fatia leem uma vizinha que pertence a
outra thread. O programa guarda dois vetores, lê um e escreve no outro, troca os dois depois de cada iteração
e espera na barreira, então nenhuma thread lê uma casa da iteração $k + 1$ enquanto a dona dela ainda escreve
a iteração $k$.

```mermaid
sequenceDiagram
    participant A as thread 1 (casas 1 a 3)
    participant B as thread 2 (casas 4 a 5)
    participant M as main
    A->>A: iteração 1
    B->>B: iteração 1
    A->>M: barreira
    B->>M: barreira
    M->>M: barreira: as três chegaram
    A->>A: iteração 2
    B->>B: iteração 2
```

Com duas casas internas, uma thread e um vetor que começa em $(0, 0, 0, 1)$, uma iteração dá
$(0;\ 0;\ 0{,}5;\ 1)$ e uma segunda $(0;\ 0{,}25;\ 0{,}5;\ 1)$. Depois de muitas iterações a casa $j$ assenta
em $j / (n + 1)$, uma reta de 0 a 1.

## O barbeiro dorminhoco

Um barbeiro, algumas cadeiras e clientes que chegam em momentos sorteados. O barbeiro dorme quando a
barbearia está vazia; um cliente que chega ocupa uma cadeira e acorda o barbeiro, ou vai embora quando as
cadeiras estão cheias. A dificuldade é que ver se há cadeira livre e ocupá-la têm de ser um passo só, e o
barbeiro tem de dormir sem ficar girando.

O [`sleeping_barber.c`](../sleeping-barber/sleeping_barber.c) usa três semáforos:

- `customer_ready`, a partir de 0: a contagem dele é o número de clientes esperando, e o barbeiro dorme nele;
- `barber_ready`, a partir de 0: o barbeiro o libera para chamar o próximo cliente, que espera nele;
- `seats_lock`, a partir de 1: uma trava em volta do número de cadeiras livres e dos contadores.

```mermaid
sequenceDiagram
    participant C as cliente
    participant S as seats_lock
    participant B as barbeiro
    B->>B: sem_wait(customer_ready): dorme
    C->>S: sem_wait
    Note over C,S: há cadeira livre: ocupa
    C-->>B: sem_post(customer_ready)
    C->>S: sem_post
    C->>C: sem_wait(barber_ready)
    B->>S: desocupa a cadeira
    B-->>C: sem_post(barber_ready)
    Note over B,C: corte
```

A mesma forma, threads que passam trabalho a outra thread por meio de uma contagem de itens à espera, é o
problema do produtor e do consumidor.

## Erros comuns

- **Esperar com `if` em vez de `while`.** Uma thread acordada por uma variável de condição tem de conferir a
  condição de novo; com `if`, uma thread acordada fora da vez segue como se fosse a sua vez.
- **Pegar travas em ordens diferentes.** Duas threads que pegam as mesmas duas travas em ordem inversa podem
  entrar em deadlock, como em [evitar um deadlock](../deadlock-avoidance/README.pt-BR.md); uma ordem fixa
  para todas impede isso.
- **Destravar um mutex duas vezes, ou um que não está travado.** O POSIX deixa isso indefinido para um mutex
  padrão; o Helgrind o relata como "unlocked a not-locked lock".
- **Espera ocupada.** Um laço em volta do `pthread_mutex_trylock` ou de uma flag mantém um núcleo ocupado e,
  com alguns escalonadores, atrasa justamente a thread que ele espera; uma variável de condição ou um
  semáforo dormem em vez disso.
- **Ler dados compartilhados sem a trava "só para olhar".** A leitura de um valor que outra thread escreve
  também é uma condição de corrida.

## Confira

1. Qual das quatro condições de um deadlock o `deadlock.c` tira, e qual delas pegar os mutexes sempre na
   mesma ordem tira?
2. No `philosopher.c`, por que o `desk` começa em $n - 1$ e não em $n$? O que acontece se ele começar em $n$?
3. No `increment_with_mutex_variables.c`, uma thread acordada fora da vez sinaliza a variável de condição de
   novo antes de dormir. O que poderia acontecer com as três threads se ela não fizesse isso?
4. No `iterative_averaging.c`, por que a barreira é criada para uma thread a mais do que as que calculam, e o
   que o `main` imprimiria se não esperasse na barreira?
5. O que o barbeiro dorminhoco faria se o `customer_ready` começasse em 1?

## Referências

Os ISBNs e onde cada entrada foi conferida estão nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. Para
  a sincronização entre threads e os deadlocks.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. Os mesmos
  assuntos, num livro escrito em português.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. Para a
  sincronização entre threads e os deadlocks.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
  Para a sincronização entre threads e os deadlocks.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). O comportamento exato de cada chamada
  usada aqui: `pthread_mutex_lock` e `pthread_mutex_trylock`, `sem_init` e `sem_wait`, `pthread_cond_wait`
  e `pthread_barrier_wait`.
