#include "net.h"

#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netdb.h>
#include <netinet/in.h>
#include <poll.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static int wake_pipe[2] = {-1, -1};
static volatile sig_atomic_t stop_requested = 0;

long long net_now_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (long long)now.tv_sec * 1000 + now.tv_nsec / 1000000;
}

static int close_keeping_errno(int fd) {
    int saved = errno;
    close(fd);
    errno = saved;
    return -1;
}

static int open_on_localhost(int type, int port, int *bound_port) {
    int fd = socket(AF_INET, type, 0);
    if (fd < 0)
        return -1;
    int yes = 1;
    /* A server that starts again takes its port back while old connections are still in TIME_WAIT. */
    if (type == SOCK_STREAM && setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof yes) < 0)
        return close_keeping_errno(fd);
    struct sockaddr_in address;
    memset(&address, 0, sizeof address);
    address.sin_family = AF_INET;
    address.sin_port = htons((unsigned short)port);
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    socklen_t length = sizeof address;
    if (bind(fd, (struct sockaddr *)&address, length) < 0 ||
        getsockname(fd, (struct sockaddr *)&address, &length) < 0)
        return close_keeping_errno(fd);
    *bound_port = ntohs(address.sin_port);
    return fd;
}

int net_listen_tcp(int port, int *bound_port) {
    int fd = open_on_localhost(SOCK_STREAM, port, bound_port);
    if (fd < 0)
        return -1;
    if (listen(fd, 128) < 0)
        return close_keeping_errno(fd);
    return fd;
}

int net_bind_udp(int port, int *bound_port) {
    return open_on_localhost(SOCK_DGRAM, port, bound_port);
}

bool net_set_blocking(int fd, bool blocking) {
    int flags = fcntl(fd, F_GETFL);
    if (flags < 0)
        return false;
    return fcntl(fd, F_SETFL, blocking ? flags & ~O_NONBLOCK : flags | O_NONBLOCK) == 0;
}

int net_wait(int fd, short events, int timeout_ms) {
    long long deadline = net_now_ms() + timeout_ms;
    for (;;) {
        int left = WAIT_FOREVER;
        if (timeout_ms != WAIT_FOREVER) {
            long long remaining = deadline - net_now_ms();
            left = remaining > 0 ? (int)remaining : 0;
        }
        struct pollfd entry = {.fd = fd, .events = events};
        int ready = poll(&entry, 1, left);
        if (ready >= 0)
            return ready;
        if (errno != EINTR)
            return -1;
    }
}

/* A connect() in non-blocking mode returns at once; the socket becomes writable when the handshake ends,
   well or badly, and SO_ERROR says which. */
static bool connect_with_limit(int fd, const struct addrinfo *address, int timeout_ms) {
    if (!net_set_blocking(fd, false))
        return false;
    if (connect(fd, address->ai_addr, address->ai_addrlen) == 0)
        return true;
    if (errno != EINPROGRESS && errno != EINTR)
        return false;
    int ready = net_wait(fd, POLLOUT, timeout_ms);
    if (ready < 0)
        return false;
    if (ready == 0) {
        errno = ETIMEDOUT;
        return false;
    }
    int failure = 0;
    socklen_t length = sizeof failure;
    if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &failure, &length) < 0)
        return false;
    errno = failure;
    return failure == 0;
}

int net_connect(const char *host, const char *port, int type, int timeout_ms, const char **error) {
    struct addrinfo hints;
    memset(&hints, 0, sizeof hints);
    hints.ai_family = AF_UNSPEC;
    hints.ai_socktype = type;
    struct addrinfo *addresses = NULL;
    int lookup = getaddrinfo(host, port, &hints, &addresses);
    if (lookup != 0) {
        *error = gai_strerror(lookup);
        return -1;
    }
    int fd = -1;
    int failure = 0;
    for (struct addrinfo *address = addresses; address != NULL; address = address->ai_next) {
        fd = socket(address->ai_family, address->ai_socktype, address->ai_protocol);
        if (fd >= 0 && connect_with_limit(fd, address, timeout_ms))
            break;
        failure = errno;
        if (fd >= 0)
            close(fd);
        fd = -1;
    }
    freeaddrinfo(addresses);
    if (fd < 0)
        *error = strerror(failure);
    return fd;
}

bool net_send_all(int fd, const void *data, size_t length, int timeout_ms) {
    const char *next = data;
    while (length > 0) {
        ssize_t sent = send(fd, next, length, 0);
        if (sent >= 0) {
            next += sent;
            length -= (size_t)sent;
        } else if (errno == EAGAIN || errno == EWOULDBLOCK) {
            int ready = net_wait(fd, POLLOUT, timeout_ms);
            if (ready < 0)
                return false;
            if (ready == 0) {
                errno = ETIMEDOUT;
                return false;
            }
        } else if (errno != EINTR) {
            return false;
        }
    }
    return true;
}

ssize_t net_receive(int fd, void *data, size_t size, int timeout_ms) {
    for (;;) {
        int ready = net_wait(fd, POLLIN, timeout_ms);
        if (ready < 0)
            return -1;
        if (ready == 0) {
            errno = ETIMEDOUT;
            return -1;
        }
        ssize_t received = recv(fd, data, size, 0);
        /* poll() may announce data that the kernel then discards, such as a datagram with a bad checksum. */
        if (received >= 0 || (errno != EINTR && errno != EAGAIN && errno != EWOULDBLOCK))
            return received;
    }
}

void net_describe(const struct sockaddr *address, socklen_t length, char *text, size_t size) {
    char host[64];
    char port[16];
    if (getnameinfo(address, length, host, sizeof host, port, sizeof port, NI_NUMERICHOST | NI_NUMERICSERV) ==
        0)
        snprintf(text, size, strchr(host, ':') ? "[%s]:%s" : "%s:%s", host, port);
    else
        snprintf(text, size, "unknown address");
}

void net_wake(void) {
    int saved = errno;
    /* A full pipe is already readable, so a failed write loses nothing. */
    ssize_t ignored = write(wake_pipe[1], "", 1);
    (void)ignored;
    errno = saved;
}

static void on_signal(int number) {
    if (number != SIGCHLD)
        stop_requested = 1;
    net_wake();
}

int net_catch_signals(bool children_too) {
    if (pipe(wake_pipe) < 0 || !net_set_blocking(wake_pipe[0], false) ||
        !net_set_blocking(wake_pipe[1], false))
        return -1;
    struct sigaction action;
    memset(&action, 0, sizeof action);
    sigemptyset(&action.sa_mask);
    action.sa_handler = on_signal;
    if (sigaction(SIGINT, &action, NULL) < 0 || sigaction(SIGTERM, &action, NULL) < 0 ||
        (children_too && sigaction(SIGCHLD, &action, NULL) < 0))
        return -1;
    signal(SIGPIPE, SIG_IGN);
    return wake_pipe[0];
}

bool net_stop_requested(void) {
    return stop_requested != 0;
}

void net_hold_stop_signals(sigset_t *previous) {
    sigset_t signals;
    sigemptyset(&signals);
    sigaddset(&signals, SIGINT);
    sigaddset(&signals, SIGTERM);
    pthread_sigmask(SIG_BLOCK, &signals, previous);
}

void net_clear_wakeups(void) {
    char discarded[64];
    while (read(wake_pipe[0], discarded, sizeof discarded) > 0) {
    }
}
