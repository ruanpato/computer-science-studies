#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

void *barber(void *idp);
void *customer(void *idp);
void serve_customer();
void *init_customers(void *arg);

/* Mutex*/
pthread_mutex_t service_lock;

/* Semaphores */
sem_t barber_ready;
sem_t customer_ready;
sem_t seats_lock;

/* Inputs */
int chair_count = 4;
int total_customers = 12;

int available_seats;
int customers_who_left = 0;
time_t waiting_time_sum;

void *customer(void *idp) {
    (void)idp;
    struct timeval start, stop;

    /* Lock semaphore "seats_lock" */
    sem_wait(&seats_lock);

    /* If there is available seat*/
    if (available_seats >= 1) {
        /* Occupy a seat*/
        available_seats--;

        printf("Customer[pid = %lu] is waiting.\n", pthread_self());
        printf("Available seats: %d\n", available_seats);

        /* Start waiting-time counter */
        gettimeofday(&start, NULL);

        /* Unlock semaphore "customer_ready" - set the customer ready to be served */
        sem_post(&customer_ready);

        /* Unlock semaphore "seats_lock" */
        sem_post(&seats_lock);

        /* Lock semaphore "barber_ready" - wait for barber to get ready */
        sem_wait(&barber_ready);

        /* Stop waiting-time counter */
        gettimeofday(&stop, NULL);

        double sec = (double)(stop.tv_usec - start.tv_usec) / 1000000 + (double)(stop.tv_sec - start.tv_sec);

        /* Assigning the time spent to global variable (ms), with the seats locked */
        sem_wait(&seats_lock);
        waiting_time_sum += 1000 * sec;
        sem_post(&seats_lock);
        printf("Customer[pid = %lu] is being served. \n", pthread_self());
    } else {
        customers_who_left++;
        /* Unlock semaphore "seats_lock" */
        sem_post(&seats_lock);
        printf("A Customer left.\n");
    }

    pthread_exit(NULL);
}

void *barber(void *idp) {
    (void)idp;
    int counter = 0;

    while (1) {
        /* Lock semaphore "customer_ready" - try to get a customer or sleep if there is none */
        sem_wait(&customer_ready);

        /* Lock semaphore "seats_lock" - try to get access to seats */
        sem_wait(&seats_lock);

        /* Increment by 1 the available seats */
        available_seats++;

        /* Unlock semaphore "seats_lock" */
        sem_post(&seats_lock);

        /*Unlock semaphore "barber_ready" - set barber ready to serve" */
        sem_post(&barber_ready);

        /* Lock mutex "service_lock" - protect service from the same barber from other threads */
        pthread_mutex_lock(&service_lock);

        /* serve customer */
        serve_customer();

        /* Unlock mutex "service_lock" - finished service */
        pthread_mutex_unlock(&service_lock);

        printf("Customer was served.\n");
        counter++;
        sem_wait(&seats_lock);
        int everyone_done = counter == (total_customers - customers_who_left);
        sem_post(&seats_lock);
        if (everyone_done)
            break;
    }
    pthread_exit(NULL);
}

void serve_customer() {
    int s = rand() % 401; /* Random number between 0 and 400 (miliseconds)*/ // time taken to serve a customer

    s = s * 1000; /* Convert miliseconds to microseconds*/
    usleep(s);    // wait for customer to be served
}

// creates threads with the function customer_function() representing the customers (we only call it once to
// creates all customers)
void *init_customers(void *arg) {
    (void)arg;
    int tmp;
    int counter = 0, created = 0;
    pthread_t customer_threads[total_customers];

    while (counter < total_customers) {
        /* Create a customer thread */
        tmp = pthread_create(&customer_threads[created], NULL, customer, NULL);
        if (tmp)
            printf("Failed to create thread.");
        else
            created++;

        /* Increment the counter */
        counter++;

        /* Sleep for 100ms before creating another customer */
        usleep(100000);
    }

    /* Wait for every customer, so that main reads the counters after the last one */
    for (int i = 0; i < created; i++)
        pthread_join(customer_threads[i], NULL);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        printf("Missing arguments must be: chair_count customers_amount\n");
        return 0;
    }
    // argv[0] is the program name
    chair_count = atoi(argv[1]);     // chair count
    total_customers = atoi(argv[2]); // customers amount

    // check if number of clients is greater than number of chairs
    if (chair_count >= total_customers) {
        printf("Number of customers must be greater than the number of chairs\n");
        return 0;
    }

    /* Initialization, should only be called once. */
    srand(time(NULL));

    /* Barber 1 thread */
    pthread_t barber_1;

    /* Thread that creates customers. */
    pthread_t customer_maker;

    int tmp;

    /* Initialize the mutex, should only be called once.*/
    // used to unlock variables during service_customer variable (i.e: protects available_seats,
    // customers_who_left, waiting_time_sum from being changed while serving a customer (Synchronization
    // purpose))
    pthread_mutex_init(&service_lock, NULL);

    /* Initialize semaphores */
    sem_init(&customer_ready, 0, 0);
    sem_init(&barber_ready, 0, 0);
    sem_init(&seats_lock, 0, 1);

    available_seats = chair_count;

    /* Create barber thread*/
    tmp = pthread_create(&barber_1, NULL, barber, NULL);
    if (tmp)
        printf("Failed to create thread.");

    /* Create customer_maker thread*/
    tmp = pthread_create(&customer_maker, NULL, init_customers, NULL);
    if (tmp)
        printf("Failed to create thread.");

    /* Wait for threads to finish */
    pthread_join(barber_1, NULL);
    pthread_join(customer_maker, NULL);

    printf("\n------------------------------------------------\n");
    printf("Average customers' waiting time: %f ms.\n",
           (waiting_time_sum / (double)(total_customers - customers_who_left)));
    printf("Number of customers that were forced to leave: %d\n", customers_who_left);
}
