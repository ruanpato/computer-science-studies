/* One process and one thread for every client. poll() says which sockets are ready, so no call blocks: a
   client that is slow to read keeps its own bytes waiting in its own buffer. */
#include "net.h"
#include "tcp_server.h"

#include <errno.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

struct client {
    int fd;
    unsigned id;
    char *buffer;
    size_t start, end; /* buffer[start..end) was received and not sent back yet */
    size_t total;
};

static bool would_block(void) {
    return errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR;
}

/* Returns false when the connection is over. */
static bool send_pending(const struct tcp_server *server, struct client *client, const char **failure) {
    ssize_t sent = send(client->fd, client->buffer + client->start, client->end - client->start, 0);
    if (sent < 0) {
        if (would_block())
            return true;
        *failure = strerror(errno);
        return false;
    }
    client->start += (size_t)sent;
    log_sent(server, client->id, (size_t)sent);
    return true;
}

static bool receive_more(const struct tcp_server *server, struct client *client, const char **failure) {
    ssize_t received = recv(client->fd, client->buffer, server->buffer_size, 0);
    if (received < 0) {
        if (would_block())
            return true;
        *failure = strerror(errno);
        return false;
    }
    if (received == 0)
        return false;
    client->start = 0;
    client->end = (size_t)received;
    client->total += (size_t)received;
    log_received(server, client->id, (size_t)received);
    return send_pending(server, client, failure);
}

static void forget(struct client *client, const char *failure) {
    close(client->fd);
    free(client->buffer);
    log_closed(client->id, client->total, failure);
}

bool serve_with_poll(struct tcp_server *server) {
    struct client clients[MAX_CLIENTS];
    size_t count = 0;
    bool working = true;
    while (working && !net_stop_requested()) {
        struct pollfd entries[2 + MAX_CLIENTS];
        entries[0] = (struct pollfd){.fd = server->wakeups, .events = POLLIN};
        /* poll() skips a negative descriptor: a full server leaves new connections in the queue. */
        entries[1] = (struct pollfd){.fd = count < MAX_CLIENTS ? server->listener : -1, .events = POLLIN};
        for (size_t i = 0; i < count; i++) {
            /* Nothing more is read from a client until what it sent has gone back. The buffers of the kernel
               then fill up and TCP itself tells the client to slow down. */
            bool pending = clients[i].start < clients[i].end;
            entries[2 + i] = (struct pollfd){.fd = clients[i].fd, .events = pending ? POLLOUT : POLLIN};
        }
        if (poll(entries, 2 + count, WAIT_FOREVER) < 0) {
            if (errno == EINTR)
                continue;
            working = false;
            break;
        }
        if (entries[0].revents)
            net_clear_wakeups();
        /* From the last to the first, so that the client moved into a free place was already served. */
        for (size_t i = count; i-- > 0;) {
            if (!entries[2 + i].revents)
                continue;
            struct client *client = &clients[i];
            const char *failure = NULL;
            bool pending = client->start < client->end;
            if (!(pending ? send_pending(server, client, &failure)
                          : receive_more(server, client, &failure))) {
                forget(client, failure);
                clients[i] = clients[--count];
            }
        }
        if (entries[1].revents) {
            struct client client = {.fd = accept_client(server)};
            if (client.fd >= 0) {
                client.id = server->accepted;
                client.buffer = malloc(server->buffer_size);
                if (client.buffer == NULL || !net_set_blocking(client.fd, false))
                    forget(&client, strerror(errno));
                else
                    clients[count++] = client;
            }
        }
    }
    while (count > 0)
        forget(&clients[--count], "the server stopped");
    return working;
}
