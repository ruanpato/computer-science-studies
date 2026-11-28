// The dining philosophers with a state per philosopher: five philosophers think, get hungry and eat, forever.
// A hungry philosopher eats only when neither neighbour is eating; otherwise it waits on its own semaphore
// until a neighbour that puts its forks down finds it can eat now. Each state has a colour.
#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>
#include <unistd.h>

#define PHILOSOPHERS 5

#define COLOUR_HUNGRY "\x1b[31m"
#define COLOUR_EATING "\x1b[32m"
#define COLOUR_THINKING "\x1b[33m"
#define COLOUR_FORKS "\x1b[34m"
#define COLOUR_RESET "\x1b[0m"

enum state { THINKING, HUNGRY, EATING };

static enum state states[PHILOSOPHERS];
static pthread_mutex_t table = PTHREAD_MUTEX_INITIALIZER; // guards states[] and the printing
static sem_t may_eat[PHILOSOPHERS];                       // posted when a philosopher can start eating

static int left_of(int seat) {
    return (seat + PHILOSOPHERS - 1) % PHILOSOPHERS;
}

static int right_of(int seat) {
    return (seat + 1) % PHILOSOPHERS;
}

// Called with the table locked: lets a hungry philosopher eat when both neighbours are not eating.
static void serve_if_possible(int seat) {
    if (states[seat] != HUNGRY || states[left_of(seat)] == EATING || states[right_of(seat)] == EATING) {
        return;
    }
    states[seat] = EATING;
    printf(COLOUR_FORKS "Philosopher %d picks up forks %d and %d\n" COLOUR_RESET, seat + 1, seat + 1,
           right_of(seat) + 1);
    printf(COLOUR_EATING "Philosopher %d is eating\n" COLOUR_RESET, seat + 1);
    sem_post(&may_eat[seat]);
}

static void pick_up_forks(int seat) {
    pthread_mutex_lock(&table);
    states[seat] = HUNGRY;
    printf(COLOUR_HUNGRY "Philosopher %d is hungry\n" COLOUR_RESET, seat + 1);
    serve_if_possible(seat);
    pthread_mutex_unlock(&table);
    sem_wait(&may_eat[seat]); // returns at once if serve_if_possible already let this philosopher eat
}

static void put_down_forks(int seat) {
    pthread_mutex_lock(&table);
    states[seat] = THINKING;
    printf(COLOUR_FORKS "Philosopher %d puts down forks %d and %d\n" COLOUR_RESET, seat + 1, seat + 1,
           right_of(seat) + 1);
    printf(COLOUR_THINKING "Philosopher %d is thinking\n" COLOUR_RESET, seat + 1);
    serve_if_possible(left_of(seat));
    serve_if_possible(right_of(seat));
    pthread_mutex_unlock(&table);
}

static void *philosopher(void *argument) {
    int seat = *(int *)argument;
    for (;;) {
        sleep(1); // thinks
        pick_up_forks(seat);
        sleep(2); // eats
        put_down_forks(seat);
    }
    return NULL;
}

int main(void) {
    pthread_t threads[PHILOSOPHERS];
    int seats[PHILOSOPHERS];

    for (int seat = 0; seat < PHILOSOPHERS; seat++) {
        states[seat] = THINKING;
        sem_init(&may_eat[seat], 0, 0);
    }
    for (int seat = 0; seat < PHILOSOPHERS; seat++) {
        seats[seat] = seat;
        pthread_mutex_lock(&table);
        printf(COLOUR_THINKING "Philosopher %d is thinking\n" COLOUR_RESET, seat + 1);
        pthread_mutex_unlock(&table);
        pthread_create(&threads[seat], NULL, philosopher, &seats[seat]);
    }
    for (int seat = 0; seat < PHILOSOPHERS; seat++) {
        pthread_join(threads[seat], NULL);
    }
    return 0;
}
