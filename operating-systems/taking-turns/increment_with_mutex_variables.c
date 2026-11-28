#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <pthread.h>
#include <stdlib.h>
#include <unistd.h>

#define MAX 100

pthread_t tid[3];
int counter = 0, previous_thread = 2;
pthread_mutex_t lock;
pthread_cond_t cv;

void* doSomeThing(void *arg) {
    int id=*((int *) arg);
    bool status = false;
    while(1) {
	    pthread_mutex_lock(&lock);
        status = false;

        while((previous_thread+1)%3 != id) {
            if(status) {
                pthread_cond_signal(&cv);
            } else {
                pthread_cond_wait(&cv, &lock);
            }
            status = !status;
        }
        if (counter != MAX) {
            counter++;
            printf("Thread %d : global = %d\n", id,counter);
            previous_thread = id;
            pthread_mutex_unlock(&lock);
            pthread_cond_signal(&cv);
        } else {
            exit(1);
        }
    }
    return 0;
}

int main(void) {
    int i = 0;
    int err;

    if (pthread_mutex_init(&lock, NULL) != 0) {
        printf("\n mutex init failed\n");
        return 1;
    }

    if (pthread_cond_init(&cv, NULL) != 0) {
        printf("\n cond init failed\n");
        return 1;
    }

    while(i < 3) {
        int *arg = malloc(sizeof(*arg));
        *arg = i;
        err = pthread_create(&(tid[i]), NULL, &doSomeThing, arg);
        if (err != 0)
            printf("\ncan't create thread :[%s]", strerror(err));
        i++;
    }
    pthread_join(tid[0], NULL);
    pthread_join(tid[1], NULL);
    pthread_join(tid[2], NULL);
    pthread_mutex_destroy(&lock);
    pthread_cond_destroy(&cv);

    return 0;
}
