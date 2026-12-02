/* A TCP echo client. With messages, it sends each one and waits for its echo. Without them, it copies the
   standard input to the server and what comes back to the standard output. */
#include "net.h"
#include "options.h"

#include <errno.h>
#include <getopt.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define PROGRAM "tcp_echo_client"
#define BUFFER_SIZE 16384

struct client {
    int fd;
    int timeout_ms;
    bool trace;
};

static void trace(const struct client *client, const char *what, size_t bytes) {
    if (client->trace)
        fprintf(stderr, PROGRAM ": %s %zu bytes\n", what, bytes);
}

static int fail(const char *reason) {
    fprintf(stderr, PROGRAM ": %s\n", reason);
    return EXIT_NETWORK;
}

static int fail_waiting(const struct client *client) {
    if (errno != ETIMEDOUT)
        return fail(strerror(errno));
    fprintf(stderr,
            PROGRAM ": the server was silent for %d ms. Is it an echo server? --timeout waits longer.\n",
            client->timeout_ms);
    return EXIT_NETWORK;
}

/* TCP has no messages, only bytes in order: the echo of one message may come in several pieces, and the
   client knows that it is whole because it knows how many bytes it sent. */
static int exchange(const struct client *client, const char *message) {
    size_t length = strlen(message);
    if (!net_send_all(client->fd, message, length, client->timeout_ms))
        return fail_waiting(client);
    trace(client, "sent", length);
    char *echo = malloc(length + 1);
    if (echo == NULL)
        return fail("out of memory");
    int status = EXIT_OK;
    size_t total = 0;
    while (total < length) {
        ssize_t received = net_receive(client->fd, echo + total, length - total, client->timeout_ms);
        if (received <= 0) {
            status = received == 0 ? fail("the server closed the connection before the whole echo came")
                                   : fail_waiting(client);
            break;
        }
        trace(client, "received", (size_t)received);
        total += (size_t)received;
    }
    if (status == EXIT_OK && memcmp(echo, message, length) != 0)
        status = fail("what came back is not what was sent");
    if (status == EXIT_OK) {
        fwrite(echo, 1, length, stdout);
        putchar('\n');
    }
    free(echo);
    return status;
}

static bool write_all(int fd, const char *data, size_t length) {
    while (length > 0) {
        ssize_t written = write(fd, data, length);
        if (written < 0 && errno != EINTR)
            return false;
        if (written > 0) {
            data += written;
            length -= (size_t)written;
        }
    }
    return true;
}

/* Sends and receives at the same time. A client that sent everything first and only then read would stop for
   ever with a large input: the server waits for room to send the echo back, and the client for room to send.
 */
static int copy_both_ways(const struct client *client) {
    static char outgoing[BUFFER_SIZE];
    static char incoming[BUFFER_SIZE];
    size_t start = 0;
    size_t end = 0;
    unsigned long long sent_total = 0;
    unsigned long long received_total = 0;
    bool input_open = true;
    for (;;) {
        bool pending = start < end;
        if (!pending && !input_open && received_total >= sent_total)
            break;
        struct pollfd entries[2] = {
            {.fd = input_open && !pending ? STDIN_FILENO : -1, .events = POLLIN},
            {.fd = client->fd, .events = (short)(pending ? POLLIN | POLLOUT : POLLIN)},
        };
        bool waiting_for_server = pending || received_total < sent_total;
        int ready = poll(entries, 2, waiting_for_server ? client->timeout_ms : WAIT_FOREVER);
        if (ready < 0) {
            if (errno == EINTR)
                continue;
            return fail(strerror(errno));
        }
        if (ready == 0) {
            errno = ETIMEDOUT;
            return fail_waiting(client);
        }
        if (entries[0].revents) {
            ssize_t got = read(STDIN_FILENO, outgoing, sizeof outgoing);
            if (got < 0 && errno != EINTR)
                return fail(strerror(errno));
            if (got == 0) {
                input_open = false;
                /* Half of the connection closes: the server reads an end of file and can still send. */
                shutdown(client->fd, SHUT_WR);
                trace(client, "closed its side after", (size_t)sent_total);
            }
            start = 0;
            end = got > 0 ? (size_t)got : 0;
        }
        if (entries[1].revents & POLLOUT) {
            ssize_t sent = send(client->fd, outgoing + start, end - start, 0);
            if (sent < 0 && errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR)
                return fail(strerror(errno));
            if (sent > 0) {
                start += (size_t)sent;
                sent_total += (size_t)sent;
                trace(client, "sent", (size_t)sent);
            }
        }
        if (entries[1].revents & (POLLIN | POLLHUP | POLLERR)) {
            ssize_t received = recv(client->fd, incoming, sizeof incoming, 0);
            if (received == 0)
                return fail("the server closed the connection before the whole echo came");
            if (received < 0 && errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR)
                return fail(strerror(errno));
            if (received > 0) {
                received_total += (size_t)received;
                trace(client, "received", (size_t)received);
                if (!write_all(STDOUT_FILENO, incoming, (size_t)received))
                    return fail(strerror(errno));
            }
        }
    }
    return received_total == sent_total ? EXIT_OK : fail("the server sent more than it received");
}

static void print_help(void) {
    printf(
        "Usage: " PROGRAM " [options] PORT [MESSAGE...]\n"
        "Sends each message to a TCP echo server and prints what comes back. Without a message, sends the\n"
        "standard input.\n\n"
        "  --host NAME     server to connect to (default 127.0.0.1)\n"
        "  --timeout MS    longest silence of the server to wait for (default 5000)\n"
        "  --trace         print how many bytes each send and each receive took\n"
        "  --help          this text\n");
}

int main(int argc, char **argv) {
    static const struct option options[] = {
        {"host", required_argument, NULL, 'H'},
        {"timeout", required_argument, NULL, 'T'},
        {"trace", no_argument, NULL, 't'},
        {"help", no_argument, NULL, 'h'},
        {NULL, 0, NULL, 0},
    };
    struct client client = {.timeout_ms = 5000};
    const char *host = "127.0.0.1";
    int option;
    while ((option = getopt_long(argc, argv, "", options, NULL)) != -1) {
        switch (option) {
        case 'H':
            host = optarg;
            break;
        case 'T':
            client.timeout_ms = parse_number(PROGRAM, "--timeout", optarg, 1, 600000);
            break;
        case 't':
            client.trace = true;
            break;
        case 'h':
            print_help();
            return EXIT_OK;
        default:
            usage_error(PROGRAM, "the command line has a mistake.");
        }
    }
    if (optind == argc)
        usage_error(PROGRAM,
                    "the port of the server is missing: it is in the first line that the server prints.");
    const char *port = argv[optind++];
    parse_number(PROGRAM, "the port", port, 1, 65535);

    signal(SIGPIPE, SIG_IGN);
    const char *error = NULL;
    client.fd = net_connect(host, port, SOCK_STREAM, client.timeout_ms, &error);
    if (client.fd < 0) {
        fprintf(stderr, PROGRAM ": cannot connect to %s:%s: %s. Is the server running on that port?\n", host,
                port, error);
        return EXIT_NETWORK;
    }
    int status = EXIT_OK;
    if (optind == argc)
        status = copy_both_ways(&client);
    for (int i = optind; i < argc && status == EXIT_OK; i++)
        status = exchange(&client, argv[i]);
    close(client.fd);
    return status;
}
