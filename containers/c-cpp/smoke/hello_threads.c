#include <pthread.h>
#include <stdio.h>

static void *greet(void *arg) {
    printf("hello from thread %d\n", *(int *)arg);
    return NULL;
}

int main(void) {
    pthread_t thread;
    int id = 1;
    pthread_create(&thread, NULL, greet, &id);
    pthread_join(thread, NULL);
    return 0;
}
