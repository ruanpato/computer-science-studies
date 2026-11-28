#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>

void *thread1(void *data);
void *thread2(void *data);

pthread_mutex_t mutex1 = PTHREAD_MUTEX_INITIALIZER, mutex2 = PTHREAD_MUTEX_INITIALIZER;
pthread_t first_thread, second_thread;

int main(void) {
    pthread_create(&first_thread, NULL, thread1, NULL);
    pthread_create(&second_thread, NULL, thread2, NULL);
    // now join them
    pthread_join(first_thread, NULL);
    printf("Thread ID%ld returned\n", first_thread);
    pthread_join(second_thread, NULL);
    printf("Thread ID%ld returned\n", second_thread);

    return 1;
}

void *thread1(void *data) {
    unsigned long i;
    (void)data;
    if (pthread_mutex_lock(&mutex1) == 0) {
        printf("Thread ID%ld got mutex1.\n", pthread_self());
        for (i = 0; i < 10000000; ++i)
            ;                          // just for wasting some time
        pthread_mutex_unlock(&mutex1); // Frees mutex1 once, before it tries mutex2, so it never holds both
        while (1) {
            if (pthread_mutex_trylock(&mutex2) == 0) {
                printf("Thread ID%ld got mutex2.\n", pthread_self());
                for (i = 0; i < 10000000; ++i)
                    ; // just for wasting some time
                pthread_mutex_unlock(&mutex2);
                break;
            }
        }
    } else {
        printf("\nThread ID%ld did not get mutex1.\n", pthread_self());
        pthread_exit(NULL);
    }
    return NULL;
}

void *thread2(void *data) {
    unsigned long i;
    (void)data;
    if (pthread_mutex_lock(&mutex2) == 0) {
        printf("Thread ID%ld got mutex2.\n", pthread_self());
        for (i = 0; i < 10000000; ++i)
            ;                          // just for wasting some time
        pthread_mutex_unlock(&mutex2); // Frees mutex2 once, before it tries mutex1, so it never holds both
        while (1) {
            if (pthread_mutex_trylock(&mutex1) == 0) {
                printf("Thread ID%ld got mutex1.\n", pthread_self());
                for (i = 0; i < 10000000; ++i)
                    ; // just for wasting some time
                pthread_mutex_unlock(&mutex1);
                break;
            }
        }
    } else {
        printf("\nThread ID%ld did not get mutex2.\n", pthread_self());
        pthread_exit(NULL);
    }
    return NULL;
}
