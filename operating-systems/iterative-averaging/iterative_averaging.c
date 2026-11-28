#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

pthread_barrier_t barrier; // the barrier synchronization object

typedef struct averaging_slice {
    int iterations;
    double *next;
    double *values;
    int first;
    int last;
} averaging_slice;

void *average_slice(void *par) { // averages the cells first to last of the slice, for every iteration
    averaging_slice *p = par;
    double *next = p->next;
    double *curr = p->values;

    for (int iter = 0; iter < p->iterations; iter++) {
        for (int j = p->first; j <= p->last; j++) {
            next[j] = (curr[j - 1] + curr[j + 1]) / 2.0;
        }
        double *tmp = curr;
        curr = next;
        next = tmp;
        pthread_barrier_wait(&barrier);
    }
    return NULL;
}

// Execution:
// prog n t i
// prom=name of program
// n length of the vector
// t number of threads
// i number of iterations
int main(int argc, char **argv) {
    int iterations;   // iterationss
    int thread_count; // number of threads
    int n;            // array size

    if (argc < 4) {
        printf("missing arguments\n");
        return 0;
    }
    // argv[0] is the program name
    n = atoi(argv[1]);
    thread_count = atoi(argv[2]);
    iterations = atoi(argv[3]);

    int slice = ceil((n * 1.0f) / thread_count);
    double values[n + 2];
    double next_values[n + 2];
    memset(values, 0, (n + 2) * sizeof(double));
    memset(next_values, 0, (n + 2) * sizeof(double));
    values[n + 1] = 1;
    next_values[n + 1] = 1;

    averaging_slice p[thread_count];
    int count = 0;
    for (int i = 0; i < n; i = i + slice) {
        int s = i + 1;
        int e = ((i + slice) < n) ? (i + slice) : n;
        p[count].iterations = iterations;
        p[count].next = next_values;
        p[count].values = values;
        p[count].first = s;
        p[count].last = e;
        count++;
    }
    // we might have threads that do nothing, (Example if n==9 and n_threads=6 , ceil(9/6)=2 , 2+2+2+2+1=9
    // thats 5 threads, thread number 6 is useless), that's why we stop at count only, not at number of
    // threads
    pthread_t threads[count];
    // create a barrier object
    pthread_barrier_init(&barrier, NULL, count + 1);

    for (int i = 0; i < count; i++) {
        pthread_create(&threads[i], NULL, average_slice, &p[i]);
    }

    for (int i = 0; i < iterations; i++) {
        pthread_barrier_wait(&barrier);
    }

    // Each iteration writes into the other array, so after an even number of them the result is in values.
    double *result = (iterations % 2 == 1) ? next_values : values;
    for (int i = 0; i <= n + 1; i++) {
        printf("%f , ", *(result + i));
    }
    printf("\n");
    return 0;
}
