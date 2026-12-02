/* A UDP echo client. UDP does not say whether a datagram arrived, so the client waits for each echo until a
   limit and sends again when it does not come. */
#include "net.h"
#include "options.h"

#include <arpa/inet.h>
#include <errno.h>
#include <getopt.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#define PROGRAM "udp_echo_client"
#define LARGEST_DATAGRAM 65507
/* Every datagram starts with its number, in network byte order. A reply that was late comes back with the
   number of an older datagram, and that is how the client tells it from the one it waits for. */
#define NUMBER_SIZE sizeof(uint32_t)
#define LARGEST_PAYLOAD (LARGEST_DATAGRAM - (int)NUMBER_SIZE)

struct client {
    int fd;
    int timeout_ms;
    int tries;
    bool trace;
    uint32_t number;
    unsigned long sent, repeated, ignored;
};

static char datagram[LARGEST_DATAGRAM];
static char reply[LARGEST_DATAGRAM];

static int fail(const char *reason) {
    fprintf(stderr, PROGRAM ": %s\n", reason);
    return EXIT_NETWORK;
}

static int fail_calling(void) {
    /* The kernel of the other side answers a datagram for a closed port with an ICMP message, and the next
       call on a connected socket reports it. No answer at all is the other possibility, and that is a
       timeout. */
    if (errno == ECONNREFUSED)
        return fail("no program is using that UDP port. Is the server running?");
    return fail(strerror(errno));
}

/* Waits for the reply with the number of the datagram. Returns its length, or -1 with errno. */
static ssize_t receive_reply(struct client *client) {
    long long deadline = net_now_ms() + client->timeout_ms;
    for (;;) {
        long long left = deadline - net_now_ms();
        ssize_t length = net_receive(client->fd, reply, sizeof reply, left > 0 ? (int)left : 0);
        if (length < 0)
            return -1;
        uint32_t number = 0;
        if (length >= (ssize_t)NUMBER_SIZE)
            memcpy(&number, reply, NUMBER_SIZE);
        if (length >= (ssize_t)NUMBER_SIZE && ntohl(number) == client->number)
            return length;
        client->ignored++;
        if (client->trace)
            fprintf(stderr, PROGRAM ": ignored a reply that is not for datagram %u\n",
                    (unsigned)client->number);
    }
}

/* Sends the payload that is already in `datagram`, after the number, and leaves its echo in `reply`. */
static int exchange(struct client *client, size_t payload) {
    client->number++;
    uint32_t number = htonl(client->number);
    memcpy(datagram, &number, NUMBER_SIZE);
    size_t length = NUMBER_SIZE + payload;
    for (int attempt = 1; attempt <= client->tries; attempt++) {
        client->sent++;
        client->repeated += attempt > 1;
        if (client->trace)
            fprintf(stderr, PROGRAM ": sent datagram %u, %zu bytes, try %d\n", (unsigned)client->number,
                    payload, attempt);
        if (!net_send_all(client->fd, datagram, length, client->timeout_ms))
            return fail_calling();
        ssize_t received = receive_reply(client);
        if (received >= 0) {
            if (client->trace)
                fprintf(stderr, PROGRAM ": received the echo of datagram %u, %zu bytes\n",
                        (unsigned)client->number, (size_t)received - NUMBER_SIZE);
            if ((size_t)received != length || memcmp(reply, datagram, length) != 0) {
                fprintf(stderr, PROGRAM ": the echo of datagram %u has %zu bytes and %zu were sent\n",
                        (unsigned)client->number, (size_t)received - NUMBER_SIZE, payload);
                return EXIT_NETWORK;
            }
            return EXIT_OK;
        }
        if (errno != ETIMEDOUT)
            return fail_calling();
        if (client->trace)
            fprintf(stderr, PROGRAM ": no echo in %d ms\n", client->timeout_ms);
    }
    fprintf(stderr, PROGRAM ": no echo of datagram %u after %d %s of %d ms. --timeout waits longer.\n",
            (unsigned)client->number, client->tries, client->tries == 1 ? "try" : "tries",
            client->timeout_ms);
    return EXIT_NETWORK;
}

static int send_messages(struct client *client, char **messages, int count) {
    for (int i = 0; i < count; i++) {
        size_t length = strlen(messages[i]);
        if (length > (size_t)LARGEST_PAYLOAD)
            return fail("a message does not fit in one datagram");
        memcpy(datagram + NUMBER_SIZE, messages[i], length);
        int status = exchange(client, length);
        if (status != EXIT_OK)
            return status;
        fwrite(reply + NUMBER_SIZE, 1, length, stdout);
        putchar('\n');
    }
    return EXIT_OK;
}

/* What each read() gives, a line when a person types, is one datagram. */
static int send_input(struct client *client, size_t size) {
    for (;;) {
        ssize_t got = read(STDIN_FILENO, datagram + NUMBER_SIZE, size);
        if (got < 0 && errno == EINTR)
            continue;
        if (got < 0)
            return fail(strerror(errno));
        if (got == 0)
            return EXIT_OK;
        int status = exchange(client, (size_t)got);
        if (status != EXIT_OK)
            return status;
        fwrite(reply + NUMBER_SIZE, 1, (size_t)got, stdout);
        fflush(stdout);
    }
}

static void print_help(void) {
    printf("Usage: " PROGRAM " [options] PORT [MESSAGE...]\n"
           "Sends each message to a UDP echo server as one datagram and prints what comes back. Without a "
           "message,\n"
           "sends the standard input, a piece at a time.\n\n"
           "  --host NAME     server to send to (default 127.0.0.1)\n"
           "  --timeout MS    how long to wait for each echo (default 500)\n"
           "  --tries N       times to send a datagram before giving up (default 3)\n"
           "  --size N        largest piece of the standard input, from 1 to %d (default 1024)\n"
           "  --trace         print every datagram sent, received and waited for in vain\n"
           "  --help          this text\n",
           LARGEST_PAYLOAD);
}

int main(int argc, char **argv) {
    static const struct option options[] = {
        {"host", required_argument, NULL, 'H'},
        {"timeout", required_argument, NULL, 'T'},
        {"tries", required_argument, NULL, 'n'},
        {"size", required_argument, NULL, 's'},
        {"trace", no_argument, NULL, 't'},
        {"help", no_argument, NULL, 'h'},
        {NULL, 0, NULL, 0},
    };
    struct client client = {.timeout_ms = 500, .tries = 3};
    const char *host = "127.0.0.1";
    int size = 1024;
    int option;
    while ((option = getopt_long(argc, argv, "", options, NULL)) != -1) {
        switch (option) {
        case 'H':
            host = optarg;
            break;
        case 'T':
            client.timeout_ms = parse_number(PROGRAM, "--timeout", optarg, 1, 600000);
            break;
        case 'n':
            client.tries = parse_number(PROGRAM, "--tries", optarg, 1, 1000);
            break;
        case 's':
            size = parse_number(PROGRAM, "--size", optarg, 1, LARGEST_PAYLOAD);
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
    /* connect() on a UDP socket sends nothing: it only fixes the address of the other side, so that datagrams
       from anywhere else are refused and the errors of that address are reported. */
    const char *error = NULL;
    client.fd = net_connect(host, port, SOCK_DGRAM, client.timeout_ms, &error);
    if (client.fd < 0) {
        fprintf(stderr, PROGRAM ": cannot use %s:%s: %s\n", host, port, error);
        return EXIT_NETWORK;
    }
    int status = optind < argc ? send_messages(&client, argv + optind, argc - optind)
                               : send_input(&client, (size_t)size);
    if (client.trace)
        fprintf(stderr, PROGRAM ": %lu datagrams sent, %lu of them again, %lu replies ignored\n", client.sent,
                client.repeated, client.ignored);
    close(client.fd);
    return status;
}
