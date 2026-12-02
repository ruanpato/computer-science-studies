/* A UDP echo server on 127.0.0.1. One socket serves every client: there are no connections to accept. */
#include "net.h"
#include "options.h"

#include <errno.h>
#include <getopt.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define PROGRAM "udp_echo_server"
#define LARGEST_DATAGRAM 65507 /* 65535 minus 20 bytes of IPv4 header and 8 of UDP header */

struct udp_server {
    int fd;
    int wakeups;
    size_t buffer_size;
    int drop_every;
    bool trace;
    unsigned long received, dropped;
};

/* Takes one datagram and sends it back. Each recvmsg() gives one whole datagram, never half of one nor two
   together, and what does not fit in the buffer is lost. */
static void echo_one(struct udp_server *server, char *buffer) {
    struct sockaddr_storage address;
    struct iovec part = {.iov_base = buffer, .iov_len = server->buffer_size};
    struct msghdr message;
    memset(&message, 0, sizeof message);
    message.msg_name = &address;
    message.msg_namelen = sizeof address;
    message.msg_iov = &part;
    message.msg_iovlen = 1;
    ssize_t length = recvmsg(server->fd, &message, 0);
    if (length < 0)
        return;
    server->received++;
    char from[80];
    net_describe((struct sockaddr *)&address, message.msg_namelen, from, sizeof from);
    const char *cut = message.msg_flags & MSG_TRUNC ? ", the rest did not fit in the buffer" : "";
    bool dropped = server->drop_every > 0 && server->received % (unsigned long)server->drop_every == 0;
    if (server->trace)
        printf("datagram %lu from %s: %zd bytes%s%s\n", server->received, from, length, cut,
               dropped ? ", dropped on purpose" : "");
    if (dropped) {
        server->dropped++;
        return;
    }
    if (sendto(server->fd, buffer, (size_t)length, 0, (struct sockaddr *)&address, message.msg_namelen) < 0)
        printf("datagram %lu: no echo: %s\n", server->received, strerror(errno));
}

static void print_help(void) {
    printf("Usage: " PROGRAM " [options]\n"
           "Sends each datagram back to where it came from, on 127.0.0.1, until Ctrl+C or SIGTERM.\n\n"
           "  --port N        port to use; 0, the default, lets the system choose one\n"
           "  --buffer N      most bytes taken of a datagram, from 1 to %d (default %d)\n"
           "  --drop N        ignore one datagram in every N, as a network that loses them (default: none)\n"
           "  --trace         print every datagram\n"
           "  --help          this text\n\n"
           "The first line says the port: listening on 127.0.0.1:PORT (udp)\n",
           LARGEST_DATAGRAM, LARGEST_DATAGRAM);
}

int main(int argc, char **argv) {
    static const struct option options[] = {
        {"port", required_argument, NULL, 'p'}, {"buffer", required_argument, NULL, 'b'},
        {"drop", required_argument, NULL, 'd'}, {"trace", no_argument, NULL, 't'},
        {"help", no_argument, NULL, 'h'},       {NULL, 0, NULL, 0},
    };
    struct udp_server server = {.buffer_size = LARGEST_DATAGRAM};
    int port = 0;
    int option;
    while ((option = getopt_long(argc, argv, "", options, NULL)) != -1) {
        switch (option) {
        case 'p':
            port = parse_number(PROGRAM, "--port", optarg, 0, 65535);
            break;
        case 'b':
            server.buffer_size = (size_t)parse_number(PROGRAM, "--buffer", optarg, 1, LARGEST_DATAGRAM);
            break;
        case 'd':
            server.drop_every = parse_number(PROGRAM, "--drop", optarg, 1, 1000000);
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

    setvbuf(stdout, NULL, _IOLBF, BUFSIZ);
    char *buffer = malloc(server.buffer_size);
    server.wakeups = net_catch_signals(false);
    if (buffer == NULL || server.wakeups < 0) {
        perror(PROGRAM ": cannot start");
        return EXIT_NETWORK;
    }
    server.fd = net_bind_udp(port, &port);
    if (server.fd < 0 || !net_set_blocking(server.fd, false)) {
        fprintf(stderr, PROGRAM ": cannot use port %d: %s. Try another --port, or 0 for a free one.\n", port,
                strerror(errno));
        return EXIT_NETWORK;
    }
    printf("listening on 127.0.0.1:%d (udp)\n", port);
    bool working = true;
    while (working && !net_stop_requested()) {
        struct pollfd entries[2] = {
            {.fd = server.wakeups, .events = POLLIN},
            {.fd = server.fd, .events = POLLIN},
        };
        if (poll(entries, 2, WAIT_FOREVER) < 0) {
            working = errno == EINTR;
            if (!working)
                perror(PROGRAM);
            continue;
        }
        if (entries[1].revents)
            echo_one(&server, buffer);
    }
    close(server.fd);
    free(buffer);
    printf("stopped after %lu %s, %lu dropped\n", server.received,
           server.received == 1 ? "datagram" : "datagrams", server.dropped);
    return working ? EXIT_OK : EXIT_NETWORK;
}
