/* A TCP echo server on 127.0.0.1 that handles several clients, in one of three designs. */
#include "net.h"
#include "options.h"
#include "tcp_server.h"

#include <errno.h>
#include <getopt.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define PROGRAM "tcp_echo_server"

static const struct {
    const char *name;
    bool (*serve)(struct tcp_server *server);
} designs[] = {
    {"poll", serve_with_poll},
    {"processes", serve_with_processes},
    {"threads", serve_with_threads},
};

int accept_client(struct tcp_server *server) {
    struct sockaddr_storage address;
    socklen_t length = sizeof address;
    int fd = accept(server->listener, (struct sockaddr *)&address, &length);
    if (fd < 0)
        return -1;
    /* Some systems give the new socket the non-blocking mode of the listening one. */
    if (!net_set_blocking(fd, true)) {
        close(fd);
        return -1;
    }
    /* Nagle's algorithm keeps a small segment back while an older one was not acknowledged, and the other
       side delays its acknowledgement in the hope of sending it with data. An echo in two pieces then waits
       for some 40 ms. */
    int yes = 1;
    if (!server->nagle)
        setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &yes, sizeof yes);
    char text[80];
    net_describe((struct sockaddr *)&address, length, text, sizeof text);
    printf("client %u: connected from %s\n", ++server->accepted, text);
    return fd;
}

void log_received(const struct tcp_server *server, unsigned id, size_t bytes) {
    if (server->trace)
        printf("client %u: recv() gave %zu bytes\n", id, bytes);
}

void log_sent(const struct tcp_server *server, unsigned id, size_t bytes) {
    if (server->trace)
        printf("client %u: send() took %zu bytes\n", id, bytes);
}

void log_closed(unsigned id, size_t total, const char *failure) {
    if (failure != NULL)
        printf("client %u: ended after %zu bytes: %s\n", id, total, failure);
    else
        printf("client %u: closed after %zu bytes\n", id, total);
}

void echo_until_closed(const struct tcp_server *server, int fd, unsigned id) {
    const char *failure = NULL;
    size_t total = 0;
    char *buffer = malloc(server->buffer_size);
    if (buffer == NULL) {
        log_closed(id, total, strerror(errno));
        return;
    }
    for (;;) {
        ssize_t received = net_receive(fd, buffer, server->buffer_size, WAIT_FOREVER);
        if (received <= 0) {
            if (received < 0)
                failure = strerror(errno);
            break;
        }
        total += (size_t)received;
        log_received(server, id, (size_t)received);
        if (!net_send_all(fd, buffer, (size_t)received, WAIT_FOREVER)) {
            failure = strerror(errno);
            break;
        }
        log_sent(server, id, (size_t)received);
    }
    free(buffer);
    log_closed(id, total, failure);
}

static void print_help(void) {
    printf("Usage: " PROGRAM " [options]\n"
           "Sends back to each client what it sends, on 127.0.0.1, until Ctrl+C or SIGTERM.\n\n"
           "  --design NAME   how clients share the server: poll (default), processes or threads\n"
           "  --port N        port to listen on; 0, the default, lets the system choose one\n"
           "  --buffer N      most bytes taken by one recv(), from 1 to 65536 (default 4096)\n"
           "  --nagle         leave Nagle's algorithm on (default: off, with TCP_NODELAY)\n"
           "  --trace         print every recv() and send()\n"
           "  --help          this text\n\n"
           "The first line says the port: listening on 127.0.0.1:PORT (tcp, DESIGN)\n");
}

int main(int argc, char **argv) {
    static const struct option options[] = {
        {"design", required_argument, NULL, 'd'},
        {"port", required_argument, NULL, 'p'},
        {"buffer", required_argument, NULL, 'b'},
        {"trace", no_argument, NULL, 't'},
        {"nagle", no_argument, NULL, 'n'},
        {"help", no_argument, NULL, 'h'},
        {NULL, 0, NULL, 0},
    };
    struct tcp_server server = {.buffer_size = 4096};
    size_t design = 0;
    int port = 0;
    int option;
    while ((option = getopt_long(argc, argv, "", options, NULL)) != -1) {
        switch (option) {
        case 'd':
            for (design = 0; design < sizeof designs / sizeof designs[0]; design++)
                if (strcmp(designs[design].name, optarg) == 0)
                    break;
            if (design == sizeof designs / sizeof designs[0])
                usage_error(PROGRAM, "there is no design '%s': choose poll, processes or threads.", optarg);
            break;
        case 'p':
            port = parse_number(PROGRAM, "--port", optarg, 0, 65535);
            break;
        case 'b':
            server.buffer_size = (size_t)parse_number(PROGRAM, "--buffer", optarg, 1, 65536);
            break;
        case 'n':
            server.nagle = true;
            break;
        case 't':
            server.trace = true;
            break;
        case 'h':
            print_help();
            return EXIT_OK;
        default:
            usage_error(PROGRAM, "the command line has a mistake.");
        }
    }
    if (optind < argc)
        usage_error(PROGRAM, "'%s' is not expected: the server only takes options.", argv[optind]);

    /* Whole lines, so that the lines of several processes do not mix and a script sees the port at once. */
    setvbuf(stdout, NULL, _IOLBF, BUFSIZ);
    server.wakeups = net_catch_signals(true);
    if (server.wakeups < 0) {
        perror(PROGRAM ": cannot catch signals");
        return EXIT_NETWORK;
    }
    server.listener = net_listen_tcp(port, &port);
    if (server.listener < 0 || !net_set_blocking(server.listener, false)) {
        fprintf(stderr, PROGRAM ": cannot listen on port %d: %s. Try another --port, or 0 for a free one.\n",
                port, strerror(errno));
        return EXIT_NETWORK;
    }
    printf("listening on 127.0.0.1:%d (tcp, %s)\n", port, designs[design].name);
    bool worked = designs[design].serve(&server);
    if (!worked)
        perror(PROGRAM);
    close(server.listener);
    printf("stopped after %u %s\n", server.accepted, server.accepted == 1 ? "client" : "clients");
    return worked ? EXIT_OK : EXIT_NETWORK;
}
