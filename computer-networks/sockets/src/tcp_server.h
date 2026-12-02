/* The three designs of the TCP echo server. Each one accepts connections until SIGINT or SIGTERM comes and
   sends back to each client what the client sends. */
#ifndef TCP_SERVER_H
#define TCP_SERVER_H

#include <stdbool.h>
#include <stddef.h>

/* Clients served at the same time. Others wait in the queue of the listening socket. */
#define MAX_CLIENTS 128

struct tcp_server {
    int listener;       /* the listening socket, in non-blocking mode */
    int wakeups;        /* the descriptor of net_catch_signals() */
    size_t buffer_size; /* most bytes taken by one recv() */
    bool trace;         /* print every recv() and send() */
    bool nagle;         /* leave Nagle's algorithm on */
    unsigned accepted;  /* connections so far, which also number the clients */
};

/* Each returns true after a stop signal and false, with errno, when a call that it needs fails. */
bool serve_with_poll(struct tcp_server *server);
bool serve_with_processes(struct tcp_server *server);
bool serve_with_threads(struct tcp_server *server);

/* Accepts one connection, numbers it and prints it. Returns -1 when there is none to accept. */
int accept_client(struct tcp_server *server);

/* Serves one client from start to end with blocking calls: the body of a process or of a thread. */
void echo_until_closed(const struct tcp_server *server, int fd, unsigned id);

/* Prints the lines of the log that the designs share. */
void log_received(const struct tcp_server *server, unsigned id, size_t bytes);
void log_sent(const struct tcp_server *server, unsigned id, size_t bytes);
void log_closed(unsigned id, size_t total, const char *failure);

#endif
