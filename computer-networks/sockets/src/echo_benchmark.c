/* Measures an echo server: several clients send a message, wait for the whole echo and send the next one. */
#include "net.h"
#include "options.h"

#include <errno.h>
#include <getopt.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define PROGRAM "echo_benchmark"
#define TIMEOUT_MS 5000
#define LOST_MS 200

struct job {
    const char *port;
    bool udp;
    int round_trips;
    int size;
    double *times; /* microseconds of each round trip that ended */
    int ended;
    int lost;
    const char *failure;
    pthread_t thread;
};

static double now_us(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (double)now.tv_sec * 1e6 + (double)now.tv_nsec / 1e3;
}

/* Sends a message and waits for the whole echo. */
static const char *exchange_stream(const struct job *job, int fd, const char *message, char *echo) {
    if (!net_send_all(fd, message, (size_t)job->size, TIMEOUT_MS))
        return strerror(errno);
    int total = 0;
    while (total < job->size) {
        ssize_t received = net_receive(fd, echo + total, (size_t)(job->size - total), TIMEOUT_MS);
        if (received <= 0)
            return received == 0 ? "the server closed the connection" : strerror(errno);
        total += (int)received;
    }
    return memcmp(message, echo, (size_t)job->size) == 0 ? NULL : "the echo is not what was sent";
}

/* The same with one datagram, which is counted as lost when its echo does not come within LOST_MS. An echo
   that comes after that is not equal to the next message, and is ignored. */
static const char *exchange_datagram(const struct job *job, int fd, const char *message, char *echo,
                                     bool *lost) {
    if (!net_send_all(fd, message, (size_t)job->size, TIMEOUT_MS))
        return strerror(errno);
    long long deadline = net_now_ms() + LOST_MS;
    for (;;) {
        long long left = deadline - net_now_ms();
        ssize_t received = net_receive(fd, echo, (size_t)job->size, left > 0 ? (int)left : 0);
        *lost = received < 0 && errno == ETIMEDOUT;
        if (received < 0)
            return *lost ? NULL : strerror(errno);
        if (received == job->size && memcmp(message, echo, (size_t)job->size) == 0)
            return NULL;
    }
}

static void *run_client(void *argument) {
    struct job *job = argument;
    int fd =
        net_connect("127.0.0.1", job->port, job->udp ? SOCK_DGRAM : SOCK_STREAM, TIMEOUT_MS, &job->failure);
    if (fd < 0)
        return NULL;
    /* Nagle's algorithm would hold a small message back until the one before it is acknowledged. */
    int yes = 1;
    if (!job->udp)
        setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &yes, sizeof yes);
    char *message = malloc((size_t)job->size);
    char *echo = malloc((size_t)job->size);
    if (message == NULL || echo == NULL)
        job->failure = "out of memory";
    for (int i = 0; i < job->round_trips && job->failure == NULL; i++) {
        memset(message, 'a' + i % 26, (size_t)job->size);
        double start = now_us();
        bool lost = false;
        job->failure = job->udp ? exchange_datagram(job, fd, message, echo, &lost)
                                : exchange_stream(job, fd, message, echo);
        if (lost)
            job->lost++;
        else
            job->times[job->ended++] = now_us() - start;
    }
    free(message);
    free(echo);
    close(fd);
    return NULL;
}

static int compare_times(const void *a, const void *b) {
    double left = *(const double *)a;
    double right = *(const double *)b;
    return (left > right) - (left < right);
}

static void print_help(void) {
    printf(
        "Usage: " PROGRAM " [options] PORT\n"
        "Measures an echo server on 127.0.0.1 and prints one row: clients, message size, the median and the\n"
        "99th percentile of the round trip in microseconds, round trips per second, megabytes per second in\n"
        "each direction, and datagrams whose echo did not come in 200 ms.\n\n"
        "  --udp             the server is the UDP one (default: TCP)\n"
        "  --clients N       clients at the same time, from 1 to 64 (default 1)\n"
        "  --round-trips N   messages sent by each client (default 10000)\n"
        "  --size N          bytes of each message, from 1 to 65507 (default 64)\n"
        "  --help            this text\n");
}

int main(int argc, char **argv) {
    static const struct option options[] = {
        {"udp", no_argument, NULL, 'u'},
        {"clients", required_argument, NULL, 'c'},
        {"round-trips", required_argument, NULL, 'r'},
        {"size", required_argument, NULL, 's'},
        {"help", no_argument, NULL, 'h'},
        {NULL, 0, NULL, 0},
    };
    struct job model = {.round_trips = 10000, .size = 64};
    int clients = 1;
    int option;
    while ((option = getopt_long(argc, argv, "", options, NULL)) != -1) {
        switch (option) {
        case 'u':
            model.udp = true;
            break;
        case 'c':
            clients = parse_number(PROGRAM, "--clients", optarg, 1, 64);
            break;
        case 'r':
            model.round_trips = parse_number(PROGRAM, "--round-trips", optarg, 1, 1000000);
            break;
        case 's':
            model.size = parse_number(PROGRAM, "--size", optarg, 1, 65507);
            break;
        case 'h':
            print_help();
            return EXIT_OK;
        default:
            usage_error(PROGRAM, "the command line has a mistake.");
        }
    }
    if (optind + 1 != argc)
        usage_error(PROGRAM, "give the port of the echo server.");
    model.port = argv[optind];
    parse_number(PROGRAM, "the port", model.port, 1, 65535);

    signal(SIGPIPE, SIG_IGN);
    size_t total = (size_t)clients * (size_t)model.round_trips;
    double *times = malloc(total * sizeof *times);
    struct job *jobs = malloc((size_t)clients * sizeof *jobs);
    if (times == NULL || jobs == NULL) {
        fprintf(stderr, PROGRAM ": out of memory\n");
        return EXIT_NETWORK;
    }
    const char *failure = NULL;
    double start = now_us();
    int started = 0;
    for (; started < clients && failure == NULL; started++) {
        jobs[started] = model;
        jobs[started].times = times + (size_t)started * (size_t)model.round_trips;
        int error = pthread_create(&jobs[started].thread, NULL, run_client, &jobs[started]);
        if (error != 0) {
            failure = strerror(error);
            break;
        }
    }
    size_t ended = 0;
    int lost = 0;
    for (int i = 0; i < started; i++) {
        pthread_join(jobs[i].thread, NULL);
        memmove(times + ended, jobs[i].times, (size_t)jobs[i].ended * sizeof *times);
        ended += (size_t)jobs[i].ended;
        lost += jobs[i].lost;
        if (failure == NULL)
            failure = jobs[i].failure;
    }
    double seconds = (now_us() - start) / 1e6;
    if (failure == NULL && ended == 0)
        failure = "every datagram was lost";
    if (failure == NULL) {
        qsort(times, ended, sizeof *times, compare_times);
        double rate = (double)ended / seconds;
        printf("%7d %7d %10.1f %10.1f %14.0f %9.1f %5d\n", clients, model.size, times[ended / 2],
               times[ended * 99 / 100], rate, rate * model.size / 1e6, lost);
    } else {
        fprintf(stderr, PROGRAM ": %s\n", failure);
    }
    free(times);
    free(jobs);
    return failure == NULL ? EXIT_OK : EXIT_NETWORK;
}
