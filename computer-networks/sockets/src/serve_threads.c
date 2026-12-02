/* One thread per client. A thread blocks on its own connection; the main thread accepts, and joins the
   threads that ended. Only `ended` is written by one thread and read by another, under the lock. */
#include "net.h"
#include "tcp_server.h"

#include <errno.h>
#include <poll.h>
#include <pthread.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

struct worker {
    const struct tcp_server *server;
    pthread_t thread;
    int fd;
    unsigned id;
    bool used;  /* read and written by the main thread only */
    bool ended; /* under the lock */
};

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static void set_ended(struct worker *worker, bool ended) {
    pthread_mutex_lock(&lock);
    worker->ended = ended;
    pthread_mutex_unlock(&lock);
}

static bool has_ended(struct worker *worker) {
    pthread_mutex_lock(&lock);
    bool ended = worker->ended;
    pthread_mutex_unlock(&lock);
    return ended;
}

static void *run_worker(void *argument) {
    struct worker *worker = argument;
    echo_until_closed(worker->server, worker->fd, worker->id);
    set_ended(worker, true);
    net_wake();
    return NULL;
}

/* The main thread closes the descriptor, after the join: a number closed by the worker could be given to
   another connection before the server stops and shuts down the old one. */
static void join_worker(struct worker *worker) {
    pthread_join(worker->thread, NULL);
    close(worker->fd);
    worker->used = false;
}

static void start_worker(struct tcp_server *server, struct worker *workers) {
    int fd = accept_client(server);
    if (fd < 0)
        return;
    struct worker *worker = workers;
    while (worker->used)
        worker++;
    worker->server = server;
    worker->fd = fd;
    worker->id = server->accepted;
    set_ended(worker, false);
    /* The thread keeps the stop signals blocked, so that the system gives them to the main thread. */
    sigset_t mask;
    net_hold_stop_signals(&mask);
    int failure = pthread_create(&worker->thread, NULL, run_worker, worker);
    pthread_sigmask(SIG_SETMASK, &mask, NULL);
    worker->used = failure == 0;
    if (failure != 0) {
        close(fd);
        log_closed(worker->id, 0, strerror(failure));
    }
}

bool serve_with_threads(struct tcp_server *server) {
    static struct worker workers[MAX_CLIENTS];
    bool working = true;
    while (working && !net_stop_requested()) {
        size_t busy = 0;
        for (size_t i = 0; i < MAX_CLIENTS; i++) {
            if (workers[i].used && has_ended(&workers[i]))
                join_worker(&workers[i]);
            busy += workers[i].used;
        }
        struct pollfd entries[2] = {
            {.fd = server->wakeups, .events = POLLIN},
            {.fd = busy < MAX_CLIENTS ? server->listener : -1, .events = POLLIN},
        };
        if (poll(entries, 2, WAIT_FOREVER) < 0) {
            working = errno == EINTR;
            continue;
        }
        if (entries[0].revents)
            net_clear_wakeups();
        if (entries[1].revents)
            start_worker(server, workers);
    }
    for (size_t i = 0; i < MAX_CLIENTS; i++)
        if (workers[i].used) {
            /* Wakes a recv() that waits for a client that says nothing. */
            shutdown(workers[i].fd, SHUT_RDWR);
            join_worker(&workers[i]);
        }
    return working;
}
