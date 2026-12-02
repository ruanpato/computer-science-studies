/* One process per client. The child owns the connection and blocks on it; the parent only accepts, and
   collects the children that ended so that they do not stay as zombies. */
#include "net.h"
#include "tcp_server.h"

#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static _Noreturn void run_child(const struct tcp_server *server, int fd, const sigset_t *mask) {
    signal(SIGINT, SIG_DFL);
    signal(SIGTERM, SIG_DFL);
    sigprocmask(SIG_SETMASK, mask, NULL);
    close(server->listener);
    echo_until_closed(server, fd, server->accepted);
    fflush(stdout);
    _exit(0);
}

static void collect_ended(pid_t *children, size_t *count) {
    pid_t ended;
    while ((ended = waitpid(-1, NULL, WNOHANG)) > 0)
        for (size_t i = 0; i < *count; i++)
            if (children[i] == ended) {
                children[i] = children[--*count];
                break;
            }
}

bool serve_with_processes(struct tcp_server *server) {
    pid_t children[MAX_CLIENTS];
    size_t count = 0;
    bool working = true;
    while (working && !net_stop_requested()) {
        struct pollfd entries[2] = {
            {.fd = server->wakeups, .events = POLLIN},
            {.fd = count < MAX_CLIENTS ? server->listener : -1, .events = POLLIN},
        };
        if (poll(entries, 2, WAIT_FOREVER) < 0) {
            working = errno == EINTR;
            continue;
        }
        if (entries[0].revents) {
            net_clear_wakeups();
            collect_ended(children, &count);
        }
        if (!entries[1].revents)
            continue;
        int fd = accept_client(server);
        if (fd < 0)
            continue;
        /* A signal that comes between fork() and the first lines of the child waits until the child has its
           own handlers; otherwise the copied handler of the parent would swallow it. */
        sigset_t mask;
        net_hold_stop_signals(&mask);
        pid_t child = fork();
        if (child == 0)
            run_child(server, fd, &mask);
        sigprocmask(SIG_SETMASK, &mask, NULL);
        if (child > 0)
            children[count++] = child;
        else
            log_closed(server->accepted, 0, strerror(errno));
        /* The child has its own copy of the descriptor: the connection ends when both are closed. */
        close(fd);
    }
    for (size_t i = 0; i < count; i++)
        kill(children[i], SIGTERM);
    for (size_t i = 0; i < count; i++)
        while (waitpid(children[i], NULL, 0) < 0 && errno == EINTR) {
        }
    return working;
}
