/* The few functions of the OpenMP library that the code of this work calls, on POSIX threads, for the search
   for data races.

   GCC turns the directives into calls of libgomp, which makes its threads wait with system calls of its own.
   Helgrind does not know them, and takes two threads that the library puts in order for two that race. It
   does know pthread_create, pthread_barrier_wait and pthread_mutex_lock. With these functions in the place of
   libgomp it sees all the order that OpenMP promises: the start and the end of a parallel region, the
   barriers, also those at the end of single and of a loop, and the turns at the chunks of a loop and at a
   reduction.

   Not for anything else: it is slow, and has no nested regions and only what is listed here. */
#include <pthread.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

enum { MOST = 64 };

static struct {
    int size;
    void (*body)(void *);
    void *data;
    pthread_barrier_t barrier;
    pthread_mutex_t turn;                      /* protects the fields below */
    unsigned singles;                          /* how many `single` the team has begun */
    unsigned loops;                            /* how many dynamic loops */
    unsigned long long next, end, step, chunk; /* what is left of the loop */
} team = {.size = 1};

/* Each thread counts the singles and the loops it has met, and the first one at each of them is the one that
 * counts. */
static _Thread_local struct {
    int number;
    unsigned singles, loops;
} me;

static void check(int error) {
    if (error != 0) {
        fprintf(stderr, "openmp_on_pthreads: error %d\n", error);
        abort();
    }
}

static void *run(void *number) {
    me.number = *(int *)number;
    me.singles = me.loops = 0;
    team.body(team.data);
    return NULL;
}

void GOMP_parallel(void (*body)(void *), void *data, unsigned threads, unsigned flags);
void GOMP_barrier(void);
bool GOMP_single_start(void);
void GOMP_atomic_start(void);
void GOMP_atomic_end(void);
bool GOMP_loop_ull_nonmonotonic_dynamic_start(bool up, unsigned long long start, unsigned long long end,
                                              unsigned long long step, unsigned long long chunk,
                                              unsigned long long *first, unsigned long long *last);
bool GOMP_loop_ull_nonmonotonic_dynamic_next(unsigned long long *first, unsigned long long *last);
void GOMP_loop_end(void);
int omp_get_thread_num(void);
int omp_get_num_threads(void);

void GOMP_parallel(void (*body)(void *), void *data, unsigned threads, unsigned flags) {
    (void)flags;
    int numbers[MOST];
    pthread_t started[MOST];
    if (threads == 0 || threads > MOST) {
        fprintf(stderr, "openmp_on_pthreads: num_threads is missing, or more than %d\n", MOST);
        abort();
    }
    team.size = (int)threads;
    team.body = body;
    team.data = data;
    team.singles = team.loops = 0;
    check(pthread_barrier_init(&team.barrier, NULL, threads));
    check(pthread_mutex_init(&team.turn, NULL));
    for (int i = 1; i < (int)threads; i++) {
        numbers[i] = i;
        check(pthread_create(&started[i], NULL, run, &numbers[i]));
    }
    numbers[0] = 0;
    run(&numbers[0]);
    for (int i = 1; i < (int)threads; i++) {
        check(pthread_join(started[i], NULL));
    }
    check(pthread_mutex_destroy(&team.turn));
    check(pthread_barrier_destroy(&team.barrier));
    team.size = 1;
}

void GOMP_barrier(void) {
    pthread_barrier_wait(&team.barrier);
}

/* Whether this thread is the first one here. GCC puts a barrier at the end. */
bool GOMP_single_start(void) {
    pthread_mutex_lock(&team.turn);
    bool first = team.singles == me.singles;
    me.singles++;
    team.singles = first ? me.singles : team.singles;
    pthread_mutex_unlock(&team.turn);
    return first;
}

/* The turns at the end of a reduction. */
void GOMP_atomic_start(void) {
    pthread_mutex_lock(&team.turn);
}

void GOMP_atomic_end(void) {
    pthread_mutex_unlock(&team.turn);
}

bool GOMP_loop_ull_nonmonotonic_dynamic_next(unsigned long long *first, unsigned long long *last) {
    pthread_mutex_lock(&team.turn);
    bool some = team.next < team.end;
    if (some) {
        *first = team.next;
        team.next += team.chunk * team.step;
        *last = team.next < team.end ? team.next : team.end;
    }
    pthread_mutex_unlock(&team.turn);
    return some;
}

bool GOMP_loop_ull_nonmonotonic_dynamic_start(bool up, unsigned long long start, unsigned long long end,
                                              unsigned long long step, unsigned long long chunk,
                                              unsigned long long *first, unsigned long long *last) {
    if (!up) {
        fprintf(stderr, "openmp_on_pthreads: a loop that counts down\n");
        abort();
    }
    pthread_mutex_lock(&team.turn);
    if (team.loops == me.loops) {
        team.loops++;
        team.next = start;
        team.end = end;
        team.step = step;
        team.chunk = chunk;
    }
    me.loops++;
    pthread_mutex_unlock(&team.turn);
    return GOMP_loop_ull_nonmonotonic_dynamic_next(first, last);
}

void GOMP_loop_end(void) {
    GOMP_barrier();
}

int omp_get_thread_num(void) {
    return me.number;
}

int omp_get_num_threads(void) {
    return team.size;
}
