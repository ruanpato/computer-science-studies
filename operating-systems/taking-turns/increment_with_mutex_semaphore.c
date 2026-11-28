#include <stdio.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#include <semaphore.h>

#define MAX 100
pthread_t tid[3];
int counter = 0, previous_thread = 2;
sem_t semaphore;
pthread_mutex_t lock;

void* take_turns(void *arg) {
    int id=*((int *) arg);
    bool status = true;
    while(1) {
        status = true;
        while (status) {
            if (pthread_mutex_trylock(&lock) == 0) {
                if ((previous_thread+1)%3 == id) {
                    status = false; // its turn: keeps the lock
                } else {
                    pthread_mutex_unlock(&lock);
                }
            }
        }
        if (counter != MAX) {
            counter++;
            printf("Thread %d : global = %d\n", id,counter);
            previous_thread = id;
            pthread_mutex_unlock(&lock);
        } else {
            exit(1);
        }
    }

    return NULL;
}

int main(void) {
    int i = 0;
    int err;
    sem_init(&semaphore,0,1);

    if (pthread_mutex_init(&lock, NULL) != 0) {
        printf("Mutex init failed\n");
        return 1;
    }

    while(i < 3) {
        int *arg = malloc(sizeof(*arg));
        *arg = i;
        err = pthread_create(&(tid[i]), NULL, &take_turns, arg);
        if (err != 0)
            printf("\ncan't create thread :[%s]", strerror(err));
        i++;
    }

    pthread_join(tid[0], NULL);
    pthread_join(tid[1], NULL);
    pthread_join(tid[2], NULL);

    return 0;
}
