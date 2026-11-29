**English** · [Português](synchronisation.pt-BR.md)

# Synchronising threads

Threads of one process share its memory, so they can work on the same data at once, and that is also
how they break it. This note explains the tools that keep shared data right and the threads moving:
mutual exclusion, semaphores, condition variables and barriers, and the deadlock that waits can fall into.
Each idea comes with one of the classic problems, solved by a program of this area.

**Before reading:** C, pointers, and what a thread is: a sequence of instructions with its own stack that
runs inside a process and shares the process's global variables and heap with the other threads.
**In this repository:** [deadlock avoidance](../deadlock-avoidance/README.md),
[dining philosophers](../dining-philosophers/README.md), [taking turns](../taking-turns/README.md),
[iterative averaging](../iterative-averaging/README.md) and [sleeping barber](../sleeping-barber/README.md).

## Race conditions and mutual exclusion

`counter++` looks like one step but is three: read the counter into a register, add 1, write it back. The
scheduler can stop a thread between any two of them and run another one. When the result depends on how
the threads happened to interleave, the program has a **race condition**.

### Worked example

Two threads add 1 to a counter that holds 5:

| Step | Thread A | Thread B | counter |
|---|---|---|---|
| 1 | reads 5 | | 5 |
| 2 | | reads 5 | 5 |
| 3 | writes 6 | | 6 |
| 4 | | writes 6 | 6 |

Two increments ran and the counter went up by one.

### Mutual exclusion

The part of the code that touches the shared data is a **critical section**, and the fix is to let only one
thread at a time run it. A **mutex** (mutual exclusion lock) does that: `pthread_mutex_lock` takes it, and
blocks while another thread holds it; `pthread_mutex_unlock` frees it. `pthread_mutex_trylock` takes it if
it is free and returns `EBUSY` at once if it is not.

```c
pthread_mutex_lock(&lock);
counter++; // only one thread at a time gets here
pthread_mutex_unlock(&lock);
```

A mutex says that two threads never run the critical section together; it does not say in which order
they run it. [Taking turns](#condition-variables) needs both.

### In the code

`philosopher.c` guards its three counters with the mutex `counters`, and `philosopher_states.c` guards the
states of the five philosophers with the mutex `table`. The tests run the programs under Helgrind, the
thread error detector of Valgrind, which reports a "possible data race" when two threads touch the same
memory without a lock in common.

## Deadlock

A set of threads is **deadlocked** when each of them waits for something that only another thread of the
set can give, so none of them ever goes on. Four conditions must hold at the same time:

1. **mutual exclusion**: a resource is held by one thread at a time;
2. **hold and wait**: a thread holds a resource while it waits for another;
3. **no preemption**: a resource is never taken away from a thread; the thread has to free it;
4. **circular wait**: the waits form a cycle, $T_1$ waits for $T_2$, which waits for … $T_1$.

Removing any one of them makes a deadlock impossible.

### Worked example

Two threads and two mutexes, taken in opposite order. If each one gets its first mutex before the other
asks for it, the waits form a cycle:

```mermaid
flowchart LR
    T1([thread 1]) -- holds --> M1[mutex1]
    T1 -. waits for .-> M2[mutex2]
    T2([thread 2]) -- holds --> M2
    T2 -. waits for .-> M1
```

### In the code

[`deadlock.c`](../deadlock-avoidance/deadlock.c) removes hold and wait: each thread frees its first mutex
before it asks for the second, and asks with `pthread_mutex_trylock` in a loop, so it never holds one
mutex while it waits for the other.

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
    T1->>M2: trylock, until it is free
    T2->>M1: trylock, until it is free
    T1->>M2: unlock
    T2->>M1: unlock
```

The other common fix removes the circular wait instead: every thread takes the mutexes in the same global
order, `mutex1` before `mutex2`, and then a cycle cannot form.

## Semaphores

A **semaphore** is a counter that never goes below zero, with two operations:

- `sem_wait` (also called P, or down): if the count is above 0, subtract 1 and go on; if it is 0, block
  until another thread posts;
- `sem_post` (also called V, or up): add 1, and wake one thread blocked in `sem_wait`, if there is one.

What a semaphore means depends on its initial value:

| Starts at | Used as | In this area |
|---|---|---|
| 1 | a lock: one thread at a time | each fork in `philosopher.c`, `seats_lock` in the barber |
| 0 | a signal: one thread waits until another says it may go | `may_eat` in `philosopher_states.c`, `customer_ready` and `barber_ready` in the barber |
| $k$ | $k$ units of a resource | `desk` in `philosopher.c`, which starts at $n - 1$ |

A mutex must be freed by the thread that took it; a semaphore can be posted by any thread, which is what
makes it work as a signal from one thread to another.

## The dining philosophers

$n$ philosophers sit around a table with a fork between each two of them, and each one needs both forks
next to them to eat. If every fork is a lock and every philosopher picks up the left fork first, all of
them can pick up their left fork at the same moment and wait for the right one forever: the circular wait
of a deadlock, around the table.

### At most n − 1 at the table

[`philosopher.c`](../dining-philosophers/philosopher.c) makes each fork a semaphore that starts at 1, and
adds a semaphore `desk` that starts at $n - 1$: a philosopher waits on `desk` before picking up the forks
and posts it after putting them down. With at most $n - 1$ philosophers reaching for $n$ forks, one of
them always finds both forks free, so the waits cannot close the cycle.

```mermaid
sequenceDiagram
    participant P as philosopher i
    participant D as desk (starts at n − 1)
    participant L as fork i
    participant R as fork i + 1
    P->>D: sem_wait: sits down
    P->>L: sem_wait
    P->>R: sem_wait
    Note over P: eats
    P->>D: sem_post: leaves
    P->>R: sem_post
    P->>L: sem_post
```

### A state per philosopher

[`philosopher_states.c`](../dining-philosophers/philosopher_states.c) never locks the forks one by one.
Each philosopher has a state, thinking, hungry or eating, read and changed only with the mutex `table`
locked, and a semaphore of its own that starts at 0. A hungry philosopher eats only if neither neighbour
is eating; if one is, it waits on its own semaphore, and the neighbour that puts its forks down checks
both sides and posts the semaphore of a hungry philosopher who can eat now.

```mermaid
sequenceDiagram
    participant P as philosopher 2
    participant T as table (mutex)
    participant S as may_eat[2]
    participant N as philosopher 1
    P->>T: lock, state = hungry
    Note over P,T: philosopher 1 is eating: not yet
    P->>T: unlock
    P->>S: sem_wait: sleeps
    N->>T: lock, state = thinking
    N->>T: philosopher 2 is hungry and its neighbours are not eating
    N->>S: state of 2 = eating, sem_post
    N->>T: unlock
    S-->>P: wakes up and eats
```

Both forks are taken in one step under the mutex, so no philosopher ever holds one fork while it waits for
the other: hold and wait is gone.

## Condition variables

A mutex keeps two threads apart; often a thread also has to wait until the shared data reaches some state,
such as "it is my turn". Looping on the mutex until it does keeps a core busy. A **condition variable** lets
the thread sleep until another thread says the state may have changed:

- `pthread_cond_wait(&cv, &lock)` frees `lock` and puts the thread to sleep in one step, and takes `lock`
  back before it returns;
- `pthread_cond_signal(&cv)` wakes one thread sleeping on `cv`, and `pthread_cond_broadcast(&cv)` wakes all.

The condition is always checked again in a `while` loop after waking up: the thread woken may not be the
one whose condition is now true, and a wait may also return without a signal.

```c
pthread_mutex_lock(&lock);
while (!my_turn())
    pthread_cond_wait(&cv, &lock);
// it is my turn, and the lock is held
pthread_mutex_unlock(&lock);
```

### Taking turns

In [taking turns](../taking-turns/README.md) three threads add 1 to a counter in the order 0, 1, 2, 0, …;
thread $i$ may write when `(previous_thread + 1) % 3 == i`.
[`increment_with_mutex_variables.c`](../taking-turns/increment_with_mutex_variables.c) uses one condition
variable and `pthread_cond_signal`, which wakes one thread, maybe the wrong one; a thread woken out of turn
signals again before it goes back to sleep, so the wake-up travels until it reaches the right thread.

```mermaid
sequenceDiagram
    participant T0 as thread 0
    participant T1 as thread 1
    participant T2 as thread 2
    Note over T1,T2: waiting on the condition variable
    T0->>T0: counter = 1, previous = 0
    T0-->>T2: signal
    T2->>T2: not my turn
    T2-->>T1: signal
    T1->>T1: counter = 2, previous = 1
    T1-->>T2: signal
    T2->>T2: counter = 3, previous = 2
```

[`increment_with_mutex_semaphore.c`](../taking-turns/increment_with_mutex_semaphore.c) does the same
without sleeping: it tries the mutex with `pthread_mutex_trylock`, looks at the turn, and frees the mutex
again when it is not its own. It gives the same output and keeps a core busy while it waits.

## Barriers

Some computations go in steps, and every thread has to finish step $k$ before any thread starts step
$k + 1$. A **barrier** is set up for a number of threads; `pthread_barrier_wait` blocks each thread until
that many have called it, and then releases them all together.

### Iterative averaging

[Iterative averaging](../iterative-averaging/README.md) replaces each inner cell of an array by the mean of
its two neighbours, with the two ends fixed at 0 and 1:

$$
x_j^{(k+1)} = \frac{x_{j-1}^{(k)} + x_{j+1}^{(k)}}{2}
$$

Each thread owns a slice of cells, but the cells at the edge of a slice read a neighbour that belongs to
another thread. The program keeps two arrays, reads one and writes the other, swaps them after every
iteration and waits at the barrier, so no thread reads a cell of iteration $k + 1$ while its owner is still
writing iteration $k$.

```mermaid
sequenceDiagram
    participant A as thread 1 (cells 1 to 3)
    participant B as thread 2 (cells 4 to 5)
    participant M as main
    A->>A: iteration 1
    B->>B: iteration 1
    A->>M: barrier
    B->>M: barrier
    M->>M: barrier: all three arrived
    A->>A: iteration 2
    B->>B: iteration 2
```

With two inner cells, one thread and an array that starts at $(0, 0, 0, 1)$, one iteration gives
$(0, 0, 0.5, 1)$ and a second one $(0, 0.25, 0.5, 1)$. After many iterations cell $j$ settles at
$j / (n + 1)$, a straight line from 0 to 1.

## The sleeping barber

One barber, a few chairs, and customers who arrive at random. The barber sleeps when the shop is empty; a
customer who arrives takes a chair and wakes the barber, or leaves when the chairs are full. The difficulty
is that checking for a free chair and taking it have to be one step, and the barber must sleep without
spinning.

[`sleeping_barber.c`](../sleeping-barber/sleeping_barber.c) uses three semaphores:

- `customer_ready`, from 0: its count is the number of customers waiting, and the barber sleeps on it;
- `barber_ready`, from 0: the barber posts it to call the next customer, who waits on it;
- `seats_lock`, from 1: a lock around the number of free chairs and the counters.

```mermaid
sequenceDiagram
    participant C as customer
    participant S as seats_lock
    participant B as barber
    B->>B: sem_wait(customer_ready): sleeps
    C->>S: sem_wait
    Note over C,S: a chair is free: take it
    C-->>B: sem_post(customer_ready)
    C->>S: sem_post
    C->>C: sem_wait(barber_ready)
    B->>S: free the chair
    B-->>C: sem_post(barber_ready)
    Note over B,C: haircut
```

The same shape, threads that hand work to another thread through a count of waiting items, is the
producer and consumer problem.

## Common mistakes

- **Waiting with `if` instead of `while`.** A thread woken by a condition variable has to check the
  condition again; with `if`, a thread woken out of turn goes on as if it were its turn.
- **Taking locks in different orders.** Two threads that take the same two locks in opposite order can
  deadlock, as in [deadlock avoidance](../deadlock-avoidance/README.md); a fixed order for all of them
  prevents it.
- **Unlocking a mutex twice, or one that is not held.** POSIX leaves it undefined for a default mutex;
  Helgrind reports it as "unlocked a not-locked lock".
- **Busy waiting.** A loop around `pthread_mutex_trylock` or a flag keeps a core busy and, under some
  schedulers, slows down the very thread it waits for; a condition variable or a semaphore sleeps instead.
- **Reading shared data without the lock "just to look".** A read of a value that another thread writes
  is a data race too.

## Check yourself

1. Which of the four conditions of a deadlock does `deadlock.c` remove, and which does taking the mutexes
   always in the same order remove?
2. In `philosopher.c`, why does `desk` start at $n - 1$ and not at $n$? What happens if it starts at $n$?
3. In `increment_with_mutex_variables.c`, a thread woken out of turn signals the condition variable again
   before it sleeps. What could happen to the three threads if it did not?
4. In `iterative_averaging.c`, why is the barrier set up for one thread more than the threads that compute,
   and what would `main` print if it did not wait at the barrier?
5. What would the sleeping barber do if `customer_ready` started at 1?

## References

The ISBNs and where each entry was checked are in the
[operating systems references](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. For
  synchronisation between threads and deadlocks.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. The same
  topics, in a book written in Portuguese.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. For
  synchronisation between threads and deadlocks.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
  For synchronisation between threads and deadlocks.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). The exact behaviour of each call used
  here: `pthread_mutex_lock` and `pthread_mutex_trylock`, `sem_init` and `sem_wait`, `pthread_cond_wait`
  and `pthread_barrier_wait`.
