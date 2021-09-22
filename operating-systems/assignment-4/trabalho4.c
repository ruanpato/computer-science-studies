#include <stdio.h>
#include <pthread.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

pthread_barrier_t   barrier; // the barrier synchronization object

typedef struct params {
    int iterations;
    double* myNew;
    double* myVal;
    int m;
    int n;
} params;

void* Avg(void* par) {//(int iterations, double* myNew, double* myVal, int m, int n)
    params* p=par;
    double* next = p->myNew;
    double* curr = p->myVal;

    for (int iter = 0; iter < p->iterations; iter++) {
        for (int j = p->m; j <= p->n; j++) {
            next[j] = (curr[j - 1] + curr[j + 1]) / 2.0;
        }
        double* tmp = curr;
        curr = next;
        next = tmp;
        pthread_barrier_wait (&barrier);
    }
}

//Execution:
//prog n t i
//prom=name of program
//n length of the vector
//t number of threads
//i number of iterations
int main(int argc, char** argv) {
    int iterations; //iterationss
    int d; //number of threads
    int n; // array size

    if(argc<4) {
        printf("missing arguments\n" );
        return 0;
    }
    //argv[0] is the program name
    n=atoi(argv[1]);
    d=atoi(argv[2]);
    iterations=atoi(argv[3]);

    int slice=ceil((n*1.0f)/d);
    double O[n+2];
    double N[n+2];
    memset( O, 0, n*sizeof(double) );
    memset( N, 0, n*sizeof(double) );
    O[n+1]=1;
    N[n+1]=1;

    params p[d];
    int count=0;
    for(int i=0;i<n;i=i+slice) {
        int s=i+1;
        int e=((i+slice)<n)?(i+slice):n;
        p[count].iterations=iterations;
        p[count].myNew=N;
        p[count].myVal=O;
        p[count].m=s;
        p[count].n=e;
        count++;

    }
    //we might have threads that do nothing, (Example if n==9 and n_threads=6 , ceil(9/6)=2 , 2+2+2+2+1=9 thats 5 threads, thread number 6 is useless), that's why we stop at count only, not at number of threads
    pthread_t threads[count];
    // create a barrier object
    pthread_barrier_init (&barrier, NULL, count+1);

    for (int i=0;i<count;i++) {
        pthread_create (&threads[i], NULL, Avg, &p[i]);
    }


    for (int i=0;i<iterations;i++) {
        pthread_barrier_wait (&barrier);
    }

    for(int i=0;i<=n+1;i++) {
        printf("%f , ",*(N+i));
    }
    printf("\n");
    return 0;
}
